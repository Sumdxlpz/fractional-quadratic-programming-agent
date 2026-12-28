"""Analytic checks for the rank-condition families F1/F2 + 2-flip repair test.

Part A (analytic claims, numerically audited):
  Claim A1. For a in R^n,  min{ a^T X a : X >= 0, diag(X) = 1 }
            = ( max_i a_i - sum_{j != i} a_j )_+^2 .
            (0 iff the lengths |a_i| form a closed polygon.)
  Claim A2. F1 family (A = B = a a^T, alpha = 0, beta = 1):
            f* = r^2/(1+r^2) with r = min_x |a^T x|;
            L(f*) = -f*  (whenever the polygon inequality holds);
            certified lower bound  f* + L(f*)/d_min = f*^2  with d_min = 1 + r^2.
  Claim A3. F2 family (A = -a a^T, B = a a^T, alpha = 0, beta = 1):
            f* = -S^2/(S^2+1) with S = sum_i |a_i|;
            L(f*) = 0 exactly  =>  Shor relaxation is exact, certified gap 0.

Part B (repair test for the n=10 seed-22 failure):
  On make_instance(10, 3022, "random"), test whether 2-flip local search or
  multi-restart 1-flip recovers the inner error bound G_lam(x) <= F(lam)+eps
  for the spectral and box-projected-gradient inner solvers.

Outputs: workspace/results_rank_analytic.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, make_instance,
                      local_search, inner_spectral, inner_cont, dinkelbach)

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_min_aXa(a):
    import cvxpy as cp
    n = len(a)
    Xv = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize(cp.quad_form(a, Xv)),
                      [Xv >> 0, cp.diag(Xv) == 1])
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.SCS)
    if Xv.value is None:
        return None, prob.status
    return float(a @ Xv.value @ a), prob.status


def part_a():
    rows = []
    rng = np.random.default_rng(7)
    # A1: polygon formula
    for n in [4, 6, 8]:
        for t in range(6):
            a = rng.uniform(0.5, 3.0, size=n)
            val, st = sdp_min_aXa(a)
            imax = int(np.argmax(a))
            rest = float(np.sum(a) - a[imax])
            pred = max(0.0, float(a[imax]) - rest) ** 2
            rows.append(dict(check="A1", n=n, trial=t, sdp=val, pred=pred,
                             abs_err=abs(val - pred), status=st,
                             polygon_ok=bool(a[imax] <= rest)))
    # A2 / A3: F1 and F2 closed forms
    for n in [6, 8, 10, 12]:
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            X = all_vertices(n)
            rmin = float(np.min(np.abs(X @ a)))
            S = float(np.sum(np.abs(a)))
            # F1
            A = np.outer(a, a)
            inst = dict(n=n, A=A, B=A.copy(), alpha=0.0, beta=1.0)
            fstar, _, _ = exact_optimum(inst)
            f_pred = rmin ** 2 / (rmin ** 2 + 1.0)
            L, st = sdp_min_aXa(a)
            L_f1 = (1.0 - fstar) * L - fstar
            d_min = 1.0 + rmin ** 2
            cert_lo = fstar + L_f1 / d_min
            rows.append(dict(check="A2", n=n, seed=seed, f_star=fstar,
                             f_pred=f_pred, f_err=abs(fstar - f_pred),
                             L_at_fstar=L_f1, L_pred=-fstar,
                             L_err=abs(L_f1 + fstar),
                             cert_lo=cert_lo, cert_lo_pred=fstar ** 2,
                             cert_err=abs(cert_lo - fstar ** 2),
                             sdp_min_aXa=L, status=st))
            # F2
            A2 = -np.outer(a, a)
            inst2 = dict(n=n, A=A2, B=A.copy(), alpha=0.0, beta=1.0)
            f2, _, _ = exact_optimum(inst2)
            f2_pred = -S ** 2 / (S ** 2 + 1.0)
            # L(f*) = -(1+f*) * max_X a^T X a - f* ; max_X a^T X a = S^2
            L2 = -(1.0 + f2) * S ** 2 - f2
            rows.append(dict(check="A3", n=n, seed=seed, f_star=f2,
                             f_pred=f2_pred, f_err=abs(f2 - f2_pred),
                             L_at_fstar=L2, L_err=abs(L2)))
    return rows


def local_search_2flip(x, M, max_steps=200):
    """Greedy 1-flip then 2-flip local search for min x^T M x."""
    x = local_search(x, M)
    n = len(x)
    for _ in range(max_steps):
        best_delta = 0.0
        best_pair = None
        for i in range(n):
            for j in range(i + 1, n):
                y = x.copy()
                y[i] = -y[i]
                y[j] = -y[j]
                d = float(y @ M @ y - x @ M @ x)
                if d < best_delta - 1e-12:
                    best_delta = d
                    best_pair = (i, j)
        if best_pair is None:
            break
        i, j = best_pair
        x[i] = -x[i]
        x[j] = -x[j]
    return x


def part_b():
    inst = make_instance(10, 3022, "random")
    n = inst["n"]
    A = np.asarray(inst["A"], float)
    B = np.asarray(inst["B"], float)
    X = all_vertices(n)
    out = {}

    def run(name, solver):
        res = dinkelbach(inst, solver, max_iter=30, tol=1e-9, eps_inner=1e-6)
        out[name] = dict(iterations=res["iterations"],
                         final_f=res["final_f"],
                         true_opt_f=res["true_opt_f"],
                         final_gap_to_opt=res["final_gap_to_opt"],
                         all_inner_ok=res["all_inner_ok"],
                         max_inner_gap=res["max_inner_gap"],
                         stop_reason=res["stop_reason"],
                         gaps=[t["gap"] for t in res["trajectory"]])
        print(f"{name:28s} it={res['iterations']} final_f={res['final_f']:.6f} "
              f"gap_opt={res['final_gap_to_opt']:.6f} "
              f"inner_ok={res['all_inner_ok']} max_gap={res['max_inner_gap']:.6f}")

    run("spectral", lambda M, c, X: inner_spectral(M, c, X, refine=False))
    run("spectral+ls1", lambda M, c, X: inner_spectral(M, c, X, refine=True))
    run("spectral+ls2", lambda M, c, X: (lambda x: (x, float(x @ M @ x + c), {}))(
        local_search_2flip(np.where(np.linalg.eigh(M)[1][:, 0] >= 0, 1.0, -1.0), M)))
    run("cont", lambda M, c, X: inner_cont(M, c, X, refine=False))
    run("cont+ls1", lambda M, c, X: inner_cont(M, c, X, refine=True))

    def cont_ls2(M, c, X):
        x, g, info = inner_cont(M, c, X, refine=False)
        x = local_search_2flip(x, M)
        return x, float(x @ M @ x + c), info

    run("cont+ls2", cont_ls2)

    def spectral_multirestart(M, c, X, n_restarts=20, seed=0):
        w, V = np.linalg.eigh(M)
        rng = np.random.default_rng(seed)
        best_x, best_v = None, np.inf
        cands = [np.where(V[:, 0] >= 0, 1.0, -1.0)]
        for _ in range(n_restarts):
            g = rng.normal(size=M.shape[0])
            z = V @ (np.sqrt(np.clip(w - w[0], 0, None)) * g)
            cands.append(np.where(z >= 0, 1.0, -1.0))
        for x in cands:
            x = local_search(x, M)
            v = float(x @ M @ x + c)
            if v < best_v:
                best_v, best_x = v, x
        return best_x, best_v, {}

    run("spectral+ls1+restarts", spectral_multirestart)
    return out


def main():
    rows = part_a()
    for r in rows:
        if r["check"] == "A1":
            print(f"A1 n={r['n']} t={r['trial']} sdp={r['sdp']:.6f} "
                  f"pred={r['pred']:.6f} err={r['abs_err']:.2e} "
                  f"polygon_ok={r['polygon_ok']}")
        elif r["check"] == "A2":
            print(f"A2 n={r['n']} s={r['seed']} f*={r['f_star']:.6f} "
                  f"f_err={r['f_err']:.2e} L={r['L_at_fstar']:+.6f} "
                  f"L_err={r['L_err']:.2e} cert_lo={r['cert_lo']:+.6f} "
                  f"cert_err={r['cert_err']:.2e}")
        else:
            print(f"A3 n={r['n']} s={r['seed']} f*={r['f_star']:.6f} "
                  f"f_err={r['f_err']:.2e} L={r['L_at_fstar']:+.2e} "
                  f"L_err={r['L_err']:.2e}")
    print("\n--- Part B: n=10 seed 22 repair test ---")
    b = part_b()
    path = os.path.join(HERE, "results_rank_analytic.json")
    with open(path, "w") as fh:
        json.dump(dict(part_a=rows, part_b=b), fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
