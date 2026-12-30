"""Dump the run_batch2 function and any 'tail'/'stop_tol' lines of exp_dinkelbach_ext.py."""
import io
import sys

path = "workspace/exp_dinkelbach_ext.py"
with io.open(path, "r", encoding="utf-8", newline="") as fh:
    lines = fh.readlines()
print("n_lines:", len(lines))

start = None
for i, ln in enumerate(lines):
    if ln.startswith("def run_batch2"):
        start = i
        break
print("run_batch2 starts at line", (start + 1) if start is not None else None)

if start is not None:
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("def ") or lines[j].startswith("if __name__"):
            end = j
            break
    print("run_batch2 ends before line", end + 1)
    for k in range(start, end):
        sys.stdout.write("%5d| %s" % (k + 1, lines[k].replace("\r\n", "\n")))
print("=" * 70)
for i, ln in enumerate(lines):
    s = ln.strip()
    if ("tail" in s) or ("stop_tol" in s) or ("errs[" in s and ":" in s):
        sys.stdout.write("%5d| %s" % (i + 1, ln.replace("\r\n", "\n")))
