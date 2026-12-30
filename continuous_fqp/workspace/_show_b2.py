import sys

path = "workspace/exp_dinkelbach_ext.py"
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 440
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 540
with open(path, "r", encoding="utf-8") as fh:
    lines = fh.readlines()
print("n_lines:", len(lines))
for i in range(max(0, lo - 1), min(len(lines), hi)):
    print(f"{i+1:5d}| {lines[i].rstrip()}")
