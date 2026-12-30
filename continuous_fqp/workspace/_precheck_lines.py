"""Print selected line ranges of exp_dinkelbach_ext.py."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "workspace", "exp_dinkelbach_ext.py")
lines = open(EXP, encoding="utf-8").read().splitlines()
a, b = int(sys.argv[1]), int(sys.argv[2])
for i in range(a, min(b, len(lines)) + 1):
    print(f"{i:5d}: {lines[i-1]}")
