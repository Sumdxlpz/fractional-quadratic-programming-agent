"""Certified bounds for the binary fractional quadratic program.

    f(x) = num(x)/den(x),  num(x) = x^T A x + alpha,  den(x) = x^T B x + beta,
    x in {-1,1}^n,  den(x) > 0 on {-1,1}^n,  f* = min_x f(x).

Notation
--------
    d_min = min_x den(x) > 0,   D_max = max_x den(x) > 0,
    G_lam(x) = num(x) - lam*den(x) = x^T (A - lam B) x + (alpha - lam beta),
    F(lam)   = min_{x in {-1,1}^n} G_lam(x),
    L(lam)   = min{ tr(M X) + c : X >= 0, diag(X) = 1 },  M = A - lam B,
               c = alpha - lam beta   (Shor / SDP relaxation).

Facts used (all proved in the research log)
-------------------------------------------
(F1) L(lam) <= F(lam)  (every xx^T is feasible for the SDP).
(F2) F(lam) >= d_min * (f* - lam), hence  f* <= lam + F(lam)/d_min.
(F3) f* >= lam + F(lam)/d_min  always;  and  f* >= lam + F(lam)/D_max
     whenever F(lam) >= 0.
(F4) F(lam) >= 0  <=>  lam <= f*.
(F5) L(lam) is concave in lam, so {lam : L(lam) >= 0} is an interval and
     t* := sup{lam : L(lam) >= 0} satisfies t* <= f*.

NOTE (corrected error): an earlier version of this script used
    f* >= lam + L(lam)/D_max
unconditionally.  That is FALSE; it produced inverted intervals (lo > hi) on
6 of 9 test instances.  Counterexample: n=2, A=[[0,1],[1,0]], alpha=0,
B=[[0,1],[1,0]], beta=3 gives den in {1,5}, d_min=1, D_max=5, f*=-2, and at
lam=0.4: F(lam)=-2.4, so lam+F/D_max = -0.08 > -2 = f*.  The correct
universal bound uses d_min.

Outputs: workspace/results_certified.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, inner_sdp)

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_lower_bound(M, c, n_samples=200, seed=0):
    """Return (L, x_hat, U, info) with L <= F <= U."""
    X = all_vertices(M.shape[0])
    x_hat, g_val, info = inner_sdp(M, c, X, n_samples=n_samples, seed=seed,
                                   refine=True)
    L = float(info["sdp_bound"])
    return L, x_hat, float(g_val), info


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
    hi = lam
    rows = []
    for k in range(max_iter):
        M = A - lam * B
        c = alpha - lam * beta
        L, x_hat, U, info = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
        F_exact = float(np.min(quad_vals(M, X) + c))
        L_safe = L - safety * (1.0 + abs(L))
        # certified lower bound on f*
        if L_safe >= 0.0:
            lo_cand = lam + L_safe / D_max
        else:
            lo_cand = lam + L_safe / d_min
        lo = max(lo, lo_cand)
        # certified upper bound on f*
        hi = min(hi, f(x_hat), lam + U / d_min)
        rows.append(dict(k=k, lam=lam, L=L, F_exact=F_exact, U=U,
                         relax_violation=float(L - F_exact),
                         lo_cand=float(lo_cand), lo=float(lo), hi=float(hi),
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


def certified_bisection(inst, n_bisect=40, n_samples=200, seed=0, safety=1e-7):
    """t* = sup{lam : L(lam) >= 0} is a certified lower bound on f*."""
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

    # bracket: a with L(a) >= 0 (or -inf), b with L(b) < 0
    a = float(fvals.min()) - 1.0
    b = float(fvals.max()) + 1.0
    La, _, _ = L_of(a)
    Lb, _, _ = L_of(b)
    if La < 0 or Lb >= 0:
        return dict(n=n, f_star=f_star, ok=False, note="bracket failed",
                    La=La, Lb=Lb)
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
                hi=float(best_hi))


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
    """Instance where d_min and D_max differ a lot (tests the corrected bound)."""
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind="varying_den", seed=seed)


def sharpness_checks():
    out = {}
    A = np.array([[0.0, -0.75], [-0.75, 0.0]])
    B = np.array([[0.0, 1.0], [1.0, 0.0]])
    inst = dict(n=2, A=A, B=B, alpha=-3.5, beta=3.0, kind="sharp_d", seed=0)
    opt, optx, _ = exact_optimum(inst)
    out["drop_d"] = dict(f_ones=-1.0, f_opt=float(opt),
                         opt_x=[float(v) for v in optx],
                         ones_optimal=bool(abs(opt - (-1.0)) < 1e-12))
    A = np.array([[0.0, 1.0], [1.0, 0.0]]); B = np.eye(2)
    inst = dict(n=2, A=A, B=B, alpha=0.0, beta=3.0, kind="sharp_a", seed=0)
    opt, optx, _ = exact_optimum(inst)
    out["drop_a"] = dict(f_ones=0.4, f_opt=float(opt),
                         opt_x=[float(v) for v in optx],
                         ones_optimal=bool(abs(opt - 0.4) < 1e-12))
    A = np.array([[2.0, -1.0], [-1.0, 2.0]])
    B = np.array([[0.0, -1.0], [-1.0, 0.0]])
    inst = dict(n=2, A=A, B=B, alpha=0.0, beta=3.0, kind="sharp_b", seed=0)
    opt, optx, _ = exact_optimum(inst)
    out["drop_b"] = dict(f_ones=2.0, f_opt=float(opt),
                         opt_x=[float(v) for v in optx],
                         ones_optimal=bool(abs(opt - 2.0) < 1e-12))
    # counterexample to the WRONG bound  f* >= lam + F(lam)/D_max
    A = np.array([[0.0, 1.0], [1.0, 0.0]])
    B = np.array([[0.0, 1.0], [1.0, 0.0]])
    inst = dict(n=2, A=A, B=B, alpha=0.0, beta=3.0, kind="wrong_bound", seed=0)
    X = all_vertices(2)
    den = quad_vals(B, X) + 3.0
    fv = quad_vals(A, X) / den
    lam = float(fv[0])
    G = quad_vals(A, X) - lam * den
    out["wrong_bound_ce"] = dict(
        d_min=float(den.min()), D_max=float(den.max()),
        f_star=float(fv.min()), lam=lam, F_lam=float(G.min()),
        wrong_lo=float(lam + G.min() / den.max()),
        correct_lo=float(lam + G.min() / den.min()),
        wrong_bound_valid=bool(lam + G.min() / den.max() <= fv.min() + 1e-12))
    return out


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
    print("=== certified Dinkelbach (corrected bound, d_min) ===")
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
                  f"F={row['F_exact']:10.6f} U={row['U']:10.6f} "
                  f"lo={row['lo']:10.6f} hi={row['hi']:10.6f}")

    print("\n=== certified bisection on t* = sup{lam : L(lam) >= 0} ===")
    bis = []
    for inst in insts:
        r = certified_bisection(inst)
        r["kind"] = inst["kind"]; r["seed"] = inst["seed"]
        bis.append(r)
        if r.get("ok"):
            print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
                  f"f*={r['f_star']:10.6f} t*={r['t_star']:10.6f} "
                  f"hi={r['hi']:10.6f} gap={r['certified_gap']:.3e} "
                  f"brackets={r['brackets']}")
        else:
            print(f"{inst['kind']:12s} n={inst['n']:2d} s={inst['seed']:3d} "
                  f"FAILED {r.get('note')}")

    print("\n=== sharpness + wrong-bound counterexample ===")
    sh = sharpness_checks()
    for k, v in sh.items():
        print(k, v)

    out = dict(certified=recs, bisection=bis, sharpness=sh)
    path = os.path.join(HERE, "results_certified.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
