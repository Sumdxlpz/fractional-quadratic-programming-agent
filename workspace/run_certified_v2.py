"""Certified bounds for the binary fractional quadratic program -- version 2.

Fixes the two bugs found in run_certified.py (v1):

BUG 1 (invalid upper bound).  v1 used
        hi = min(hi, f(x_hat), lam + U/d_min)
    The term  lam + U/d_min  is NOT an upper bound on f*.  Indeed
    U = G_lam(x_hat) = den(x_hat)*(f(x_hat) - lam), so
        lam + U/d_min = lam + (den(x_hat)/d_min)*(f(x_hat) - lam),
    which is < f(x_hat) whenever den(x_hat) > d_min and f(x_hat) < lam.
    It poisoned hi on 7 of 11 instances and produced inverted intervals.
    The only valid upper bound available is  f* <= f(x_hat)  for a feasible
    x_hat (plus the trivial hi = lam at the start, since lam = f(1) is a
    feasible value).

BUG 2 (bisection bracket).  v1 bracketed with a = f_min - 1, b = f_max + 1
    and assumed L(a) >= 0.  That can fail: L is the Shor bound and may be
    negative even when F(a) > 0 (integrality gap).  v2 scans a grid for a
    genuine sign change of L and reports "vacuous" when none exists.

Valid facts used (all proved in the research log)
-------------------------------------------------
    d_min = min_x den(x) > 0,  D_max = max_x den(x) > 0,
    G_lam(x) = num(x) - lam*den(x),  F(lam) = min_x G_lam(x),
    L(lam) = min{ tr(M X) + c : X >= 0, diag(X) = 1 } <= F(lam).

(L1) For every x:  f(x) >= lam + F(lam)/den(x).
(L2) If F(lam) >= 0:  f* >= lam + F(lam)/D_max.
(L3) If F(lam) <  0:  f* >= lam + F(lam)/d_min.
(L4) With only L <= F known:
        L(lam) >= 0  =>  f* >= lam + L(lam)/D_max,
        L(lam) <  0  =>  f* >= lam + L(lam)/d_min.
(L5) F(lam) >= 0  <=>  lam <= f*.
(L6) L is concave in lam, so {lam : L(lam) >= 0} is an interval and
     t* := sup{lam : L(lam) >= 0} <= f*.

Outputs: workspace/results_certified_v2.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, inner_sdp

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_lower_bound(M, c, n_samples=200, seed=0):
    X = all_vertices(M.shape[0])
    x_hat, g_val, info = inner_sdp(M, c, X, n_samples=n_samples, seed=seed,
                                   refine=True)
    return float(info["sdp_bound"]), x_hat, float(g_val), info


def certified_dinkelbach(inst, max_iter=30, tol=1e-9, n_samples=200, seed=0,
                         safety=1e-7):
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

    def f(x):
        return float((x @ A @ x + alpha) / (x @ B @ x + beta))

    lam = f(np.ones(n))
    lo = -np.inf
    hi = lam                      # f(1) is a feasible value
    rows = []
    for k in range(max_iter):
        M = A - lam * B
        c = alpha - lam * beta
        L, x_hat, U, info = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
        F_exact = float(np.min(quad_vals(M, X) + c))
        L_safe = L - safety * (1.0 + abs(L))
        if L_safe >= 0.0:
            lo_cand = lam + L_safe / D_max
        else:
            lo_cand = lam + L_safe / d_min
        lo = max(lo, lo_cand)
        hi = min(hi, f(x_hat))    # only valid upper bound
        rows.append(dict(k=k, lam=lam, L=L, F_exact=F_exact, U=U,
                         relax_violation=float(L - F_exact),
                         lo_cand=float(lo_cand), lo=float(lo), hi=float(hi),
                         f_xhat=float(f(x_hat)),
                         sdp_status=info.get("sdp_status")))
        if hi - lo <= tol:
            break
        if abs(f(x_hat) - lam) <= 1e-14:
            break
        lam = f(x_hat)
    return dict(n=n, f_star=f_star, d_min=d_min, D_max=D_max,
                iterations=len(rows), lo=float(lo), hi=float(hi),
                certified_gap=float(hi - lo),
                brackets=bool(lo - 1e-9 <= f_star <= hi + 1e-9),
                max_relax_violation=float(max(r["relax_violation"] for r in rows)),
                rows=rows)


def certified_bisection(inst, n_bisect=40, n_samples=200, seed=0, safety=1e-7,
                        n_grid=41):
    n = inst["n"]
    A = np.asarray(inst["A"], float)
    B = np.asarray(inst["B"], float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = all_vertices(n)
    den = quad_vals(B, X) + beta
    fvals = (quad_vals(A, X) + alpha) / den
    f_star = float(fvals.min())

    def L_of(lam):
        M = A - lam * B
        c = alpha - lam * beta
        L, x_hat, U, info = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
        return L - safety * (1.0 + abs(L)), x_hat, U

    grid = np.linspace(float(fvals.min()) - 5.0, float(fvals.max()) + 5.0, n_grid)
    Ls = [L_of(float(g))[0] for g in grid]
    pos = [i for i, v in enumerate(Ls) if v >= 0.0]
    if not pos:
        return dict(n=n, f_star=f_star, ok=False,
                    note="vacuous: L(lam) < 0 on the whole scanned grid",
                    min_L=float(min(Ls)), max_L=float(max(Ls)))
    i = max(pos)
    if i == len(grid) - 1:
        return dict(n=n, f_star=f_star, ok=False,
                    note="bracket failed: L >= 0 at right end of grid",
                    min_L=float(min(Ls)), max_L=float(max(Ls)))
    a = float(grid[i])
    b = float(grid[i + 1])
    best_hi = float(fvals.max())
    for _ in range(n_bisect):
        m = 0.5 * (a + b)
        Lm, x_hat, U = L_of(m)
        best_hi = min(best_hi, float((x_hat @ A @ x_hat + alpha) /
                                     (x_hat @ B @ x_hat + beta)))
        if Lm >= 0.0:
            a = m
        else:
            b = m
    return dict(n=n, f_star=f_star, ok=True, t_star=float(a),
                certified_gap=float(best_hi - a),
                brackets=bool(a - 1e-9 <= f_star <= best_hi + 1e-9),
                hi=float(best_hi), grid_pos_count=len(pos))


def gen_random(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind="random", seed=seed)


def gen_maxcut(n, seed):
    rng = np.random.default_rng(seed)
    W = rng.uniform(0.0, 1.0, size=(n, n)); W = (W + W.T) / 2
    np.fill_diagonal(W, 0.0)
    S = rng.normal(size=(n, n)); S = (S + S.T) / 2
    B = np.eye(n) + 0.1 * S
    alpha = float(rng.uniform(-1, 1))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=W, B=B, alpha=alpha, beta=beta, kind="maxcut_fixed", seed=seed)


def gen_rank1_psd(n, seed):
    rng = np.random.default_rng(seed)
    a = rng.uniform(0.5, 3.0, size=n)
    return dict(n=n, A=np.outer(a, a), B=np.eye(n), alpha=0.0, beta=n + 1.0,
                kind="rank1_psd", seed=seed)


def gen_varying_den(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind="varying_den", seed=seed)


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
    print("=== certified Dinkelbach v2 (valid upper bound only) ===")
    for inst in insts:
        r = certified_dinkelbach(inst)
        r["kind"] = inst["kind"]; r["seed"] = inst["seed"]
        recs.append(r)
        print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
              f"f*={r['f_star']:10.6f} it={r['iterations']:2d} "
              f"cert=[{r['lo']:10.6f},{r['hi']:10.6f}] "
              f"gap={r['certified_gap']:.3e} brackets={r['brackets']} "
              f"d_min={r['d_min']:.3f} D_max={r['D_max']:.3f} "
              f"max_relax_viol={r['max_relax_violation']:.2e}")
        for row in r["rows"]:
            print(f"    k={row['k']} lam={row['lam']:10.6f} L={row['L']:10.6f} "
                  f"F={row['F_exact']:10.6f} f_xhat={row['f_xhat']:10.6f} "
                  f"lo={row['lo']:10.6f} hi={row['hi']:10.6f}")

    print("\n=== certified bisection v2 (grid bracket) ===")
    bis = []
    for inst in insts:
        r = certified_bisection(inst)
        r["kind"] = inst["kind"]; r["seed"] = inst["seed"]
        bis.append(r)
        if r.get("ok"):
            print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
                  f"f*={r['f_star']:10.6f} t*={r['t_star']:10.6f} "
                  f"hi={r['hi']:10.6f} gap={r['certified_gap']:.3e} "
                  f"brackets={r['brackets']} grid_pos={r['grid_pos_count']}")
        else:
            print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
                  f"FAILED {r.get('note')}")

    out = dict(certified=recs, bisection=bis)
    path = os.path.join(HERE, "results_certified_v2.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
