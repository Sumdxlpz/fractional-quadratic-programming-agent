"""Diagnose WHY the naive zonotope-vertex reconstruction fails on T1/T2.

Hypothesis: at lam = f* < 0 the Dinkelbach inner quadratic
    G_lam(x) = x^T (A - lam B) x + alpha - lam beta
is INDEFINITE in y = M x, so its minimum over the zonotope Z is NOT attained
at a vertex of Z (vertices of Z = {M x : x = sign(M^T c)}), hence the
candidate set misses the true inner minimiser.

Checks per instance:
  * is the exact inner minimiser x* (argmin over {-1,1}^n) in the candidate set?
  * eigenvalues of the reduced Hessian diag(d_k) in y-space
  * whether the exact inner min is attained at a vertex of Z
Outputs: workspace/results_lowrank_diag.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum
from run_lowrank_sim import candidates, make_instances

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rows = []
    for inst in make_instances():
        n = inst["n"]
        A, B, alpha, beta = inst["A"], inst["B"], inst["alpha"], inst["beta"]
        M = inst["M"]                      # shape (d, n); row k is m_k^T
        X = all_vertices(n)
        f_star, x_star, _ = exact_optimum(inst)
        cands = candidates(M)
        cand_keys = set(tuple(np.asarray(c, dtype=int).tolist()) for c in cands)

        lam = f_star
        Mlam = A - lam * B
        vals = quad_vals(Mlam, X) + alpha - lam * beta
        i_best = int(np.argmin(vals))
        x_best = X[i_best]
        g_exact = float(vals[i_best])
        g_cand = min(float(c @ Mlam @ c + alpha - lam * beta) for c in cands)
        in_cand = tuple(np.asarray(x_best, dtype=int).tolist()) in cand_keys

        # G_lam(x) = sum_k d_k (m_k^T x)^2 + const, with m_k = M[k] (row k)
        d = M.shape[0]
        rng = np.random.default_rng(0)
        Xs = rng.choice([-1.0, 1.0], size=(d + 3, n))
        Amat = np.array([[float((M[k] @ x) ** 2) for k in range(d)] for x in Xs])
        bvec = np.array([float(x @ Mlam @ x) for x in Xs])
        dvec, *_ = np.linalg.lstsq(Amat, bvec, rcond=None)
        resid = float(np.max(np.abs(Amat @ dvec - bvec)))

        rows.append(dict(tag=inst["tag"], n=n, d=d, kind=inst["kind"],
                         f_star=float(f_star),
                         lam=float(lam),
                         g_exact=g_exact, g_cand=g_cand,
                         inner_gap=float(g_cand - g_exact),
                         exact_minimiser_in_candidates=bool(in_cand),
                         reduced_hessian_eigs=[float(v) for v in dvec],
                         indefinite=bool(np.min(dvec) < -1e-9 and np.max(dvec) > 1e-9),
                         fit_resid=resid))
        print("%-18s f*=%9.4f  inner_gap=%9.3e  x*_in_cand=%-5s  "
              "eigs=[%s]  indef=%s"
              % (inst["tag"], f_star, g_cand - g_exact, in_cand,
                 ", ".join("%.2f" % v for v in dvec),
                 np.min(dvec) < -1e-9 and np.max(dvec) > 1e-9))

    path = os.path.join(HERE, "results_lowrank_diag.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)

    print("\n--- summary ---")
    for kind in ("T1", "T2", "T3", "T4"):
        sub = [r for r in rows if r["kind"] == kind]
        if not sub:
            continue
        print("%s: x*_in_cand=%d/%d  indefinite=%d/%d  max_inner_gap=%.3e"
              % (kind,
                 sum(r["exact_minimiser_in_candidates"] for r in sub), len(sub),
                 sum(r["indefinite"] for r in sub), len(sub),
                 max(r["inner_gap"] for r in sub)))
    print("\nsaved", path)


if __name__ == "__main__":
    main()
