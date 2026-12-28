"""Diagnose the ACTUAL mechanism behind the failure of the naive
zonotope-vertex reconstruction (T1/T2/T4 fail, T3 succeeds).

The previous hypothesis ("the inner quadratic is indefinite, therefore the
minimum over the zonotope is not at a vertex") is REFUTED by
results_lowrank_diag.json: T3 is indefinite 9/9 yet succeeds 9/9, and T4 is
definite in 5/9 cases yet fails.

Alternative mechanism tested here.  Write y = M x in R^d and
    G_lam(x) = sum_k d_k y_k^2 + const,   d = dvec(kind, lam).
The candidate set used by run_lowrank_sim.py is the VERTEX SET of the
zonotope Z = conv{M x : x in {-1,1}^n}.  For a CONVEX quadratic the minimum
over a polytope is attained at a vertex, so the vertex set is the right
candidate set.  For an INDEFINITE quadratic the continuous minimum over Z is
attained in the relative interior of a face (edge or facet), and the discrete
minimiser y* = M x* need not be a vertex of Z.

Checks per instance:
  * |Y| = 2^n, |vertices of Z|, |edges|, |facets|
  * is y* = M x* (exact minimiser of G_lam at lam = f*) a vertex of Z?
  * min of q over vertices / edges / facet interiors of Z (exact)
  * where is the continuous minimiser over Z attained?
Outputs: workspace/results_zonotope_diag.json
"""
import json
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, exact_optimum
from run_lowrank_sim import make_instances

HERE = os.path.dirname(os.path.abspath(__file__))


def dvec_for(kind, lam):
    """Exact coefficients of G_lam in y = M x coordinates."""
    if kind == "T1":      # A=-uu^T, B=vv^T
        return np.array([-1.0, -lam])
    if kind == "T2":      # A=-uu^T, B=vv^T+v2v2^T
        return np.array([-1.0, -lam, -lam])
    if kind == "T3":      # A=-uu^T-u2u2^T, B=vv^T
        return np.array([-1.0, -1.0, -lam])
    if kind == "T4":      # A=+uu^T, B=vv^T
        return np.array([1.0, -lam])
    raise ValueError(kind)


def qval(d, y):
    return float(np.sum(d * y * y))


def edge_min(d, a, b):
    """Exact min of q(y)=sum d_k y_k^2 over the segment [a,b]."""
    v = b - a
    A = float(np.sum(d * v * v))
    B = float(np.sum(d * a * v))
    C = float(np.sum(d * a * a))
    ts = [0.0, 1.0]
    if A > 1e-15:
        t0 = -B / A
        if 0.0 < t0 < 1.0:
            ts.append(t0)
    best = min(A * t * t + 2.0 * B * t + C for t in ts)
    return float(best)


def tri_min(d, a, b, c):
    """Exact min of q(y)=sum d_k y_k^2 over the triangle conv{a,b,c}."""
    u = b - a
    v = c - a
    A11 = float(np.sum(d * u * u))
    A12 = float(np.sum(d * u * v))
    A22 = float(np.sum(d * v * v))
    B1 = float(np.sum(d * a * u))
    B2 = float(np.sum(d * a * v))
    C = float(np.sum(d * a * a))
    cands = [qval(d, a), qval(d, b), qval(d, c),
             edge_min(d, a, b), edge_min(d, b, c), edge_min(d, c, a)]
    det = A11 * A22 - A12 * A12
    if abs(det) > 1e-15:
        s = (-B1 * A22 + B2 * A12) / det
        t = (-B2 * A11 + B1 * A12) / det
        if s > 0.0 and t > 0.0 and s + t < 1.0:
            y = a + s * u + t * v
            cands.append(qval(d, y))
    return float(min(cands))


def main():
    rows = []
    for inst in make_instances():
        n, kind, d = inst["n"], inst["kind"], inst["d"]
        M = inst["M"]
        X = all_vertices(n)
        Y = X @ M.T                                   # (2^n, d)
        hull = ConvexHull(Y)
        vset = sorted(int(i) for i in hull.vertices)
        edges = set()
        for s in hull.simplices:
            s = [int(v) for v in s]
            for i in range(len(s)):
                for j in range(i + 1, len(s)):
                    edges.add((min(s[i], s[j]), max(s[i], s[j])))

        f_star, _, _ = exact_optimum(inst)
        lam = float(f_star)
        dv = dvec_for(kind, lam)
        q = np.sum(dv[None, :] * Y * Y, axis=1)
        i_best = int(np.argmin(q))
        q_disc = float(q[i_best])
        is_vertex = i_best in set(vset)

        q_vert = float(np.min(q[vset]))
        q_edge = min(edge_min(dv, Y[i], Y[j]) for (i, j) in edges)
        q_facet = np.inf
        if d == 3:
            for s in hull.simplices:
                s = [int(v) for v in s]
                q_facet = min(q_facet, tri_min(dv, Y[s[0]], Y[s[1]], Y[s[2]]))
        q_cont = min(q_vert, q_edge, q_facet)

        if q_facet < min(q_vert, q_edge) - 1e-9:
            where = "facet_interior"
        elif q_edge < q_vert - 1e-9:
            where = "edge_interior"
        else:
            where = "vertex"

        rows.append(dict(
            tag=inst["tag"], n=n, d=d, kind=kind,
            n_points=int(Y.shape[0]), n_vertices=len(vset),
            n_edges=len(edges), n_facets=int(len(hull.simplices)),
            f_star=lam, dvec=[float(v) for v in dv],
            q_discrete=q_disc, q_vertex=q_vert, q_edge=q_edge,
            q_facet=(None if not np.isfinite(q_facet) else float(q_facet)),
            q_continuous=q_cont,
            discrete_minimiser_is_vertex=bool(is_vertex),
            continuous_minimiser_at=where,
            vertex_gap=float(q_vert - q_disc),
            cont_gap=float(q_cont - q_disc),
        ))
        print("%-18s d=%d |Y|=%4d |V|=%3d |E|=%4d  y*_vertex=%-5s  "
              "cont_at=%-14s  q_disc=%10.4f q_vert=%10.4f q_cont=%10.4f"
              % (inst["tag"], d, Y.shape[0], len(vset), len(edges),
                 is_vertex, where, q_disc, q_vert, q_cont))

    path = os.path.join(HERE, "results_zonotope_diag.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)

    print("\n--- summary by kind ---")
    for kind in ("T1", "T2", "T3", "T4"):
        sub = [r for r in rows if r["kind"] == kind]
        if not sub:
            continue
        print("%s: y*_is_vertex=%d/%d  cont_at_vertex=%d/%d  "
              "cont_at_edge=%d/%d  cont_at_facet=%d/%d  "
              "max_vertex_gap=%.3e  max_cont_gap=%.3e"
              % (kind,
                 sum(r["discrete_minimiser_is_vertex"] for r in sub), len(sub),
                 sum(r["continuous_minimiser_at"] == "vertex" for r in sub), len(sub),
                 sum(r["continuous_minimiser_at"] == "edge_interior" for r in sub), len(sub),
                 sum(r["continuous_minimiser_at"] == "facet_interior" for r in sub), len(sub),
                 max(r["vertex_gap"] for r in sub),
                 max(r["cont_gap"] for r in sub)))
    print("\nsaved", path)


if __name__ == "__main__":
    main()
