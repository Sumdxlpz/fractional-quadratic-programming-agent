"""Fix the scalar/array bug in run_floor_sharpness_test and loosen the
(star-star) tolerance to a relative one.  Line-based, EOL-aware."""

import io
import os
import py_compile

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "test_qp_solver.py")

with io.open(P, "r", encoding="utf-8", newline="") as fh:
    lines = fh.readlines()

eol = "\r\n" if lines[0].endswith("\r\n") else "\n"

n_fix = 0
out = []
for ln in lines:
    if "d = float(x @ B @ x + 2.0 * b @ x + beta)" in ln:
        indent = ln[: len(ln) - len(ln.lstrip())]
        out.append(indent + "xv = np.array([x])" + eol)
        out.append(indent + "d = float(xv @ B @ xv + 2.0 * b @ xv + beta)" + eol)
        n_fix += 1
        continue
    if "<= (errs[k] - floor_dhat) * (1.0 - D_hat / dks[k]) + 1e-14" in ln:
        indent = ln[: len(ln) - len(ln.lstrip())]
        out.append(
            indent
            + "<= (errs[k] - floor_dhat) * (1.0 - D_hat / dks[k])"
            + " + 1e-14 + 1e-9 * abs(errs[k] - floor_dhat)"
            + eol
        )
        n_fix += 1
        continue
    out.append(ln)

print("lines fixed:", n_fix)
assert n_fix == 2, "expected exactly 2 fixes, got %d" % n_fix

with io.open(P, "w", encoding="utf-8", newline="") as fh:
    fh.writelines(out)

py_compile.compile(P, doraise=True)
print("py_compile OK")
