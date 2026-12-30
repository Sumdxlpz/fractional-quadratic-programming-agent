"""Patch: lambda_star must not evaluate f at corners where D vanishes.

Needed for the Batch-3 control (d) 'D_vanishing' (B = I, b = 0, beta = 0 so
D(x) = ||x||^2 vanishes at the corner x = 0).  For every other instance
delta > 0, so no corner has D = 0 and the patch is a no-op there.
"""
import io
import os
import py_compile

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exp_dinkelbach_ext.py")

OLD = """    hi = np.inf
    for bits in itertools.product((0.0, 1.0), repeat=n):
        hi = min(hi, f_val(inst, np.array(bits)))
"""

NEW = """    hi = np.inf
    for bits in itertools.product((0.0, 1.0), repeat=n):
        _xc = np.array(bits)
        if D_val(inst, _xc) <= 0.0:      # D vanishes here (delta = 0 control)
            continue
        hi = min(hi, f_val(inst, _xc))
"""

with io.open(P, "r", encoding="utf-8") as f:
    src = f.read()

print("old size", len(src))
if NEW.split("\n")[3] in src:
    print("ALREADY PATCHED")
else:
    assert src.count(OLD) == 1, src.count(OLD)
    src = src.replace(OLD, NEW)
    with io.open(P, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    print("patched; new size", len(src))

py_compile.compile(P, doraise=True)
print("py_compile OK")
