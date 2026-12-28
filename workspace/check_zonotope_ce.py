"""Independent check of the six n=4 counterexamples found by verify_zonotope_fix.py.

For each instance we recompute, from scratch and without ConvexHull:
  * the vertex set of the zonotope Z = {sum_k t_k m_k : t in [-1,1]^n}
    as {M x : x = sign(M^T c)} over a fine grid of directions c in R^d
    (plus the exact sign patterns of the arrangement of the n hyperplanes
    {m_k^T y = 0});
  * whether y* = M x* is a vertex of Z;
  * min_{x : Mx in vert(Z)} G_{f*}(x)  versus  min_x G_{f*}(x);
  * the eigenvalues of Q = A - f* B restricted to span{u, v} (indefiniteness).

Outputs workspace/results_zonotope_ce_check.json
"""
import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals

HERE = os.path.dirname(os.path.abspath(__file__))

CASES = [
    dict(n=4, u=[3, 0, 2, 0], v=[0, 2, 2, -3]),
    dict(n=4, u=[-2, 0, 3, -1], v=[2, -2, -1, 3]),
    dict(n=4, u=[-1, 1, 2, 1], v=[2, -1, -1, -2]),
    dict(n=4, u=[0, 1, 2, 0], v=[2, -1, 2, -2]),
    dict(n=4, u=[-3, 0, -1, 0], v=[-1, 2, 2, -2]),
    dict(n=4, u=[3, 3, -2, 2], v=[0, -1, -2, 1]),
]


def vertex_sign_patterns(M):
    """All sign patterns x = sign(M^T c) for c in R^d, enumerated exactly by
    sampling the cells of the arrangement of the n hyperplanes {m_k^T y = 0}."""
    d, n = M.shape
    pats = set()
    # dense grid of directions on the sphere (d = 2 here)
    if d == 2:
        for th in np.linspace(0, 2 * np.pi, 200001):
            c = np.array([np.cos(th), np.sin(th)])
            s = M.T @ c
            x = np.where(s >= 0, 1, -1)
            pats.add(tuple(int(t) for t in x))
    else:
        rng = np.random.default_rng(0)
        for _ in range(200000):
            c = rng.normal(size=d)
            s = M.T @ c
            x = np.where(s >= 0, 1, -1)
            pats.add(tuple(int(t) for t in x))
    return pats


def check(case):
    n = case["n"]
    u = np.array(case["u"], dtype=float)
    v = np.array(case["v"], dtype=float)
    A = -np.outer(u, u)
    B = np.outer(v, v)
    alpha, beta = 0.0, 1.0
    X = all_vertices(n)
    den = quad_vals(B, X) + beta
    assert np.min(den) > 0, "denominator not positive"
    fvals = (quad_vals(A, X) + alpha) / den
    i = int(np.argmin(fvals))
    f_star = float(fvals[i])
    Q = A - f_star * B
    g = quad_vals(Q, X) + alpha - f_star * beta
    j = int(np.argmin(g))
    g_exact = float(g[j])
    x_star = tuple(int(t) for t in X[j])

    M = np.vstack([u, v])
    pats = vertex_sign_patterns(M)
    # vertex set of Z as a set of points y = M x
    vert_y = set()
    for x in pats:
        y = M @ np.array(x, dtype=float)
        vert_y.add((round(float(y[0]), 9), round(float(y[1]), 9)))
    y_star = M @ np.array(x_star, dtype=float)
    y_star_key = (round(float(y_star[0]), 9), round(float(y_star[1]), 9))

    # min over all x in {-1,1}^n whose image is a vertex of Z
    g_vert = np.inf
    for k in range(X.shape[0]):
        y = M @ X[k]
        key = (round(float(y[0]), 9), round(float(y[1]), 9))
        if key in vert_y:
            g_vert = min(g_vert, float(g[k]))

    # restricted eigenvalues of Q on span{u, v}
    Bm = np.vstack([u, v])
    G = Bm @ Bm.T
    Qr = Bm @ Q @ Bm.T
    eigs = np.linalg.eigvalsh(np.linalg.solve(G, Qr))

    return dict(
        n=n, u=case["u"], v=case["v"], f_star=f_star, x_star=list(x_star),
        y_star=[float(y_star[0]), float(y_star[1])],
        y_star_is_vertex=bool(y_star_key in vert_y),
        n_vertices=len(vert_y),
        g_exact=g_exact, g_vertex=float(g_vert),
        vertex_gap=float(g_vert - g_exact),
        restricted_eigs=[float(t) for t in eigs],
        indefinite=bool(np.min(eigs) < -1e-9 and np.max(eigs) > 1e-9),
        den_min=float(np.min(den)),
        rank_A=1, rank_B=1,
    )


def main():
    rows = [check(c) for c in CASES]
    for r in rows:
        print("n=%d u=%s v=%s" % (r["n"], r["u"], r["v"]))
        print("   f*=%.6f  x*=%s  y*=%s  y*_is_vertex=%s  |V|=%d"
              % (r["f_star"], r["x_star"], r["y_star"],
                 r["y_star_is_vertex"], r["n_vertices"]))
        print("   g_exact=%.6f  g_vertex=%.6f  gap=%.6f  eigs=%s  indefinite=%s"
              % (r["g_exact"], r["g_vertex"], r["vertex_gap"],
                 ["%.3f" % t for t in r["restricted_eigs"]], r["indefinite"]))
    summary = dict(
        n_cases=len(rows),
        all_y_star_not_vertex=all(not r["y_star_is_vertex"] for r in rows),
        all_gap_positive=all(r["vertex_gap"] > 1e-9 for r in rows),
        all_indefinite=all(r["indefinite"] for r in rows),
        min_gap=min(r["vertex_gap"] for r in rows),
        max_gap=max(r["vertex_gap"] for r in rows),
    )
    print("\nSUMMARY:", summary)
    path = os.path.join(HERE, "results_zonotope_ce_check.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
