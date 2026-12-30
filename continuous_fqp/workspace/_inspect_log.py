import json, io, sys

p = "memory/research_log.jsonl"
with io.open(p, encoding="utf-8") as f:
    lines = [l for l in f if l.strip()]
print("num records:", len(lines))
last = json.loads(lines[-1])
print("keys:", sorted(last.keys()))
for k, v in last.items():
    s = str(v)
    print(f"  {k}: {s[:300]}")
print("types seen:", sorted(set(json.loads(l).get("type") for l in lines)))

import importlib
for m in ["numpy", "scipy", "cvxpy"]:
    try:
        mod = importlib.import_module(m)
        print(m, "OK", getattr(mod, "__version__", "?"))
    except Exception as e:
        print(m, "MISSING", type(e).__name__, e)
