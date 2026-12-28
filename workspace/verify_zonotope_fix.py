"""Fix two defects found in verify_zonotope_theorem.py.

Defect 1 (Part A).  The hand-built n=4 instance u=(1,1,1,1), v=(1,2,3,4) is
NOT a counterexample: the vertex set of the zonotope does contain the discrete
minimiser (gap 0).  Here we SEARCH for a genuine counterexample over small
integer data.

Defect 2 (Part B).  The "concave" instances were not concave: with
A = -uu^T, B = vv^T and alpha = 10 the value f* came out negative, so
Q = A - f* B = -uu^T - f* vv^T was INDEFINITE (dvec = [-1, +28.24]).
To make Q negative semidefinite we need f* > 0, which is forced by taking
alpha > max_x (u^T x)^2 = (sum |u_i|)^2.

Lemma S (to be tested).  If Q = A - lam B is negative semidefinite on the row
space of M (i.e. q(y) = y^T D y is concave), then
    min_{x in {-1,1}^n} G_lam(x) = min_{v vertex of Z} G_lam(v),
because Z = conv{M x} is a polytope with vertices in {M x}, and a concave
function attains its minimum over a polytope at an extreme point.

Outputs: workspace/results_zonotope_fix.json
"""
import itertools
import json
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_lowrank_sim import candidates

HERE = os.path.dirname(os.path.abspath(__file__))


def vertex_x_set(M, n):
    X = all_vertices(n)
    Y = X @ M.T
    hull = ConvexHull(Y)
    return set(tuple(int(t) for t in X[i]) for i in hull.vertices)


def search_counterexample():
    """Search small integer (u, v) for n=4,6 where the vertex set of the
    zonotope misses the discrete minimiser of G_{f*}."""
    rng = np.random.default_rng(20240607)
    found = []
    tried = 0
    for n in (4, 6):
        X = all_vertices(n)
        for _ in range(4000):
            u = rng.integers(-3, 4, size=n).astype(float)
            v = rng.integers(-3, 4, size=n).astype(float)
            if np.all(u == 0) or np.all(v == 0):
                continue
            tried += 1
            A = -np.outer(u, u)
            B = np.outer(v, v)
            alpha, beta = 0.0, 1.0
            den = quad_vals(B, X) + beta
            if np.min(den) <= 0:
                continue
            fvals = (quad_vals(A, X) + alpha) / den
            i = int(np.argmin(fvals))
            f_star = float(fvals[i])
            Q = A - f_star * B
            g = quad_vals(Q, X) + alpha - f_star * beta
            j = int(np.argmin(g))
            g_exact = float(g[j])
            x_best = tuple(int(t) for t in X[j])
            M = np.vstack([u, v])
            vx = vertex_x_set(M, n)
            if x_best in vx:
                continue
            g_vert = min(float(x @ Q @ x + alpha - f_star * beta)
                         for x in X if tuple(int(t) for t in x) in vx)
            if g_vert - g_exact > 1e-9:
                found.append(dict(
                    n=n, u=[int(t) for t in u], v=[int(t) for t in v],
                    f_star=f_star, x_best=list(x_best),
                    g_exact=g_exact, g_vertex=g_vert,
                    vertex_gap=float(g_vert - g_exact),
                    n_vertices=len(vx),
                    den_min=float(np.min(den)),
                    rank_A=1, rank_B=1,
                    A_diag=[float(A[k, k]) for k in range(n)],
                    B_diag=[float(B[k, k]) for k in range(n)],
                ))
                if len(found) >= 6:
                    break
        if len(found) >= 6:
            break
    print("=== counterexample search: tried %d instances, found %d ==="
          % (tried, len(found)))
    for r in found:
        print("  n=%d u=%s v=%s  f*=%.6f  x*=%s  gap=%.6f  |V|=%d"
              % (r["n"], r["u"], r["v"], r["f_star"], r["x_best"],
                 r["vertex_gap"], r["n_vertices"]))
    return found


def test_lemma_S():
    """Concave instances: A = -uu^T, B = vv^T, alpha > (sum|u_i|)^2 so f* > 0
    and Q = -uu^T - f* vv^T is negative semidefinite."""
    rng = np.random.default_rng(31337)
    rows = []
    for n in (8, 10):
        X = all_vertices(n)
        for trial in range(8):
            u = rng.normal(size=n)
            v = rng.normal(size=n)
            A = -np.outer(u, u)
            B = np.outer(v, v)
            alpha = float(np.sum(np.abs(u)) ** 2 + 5.0)
            beta = 1.0
            den = quad_vals(B, X) + beta
            fvals = (quad_vals(A, X) + alpha) / den
            i = int(np.argmin(fvals))
            f_star = float(fvals[i])
            Q = A - f_star * B
            g = quad_vals(Q, X) + alpha - f_star * beta
            j = int(np.argmin(g))
            g_exact = float(g[j])
            x_best = tuple(int(t) for t in X[j])
            M = np.vstack([u, v])
            vx = vertex_x_set(M, n)
            g_vert = min(float(x @ Q @ x + alpha - f_star * beta)
                         for x in X if tuple(int(t) for t in x) in vx)
            # eigenvalues of Q restricted to span{u, v}
            Bm = np.vstack([u, v])
            G = Bm @ Bm.T
            Qr = Bm @ Q @ Bm.T
            eigs = np.linalg.eigvalsh(np.linalg.solve(G, Qr))
            rows.append(dict(n=n, trial=trial, f_star=f_star,
                             in_vertex_set=bool(x_best in vx),
                             g_exact=g_exact, g_vertex=g_vert,
                             vertex_gap=float(g_vert - g_exact),
                             restricted_eigs=[float(t) for t in eigs],
                             nsd=bool(np.max(eigs) <= 1e-9)))
    print("\n=== Lemma S test (concave instances) ===")
    print("  nsd=%d/%d  in_vertex_set=%d/%d  max_vertex_gap=%.3e"
          % (sum(r["nsd"] for r in rows), len(rows),
             sum(r["in_vertex_set"] for r in rows), len(rows),
             max(r["vertex_gap"] for r in rows)))
    for r in rows:
        print("   n=%2d t=%d  f*=%9.4f  nsd=%-5s  in_V=%-5s  gap=%9.3e  eigs=%s"
              % (r["n"], r["trial"], r["f_star"], r["nsd"],
                 r["in_vertex_set"], r["vertex_gap"],
                 ["%.3f" % t for t in r["restricted_eigs"]]))
    return rows


def main():
    res = dict(counterexamples=search_counterexample(),
               lemma_S=test_lemma_S())
    path = os.path.join(HERE, "results_zonotope_fix.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print("\nsaved", path)


if __name__ == "__main__":
    main()
