"""Print a line range of exp_dinkelbach_ext.py: python _show_range.py A B"""
import io
import sys

a = int(sys.argv[1]) if len(sys.argv) > 1 else 1
b = int(sys.argv[2]) if len(sys.argv) > 2 else 120
path = "workspace/exp_dinkelbach_ext.py"
with io.open(path, "r", encoding="utf-8", newline="") as fh:
    lines = fh.readlines()
print("n_lines:", len(lines))
for k in range(max(0, a - 1), min(len(lines), b)):
    sys.stdout.write("%5d| %s" % (k + 1, lines[k].replace("\r\n", "\n")))
