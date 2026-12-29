"""Task 1 of next_prompt4.md: why does the triangle-strengthened SDP fail to
close the certified gap on F5 (rank(A) = rank(B) = 2)?

Probes
  A. Inspect the optimal X_tri (eigenvalues, rank, off-diagonal spread,
     whether it is a cut matrix).
  B. Test the explicit family X(t) = (1-t) I + t J, t in [-1/(n-1), 1],
     which lies in the metric polytope MET_n for n >= 4 (Proposition Q).
     tr(M X(t)) = (1-t) tr(M) + t * 1^T M 1 is affine in t, so its minimum
     over the interval is min{1^T M 1, (n tr(M) - 1^T M 1)/(n-1)}.
     Compare with L_tri.
  C. Add hypermetric (pentagonal) inequalities with support 5 on top of the
     triangle inequalities (n = 12 only) and see whether the gap closes.

Outputs: workspace/results_f5_explain.json
"""
import json
import os
import sys
import time
from itertools import combinations, product

import numpy as np
import cvxpy as cp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_tri_n1214 import gen_f5, tri_constraints

HERE = os.path.dirname(os.path.abspath(__file__))


def hypermetric5(X, n):
    """Hypermetric inequalities with support 5: b in {+1,-1}^5, sum b = 1."""
    cons = []
    for S in combinations(range(n), 5):
        for signs in product((1, -1), repeat=5):
            if sum(signs) != 1:
                continue
            expr = 0
            for a in range(5):
                for c in range(a + 1, 5):
                    expr = expr + signs[a] * signs[c] * X[S[a], S[c]]
            cons.append(expr >= -2.0)
    return cons


def solve(M, c, n, triangle=True, hyper5=False, solver="CLARABEL", **kw):
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    if triangle:
        cons += tri_constraints(X, n)
    if hyper5:
        cons += hypermetric5(X, n)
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
    return Xv, prob.status, t


def main():
    rows = []
    for n in (12, 14):
        for seed in (1, 2):
            inst = gen_f5(n, seed)
            A, B, alpha, beta = inst["A"], inst["B"], inst["alpha"], inst["beta"]
            Xall = all_vertices(n)
            den = quad_vals(B, Xall) + beta
            num = quad_vals(A, Xall) + alpha
            fstar = float((num / den).min())
            d_min = float(den.min())
            M = A - fstar * B
            c = alpha - fstar * beta
            F_at = float(np.min(quad_vals(M, Xall) + c))

            Xtri, st, t_tri = solve(M, c, n, triangle=True)
            L_tri = float(np.trace(M @ Xtri) + c) if Xtri is not None else None

            trM = float(np.trace(M))
            oneM = float(np.ones(n) @ M @ np.ones(n))
            t_lo = -1.0 / (n - 1)
            val_lo = (1 - t_lo) * trM + t_lo * oneM
            val_hi = oneM
            uni_min = min(val_lo, val_hi)

            ev = np.linalg.eigvalsh(Xtri) if Xtri is not None else None
            off = Xtri - np.diag(np.diag(Xtri)) if Xtri is not None else None
            off_spread = float(off.max() - off.min()) if off is not None else None
            rank_tri = int(np.sum(ev > 1e-6)) if ev is not None else None

            rec = dict(n=n, seed=seed, f_star=fstar, d_min=d_min,
                       F_at_fstar=F_at, L_tri=L_tri, status=st, t_tri=t_tri,
                       gap_tri=(abs(L_tri) / d_min if L_tri is not None else None),
                       trM=trM, oneM=oneM,
                       uniform_val_lo=val_lo, uniform_val_hi=val_hi,
                       uniform_min=uni_min,
                       uniform_matches_tri=bool(L_tri is not None and
                                                abs(uni_min - L_tri) <= 1e-6),
                       eig_min=float(ev.min()) if ev is not None else None,
                       eig_max=float(ev.max()) if ev is not None else None,
                       rank_tri=rank_tri,
                       offdiag_spread=off_spread,
                       is_cut=bool(rank_tri == 1) if rank_tri is not None else None)
            rows.append(rec)
            print("F5 n=%2d s=%d  L_tri=%+.6f  uniform_min=%+.6f  match=%s  "
                  "rank(X_tri)=%s  off_spread=%.3f"
                  % (n, seed, L_tri, uni_min, rec["uniform_matches_tri"],
                     rank_tri, off_spread))

    # Part C: hypermetric support 5, n = 12 only
    hyp_rows = []
    for seed in (1, 2):
        n = 12
        inst = gen_f5(n, seed)
        A, B, alpha, beta = inst["A"], inst["B"], inst["alpha"], inst["beta"]
        Xall = all_vertices(n)
        den = quad_vals(B, Xall) + beta
        num = quad_vals(A, Xall) + alpha
        fstar = float((num / den).min())
        d_min = float(den.min())
        M = A - fstar * B
        c = alpha - fstar * beta
        Xh, sth, th = solve(M, c, n, triangle=True, hyper5=True)
        Lh = float(np.trace(M @ Xh) + c) if Xh is not None else None
        hyp_rows.append(dict(n=n, seed=seed, L_hyp=Lh, status=sth, t=th,
                             gap_hyp=(abs(Lh) / d_min if Lh is not None else None)))
        print("HYPER5 n=%2d s=%d  L_hyp=%+.6f  status=%s  t=%.2fs"
              % (n, seed, Lh if Lh is not None else float("nan"), sth, th))

    path = os.path.join(HERE, "results_f5_explain.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, hyper5=hyp_rows), fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
