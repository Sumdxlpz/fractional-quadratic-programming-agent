"""Patch invalid keyword names in run_batch3 by line index."""
import io
import py_compile
import sys

path = "workspace/exp_dinkelbach_ext.py"
with io.open(path, "r", encoding="utf-8", newline="") as fh:
    lines = fh.readlines()

eol = "\r\n" if lines and lines[0].endswith("\r\n") else "\n"
print("eol:", repr(eol), "n_lines:", len(lines))

# locate the offending line by content, not by number
idx = None
for i, ln in enumerate(lines):
    if "K_obs_1e-6=" in ln:
        idx = i
        break
if idx is None:
    print("no offending line found (already patched?)")
    for i, ln in enumerate(lines):
        if "K_obs_1e-6" in ln:
            print("info line", i + 1, repr(ln))
    py_compile.compile(path, doraise=True)
    print("compile ok")
    sys.exit(0)

print("offending line", idx + 1, ":", repr(lines[idx]))
print("next line", idx + 2, ":", repr(lines[idx + 1]))

new1 = ('                          **{"K_obs_1e-6": K_obs,'
        ' "K_th_1e-6": K_th,' + eol)
new2 = ('                             "bound_ok": bool(K_obs is not None'
        ' and K_obs <= K_th)}))' + eol)
lines[idx] = new1
lines[idx + 1] = new2

with io.open(path, "w", encoding="utf-8", newline="") as fh:
    fh.writelines(lines)

py_compile.compile(path, doraise=True)
print("patched + compile ok")
