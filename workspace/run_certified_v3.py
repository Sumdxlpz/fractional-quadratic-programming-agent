"""Certified bounds v3: combined certificate + integrality-gap diagnostic.

Combines the two certified lower bounds
    lo_dink  = max_k  lam_k + L(lam_k)/d_min   (or /D_max when L >= 0)
    t_star   = sup{lam : L(lam) >= 0}          (bisection)
and the two certified upper bounds
    hi_dink  = min_k f(x_hat_k)
    hi_bis   = min_k f(x_hat_k)  from bisection
into a single interval [lo, hi] that is guaranteed to contain f*.

Key diagnostic: at lam = f* we have F(lam) = 0, so the certified lower bound
degenerates to  f* + L(f*)/d_min  (when L(f*) < 0).  Hence

    certified_gap  ~=  |L(f*)| / d_min ,

i.e. the quality of the certificate is governed by the Shor integrality gap
at the optimal Dinkelbach parameter.  This is measured directly below.

Outputs: workspace/results_certified_v3.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, inner_sdp
from run_certified_v2 import (certified_dinkelbach, certified_bisection,
                              gen_random, gen_maxcut, gen_rank1_psd,
                              gen_varying_den, sdp_lower_bound)

HERE = os.path.dirname(os.path.abspath(__file__))


def combined_certificate(inst, n_bisect=40, n_samples=200, seed=0, safety=1e-7):
    n = inst["n"]
    A = np.asarray(inst["A"], float)
    B = np.asarray(inst["B"], float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = all_vertices(n)
    den = quad_vals(B, X) + beta
    d_min = float(den.min())
    D_max = float(den.max())
    fvals = (quad_vals(A, X) + alpha) / den
    f_star = float(fvals.min())

    rd = certified_dinkelbach(inst, n_samples=n_samples, seed=seed, safety=safety)
    rb = certified_bisection(inst, n_bisect=n_bisect, n_samples=n_samples,
                             seed=seed, safety=safety)

    lo = rd["lo"]
    hi = rd["hi"]
    if rb.get("ok"):
        lo = max(lo, rb["t_star"])
        hi = min(hi, rb["hi"])

    # integrality-gap diagnostic at lam = f*
    M = A - f_star * B
    c = alpha - f_star * beta
    L_star, x_hat, U, info = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
    F_star = float(np.min(quad_vals(M, X) + c))
    gap_pred = abs(L_star) / d_min if L_star < 0 else 0.0

    return dict(n=n, f_star=f_star, d_min=d_min, D_max=D_max,
                lo_dinkelbach=rd["lo"], hi_dinkelbach=rd["hi"],
                t_star=rb.get("t_star") if rb.get("ok") else None,
                lo=float(lo), hi=float(hi),
                certified_gap=float(hi - lo),
                brackets=bool(lo - 1e-9 <= f_star <= hi + 1e-9),
                L_at_fstar=float(L_star), F_at_fstar=float(F_star),
                predicted_gap=float(gap_pred),
                sdp_status=info.get("sdp_status"))


def main():
    insts = []
    for n, seed in [(6, 101), (6, 202), (8, 404), (8, 505)]:
        insts.append(gen_random(n, seed))
    for n, seed in [(6, 303), (8, 707)]:
        insts.append(gen_maxcut(n, seed))
    for n, seed in [(6, 1), (8, 2), (10, 3)]:
        insts.append(gen_rank1_psd(n, seed))
    for n, seed in [(6, 11), (8, 12)]:
        insts.append(gen_varying_den(n, seed))

    recs = []
    print("=== combined certified interval [lo, hi] ===")
    for inst in insts:
        r = combined_certificate(inst)
        r["kind"] = inst["kind"]; r["seed"] = inst["seed"]
        recs.append(r)
        print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
              f"f*={r['f_star']:10.6f} lo={r['lo']:10.6f} hi={r['hi']:10.6f} "
              f"gap={r['certified_gap']:.3e} brackets={r['brackets']} "
              f"L(f*)={r['L_at_fstar']:10.6f} pred_gap={r['predicted_gap']:.3e}")

    n_ok = sum(1 for r in recs if r["brackets"])
    print(f"\nbrackets: {n_ok}/{len(recs)}")
    gaps = [r["certified_gap"] for r in recs]
    print(f"certified gap: min={min(gaps):.3e} median={np.median(gaps):.3e} "
          f"max={max(gaps):.3e}")

    out = dict(combined=recs)
    path = os.path.join(HERE, "results_certified_v3.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("Saved:", path)


if __name__ == "__main__":
    main()
