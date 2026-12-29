"""Exact proof that the triangle-strengthened SDP does NOT close the certified
gap on a low-rank instance (rank(A) = rank(B) = 2), for every odd n >= 5.

Construction (odd n >= 5):
    A = J - e_1 e_1^T          (rank 2)
    B = J + e_2 e_2^T          (rank 2)
    alpha = 0, beta = 1
Then  x^T A x = s^2 - 1,  x^T B x = s^2 + 1,  s = sum_i x_i  (odd, so s^2 >= 1)
      f(x) = (s^2 - 1)/(s^2 + 2),  f* = 0,  d_min = 3,  F(f*) = 0.
Witness  X = (n/(n-1)) (I - J/n)  satisfies
      diag(X) = 1,  X >= 0 (projection scaled),  all triangle inequalities (n >= 4),
      tr(A X) + alpha - f* beta = 1^T X 1 - X_11 = 0 - 1 = -1 < 0 = F(f*).
Hence L_tri(f*) <= -1 and the certified gap |L_tri|/d_min >= 1/3 > 0.

Outputs: workspace/results_tri_f5_theorem.json
"""
import json
import os
import sys
from fractions import Fraction as F

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices

HERE = os.path.dirname(os.path.abspath(__file__))


def build(n):
    """Exact rational instance: A = J - e1 e1^T, B = J + e2 e2^T, alpha=0, beta=1."""
    A = [[F(1) for _ in range(n)] for _ in range(n)]
    A[0][0] = F(0)
    B = [[F(1) for _ in range(n)] for _ in range(n)]
    B[1][1] = F(2)
    return A, B, F(0), F(1)


def quad(M, x):
    n = len(x)
    tot = F(0)
    for i in range(n):
        xi = x[i]
        if xi == 0:
            continue
        row = M[i]
        for j in range(n):
            if x[j] != 0:
                tot += row[j] * xi * x[j]
    return tot


def exact_analysis(n):
    A, B, alpha, beta = build(n)
    verts = all_vertices(n)
    fvals = []
    dens = []
    for xv in verts:
        x = [F(int(v)) for v in xv]
        num = quad(A, x) + alpha
        den = quad(B, x) + beta
        dens.append(den)
        fvals.append(num / den)
    fstar = min(fvals)
    dmin = min(dens)
    F_at = min(quad(A, [F(int(v)) for v in xv]) + alpha
               - fstar * (quad(B, [F(int(v)) for v in xv]) + beta) for xv in verts)

    # witness X = (n/(n-1)) (I - J/n)
    c = F(n, n - 1)
    X = [[(c if i == j else F(0)) - c / n for j in range(n)] for i in range(n)]
    diag_ok = all(X[i][i] == 1 for i in range(n))
    # triangle inequalities
    tri_ok = True
    worst = None
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, cc = X[i][j], X[j][k], X[i][k]
                for val in (a + b + cc, a - b - cc, -a + b - cc, -a - b + cc):
                    if val < -1:
                        tri_ok = False
                    if worst is None or val < worst:
                        worst = val
    # PSD: X = c * P with P = I - J/n, P symmetric and P^2 = P
    P = [[(F(1) if i == j else F(0)) - F(1, n) for j in range(n)] for i in range(n)]
    sym = all(P[i][j] == P[j][i] for i in range(n) for j in range(n))
    P2 = [[sum(P[i][k] * P[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    idem = all(P2[i][j] == P[i][j] for i in range(n) for j in range(n))
    psd_ok = bool(sym and idem and c > 0)

    trAX = sum(A[i][j] * X[j][i] for i in range(n) for j in range(n))
    obj = trAX + alpha - fstar * beta

    # ranks (exact, via rational Gaussian elimination)
    def rank(M):
        M = [row[:] for row in M]
        r = 0
        for col in range(n):
            piv = None
            for i in range(r, n):
                if M[i][col] != 0:
                    piv = i
                    break
            if piv is None:
                continue
            M[r], M[piv] = M[piv], M[r]
            pv = M[r][col]
            M[r] = [v / pv for v in M[r]]
            for i in range(n):
                if i != r and M[i][col] != 0:
                    fac = M[i][col]
                    M[i] = [M[i][j] - fac * M[r][j] for j in range(n)]
            r += 1
        return r

    return dict(
        n=n,
        f_star=str(fstar), d_min=str(dmin), F_at_fstar=str(F_at),
        rank_A=rank(A), rank_B=rank(B),
        A_diag=[str(A[i][i]) for i in range(n)],
        B_diag=[str(B[i][i]) for i in range(n)],
        witness_diag_ok=bool(diag_ok), witness_tri_ok=bool(tri_ok),
        witness_worst_tri=str(worst), witness_psd_ok=psd_ok,
        witness_obj=str(obj),
        obj_lt_F=bool(obj < F_at),
        gap_lower_bound=str(abs(obj) / dmin),
    )


def sdp_check(n):
    import cvxpy as cp
    A = np.ones((n, n))
    A[0, 0] = 0.0
    B = np.ones((n, n))
    B[1, 1] = 2.0
    Xv = all_vertices(n)
    den = np.einsum("mi,ij,mj->m", Xv, B, Xv) + 1.0
    num = np.einsum("mi,ij,mj->m", Xv, A, Xv)
    fstar = float((num / den).min())
    dmin = float(den.min())
    M = A - fstar * B
    c = -fstar * 1.0
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, cc = X[i, j], X[j, k], X[i, k]
                cons += [a + b + cc >= -1, a - b - cc >= -1,
                         -a + b - cc >= -1, -a - b + cc >= -1]
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) + c), cons)
    prob.solve(solver="CLARABEL")
    Ltri = float(np.trace(M @ X.value) + c) if X.value is not None else None
    Xs = cp.Variable((n, n), symmetric=True)
    prob2 = cp.Problem(cp.Minimize(cp.trace(M @ Xs) + c),
                       [Xs >> 0, cp.diag(Xs) == 1])
    prob2.solve(solver="CLARABEL")
    Lshor = float(np.trace(M @ Xs.value) + c) if Xs.value is not None else None
    return dict(n=n, f_star=fstar, d_min=dmin, L_shor=Lshor, L_tri=Ltri,
                status_tri=prob.status,
                gap_shor=(abs(Lshor) / dmin if Lshor is not None else None),
                gap_tri=(abs(Ltri) / dmin if Ltri is not None else None))


def main():
    exact = [exact_analysis(n) for n in (5, 7, 9)]
    for r in exact:
        print("n=%d  f*=%s d_min=%s F(f*)=%s  rankA=%d rankB=%d" %
              (r["n"], r["f_star"], r["d_min"], r["F_at_fstar"],
               r["rank_A"], r["rank_B"]))
        print("   witness: diag_ok=%s tri_ok=%s worst_tri=%s psd_ok=%s obj=%s "
              "obj<F=%s gap_lb=%s" %
              (r["witness_diag_ok"], r["witness_tri_ok"], r["witness_worst_tri"],
               r["witness_psd_ok"], r["witness_obj"], r["obj_lt_F"],
               r["gap_lower_bound"]))
    num = [sdp_check(n) for n in (5, 7, 9)]
    for r in num:
        print("SDP n=%d  L_shor=%.6f L_tri=%.6f  gap_shor=%.6f gap_tri=%.6f (%s)"
              % (r["n"], r["L_shor"], r["L_tri"], r["gap_shor"], r["gap_tri"],
                 r["status_tri"]))
    out = dict(exact=exact, sdp=num,
               all_obj_lt_F=all(r["obj_lt_F"] for r in exact),
               all_witness_feasible=all(r["witness_diag_ok"] and r["witness_tri_ok"]
                                        and r["witness_psd_ok"] for r in exact),
               all_rank2=all(r["rank_A"] == 2 and r["rank_B"] == 2 for r in exact))
    print("SUMMARY:", json.dumps({k: v for k, v in out.items()
                                  if k not in ("exact", "sdp")}, indent=1))
    path = os.path.join(HERE, "results_tri_f5_theorem.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
