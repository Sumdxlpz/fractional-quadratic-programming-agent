"""Generalization of Proposition T (task 2 of next_prompt6).

Family: n odd >= 5, p in [1,n], q in [0,n],
    A = 11^T - sum_{i in S} e_i e_i^T   (|S| = p)
    B = 11^T + sum_{j in T} e_j e_j^T   (|T| = q)
    alpha = 0, beta = 1.
Then num(x) = s^2 - p, den(x) = s^2 + q + 1 with s = sum x_i (odd, so s^2 >= 1).
Predicted:
    f* = (1-p)/(q+2),  d_min = q+2,
    L_shor(f*) = L_tri(f*) = -(p+q+1)/(q+2),
    certified gap = (p+q+1)/(q+2)^2.
Proposition T is the case p = q = 1 (gap 1/3).
"""
import json
import itertools
from fractions import Fraction as F

import numpy as np
import cvxpy as cp

OUT = "workspace/results_prop_T_general.json"


def exact_scan(n, p, q):
    S = list(range(p))
    T = list(range(q))
    best = None
    best_x = None
    dmin = None
    for x in itertools.product([-1, 1], repeat=n):
        s = sum(x)
        num = s * s - sum(x[i] * x[i] for i in S)
        den = s * s + sum(x[j] * x[j] for j in T) + 1
        f = F(num, den)
        if best is None or f < best:
            best = f
            best_x = x
        if dmin is None or den < dmin:
            dmin = den
    return best, best_x, dmin


def sdp_L(n, p, q, lam):
    """L(lam) = min tr((A - lam B) X) + alpha - lam beta over X>=0, diag X = 1."""
    A = np.ones((n, n))
    for i in range(p):
        A[i, i] -= 1.0
    B = np.ones((n, n))
    for j in range(q):
        B[j, j] += 1.0
    M = A - lam * B
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) - lam), cons)
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.SCS, eps=1e-9)
    return float(prob.value), prob.status


def tri_L(n, p, q, lam):
    """Same but with triangle inequalities added."""
    A = np.ones((n, n))
    for i in range(p):
        A[i, i] -= 1.0
    B = np.ones((n, n))
    for j in range(q):
        B[j, j] += 1.0
    M = A - lam * B
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                cons += [X[i, j] + X[j, k] + X[i, k] >= -1,
                         X[i, j] - X[j, k] - X[i, k] >= -1,
                         -X[i, j] + X[j, k] - X[i, k] >= -1,
                         -X[i, j] - X[j, k] + X[i, k] >= -1]
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) - lam), cons)
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.SCS, eps=1e-9)
    return float(prob.value), prob.status


def main():
    rows = []
    cases = []
    for n in (5, 7, 9):
        for (p, q) in [(1, 1), (1, 0), (2, 0), (3, 1), (n, 0), (n, n), (1, n)]:
            if p <= n and q <= n:
                cases.append((n, p, q))

    for (n, p, q) in cases:
        fstar, xstar, dmin = exact_scan(n, p, q)
        pred_f = F(1 - p, q + 2)
        pred_dmin = F(q + 2)
        pred_L = F(-(p + q + 1), q + 2)
        pred_gap = F(p + q + 1, (q + 2) ** 2)

        # L(lam) formula for lam <= 1:  -p - lam*(q+1)
        L_formula = -F(p) - fstar * (q + 1)
        gap = abs(L_formula) / dmin

        Ls, st_s = sdp_L(n, p, q, float(fstar))
        Lt, st_t = tri_L(n, p, q, float(fstar))

        rows.append({
            "n": n, "p": p, "q": q,
            "f_star": str(fstar), "f_star_pred": str(pred_f),
            "f_ok": fstar == pred_f,
            "d_min": str(dmin), "d_min_pred": str(pred_dmin),
            "dmin_ok": dmin == pred_dmin,
            "L_formula": str(L_formula), "L_pred": str(pred_L),
            "L_ok": L_formula == pred_L,
            "gap_exact": str(gap), "gap_pred": str(pred_gap),
            "gap_ok": gap == pred_gap,
            "L_shor_sdp": Ls, "status_shor": st_s,
            "L_tri_sdp": Lt, "status_tri": st_t,
            "sdp_matches_formula": abs(Ls - float(L_formula)) < 1e-6,
            "tri_matches_formula": abs(Lt - float(L_formula)) < 1e-6,
            "gap_float": float(gap),
        })

    summary = {
        "n_cases": len(rows),
        "all_f_ok": all(r["f_ok"] for r in rows),
        "all_dmin_ok": all(r["dmin_ok"] for r in rows),
        "all_L_ok": all(r["L_ok"] for r in rows),
        "all_gap_ok": all(r["gap_ok"] for r in rows),
        "all_sdp_match": all(r["sdp_matches_formula"] for r in rows),
        "all_tri_match": all(r["tri_matches_formula"] for r in rows),
        "max_gap": max(r["gap_float"] for r in rows),
        "max_gap_case": max(rows, key=lambda r: r["gap_float"])["n"],
        "max_gap_pq": (max(rows, key=lambda r: r["gap_float"])["p"],
                       max(rows, key=lambda r: r["gap_float"])["q"]),
    }
    out = {"summary": summary, "rows": rows}
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(summary, indent=1))
    for r in rows:
        print(f"n={r['n']:2d} p={r['p']:2d} q={r['q']:2d}  f*={r['f_star']:>8s} "
              f"L={r['L_formula']:>10s} gap={r['gap_exact']:>10s} "
              f"Lshor={r['L_shor_sdp']:+.6f} Ltri={r['L_tri_sdp']:+.6f}")


if __name__ == "__main__":
    main()
