import json, os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
jl = os.path.join(root, "memory", "research_log.jsonl")
md = os.path.join(root, "memory", "research_log.md")

recs = []
with open(jl, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            recs.append(json.loads(line))

print("jsonl records:", len(recs))
from collections import Counter
print("types:", dict(Counter(r.get("type") for r in recs)))

ids = ["rec-8b0dab74f3bf4483", "rec-2af4dc795cfa4276", "rec-b7bfa9cde5944a77",
       "rec-6417bf7f10ed4e2c", "rec-4ee6016d1d0c45fd"]
by_id = {r.get("id"): r for r in recs}
for i in ids:
    r = by_id.get(i)
    print(" ", i, "PRESENT" if r else "MISSING", "|", (r or {}).get("type"), "|", (r or {}).get("title", "")[:70])

md_text = open(md, "r", encoding="utf-8").read()
print("md size:", len(md_text))
for i in ids:
    print("  md contains", i, ":", i in md_text)
