"""Repair workspace/exp_dinkelbach_ext.py (two independent defects).

D1  line ~559 (run_batch3): dict(kind=..., K_obs_1e-6=K_obs, K_th_1e-6=K_th, ...)
    uses keyword names that are not identifiers -> SyntaxError at import time,
    so NO subcommand of the module can run.

D2  run_batch2 check block:
      bound_ok used the nominal floor  floor_th = eps/delta  although the
        certified eps-oracle runs at cap = 0.9*eps and realises eps_k <= eps;
        the tightest observable floor is floor_meas = eps_max/delta
        (verified variable-eps bound: e_k <= epsbar_k/delta + rho^k (e_0 - epsbar_k/delta)_+).
      inv_ok asserted  errs[k] <= floor  for ALL k >= 1, which is NOT what the
        verified theorem gives (it gives the entry bound above plus forward
        invariance of {e <= floor} once entered).  Replaced by: starting at the
        first index k_floor with errs[k_floor] <= floor_meas, every later
        iterate stays <= floor_meas + tol.  k_floor is stored in the row.
"""
import os
import py_compile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "workspace", "exp_dinkelbach_ext.py")

raw = open(EXP, "rb").read()
text = raw.decode("utf-8")
eol = "\r\n" if "\r\n" in text else "\n"
lines = [l.rstrip("\r") for l in text.split("\n")]
changed = []

# ---------------- D1: invalid keyword identifiers -------------------------
for i, ln in enumerate(lines):
    if "K_obs_1e-6=K_obs" in ln:
        ind = ln[: len(ln) - len(ln.lstrip())]
        lines[i] = ind + '**{"K_obs_1e-6": K_obs, "K_th_1e-6": K_th,'
        lines[i + 1] = ind + '   "bound_ok": bool(K_obs is not None and K_obs <= K_th)}))'
        changed.append("D1 line %d" % (i + 1))
        break
else:
    print("D1: pattern not found (maybe already fixed)")

# ---------------- D2: batch2 bound/invariance ----------------------------
for i, ln in enumerate(lines):
    if (
        ln.strip() == "bound_ok = all("
        and "floor_th + (rho ** k)" in lines[i + 1]
        and "for k in range(len(errs)))" in lines[i + 2]
        and "inv_ok = all(errs[k] <= floor_th + tol" in lines[i + 3]
    ):
        ind = ln[: len(ln) - len(ln.lstrip())]
        lines[i : i + 4] = [
            ind + "bound_ok = all(",
            ind + "    errs[k] <= floor_meas + (rho ** k) * max(e0 - floor_meas, 0.0) + tol",
            ind + "    for k in range(len(errs)))",
            ind + "_hits = [k for k in range(len(errs)) if errs[k] <= floor_meas + tol]",
            ind + "k_floor = _hits[0] if _hits else None",
            ind + "inv_ok = (k_floor is not None) and all(",
            ind + "    errs[k] <= floor_meas + tol for k in range(k_floor, len(errs)))",
        ]
        changed.append("D2 check block at line %d" % (i + 1))
        break
else:
    print("D2: check-block pattern not found (maybe already fixed)")

# ---------------- D2b: record k_floor in the batch2 row ------------------
for i, ln in enumerate(lines):
    if "invariant_ok=bool(inv_ok)" in ln and "k_floor" not in ln:
        ind = ln[: len(ln) - len(ln.lstrip())]
        lines.insert(i + 1, ind + "k_floor=(k_floor if k_floor is not None else -1),")
        changed.append("D2b row key at line %d" % (i + 1))
        break

if changed:
    open(EXP, "wb").write(eol.join(lines).encode("utf-8"))
    print("APPLIED:", "; ".join(changed))
else:
    print("NOTHING APPLIED")

src = open(EXP, encoding="utf-8").read().splitlines()
for i, l in enumerate(src, 1):
    if ("K_obs_1e-6" in l or "k_floor" in l or "inv_ok" in l
            or "floor_meas" in l or "errs[k] <= floor_" in l):
        print("%5d: %s" % (i, l))

py_compile.compile(EXP, doraise=True)
print("PY_COMPILE OK; size=%d" % os.path.getsize(EXP))
