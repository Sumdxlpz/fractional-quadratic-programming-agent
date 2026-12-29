"""Check that Lemma T strictly generalizes Proposition R Part I (concavity).

Re-runs the same 400 random d=2 trials as run_tasks34.task3 and records, for
the trials where argmin_Z q is attained at a vertex of Z, whether Q is NSD
(i.e. whether the concavity hypothesis of Proposition R Part I holds).

If some at_vertex trials have Q NOT negative semidefinite, then Lemma T is
strictly more general than the concavity condition.

Outputs: workspace/results_lemmaT_general.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals
from run_tasks34 import hull_vertices_2d, min_q_over_polygon

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rng = np.random.default_rng(31337)
    n = 4
    X = all_vertices(n)
    rows = []
    for trial in range(400):
        d = 2
        M = rng.normal(size=(d, n))
        dA = rng.uniform(-3.0, 3.0, size=d)
        dB = rng.uniform(0.0, 3.0, size=d)
        D_A = np.diag(dA)
        D_B = np.diag(dB)
        A = M.T @ D_A @ M
        B = M.T @ D_B @ M
        alpha = float(rng.uniform(-2.0, 2.0))
        bv = quad_vals(B, X)
        beta = float(max(1.0, -bv.min() + 1.0))
        den = bv + beta
        num = quad_vals(A, X) + alpha
        fstar = float((num / den).min())
        Q = D_A - fstar * D_B
        c = alpha - fstar * beta

        Y = X @ M.T
        qY = np.einsum("mi,ij,mj->m", Y, Q, Y) + c
        min_Y = float(qY.min())
        vidx = hull_vertices_2d(Y)
        poly = Y[vidx]
        qV = np.einsum("mi,ij,mj->m", poly, Q, poly) + c
        min_V = float(qV.min())
        min_Z, where = min_q_over_polygon(Q, c, poly)
        ev = np.linalg.eigvalsh(Q)
        nsd = bool(ev.max() <= 1e-12)
        exact = bool(abs(min_Y - min_V) <= 1e-9 * max(1.0, abs(min_Y)))
        rows.append(dict(trial=trial, where=where, nsd=nsd, exact=exact,
                         eig_max=float(ev.max()), eig_min=float(ev.min()),
                         min_Z=min_Z, min_V=min_V, min_Y=min_Y))

    at_vertex = [r for r in rows if r["where"] == "vertex"]
    at_vertex_nsd = [r for r in at_vertex if r["nsd"]]
    at_vertex_not_nsd = [r for r in at_vertex if not r["nsd"]]
    nsd_all = [r for r in rows if r["nsd"]]
    nsd_exact = [r for r in nsd_all if r["exact"]]

    print("trials=%d" % len(rows))
    print("argmin_Z at vertex: %d   of which NSD: %d   NOT NSD: %d"
          % (len(at_vertex), len(at_vertex_nsd), len(at_vertex_not_nsd)))
    print("NSD trials: %d   of which exact: %d" % (len(nsd_all), len(nsd_exact)))
    print("Lemma T violations: %d"
          % sum(1 for r in at_vertex if not r["exact"]))
    if at_vertex_not_nsd:
        r = at_vertex_not_nsd[0]
        print("example at_vertex with Q NOT NSD: trial=%d eig=(%.4f, %.4f) "
              "min_Z=%.6f min_V=%.6f min_Y=%.6f"
              % (r["trial"], r["eig_min"], r["eig_max"], r["min_Z"],
                 r["min_V"], r["min_Y"]))

    out = dict(n_trials=len(rows), n_at_vertex=len(at_vertex),
               n_at_vertex_nsd=len(at_vertex_nsd),
               n_at_vertex_not_nsd=len(at_vertex_not_nsd),
               n_nsd=len(nsd_all), n_nsd_exact=len(nsd_exact),
               lemma_T_violations=sum(1 for r in at_vertex if not r["exact"]),
               strictly_more_general=bool(len(at_vertex_not_nsd) > 0),
               rows=rows)
    path = os.path.join(HERE, "results_lemmaT_general.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
