import json,glob,sys,collections
sys.path.insert(0,"src")
from blindspots.observers import quote_validity
from blindspots.specs import load_variant
root=sys.argv[1] if len(sys.argv)>1 else "runs"
rows=collections.defaultdict(list)
for f in glob.glob(f"{root}/sl5_facility/raw/single/*/*/run*.json"):
    r=json.load(open(f,encoding="utf-8"))
    q=quote_validity(r["threats"],load_variant("sl5_facility",r["variant"])) if r["threats"] else 0
    rows[r["model"]].append((r["parse_status"],r["n_threats"],round(q,2),round(r["cost_usd"],3),r.get("provider"),r.get("finish_reason")))
for m,v in sorted(rows.items()):
    bad=[x for x in v if x[0]!="ok" or x[1]<10 or x[2]<0.9 or x[5] not in ("stop",None)]
    print(f"{m:40} n={len(v):2} threats={sorted(x[1] for x in v)} quotes_min={min(x[2] for x in v)} cost/run=${sum(x[3] for x in v)/len(v):.3f} providers={sorted(set(x[4] for x in v))} {'FLAG '+str(bad) if bad else ''}")
