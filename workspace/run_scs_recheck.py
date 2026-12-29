"""Task 2 of next_prompt4.md: high-precision recheck of the rows of
results_tri_n1214.json whose status was `optimal_inaccurate`.

Those rows are (all in family F4, diag-sign-only):
    F4 n=12 s=1,  F4 n=14 s=1,  F4 n=14 s=2
For each we recompute L_tri with
    (i)   CLARABEL default,
    (ii)  CLARABEL with tightened tolerances,
    (iii) SCS with eps = 1e-9,
and compare with F(f*) (brute force over 2^n vertices) and with the certified
gap |L_tri| / d_min (Theorem A).

Outputs: workspace/results_scs_recheck.json
"""
import json
import os
import sys
import time

import numpy as np
import cvxpy as cp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_tri_n1214 import gen_f4, tri_constraints

HERE = os.path.dirname(os.path.abspath(__file__))

ROWS = [(12, 1), (14, 1), (14, 2)]


def solve_tri(M, c, n, solver, **kw):
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1] + tri_constraints(X, n)
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) + c), cons)
    t0 = time.perf_counter()
    try:
        prob.solve(solver=solver, **kw)
    except Exception as e:  # noqa: BLE001
        return None, "fail:%r" % (e,), time.perf_counter() - t0
    t = time.perf_counter() - t0
    if X.value is None:
        return None, prob.status, t
    Xv = 0.5 * (X.value + X.value.T)
    return float(np.trace(M @ Xv) + c), prob.status, t


def main():
    rows = []
    for n, seed in ROWS:
        inst = gen_f4(n, seed)
        A, B = inst["A"], inst["B"]
        alpha, beta = inst["alpha"], inst["beta"]
        Xall = all_vertices(n)
        den = quad_vals(B, Xall) + beta
        num = quad_vals(A, Xall) + alpha
        fstar = float((num / den).min())
        d_min = float(den.min())
        M = A - fstar * B
        c = alpha - fstar * beta
        F_at = float(np.min(quad_vals(M, Xall) + c))

        rec = dict(n=n, seed=seed, f_star=fstar, d_min=d_min, F_at_fstar=F_at,
                   runs=[])
        for tag, solver, kw in [
            ("clarabel_default", "CLARABEL", {}),
            ("clarabel_tight", "CLARABEL",
             dict(tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)),
            ("scs_1e-9", "SCS", dict(eps=1e-9, max_iters=200000)),
        ]:
            L, st, t = solve_tri(M, c, n, solver, **kw)
            r = dict(tag=tag, L_tri=L, status=st, t=t)
            if L is not None:
                r["gap_tri"] = abs(L) / d_min
                r["tri_valid"] = bool(L <= F_at + 1e-6)
                r["excess_over_F"] = float(L - F_at)
            rec["runs"].append(r)
            print("F4 n=%2d s=%d  %-16s  L_tri=%+.9e  status=%-20s "
                  "excess=%+.3e  t=%.2fs"
                  % (n, seed, tag, L if L is not None else float("nan"), st,
                     (L - F_at) if L is not None else float("nan"), t))
        rows.append(rec)
        print()

    summary = dict(
        n_rows=len(rows),
        all_scs_valid=all(r["tri_valid"] for rec in rows for r in rec["runs"]
                          if r["tag"] == "scs_1e-9" and "tri_valid" in r),
        max_excess_scs=max((r["excess_over_F"] for rec in rows
                            for r in rec["runs"]
                            if r["tag"] == "scs_1e-9" and "excess_over_F" in r),
                           default=None),
        max_excess_clarabel_default=max(
            (r["excess_over_F"] for rec in rows for r in rec["runs"]
             if r["tag"] == "clarabel_default" and "excess_over_F" in r),
            default=None),
    )
    print("SUMMARY:", json.dumps(summary, indent=1))
    path = os.path.join(HERE, "results_scs_recheck.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
