"""next_prompt5.md tasks 1, 2, 5.

Task 1  F5: why does the triangle-strengthened SDP fail to close the gap?
        Explicit feasible family X = (1/2)(I + P), P an involution matrix.
        P symmetric with eigenvalues +-1  =>  X >= 0;  diag(X) = 1;
        off-diagonal entries in {0, 1/2}  =>  all four triangle inequalities
        hold (worst case 0 - 1/2 - 1/2 = -1).  Hence
            L_tri <= (1/2)(tr M + min_{pi involution} sum_i M[i, pi(i)]) + c.
        The inner minimum is computed exactly by DP over subsets.
        If that bound is < 0 = F(f*), non-closure is certified rigorously.

Task 2  F4 n=12 s=1: the 1.46e-9 excess of L_tri over F(f*).
        (i)  the vertex x* attaining F(f*) gives X = x* x*^T which satisfies
             every triangle inequality exactly, so L_tri <= F(f*) is a theorem;
        (ii) rerun with tighter SCS / CLARABEL settings.

Task 5  arXiv:2411.09190v1 text observations.
        (a) WLOG shift A -> A + gamma B (gamma > 0) needed to make delta* >= 0
            does NOT preserve A_ii <= 0 when B_ii > 0.
        (b) Footnote 1 writes "rank(Q)=1, Q <= 0 ... Q = a a^T": a a^T is PSD,
            and rank-1 NSD Q = -a a^T is trivially solvable.

Outputs: workspace/results_final_gaps.json
"""
import json
import os
import sys
import time

import numpy as np
import cvxpy as cp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_tri_n1214 import gen_f4, gen_f5, tri_constraints

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------
def solve_tri(M, c, n, solver="CLARABEL", **kw):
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
    return Xv, prob.status, t


def tri_slack(X):
    """min over all triangle inequalities of (lhs + 1); >= 0 means feasible."""
    n = X.shape[0]
    worst = float("inf")
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, cc = X[i, j], X[j, k], X[i, k]
                for v in (a + b + cc, a - b - cc, -a + b - cc, -a - b + cc):
                    if v + 1.0 < worst:
                        worst = v + 1.0
    return worst


def best_involution_sum(M):
    """min over involutions pi of sum_i M[i, pi(i)]  (DP over subsets)."""
    n = M.shape[0]
    N = 1 << n
    INF = float("inf")
    f = [INF] * N
    f[0] = 0.0
    for S in range(1, N):
        i = (S & -S).bit_length() - 1
        rest = S ^ (1 << i)
        best = M[i, i] + f[rest]
        T = rest
        while T:
            j = (T & -T).bit_length() - 1
            T ^= (1 << j)
            v = 2.0 * M[i, j] + f[rest ^ (1 << j)]
            if v < best:
                best = v
        f[S] = best
    return f[N - 1]


# --------------------------------------------------------------------------
def task1():
    print("=" * 70)
    print("TASK 1: explicit feasible family X = (1/2)(I + P) on F5")
    rows = []
    for n in (12, 14):
        for seed in (1, 2):
            inst = gen_f5(n, seed)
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

            Xtri, st, t = solve_tri(M, c, n)
            L_tri = float(np.trace(M @ Xtri) + c) if Xtri is not None else None

            s = best_involution_sum(M)
            bound = 0.5 * (float(np.trace(M)) + s) + c

            # verify feasibility of the explicit X = (1/2)(I + P) numerically
            # (rebuild P from the DP is unnecessary: check the analytic facts)
            rec = dict(n=n, seed=seed, f_star=fstar, d_min=d_min,
                       F_at_fstar=F_at, L_tri=L_tri, status=st, t_tri=t,
                       involution_sum=s, involution_bound=bound,
                       bound_below_F=bool(bound < F_at),
                       certified_gap_lb=(abs(bound) / d_min if bound < 0 else 0.0),
                       gap_tri=(abs(L_tri) / d_min if L_tri is not None else None),
                       bound_over_Ltri=(bound / L_tri if L_tri not in (None, 0) else None))
            rows.append(rec)
            print("F5 n=%2d s=%d  F(f*)=%+.3e  L_tri=%+.6f  inv_bound=%+.6f  "
                  "bound<F:%s  gap_lb=%.4f  gap_tri=%.4f"
                  % (n, seed, F_at, L_tri, bound, rec["bound_below_F"],
                     rec["certified_gap_lb"], rec["gap_tri"]))
    return rows


# --------------------------------------------------------------------------
def task2():
    print("=" * 70)
    print("TASK 2: F4 n=12 s=1, the 1.46e-9 excess")
    n, seed = 12, 1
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
    vals = quad_vals(M, Xall) + c
    i = int(np.argmin(vals))
    F_at = float(vals[i])
    xstar = Xall[i]
    Xv = np.outer(xstar, xstar)
    slack = tri_slack(Xv)
    val_vertex = float(np.trace(M @ Xv) + c)
    print("vertex x* attaining F(f*): F(f*)=%+.6e  tr(M x*x*^T)+c=%+.6e  "
          "min triangle slack=%+.3e" % (F_at, val_vertex, slack))

    runs = []
    settings = [
        ("CLARABEL", {}),
        ("CLARABEL", dict(tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)),
        ("SCS", dict(eps=1e-9, max_iters=100000)),
        ("SCS", dict(eps=1e-10, max_iters=200000)),
        ("SCS", dict(eps=1e-11, max_iters=500000)),
    ]
    for solver, kw in settings:
        Xt, st, t = solve_tri(M, c, n, solver=solver, **kw)
        if Xt is None:
            runs.append(dict(solver=solver, kw=str(kw), status=st, L=None))
            print("  %-9s %-55s status=%s  L=None" % (solver, str(kw), st))
            continue
        L = float(np.trace(M @ Xt) + c)
        ev = np.linalg.eigvalsh(Xt)
        sl = tri_slack(Xt)
        runs.append(dict(solver=solver, kw=str(kw), status=st, L=L,
                         excess=L - F_at, t=t, eig_min=float(ev.min()),
                         tri_slack=sl))
        print("  %-9s %-55s status=%-20s L=%+.6e excess=%+.3e t=%.2fs"
              % (solver, str(kw), st, L, L - F_at, t))
    return dict(n=n, seed=seed, f_star=fstar, F_at_fstar=F_at,
                vertex_value=val_vertex, vertex_tri_slack=slack, runs=runs)


# --------------------------------------------------------------------------
def task5():
    print("=" * 70)
    print("TASK 5: arXiv:2411.09190v1 text observations")
    out = {}

    # (a) explicit example where the WLOG shift breaks A_ii <= 0
    A = np.diag([-1.0, -1.0])
    B = np.diag([10.0, 10.0])
    alpha, beta = -5.0, 1.0
    Xall = all_vertices(2)
    den = quad_vals(B, Xall) + beta
    num = quad_vals(A, Xall) + alpha
    fstar = float((num / den).min())
    gamma_min = -fstar
    gamma_max = min(-A[i, i] / B[i, i] for i in range(2) if B[i, i] > 0)
    A_shift = A + gamma_min * B
    out["shift_explicit"] = dict(
        A_diag=[float(A[i, i]) for i in range(2)],
        B_diag=[float(B[i, i]) for i in range(2)],
        alpha=alpha, beta=beta, f_star=fstar,
        gamma_min=gamma_min, gamma_max=gamma_max,
        feasible_gamma_exists=bool(gamma_min <= gamma_max),
        A_shift_diag=[float(A_shift[i, i]) for i in range(2)],
        shift_breaks_diag=bool(max(A_shift[i, i] for i in range(2)) > 0),
    )
    print("(a) explicit: f*=%+.6f  gamma_min=%.6f  gamma_max=%.6f  "
          "exists=%s  A'_ii=%s"
          % (fstar, gamma_min, gamma_max,
             out["shift_explicit"]["feasible_gamma_exists"],
             out["shift_explicit"]["A_shift_diag"]))

    # random search for violations
    rng = np.random.default_rng(2024)
    n_viol = 0
    n_tested = 0
    n_neg = 0
    for _ in range(4000):
        n = 4
        A = rng.normal(size=(n, n))
        A = (A + A.T) / 2.0
        np.fill_diagonal(A, -rng.uniform(0.1, 3.0, size=n))
        B = rng.normal(size=(n, n))
        B = (B + B.T) / 2.0
        np.fill_diagonal(B, rng.uniform(0.1, 3.0, size=n))
        alpha = float(rng.uniform(-5, 0))
        X = all_vertices(n)
        bv = quad_vals(B, X)
        beta = float(max(1.0, -bv.min() + 1.0))
        den = bv + beta
        num = quad_vals(A, X) + alpha
        fs = float((num / den).min())
        n_tested += 1
        if fs >= 0:
            continue
        n_neg += 1
        gmin = -fs
        gmax = min(-A[i, i] / B[i, i] for i in range(n) if B[i, i] > 0)
        if gmin > gmax:
            n_viol += 1
    out["shift_random"] = dict(n_tested=n_tested, n_negative_fstar=n_neg,
                               n_violations=n_viol)
    print("(a) random n=4: tested=%d  f*<0: %d  violations: %d"
          % (n_tested, n_neg, n_viol))

    # (b) footnote 1: Q = a a^T is PSD, Q = -a a^T is trivially solvable
    rng = np.random.default_rng(7)
    psd_ok = True
    nsd_trivial = True
    for _ in range(200):
        n = 6
        a = rng.normal(size=n)
        Q = np.outer(a, a)
        ev = np.linalg.eigvalsh(Q)
        if ev.min() < -1e-10:
            psd_ok = False
        X = all_vertices(n)
        vals = quad_vals(Q, X)
        # min_x (a^T x)^2 == 0 iff partition exists
        if abs(vals.min() - 0.0) > 1e-9 and vals.min() < 0:
            psd_ok = False
        Qn = -Q
        valsn = quad_vals(Qn, X)
        xsign = np.where(a >= 0, 1.0, -1.0)
        pred = -(np.abs(a).sum()) ** 2
        if abs(valsn.min() - pred) > 1e-6 * max(1.0, abs(pred)):
            nsd_trivial = False
        if abs(float(xsign @ Qn @ xsign) - valsn.min()) > 1e-6 * max(1.0, abs(pred)):
            nsd_trivial = False
    out["footnote1"] = dict(aaT_is_psd=bool(psd_ok),
                            minus_aaT_trivially_solvable=bool(nsd_trivial))
    print("(b) Q=aa^T PSD: %s ;  Q=-aa^T solved by x=sign(a): %s"
          % (psd_ok, nsd_trivial))
    return out


def main():
    res = dict(task1=task1(), task2=task2(), task5=task5())
    path = os.path.join(HERE, "results_final_gaps.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
