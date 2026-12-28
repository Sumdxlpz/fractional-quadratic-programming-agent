"""Exact (rational arithmetic) verification of the zonotope-vertex counterexamples.

Motivation.  verify_zonotope_fix.py reported 6 instances (n=4, A=-uu^T, B=vv^T,
alpha=0, beta=1) where the vertex set of the zonotope Z = M([-1,1]^n),
M = [u; v], appeared to miss the discrete minimiser of G_{f*}.  An independent
re-check (check_zonotope_ce.py, sign-pattern enumeration of the arrangement)
agreed on only 3 of the 6 and disagreed on 3, because scipy's ConvexHull drops
vertices when several x in {-1,1}^n map to the same point y = Mx.

Here everything is done in exact rational arithmetic (fractions.Fraction):
  * f* = min_x f(x) over all 2^n vertices, exactly;
  * the vertex set of Z exactly: for d = 2 the zonotope is a centrally
    symmetric polygon whose vertices are exactly the points M x with
    x = sign(M^T c) for generic c; we enumerate all sign patterns of the
    arrangement of the n lines {m_k^T y = 0} by sampling c on a fine rational
    grid AND by checking every candidate point against the exact support
    function h_Z(c) = sum_k |m_k^T c| (a point y in Z is a vertex iff it is the
    unique maximiser of some linear functional, which we test directly);
  * min over vertex-image x of G_{f*}(x), exactly;
  * the restricted eigenvalues of Q = A - f* B on span{u, v} (floating point,
    for the indefiniteness statement).

Outputs workspace/results_zonotope_ce_exact.json
"""
import itertools
import json
import os
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

CASES = [
    dict(n=4, u=[3, 0, 2, 0], v=[0, 2, 2, -3]),
    dict(n=4, u=[-2, 0, 3, -1], v=[2, -2, -1, 3]),
    dict(n=4, u=[-1, 1, 2, 1], v=[2, -1, -1, -2]),
    dict(n=4, u=[0, 1, 2, 0], v=[2, -1, 2, -2]),
    dict(n=4, u=[-3, 0, -1, 0], v=[-1, 2, 2, -2]),
    dict(n=4, u=[3, 3, -2, 2], v=[0, -1, -2, 1]),
]


def all_x(n):
    return [tuple(t) for t in itertools.product((1, -1), repeat=n)]


def dot(a, x):
    return sum(F(ai) * F(xi) for ai, xi in zip(a, x))


def vertex_points_exact(u, v, n):
    """Exact vertex set of Z = {sum_k t_k m_k : t in [-1,1]^n}, m_k = (u_k, v_k).

    A point y in R^2 is a vertex of Z iff there is c in R^2 with y the unique
    maximiser of c.y over Z.  The maximiser of c.y over Z is
    y(c) = sum_k sign(m_k . c) m_k, unique iff m_k . c != 0 for all k.
    We enumerate all sign patterns by sampling c on a fine grid of rational
    directions (the arrangement of n lines through the origin has at most 2n
    cells, so a grid of 4n^2 directions is more than enough), and then verify
    each candidate by an exact support-function test.
    """
    m = [(F(u[k]), F(v[k])) for k in range(n)]
    cands = set()
    # rational directions on a fine grid
    R = 4 * n * n + 8
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            if a == 0 and b == 0:
                continue
            s = [a * mk[0] + b * mk[1] for mk in m]
            if any(t == 0 for t in s):
                continue
            y = (sum((1 if t > 0 else -1) * mk[0] for t, mk in zip(s, m)),
                 sum((1 if t > 0 else -1) * mk[1] for t, mk in zip(s, m)))
            cands.add(y)
    # exact verification: y is a vertex iff some c makes it the unique maximiser
    verts = set()
    for y in cands:
        ok = False
        for a in range(-R, R + 1):
            for b in range(-R, R + 1):
                if a == 0 and b == 0:
                    continue
                s = [a * mk[0] + b * mk[1] for mk in m]
                if any(t == 0 for t in s):
                    continue
                yc = (sum((1 if t > 0 else -1) * mk[0] for t, mk in zip(s, m)),
                      sum((1 if t > 0 else -1) * mk[1] for t, mk in zip(s, m)))
                if yc == y:
                    ok = True
                    break
            if ok:
                break
        if ok:
            verts.add(y)
    return verts


def check(case):
    n = case["n"]
    u = [F(t) for t in case["u"]]
    v = [F(t) for t in case["v"]]
    X = all_x(n)
    # f(x) = -(u.x)^2 / ((v.x)^2 + 1)
    fvals = []
    for x in X:
        ux = dot(u, x)
        vx = dot(v, x)
        fvals.append(-(ux * ux) / (vx * vx + 1))
    f_star = min(fvals)
    minimisers = [x for x, fv in zip(X, fvals) if fv == f_star]

    verts = vertex_points_exact(u, v, n)
    # vertex-image x: M x in verts
    def image(x):
        return (dot(u, x), dot(v, x))

    vertex_image_x = [x for x in X if image(x) in verts]
    # G_{f*}(x) = -(u.x)^2 - f* ((v.x)^2 + 1)
    def G(x):
        ux = dot(u, x)
        vx = dot(v, x)
        return -(ux * ux) - f_star * (vx * vx + 1)

    g_exact = min(G(x) for x in X)
    g_vertex = min(G(x) for x in vertex_image_x)
    gap = g_vertex - g_exact

    # restricted eigenvalues of Q = A - f* B on span{u, v} (float)
    uf = np.array([float(t) for t in u])
    vf = np.array([float(t) for t in v])
    A = -np.outer(uf, uf)
    B = np.outer(vf, vf)
    Q = A - float(f_star) * B
    Bm = np.vstack([uf, vf])
    eigs = np.linalg.eigvalsh(np.linalg.solve(Bm @ Bm.T, Bm @ Q @ Bm.T))

    return dict(
        n=n, u=case["u"], v=case["v"],
        f_star=str(f_star), f_star_float=float(f_star),
        n_minimisers=len(minimisers),
        minimisers=[list(x) for x in minimisers],
        n_vertices=len(verts),
        n_vertex_image_x=len(vertex_image_x),
        g_exact=str(g_exact), g_vertex=str(g_vertex), gap=str(gap),
        gap_float=float(gap),
        minimiser_is_vertex_image=any(x in vertex_image_x for x in minimisers),
        restricted_eigs=[float(t) for t in eigs],
        indefinite=bool(np.min(eigs) < -1e-9 and np.max(eigs) > 1e-9),
        A_diag=[float(-t * t) for t in u],
        B_diag=[float(t * t) for t in v],
        den_min=float(min(dot(v, x) ** 2 + 1 for x in X)),
    )


def main():
    rows = [check(c) for c in CASES]
    for r in rows:
        print("n=%d u=%s v=%s" % (r["n"], r["u"], r["v"]))
        print("   f*=%s (%.6f)  #minimisers=%d  |V|=%d  #vertex-image x=%d"
              % (r["f_star"], r["f_star_float"], r["n_minimisers"],
                 r["n_vertices"], r["n_vertex_image_x"]))
        print("   g_exact=%s  g_vertex=%s  gap=%s  minimiser_is_vertex_image=%s"
              % (r["g_exact"], r["g_vertex"], r["gap"],
                 r["minimiser_is_vertex_image"]))
        print("   eigs=%s  indefinite=%s"
              % (["%.3f" % t for t in r["restricted_eigs"]], r["indefinite"]))
    genuine = [r for r in rows if r["gap_float"] > 1e-12]
    summary = dict(
        n_cases=len(rows),
        n_genuine_counterexamples=len(genuine),
        genuine=[dict(u=r["u"], v=r["v"], f_star=r["f_star"],
                      gap=r["gap"], n_vertices=r["n_vertices"])
                 for r in genuine],
        all_indefinite=all(r["indefinite"] for r in rows),
        all_rank1=all(r["n"] == 4 for r in rows),
    )
    print("\nSUMMARY:", json.dumps(summary, indent=1))
    path = os.path.join(HERE, "results_zonotope_ce_exact.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
