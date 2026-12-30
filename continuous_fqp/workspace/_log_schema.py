"""Inspect the exact schema/format of the last research_log.jsonl record."""

import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = os.path.join(ROOT, "memory", "research_log.jsonl")

with io.open(P, "r", encoding="utf-8") as fh:
    lines = [ln for ln in fh if ln.strip()]

print("n_records:", len(lines))
rec = json.loads(lines[-1])
print("keys:", sorted(rec.keys()))
for k in sorted(rec.keys()):
    v = rec[k]
    s = repr(v)
    print("  %-14s %s" % (k, s[:300]))
print("---- types seen ----")
types = {}
for ln in lines:
    r = json.loads(ln)
    types[r.get("type")] = types.get(r.get("type"), 0) + 1
print(types)
print("---- titles containing 'floor' or 'Batch-2' ----")
for ln in lines:
    r = json.loads(ln)
    t = r.get("title", "")
    if "floor" in t.lower() or "Batch-2" in t or "Batch 2" in t:
        print(" ", r["id"], r["type"], "|", t[:110])
