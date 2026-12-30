"""Patch run_batch2 in exp_dinkelbach_ext.py.

Two defects in the original check block:
  (1) bound_ok used the nominal floor floor_th = eps/delta.  The certified
      eps-oracle runs at cap = 0.9*eps and realises eps_k <= eps; the tightest
      observable floor is floor_meas = eps_max/delta.
  (2) inv_ok asserted  errs[k] <= floor  for all k >= 1.  The verified theorem
      gives  e_k <= eps/delta + rho^k (e_0 - eps/delta)_+  together with
      forward invariance of the region {e <= floor} ONCE ENTERED; it does not
      say e_k <= floor from k = 1.  Replaced by: check that, starting from the
      first index k_floor at which the iterate enters the floor region, every
      subsequent iterate stays inside it.  k_floor is recorded in the row.
"""
import io
import os
import py_compile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "workspace", "exp_dinkelbach_ext.py")

raw = open(EXP, "rb").read()
text = raw.decode("utf-8")
eol = "\r\n" if "\r\n" in text else "\n"
norm = text.replace("\r\n", "\n")

OLD = """            tol = 1e-13
            bound_ok = all(
                errs[k] <= floor_th + (rho ** k) * max(e0 - floor_th, 0.0) + tol
                for k in range(len(errs)))
            inv_ok = all(errs[k] <= floor_th + tol for k in range(1, len(errs)))
"""

NEW = """            tol = 1e-13
            bound_ok = all(
                errs[k] <= floor_meas + (rho ** k) * max(e0 - floor_meas, 0.0) + tol
                for k in range(len(errs)))
            _hits = [k for k in range(len(errs)) if errs[k] <= floor_meas + tol]
            k_floor = _hits[0] if _hits else None
            inv_ok = (k_floor is not None) and all(
                errs[k] <= floor_meas + tol for k in range(k_floor, len(errs)))
"""

if NEW.split("\n")[1].strip() in norm:
    print("ALREADY PATCHED")
elif OLD not in norm:
    print("PATTERN NOT FOUND")
    raise SystemExit(2)
else:
    norm = norm.replace(OLD, NEW, 1)
    # record k_floor in the row dict
    OLDROW = "                       bound_ok=bool(bound_ok), invariant_ok=bool(inv_ok),\n"
    NEWROW = ("                       bound_ok=bool(bound_ok), invariant_ok=bool(inv_ok),\n"
              "                       k_floor=(k_floor if k_floor is not None else -1),\n")
    if OLDROW in norm:
        norm = norm.replace(OLDROW, NEWROW, 1)
    else:
        print("NOTE: row-dict anchor not found, k_floor not recorded")
    out = norm.replace("\n", eol).encode("utf-8")
    open(EXP, "wb").write(out)
    print("PATCHED")

src = open(EXP, encoding="utf-8").read().splitlines()
for i, l in enumerate(src, 1):
    if "floor_meas" in l or "inv_ok" in l or "k_floor" in l or "bound_ok" in l:
        print("%5d: %s" % (i, l))

py_compile.compile(EXP, doraise=True)
print("PY_COMPILE OK")
