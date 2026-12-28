"""Task 3 (optional, time-boxed): small-scale simulation of the low-rank inner
solver idea behind the accelerated Newton-Dinkelbach method of
Yang & Xia, arXiv:2411.09190.

This is a RECONSTRUCTION, not a verified reproduction of the paper.

Idea.  If rank(A) <= r_a and rank(B) <= r_b, write
    A = sum_{i<=r_a} lam_i u_i u_i^T,   B = sum_{j<=r_b} mu_j v_j v_j^T.
Then x^T A x and x^T B x depend on x only through y = M x in R^d,
d = r_a + r_b, where M stacks the rows u_i^T and v_j^T.  The set
    Y = {M x : x in {-1,1}^n}
is contained in the zonotope Z = {sum_k t_k m_k : t in [-1,1]^n}
(m_k = k-th column of M), and the vertices of Z are exactly
    {M x : x = sign(M^T c), c generic},
of which there are O(n^{d-1}); they can be enumerated by the arrangement of
the n hyperplanes {y : m_k^T y = 0} in R^d.

Question tested here: does the vertex set of Z contain a global minimiser of
the Dinkelbach inner problem G_lam(x) = x^T (A - lam B) x + alpha - lam beta?

Outputs: workspace/results_lowrank_sim.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum

HERE = os.path.dirname(os.path.abspath(__file__))


def sign_vec(v):
    return np.where(v >= 0.0, 1.0, -1.0)


def candidates_d1(M):
    a = M[0]
    return [sign_vec(a), -sign_vec(a)]


def candidates_d2(M):
    n = M.shape[1]
    phi = np.arctan2(M[1], M[0]) % np.pi
    crit = np.sort((phi + np.pi / 2.0) % np.pi)
    cands = []
    for k in range(n):
        a0 = crit[k]
        a1 = crit[(k + 1) % n] + (np.pi if k == n - 1 else 0.0)
        theta = 0.5 * (a0 + a1)
        c = np.array([np.cos(theta), np.sin(theta)])
        x = sign_vec(M.T @ c)
        cands.append(x)
        cands.append(-x)
    return cands


def candidates_d3(M):
    d, n = M.shape
    cands = []
    eps = 1e-3
    for i in range(n):
        for j in range(i + 1, n):
            w = np.cross(M[:, i], M[:, j])
            nw = np.linalg.norm(w)
            if nw < 1e-12:
                continue
            for si in (1.0, -1.0):
                for sj in (1.0, -1.0):
                    c = w + eps * nw * (si * M[:, i] + sj * M[:, j])
                    x = sign_vec(M.T @ c)
                    cands.append(x)
                    cands.append(-x)
    return cands


def candidates(M):
    d = M.shape[0]
    if d == 1:
        raw = candidates_d1(M)
    elif d == 2:
        raw = candidates_d2(M)
    elif d == 3:
        raw = candidates_d3(M)
    else:
        raise ValueError("d=%d not supported" % d)
    seen = {}
    for x in raw:
        key = tuple(np.asarray(x, dtype=int).tolist())
        if key not in seen:
            seen[key] = np.asarray(x, dtype=float)
    return list(seen.values())


def make_instances():
    rng = np.random.default_rng(2024)
    out = []
    for n in (8, 10, 12):
        for trial in range(3):
            u = rng.normal(size=n)
            v = rng.normal(size=n)
            alpha = float(rng.normal())
            beta = float(abs(rng.normal()) + 1.0)
            # T1: rank(A)=rank(B)=1, A_ii<=0, B_ii>=0
            out.append(dict(tag="T1_r1r1_n%d_%d" % (n, trial), n=n,
                            A=-np.outer(u, u), B=np.outer(v, v),
                            alpha=alpha, beta=beta,
                            M=np.vstack([u, v]), d=2, kind="T1"))
            # T2: rank(A)=1, rank(B)=2
            v2 = rng.normal(size=n)
            out.append(dict(tag="T2_r1r2_n%d_%d" % (n, trial), n=n,
                            A=-np.outer(u, u),
                            B=np.outer(v, v) + np.outer(v2, v2),
                            alpha=alpha, beta=beta,
                            M=np.vstack([u, v, v2]), d=3, kind="T2"))
            # T3: rank(A)=2, rank(B)=1
            u2 = rng.normal(size=n)
            out.append(dict(tag="T3_r2r1_n%d_%d" % (n, trial), n=n,
                            A=-np.outer(u, u) - np.outer(u2, u2),
                            B=np.outer(v, v),
                            alpha=alpha, beta=beta,
                            M=np.vstack([u, u2, v]), d=3, kind="T3"))
            # T4 control: A_ii > 0 (violates the paper's diagonal condition)
            out.append(dict(tag="T4_ctrl_n%d_%d" % (n, trial), n=n,
                            A=np.outer(u, u), B=np.outer(v, v),
                            alpha=alpha, beta=beta,
                            M=np.vstack([u, v]), d=2, kind="T4"))
    return out


def dinkelbach_cand(inst, cands, tol=1e-12, maxit=60):
    A, B, alpha, beta = inst["A"], inst["B"], inst["alpha"], inst["beta"]
    n = inst["n"]
    x0 = np.ones(n)
    lam = float((x0 @ A @ x0 + alpha) / (x0 @ B @ x0 + beta))
    hist = []
    for _ in range(maxit):
        best_x, best_v = None, np.inf
        for x in cands:
            v = float(x @ (A - lam * B) @ x + alpha - lam * beta)
            if v < best_v:
                best_v, best_x = v, x
        fval = float((best_x @ A @ best_x + alpha) / (best_x @ B @ best_x + beta))
        hist.append(dict(lam=lam, f=fval, g=best_v))
        if abs(fval - lam) < tol:
            lam = fval
            break
        lam = fval
    return lam, hist


def main():
    rows = []
    for inst in make_instances():
        n = inst["n"]
        A, B, alpha, beta = inst["A"], inst["B"], inst["alpha"], inst["beta"]
        M = inst["M"]
        X = all_vertices(n)
        f_star, _, _ = exact_optimum(inst)
        cands = candidates(M)
        n_theory = 2 * n if inst["d"] == 2 else n * n - n + 2

        # lambda grid: f*, f(1), and offsets
        x1 = np.ones(n)
        f1 = float((x1 @ A @ x1 + alpha) / (x1 @ B @ x1 + beta))
        lams = [f_star, f1, f_star + 0.5, f_star - 0.5, 0.0, 1.0]
        lam_rows = []
        for lam in lams:
            g_exact = float(np.min(quad_vals(A - lam * B, X) + alpha - lam * beta))
            g_cand = min(float(x @ (A - lam * B) @ x + alpha - lam * beta)
                         for x in cands)
            lam_rows.append(dict(lam=float(lam), g_exact=g_exact,
                                 g_cand=g_cand,
                                 match=bool(abs(g_exact - g_cand) <= 1e-8),
                                 diff=float(g_cand - g_exact)))

        lam_fin, hist = dinkelbach_cand(inst, cands)
        rows.append(dict(tag=inst["tag"], n=n, d=inst["d"], kind=inst["kind"],
                         n_candidates=len(cands), n_vertices_theory=n_theory,
                         f_star=float(f_star), f_ones=f1,
                         lam_rows=lam_rows,
                         all_match=bool(all(r["match"] for r in lam_rows)),
                         dinkelbach_iters=len(hist),
                         dinkelbach_final=float(lam_fin),
                         dinkelbach_gap=float(lam_fin - f_star)))
        print("%-18s d=%d cand=%3d/%3d  f*=%9.5f  all_match=%-5s  "
              "dink_it=%2d gap=%.2e"
              % (inst["tag"], inst["d"], len(cands), n_theory, f_star,
                 all(r["match"] for r in lam_rows), len(hist),
                 lam_fin - f_star))

    path = os.path.join(HERE, "results_lowrank_sim.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)

    # summary by kind
    print("\n--- summary by kind ---")
    for kind in ("T1", "T2", "T3", "T4"):
        sub = [r for r in rows if r["kind"] == kind]
        if not sub:
            continue
        print("%s: n=%d  all_match=%d/%d  dinkelbach_exact=%d/%d  "
              "max_gap=%.3e"
              % (kind, len(sub),
                 sum(r["all_match"] for r in sub), len(sub),
                 sum(abs(r["dinkelbach_gap"]) <= 1e-8 for r in sub), len(sub),
                 max(abs(r["dinkelbach_gap"]) for r in sub)))
    print("\nsaved", path)


if __name__ == "__main__":
    main()
