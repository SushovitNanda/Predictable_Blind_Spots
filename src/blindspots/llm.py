"""OpenRouter client with disk cache, retries, cost log and a hard spending guard (task A5).

* The API key is read from the environment variable OPENROUTER_API_KEY, or from a .env file in the
  repo root or its parent folder (key name matched case-insensitively, e.g. OpenRouter_API_KEY).
* Every call is cached on disk under runs/cache/ keyed by (model, messages, params, cache_tag).
  Independent "seeds" use different cache_tags, so re-running a script never re-buys a finished run.
* Every paid call is appended to runs/cost_log.csv. Before each call the guard sums the costs logged
  by this process and refuses to exceed max_spend.
* Parameters a model does not support (per OpenRouter's /models metadata) are dropped, and the
  parameters actually sent are returned with the response so that they can be recorded per run.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml

from . import CONFIG_DIR, REPO_ROOT, RUNS_DIR

API_BASE = "https://openrouter.ai/api/v1"
CACHE_DIR = RUNS_DIR / "cache"
COST_LOG = RUNS_DIR / "cost_log.csv"
MODELS_META = CACHE_DIR / "openrouter_models.json"


class BudgetExceeded(RuntimeError):
    pass


def load_config() -> dict:
    with open(CONFIG_DIR / "models.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key.strip()
    for env_path in (REPO_ROOT / ".env", REPO_ROOT.parent / ".env"):
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    if k.strip().upper() == "OPENROUTER_API_KEY":
                        return v.strip().strip('"').strip("'")
    raise RuntimeError("No OpenRouter key: set OPENROUTER_API_KEY or put OpenRouter_API_KEY=... in ../.env")


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def fetch_models_meta(refresh: bool = False) -> dict:
    """Public model list (no key needed). Cached; refresh before the main grid."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if MODELS_META.exists() and not refresh:
        data = json.loads(MODELS_META.read_text(encoding="utf-8"))
    else:
        r = requests.get(f"{API_BASE}/models", timeout=60)
        r.raise_for_status()
        data = r.json()
        MODELS_META.write_text(json.dumps(data), encoding="utf-8")
    return {m["id"]: m for m in data["data"]}


@dataclass
class LLMResponse:
    model: str
    text: str
    reasoning: str | None
    usage: dict
    cost: float
    params_sent: dict
    finish_reason: str | None
    cached: bool
    latency_s: float
    served_model: str | None = None   # model id the API reports it actually served
    provider: str | None = None       # upstream provider OpenRouter routed to
    raw: dict = field(repr=False, default_factory=dict)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "raw"}


class OpenRouterClient:
    def __init__(self, max_spend: float | None = None, timeout: int = 600, max_retries: int = 5):
        cfg = load_config()
        self.key = load_api_key()
        self.max_spend = cfg.get("default_max_spend_usd", 5.0) if max_spend is None else max_spend
        self.timeout = timeout
        self.max_retries = max_retries
        self.spent = 0.0
        self._lock = threading.Lock()
        self.meta = fetch_models_meta()
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # ---------- parameters ----------
    def supported(self, model: str) -> set[str]:
        m = self.meta.get(model)
        return set(m.get("supported_parameters", [])) if m else set()

    def price(self, model: str) -> tuple[float, float]:
        """USD per token (prompt, completion)."""
        p = self.meta.get(model, {}).get("pricing", {})
        return float(p.get("prompt", 0) or 0), float(p.get("completion", 0) or 0)

    def build_params(self, model: str, temperature=None, max_tokens=None, seed=None,
                     reasoning_max_tokens=None, reasoning_effort=None, response_format=None,
                     reasoning: dict | None = None) -> dict:
        sup = self.supported(model)
        params: dict = {}
        if temperature is not None and "temperature" in sup:
            params["temperature"] = temperature
        if max_tokens is not None:
            params["max_tokens"] = max_tokens
        if seed is not None and "seed" in sup:
            params["seed"] = seed
        if "reasoning" in sup and reasoning is not None:
            params["reasoning"] = dict(reasoning)
        elif "reasoning" in sup and (reasoning_max_tokens or reasoning_effort):
            params["reasoning"] = ({"max_tokens": reasoning_max_tokens} if reasoning_max_tokens
                                   else {"effort": reasoning_effort})
        if response_format is not None and "response_format" in sup:
            params["response_format"] = response_format
        return params

    # ---------- cost guard ----------
    def _log_cost(self, model: str, tag: str, usage: dict, cost: float, latency: float):
        new = not COST_LOG.exists()
        with self._lock, open(COST_LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["utc", "model", "tag", "prompt_tokens", "completion_tokens",
                            "reasoning_tokens", "cost_usd", "latency_s"])
            details = usage.get("completion_tokens_details") or {}
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), model, tag,
                        usage.get("prompt_tokens"), usage.get("completion_tokens"),
                        details.get("reasoning_tokens"), f"{cost:.6f}", f"{latency:.1f}"])

    def _reserve(self, model: str, est_cost: float):
        with self._lock:
            if self.spent + est_cost > self.max_spend:
                raise BudgetExceeded(f"Spending guard: spent ${self.spent:.3f}, next call to {model} "
                                     f"(est. ${est_cost:.3f}) would pass max_spend ${self.max_spend:.2f}")

    def credits(self) -> dict:
        r = requests.get(f"{API_BASE}/credits", headers={"Authorization": f"Bearer {self.key}"}, timeout=30)
        r.raise_for_status()
        d = r.json()["data"]
        d["remaining"] = d["total_credits"] - d["total_usage"]
        return d

    # ---------- call ----------
    def chat(self, model: str, messages: list[dict], params: dict | None = None,
             cache_tag: str = "", use_cache: bool = True, est_prompt_tokens: int = 4000) -> LLMResponse:
        params = dict(params or {})
        key = _hash({"model": model, "messages": messages, "params": params, "tag": cache_tag})
        path = CACHE_DIR / f"{key}.json"
        if use_cache and path.exists():
            d = json.loads(path.read_text(encoding="utf-8"))
            d["cached"] = True
            return LLMResponse(**d)

        pin, pout = self.price(model)
        est = pin * est_prompt_tokens + pout * params.get("max_tokens", 4000)
        self._reserve(model, est)

        body = {"model": model, "messages": messages, "usage": {"include": True}, **params}
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json",
                   "X-Title": "blind-spots research harness"}
        last_err = None
        for attempt in range(self.max_retries):
            t0 = time.time()
            try:
                r = requests.post(f"{API_BASE}/chat/completions", headers=headers, json=body,
                                  timeout=self.timeout)
                if r.status_code in (408, 429, 500, 502, 503, 504):
                    last_err = f"HTTP {r.status_code}: {r.text[:300]}"
                    time.sleep(min(60, 2 ** attempt * 3))
                    continue
                if r.status_code == 402 and "in_flight" in r.text:
                    # OpenRouter caps concurrent spend at low balances; wait and retry
                    last_err = f"HTTP 402 in-flight budget: {r.text[:200]}"
                    time.sleep(min(120, 15 * (attempt + 1)))
                    continue
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code} from {model}: {r.text[:800]}")
                data = r.json()
                if "error" in data:
                    last_err = f"API error: {data['error']}"
                    time.sleep(min(60, 2 ** attempt * 3))
                    continue
                latency = time.time() - t0
                choice = data["choices"][0]
                msg = choice.get("message", {})
                usage = data.get("usage", {}) or {}
                cost = float(usage.get("cost") or 0.0)
                if cost == 0.0:  # fall back to list prices
                    cost = pin * (usage.get("prompt_tokens") or 0) + pout * (usage.get("completion_tokens") or 0)
                with self._lock:
                    self.spent += cost
                self._log_cost(model, cache_tag, usage, cost, latency)
                resp = LLMResponse(model=model, text=msg.get("content") or "",
                                   reasoning=msg.get("reasoning"), usage=usage, cost=cost,
                                   params_sent=params, finish_reason=choice.get("finish_reason"),
                                   cached=False, latency_s=latency, served_model=data.get("model"),
                                   provider=data.get("provider"))
                path.write_text(json.dumps(resp.to_dict(), ensure_ascii=False), encoding="utf-8")
                return resp
            except (requests.Timeout, requests.ConnectionError) as e:
                last_err = repr(e)
                time.sleep(min(60, 2 ** attempt * 3))
        raise RuntimeError(f"{model}: failed after {self.max_retries} attempts; last error: {last_err}")
