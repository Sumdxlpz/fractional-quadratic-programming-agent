"""Inspect the tail of memory/research_log.jsonl to learn the record schema."""
import json

PATH = "memory/research_log.jsonl"
lines = [l for l in open(PATH, "r", encoding="utf-8").read().splitlines() if l.strip()]
print("n_records =", len(lines))
last = json.loads(lines[-1])
print("last keys:", sorted(last.keys()))
print(json.dumps(last, indent=1, ensure_ascii=False)[:2000])

# find a failed_path record to copy its shape
for l in reversed(lines):
    r = json.loads(l)
    if r.get("type") == "failed_path":
        print("\n--- sample failed_path ---")
        print(json.dumps(r, indent=1, ensure_ascii=False)[:2000])
        break
