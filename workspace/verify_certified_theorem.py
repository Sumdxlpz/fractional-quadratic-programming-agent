"""Numerical audit of the certified-bracket theorem (Theorem A).

Theorem A.  Let A, B be symmetric real n x n matrices, alpha, beta real, and
suppose  den(x) := x^T B x + beta > 0  for every x in {-1,1}^n.  Put
    d_min = min_x den(x),   D_max = max_x den(x),
    G_lam(x) = x^T A x + alpha - lam * den(x),   F(lam) = min_x G_lam(x),
    L(lam) = min{ tr((A - lam B) X) + alpha - lam*beta : X >= 0, diag(X) = 1 }.
Then
  (i)   L(lam) <= F(lam) for every real lam;
  (ii)  L is concave in lam, hence S := {lam : L(lam) >= 0} is an interval and
        t* := sup S <= f* := min_x f(x);
  (iii) for every lam with L(lam) < 0:   f* >= lam + L(lam)/d_min;
        for every lam with L(lam) >= 0:  f* >= lam + L(lam)/D_max;
  (iv)  consequently  f* >= max( t*, sup_{L<0} [lam + L(lam)/d_min],
                                 sup_{L>=0} [lam + L(lam)/D_max] ),
        and in particular  f* >= f* + L(f*)/d_min  when L(f*) < 0, i.e. the
        certified lower bound is within |L(f*)|/d_min of f*.

This script checks (i)-(iv) numerically on random instances.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_certified_v2 import sdp_lower_bound


def make_inst(n, seed, kind="random"):
    rng = np.random.default_rng(seed)
    if kind == "random":
        A = rng.normal(size=(n, n)); A = (A + A.T) / 2
        B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
        alpha = float(rng.uniform(-2, 2))
    elif kind == "varying":
        A = rng.normal(size=(n, n)); A = (A + A.T) / 2
        B = rng.normal(size=(n, n)); B = (B + B.T) / 2
        alpha = float(rng.uniform(-2, 2))
    elif kind == "maxcut":
        W = rng.uniform(0, 1, size=(n, n)); W = (W + W.T) / 2
        np.fill_diagonal(W, 0.0)
        A = W
        S = rng.normal(size=(n, n)); S = (S + S.T) / 2
        B = np.eye(n) + 0.1 * S
        alpha = float(rng.uniform(-1, 1))
    else:
        raise ValueError(kind)
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind=kind, seed=seed)


def audit(inst, n_grid=13, n_samples=60, seed=0):
    n = inst["n"]
    A, B = inst["A"], inst["B"]
    alpha, beta = inst["alpha"], inst["beta"]
    X = all_vertices(n)
    den = quad_vals(B, X) + beta
    d_min, D_max = float(den.min()), float(den.max())
    fvals = (quad_vals(A, X) + alpha) / den
    f_star = float(fvals.min())

    lo_g, hi_g = float(fvals.min()) - 2.0, float(fvals.max()) + 2.0
    grid = np.linspace(lo_g, hi_g, n_grid)

    Ls, Fs = [], []
    for lam in grid:
        M = A - lam * B
        c = alpha - lam * beta
        L, _, _, _ = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
        F = float(np.min(quad_vals(M, X) + c))
        Ls.append(L); Fs.append(F)
    Ls = np.array(Ls); Fs = np.array(Fs)

    # (i) relaxation validity
    viol_i = float(np.max(Ls - Fs))

    # (ii) concavity: second differences must be <= 0 (up to solver noise)
    d2 = np.diff(Ls, 2)
    viol_ii = float(np.max(d2)) if len(d2) else 0.0

    # (iii) the two lower bounds
    viol_iii_neg = -np.inf
    viol_iii_pos = -np.inf
    for lam, L in zip(grid, Ls):
        if L < 0:
            viol_iii_neg = max(viol_iii_neg, lam + L / d_min - f_star)
        else:
            viol_iii_pos = max(viol_iii_pos, lam + L / D_max - f_star)

    # t* <= f*
    pos = [i for i, v in enumerate(Ls) if v >= 0]
    t_star = float(grid[max(pos)]) if pos else None
    viol_t = (t_star - f_star) if t_star is not None else -np.inf

    # (iv) bound at lam = f*
    M = A - f_star * B
    c = alpha - f_star * beta
    L_star, _, _, _ = sdp_lower_bound(M, c, n_samples=n_samples, seed=seed)
    lo_at_fstar = f_star + (L_star / d_min if L_star < 0 else L_star / D_max)
    viol_iv = float(lo_at_fstar - f_star)   # must be <= 0

    return dict(n=n, kind=inst["kind"], seed=inst["seed"], f_star=f_star,
                d_min=d_min, D_max=D_max, L_star=float(L_star),
                viol_i=viol_i, viol_ii=viol_ii,
                viol_iii_neg=float(viol_iii_neg),
                viol_iii_pos=float(viol_iii_pos),
                viol_t=float(viol_t), viol_iv=viol_iv,
                t_star=t_star)


def main():
    insts = []
    for n in (4, 5, 6):
        for s in (1, 2, 3):
            insts.append(make_inst(n, 100 * n + s, "random"))
    for n in (4, 5, 6):
        for s in (1, 2):
            insts.append(make_inst(n, 200 * n + s, "varying"))
    for n in (5, 6):
        insts.append(make_inst(n, 300 + n, "maxcut"))

    recs = []
    print(f"{'kind':8s} {'n':>2s} {'seed':>5s} {'f*':>10s} {'L(f*)':>10s} "
          f"{'v_i':>9s} {'v_ii':>9s} {'v_iii-':>9s} {'v_iii+':>9s} {'v_t':>9s} {'v_iv':>9s}")
    for inst in insts:
        r = audit(inst)
        recs.append(r)
        print(f"{r['kind']:8s} {r['n']:2d} {r['seed']:5d} {r['f_star']:10.5f} "
              f"{r['L_star']:10.5f} {r['viol_i']:9.2e} {r['viol_ii']:9.2e} "
              f"{r['viol_iii_neg']:9.2e} {r['viol_iii_pos']:9.2e} "
              f"{r['viol_t']:9.2e} {r['viol_iv']:9.2e}")

    tol = 1e-6
    checks = {
        "relaxation_L_le_F": max(r["viol_i"] for r in recs) <= tol,
        "concavity": max(r["viol_ii"] for r in recs) <= tol,
        "bound_neg_case": max(r["viol_iii_neg"] for r in recs) <= tol,
        "bound_pos_case": max(r["viol_iii_pos"] for r in recs) <= tol,
        "t_star_le_f_star": max(r["viol_t"] for r in recs) <= tol,
        "bound_at_f_star": max(r["viol_iv"] for r in recs) <= tol,
    }
    print("\nchecks:", checks)
    print("ALL PASS:", all(checks.values()))
    return recs, checks


if __name__ == "__main__":
    main()
