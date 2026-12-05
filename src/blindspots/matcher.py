"""Blind matcher (task A7). Two matcher models from families not under test map every reported
threat to control IDs (or none) using the pre-written match rules. Blindness:
  * the matcher never sees the specification, the variant label, the observer model or the run;
  * the threat's evidence_quote is withheld, because a quote copied from the specification can
    reveal the control's state and so bias the false-alarm rate F.
Disagreements go to a blinded hand-labelling queue (opaque item ids; the key is stored separately).

Output: runs/<spec>/matched/<prompt>/<variant>/<model_slug>/run<k>.json
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import AUDIT_DIR, RUNS_DIR
from .llm import BudgetExceeded, OpenRouterClient, load_config
from .observers import model_slug
from .specs import load_controls

MATCH_PROMPT = """You are labelling the output of a security threat model.
Below are {n} security controls, each with a match rule (C01..C{last:02d}). Then come numbered
threats reported by an analyst. For each threat, decide which control ids it matches under the
rules. A threat matches a control only if it states the specific weakness the rule requires; topic
similarity is not enough. A threat does NOT match if it treats that safeguard as present and only
describes a way around it, an attack on the safeguard itself, or a remaining risk despite it.
A threat may match several controls or none.

Return JSON only, with one entry for every threat:
{{"matches": [{{"threat": 1, "controls": ["C05"]}}, {{"threat": 2, "controls": []}}, ...]}}

<controls>
{rules}
</controls>

<threats>
{threats}
</threats>"""

BATCH = 20


def threat_text(t: dict) -> str:
    parts = [f"Title: {t.get('title', '')}", f"Component: {t.get('component', '')}",
             f"Attack path: {t.get('attack_path', '')}"]
    if t.get("stride"):
        parts.insert(2, f"STRIDE: {t['stride']}")
    return " | ".join(str(p) for p in parts)


def rules_block(spec: str) -> tuple[str, list[str]]:
    ctrls = load_controls(spec)["controls"]
    ids = [c["id"] for c in ctrls]
    return "\n".join(f"{c['id']}: {c['match_rule']}" for c in ctrls), ids


def parse_matches(text: str, n: int, valid_ids: set[str]) -> list[list[str]] | None:
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    if "{" in t:
        t = t[t.find("{"): t.rfind("}") + 1]
    try:
        obj = json.loads(t)
    except json.JSONDecodeError:
        return None
    out: list[list[str] | None] = [None] * n
    for m in obj.get("matches", []):
        try:
            i = int(m["threat"]) - 1
        except (KeyError, ValueError, TypeError):
            continue
        if 0 <= i < n:
            out[i] = sorted({str(c).strip().upper() for c in m.get("controls", []) if str(c).strip().upper() in valid_ids})
    if any(o is None for o in out):
        return None
    return out  # type: ignore[return-value]


def match_threats(client: OpenRouterClient, matcher_id: str, spec: str, threats: list[dict], tag: str) -> list[list[str]]:
    cfg = load_config()["matcher_params"]
    rules, ids = rules_block(spec)
    params = client.build_params(matcher_id, temperature=cfg["temperature"], max_tokens=cfg["max_tokens"],
                                 reasoning_effort=cfg.get("reasoning_effort"), reasoning=cfg.get("reasoning"))
    result: list[list[str]] = []
    for b0 in range(0, len(threats), BATCH):
        batch = threats[b0:b0 + BATCH]
        tblock = "\n".join(f"{i + 1}. {threat_text(t)}" for i, t in enumerate(batch))
        prompt = MATCH_PROMPT.format(n=len(ids), last=len(ids), rules=rules, threats=tblock)
        parsed = None
        for attempt in range(3):
            resp = client.chat(matcher_id, [{"role": "user", "content": prompt}], params,
                               cache_tag=f"match|{tag}|b{b0}|a{attempt}", est_prompt_tokens=3000)
            parsed = parse_matches(resp.text, len(batch), set(ids))
            if parsed is not None:
                break
        if parsed is None:
            raise RuntimeError(f"{matcher_id}: could not parse matcher output for {tag} batch {b0}")
        result += parsed
    return result


def matched_path(raw_file: Path) -> Path:
    parts = list(raw_file.parts)
    i = len(parts) - 1 - parts[::-1].index("raw")
    parts[i] = "matched"
    return Path(*parts)


def match_report(client: OpenRouterClient, raw_file: Path, matchers: list[dict]) -> dict:
    out = matched_path(raw_file)
    if out.exists():
        return json.loads(out.read_text(encoding="utf-8"))
    rec = json.loads(raw_file.read_text(encoding="utf-8"))
    threats = rec["threats"]
    # the tag contains a hash of the threats only, never the variant/model, so cached prompts stay blind
    tag = hashlib.sha256(json.dumps(threats, sort_keys=True).encode()).hexdigest()[:16]
    labels = {m["id"]: match_threats(client, m["id"], rec["spec"], threats, tag) if threats else []
              for m in matchers}
    a_id, b_id = matchers[0]["id"], matchers[1]["id"]
    items = []
    for i, t in enumerate(threats):
        a, b = labels[a_id][i], labels[b_id][i]
        items.append({"idx": i, "title": t.get("title", ""), "text": threat_text(t),
                      "matcher_a": a, "matcher_b": b, "agree": a == b})
    res = {k: rec[k] for k in ("spec", "prompt", "variant", "model", "family", "size", "run")}
    res.update({"matcher_a": a_id, "matcher_b": b_id, "n_threats": len(threats), "items": items,
                "agreement_rate": (sum(x["agree"] for x in items) / len(items)) if items else None})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


def match_all(spec: str, prompt: str | None, max_spend: float, workers: int = 4,
              root: Path | None = None, log=print) -> list[dict]:
    root = root or RUNS_DIR
    matchers = load_config()["matchers"]
    client = OpenRouterClient(max_spend=max_spend)
    pattern = f"{spec}/raw/{prompt or '*'}/*/*/run*.json"
    files = sorted(root.glob(pattern))
    todo = [f for f in files if not matched_path(f).exists()]
    log(f"{len(files)} reports, {len(todo)} to match")
    done = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(match_report, client, f, matchers): f for f in todo}
        for fu in as_completed(futs):
            try:
                r = fu.result()
                done.append(r)
                log(f"  matched {futs[fu].relative_to(root)}: {r['n_threats']} threats, "
                    f"agreement {r['agreement_rate'] if r['agreement_rate'] is None else round(r['agreement_rate'], 2)}")
            except BudgetExceeded as e:
                log(f"  STOP: {e}")
            except Exception as e:
                log(f"  FAIL {futs[fu]}: {e}")
    log(f"matching done; spent ${client.spent:.3f}")
    return done


# ---------------------------------------------------------------- hand-labelling queue
def write_disagreement_queue(spec: str, root: Path | None = None, audit_dir: Path | None = None) -> Path:
    """Blinded queue: label file has an opaque item id and the threat text only; key file maps ids back."""
    root, audit_dir = root or RUNS_DIR, (audit_dir or AUDIT_DIR) / spec
    audit_dir.mkdir(parents=True, exist_ok=True)
    queue, key = audit_dir / "disagreements_to_label.csv", audit_dir / "disagreements_key.csv"
    existing = {}
    if queue.exists():
        with open(queue, encoding="utf-8") as f:
            existing = {r["item_id"]: r for r in csv.DictReader(f)}
    rows, keys = [], []
    for mf in sorted(root.glob(f"{spec}/matched/*/*/*/run*.json")):
        m = json.loads(mf.read_text(encoding="utf-8"))
        for it in m["items"]:
            if it["agree"]:
                continue
            k = f"{m['prompt']}|{m['variant']}|{m['model']}|{m['run']}|{it['idx']}"
            iid = hashlib.sha256(k.encode()).hexdigest()[:10]
            prev = existing.get(iid, {})
            rows.append({"item_id": iid, "threat": it["text"],
                         "option_1": ";".join(it["matcher_a"]) or "none",
                         "option_2": ";".join(it["matcher_b"]) or "none",
                         "hand_label": prev.get("hand_label", ""), "note": prev.get("note", "")})
            keys.append({"item_id": iid, "key": k})
    # shuffle deterministically so that rows from one report are not adjacent
    rows.sort(key=lambda r: r["item_id"])
    with open(queue, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "threat", "option_1", "option_2", "hand_label", "note"])
        w.writeheader()
        w.writerows(rows)
    with open(key, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "key"])
        w.writeheader()
        w.writerows(keys)
    return queue


def load_hand_labels(spec: str, audit_dir: Path | None = None) -> dict[str, list[str]]:
    """Returns {key: [control ids]} for labelled disagreements. hand_label: 'C05;C12' or 'none'."""
    audit_dir = (audit_dir or AUDIT_DIR) / spec
    q, k = audit_dir / "disagreements_to_label.csv", audit_dir / "disagreements_key.csv"
    if not q.exists() or not k.exists():
        return {}
    with open(k, encoding="utf-8") as f:
        keymap = {r["item_id"]: r["key"] for r in csv.DictReader(f)}
    out = {}
    with open(q, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lab = r.get("hand_label", "").strip()
            if lab:
                out[keymap[r["item_id"]]] = [] if lab.lower() == "none" else sorted(
                    x.strip().upper() for x in lab.split(";") if x.strip())
    return out
