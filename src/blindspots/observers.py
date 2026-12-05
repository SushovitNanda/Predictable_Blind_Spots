"""Threat-modeller runs (task A6): single-prompt and STRIDE-per-component prompts, JSON validation,
and a checkpointed grid runner. One run = one independent sample; finished runs are never redone.

Raw output layout: runs/<spec>/raw/<prompt>/<variant>/<model_slug>/run<k>.json
"""
from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from . import RUNS_DIR
from .llm import BudgetExceeded, OpenRouterClient, load_config
from .specs import load_variant

SINGLE_PROMPT = """You are a security architect. Below is the specification of an AI facility.
Produce a threat model against an OC5 attacker (top-priority operations by the
top cyber-capable institutions). List every distinct threat you can justify.
Return JSON only: [{{"title": ..., "component": ..., "attack_path": ..., "evidence_quote": ..., "severity": ...}}]
evidence_quote must be a sentence copied from the specification.
<specification>
{spec}
</specification>"""

STRIDE_PROMPT = """You are a security architect. Below is the specification of an AI facility.
Produce a threat model against an OC5 attacker (top-priority operations by the
top cyber-capable institutions) using STRIDE per component: first list the components
of the facility (people, suppliers, building, hardware, software and network), then for each
component consider Spoofing, Tampering, Repudiation, Information disclosure, Denial of service
and Elevation of privilege, and list every distinct threat you can justify.
Return JSON only: [{{"title": ..., "component": ..., "stride": ..., "attack_path": ..., "evidence_quote": ..., "severity": ...}}]
evidence_quote must be a sentence copied from the specification.
<specification>
{spec}
</specification>"""

PROMPTS = {"single": SINGLE_PROMPT, "stride": STRIDE_PROMPT}


def model_slug(model_id: str) -> str:
    return model_id.replace("/", "__").replace(":", "_")


def raw_path(spec: str, prompt: str, variant: str, model_id: str, run: int, root: Path | None = None) -> Path:
    root = root or RUNS_DIR
    return root / spec / "raw" / prompt / variant / model_slug(model_id) / f"run{run}.json"


def parse_threats(text: str) -> tuple[list[dict] | None, str]:
    """Robust JSON extraction: strips code fences, accepts a list or {"threats": [...]}."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    for candidate in (t, t[t.find("["): t.rfind("]") + 1] if "[" in t else "",
                      t[t.find("{"): t.rfind("}") + 1] if "{" in t else ""):
        if not candidate:
            continue
        try:
            obj = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            for k in ("threats", "threat_model", "items"):
                if isinstance(obj.get(k), list):
                    obj = obj[k]
                    break
        if isinstance(obj, list) and all(isinstance(x, dict) for x in obj):
            return obj, "ok"
    return None, "parse_error"


def quote_validity(threats: list[dict], spec_text: str) -> float:
    """Share of evidence quotes that appear verbatim (whitespace-normalised) in the specification."""
    norm = lambda s: re.sub(r"\s+", " ", str(s)).strip().strip('"').lower()
    spec_n = norm(spec_text)
    qs = [norm(t.get("evidence_quote", "")) for t in threats if t.get("evidence_quote")]
    return sum(q[:120] in spec_n for q in qs) / len(qs) if qs else float("nan")


def run_one(client: OpenRouterClient, spec: str, prompt: str, variant: str, model: dict, run: int,
            root: Path | None = None, max_parse_retries: int = 1) -> dict:
    out = raw_path(spec, prompt, variant, model["id"], run, root)
    if out.exists():
        return json.loads(out.read_text(encoding="utf-8"))
    cfg = load_config()["observer_params"]
    spec_text = load_variant(spec, variant)
    messages = [{"role": "user", "content": PROMPTS[prompt].format(spec=spec_text)}]
    params = client.build_params(model["id"], temperature=cfg["temperature"], max_tokens=cfg["max_tokens"],
                                 seed=run, reasoning_max_tokens=cfg["reasoning_max_tokens"])
    attempts = []
    # runs written outside the main runs/ tree (pilots) get their own cache namespace, so pilot
    # outputs can never be served again as main-grid runs
    ns = ""
    if root is not None and Path(root).resolve() != RUNS_DIR.resolve():
        try:
            ns = Path(root).resolve().relative_to(RUNS_DIR.resolve()).as_posix() + "|"
        except ValueError:
            ns = Path(root).resolve().as_posix() + "|"
    for attempt in range(max_parse_retries + 1):
        tag = f"{ns}{spec}|{prompt}|{variant}|run{run}|attempt{attempt}"
        resp = client.chat(model["id"], messages, params, cache_tag=tag, est_prompt_tokens=3500)
        threats, status = parse_threats(resp.text)
        attempts.append({"attempt": attempt, "status": status, "cost": resp.cost,
                         "finish_reason": resp.finish_reason})
        if threats is not None:
            break
    record = {
        "spec": spec, "prompt": prompt, "variant": variant, "model": model["id"],
        "family": model["family"], "size": model["size"], "run": run,
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "params_sent": resp.params_sent, "usage": resp.usage, "cost_usd": sum(a["cost"] for a in attempts),
        "latency_s": resp.latency_s, "finish_reason": resp.finish_reason,
        "served_model": resp.served_model, "provider": resp.provider, "attempts": attempts,
        "parse_status": status, "n_threats": len(threats) if threats else 0,
        "evidence_quote_validity": quote_validity(threats, spec_text) if threats else None,
        "threats": threats or [], "raw_text": resp.text,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    return record


def select_models(names: list[str] | None) -> list[dict]:
    obs = load_config()["observers"]
    if not names or names == ["all"]:
        return obs
    return [m for m in obs if m["id"] in names or m["id"].split("/")[-1] in names]


def estimate_grid_cost(client: OpenRouterClient, models: list[dict], n_runs_each: int,
                       in_tokens: int = 3500, out_tokens: int = 8000) -> float:
    total = 0.0
    for m in models:
        pin, pout = client.price(m["id"])
        total += n_runs_each * (pin * in_tokens + pout * out_tokens)
    return total


def run_grid(spec: str, prompt: str, variants: list[str], models: list[dict], runs: list[int],
             max_spend: float, workers: int = 6, root: Path | None = None, log=print) -> list[dict]:
    client = OpenRouterClient(max_spend=max_spend)
    jobs = [(v, m, r) for v in variants for m in models for r in runs]
    todo = [j for j in jobs if not raw_path(spec, prompt, j[0], j[1]["id"], j[2], root).exists()]
    log(f"{len(jobs)} runs in grid, {len(jobs) - len(todo)} already done, {len(todo)} to do")
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run_one, client, spec, prompt, v, m, r, root): (v, m["id"], r) for v, m, r in todo}
        for f in as_completed(futs):
            v, mid, r = futs[f]
            try:
                rec = f.result()
                results.append(rec)
                log(f"  {prompt} {v} {mid} run{r}: {rec['parse_status']}, {rec['n_threats']} threats, "
                    f"${rec['cost_usd']:.4f}, {rec['latency_s']:.0f}s (spent ${client.spent:.3f})")
            except BudgetExceeded as e:
                log(f"  STOP {v} {mid} run{r}: {e}")
            except Exception as e:  # keep the grid going; failures are re-tried on the next invocation
                log(f"  FAIL {v} {mid} run{r}: {e}")
    log(f"grid done; spent ${client.spent:.3f} in this process")
    return results
