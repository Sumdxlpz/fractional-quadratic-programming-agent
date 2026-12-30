import io
import sys

path = "workspace/exp_dinkelbach_ext.py"
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 530
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 620
with io.open(path, "r", encoding="utf-8") as fh:
    lines = fh.readlines()
print("total lines:", len(lines))
for i in range(max(0, lo - 1), min(len(lines), hi)):
    sys.stdout.write("%5d| %s" % (i + 1, lines[i]))
