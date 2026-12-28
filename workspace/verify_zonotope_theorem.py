"""Verify the corrected mechanism for the failure of the naive
zonotope-vertex candidate set (and the sufficient condition that does hold).

Background.  run_lowrank_sim.py builds the candidate set
    C = {M x : x = sign(M^T c), c generic}   (= vertex set of the zonotope Z)
and asks whether C contains a minimiser of the Dinkelbach inner problem
    G_lam(x) = x^T (A - lam B) x + alpha - lam beta,   x in {-1,1}^n.

The earlier hypothesis ("G_lam is indefinite in y = M x, hence the minimum is
not at a vertex") is REFUTED by results_lowrank_diag.json: T3 is indefinite
9/9 yet succeeds 9/9, T4 is definite in 5/9 yet fails.

Correct mechanism.  A local minimiser x of G_lam over {-1,1}^n satisfies
    x_i * sum_{j != i} Q_ij x_j <= 0,   Q = A - lam B,
which is a sign condition on the OFF-DIAGONAL part of Q, not a linear
separability condition.  Vertices of Z correspond to x = sign(M^T c), i.e.
to sign patterns of a linear functional on the rows of M.  The two conditions
differ, so local (hence global) minimisers need not be vertices of Z.

Sufficient condition (Lemma S).  If D <= 0 (i.e. A - lam B is negative
semidefinite on the row space of M, so q(y) = y^T D y is concave), then
min over {-1,1}^n of G_lam is attained at a vertex of Z, because a concave
function attains its minimum over a polytope at an extreme point and the
extreme points of Z = conv{M x} lie in {M x}.

Parts:
  A. exact n=4 counterexample (rank(A)=rank(B)=1, A_ii<=0, B_ii>=0)
  B. Lemma S numerical check (D <= 0 instances)
  C. convex case D >= 0 (vertex set expected to fail)
  D. more trials for T1..T4 (statistics on "discrete minimiser is a vertex")

Outputs: workspace/results_zonotope_theorem.json
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum
from run_lowrank_sim import candidates, sign_vec, dinkelbach_cand

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------
# Part A: exact n=4 counterexample
# --------------------------------------------------------------------------
def part_a():
    n = 4
    u = [1, 1, 1, 1]
    v = [1, 2, 3, 4]
    rows = []
    for x in itertools.product([-1, 1], repeat=n):
        ux = sum(a * b for a, b in zip(u, x))
        vx = sum(a * b for a, b in zip(v, x))
        f = F(-ux * ux, vx * vx + 1)
        rows.append((x, ux, vx, f))
    f_star = min(r[3] for r in rows)
    argmins = [r[0] for r in rows if r[3] == f_star]

    # zonotope vertices
    M = np.array([u, v], dtype=float)
    X = all_vertices(n)
    Y = X @ M.T
    hull = ConvexHull(Y)
    vset = sorted(int(i) for i in hull.vertices)
    verts = [tuple(int(t) for t in Y[i]) for i in vset]
    vert_x = [tuple(int(t) for t in X[i]) for i in vset]

    # exact min of G_{f*} over vertices and over all of {-1,1}^n
    lam = f_star
    g_all = min(F(-ux * ux) - lam * F(vx * vx) for (_, ux, vx, _) in rows)
    g_vert = min(F(-ux * ux) - lam * F(vx * vx)
                 for (x, ux, vx, _) in rows if x in set(vert_x))

    # Dinkelbach with the vertex candidate set
    A = -np.outer(np.array(u, float), np.array(u, float))
    B = np.outer(np.array(v, float), np.array(v, float))
    inst = dict(n=n, A=A, B=B, alpha=0.0, beta=1.0, M=M, d=2, kind="CE")
    cands = candidates(M)
    lam_fin, hist = dinkelbach_cand(inst, cands)

    out = dict(
        n=n, u=u, v=v,
        f_star=str(f_star), f_star_float=float(f_star),
        argmin_x=[list(map(int, a)) for a in argmins],
        n_vertices=len(vset),
        vertices=verts,
        vertex_x=[list(map(int, a)) for a in vert_x],
        g_min_all=str(g_all), g_min_vertices=str(g_vert),
        vertex_gap=str(g_vert - g_all),
        dinkelbach_vertex_final=float(lam_fin),
        dinkelbach_vertex_gap=float(lam_fin - float(f_star)),
        dinkelbach_iters=len(hist),
        rank_A=int(np.linalg.matrix_rank(A)),
        rank_B=int(np.linalg.matrix_rank(B)),
        A_diag=[float(A[i, i]) for i in range(n)],
        B_diag=[float(B[i, i]) for i in range(n)],
        den_min=float(min(vx * vx + 1 for (_, _, vx, _) in rows)),
    )
    print("=== Part A: exact n=4 counterexample ===")
    print("f* = %s (%.6f), attained at %s" % (f_star, float(f_star), argmins))
    print("|vertices of Z| = %d" % len(vset))
    print("min G_{f*} over {-1,1}^4 = %s ; over vertices = %s ; gap = %s"
          % (g_all, g_vert, g_vert - g_all))
    print("Dinkelbach with vertex candidates: final f = %.6f (gap %.6f), %d iters"
          % (lam_fin, lam_fin - float(f_star), len(hist)))
    print("rank(A)=%d rank(B)=%d  A_ii=%s  B_ii=%s  den_min=%.1f"
          % (out["rank_A"], out["rank_B"], out["A_diag"], out["B_diag"],
             out["den_min"]))
    return out


# --------------------------------------------------------------------------
# helpers for Parts B, C, D
# --------------------------------------------------------------------------
def analyse(A, B, alpha, beta, M, n):
    X = all_vertices(n)
    fvals = (quad_vals(A, X) + alpha) / (quad_vals(B, X) + beta)
    i = int(np.argmin(fvals))
    f_star = float(fvals[i])
    x_star = X[i]
    lam = f_star
    Q = A - lam * B
    gvals = quad_vals(Q, X) + alpha - lam * beta
    j = int(np.argmin(gvals))
    g_exact = float(gvals[j])
    x_best = X[j]

    cands = candidates(M)
    keys = set(tuple(np.asarray(c, dtype=int).tolist()) for c in cands)
    g_cand = min(float(c @ Q @ c + alpha - lam * beta) for c in cands)
    in_cand = tuple(np.asarray(x_best, dtype=int).tolist()) in keys

    # D = diag coefficients of Q in y = M x coordinates
    d = M.shape[0]
    rng = np.random.default_rng(0)
    Xs = rng.choice([-1.0, 1.0], size=(d + 4, n))
    Amat = np.array([[float((M[k] @ x) ** 2) for k in range(d)] for x in Xs])
    bvec = np.array([float(x @ Q @ x) for x in Xs])
    dvec, *_ = np.linalg.lstsq(Amat, bvec, rcond=None)
    resid = float(np.max(np.abs(Amat @ dvec - bvec)))
    return dict(f_star=f_star, g_exact=g_exact, g_cand=g_cand,
                inner_gap=float(g_cand - g_exact), in_cand=bool(in_cand),
                dvec=[float(t) for t in dvec], fit_resid=resid,
                concave=bool(np.max(dvec) <= 1e-9),
                convex=bool(np.min(dvec) >= -1e-9))


def part_bc():
    rng = np.random.default_rng(777)
    out = {"lemma_S_concave": [], "convex_case": []}
    for n in (8, 10):
        for trial in range(6):
            u = rng.normal(size=n)
            v = rng.normal(size=n)
            # ---- concave case: A = -uu^T (NSD), alpha large so f* > 0
            A = -np.outer(u, u)
            B = np.outer(v, v)
            alpha = 10.0
            beta = 1.0
            M = np.vstack([u, v])
            r = analyse(A, B, alpha, beta, M, n)
            r.update(n=n, trial=trial, kind="concave")
            out["lemma_S_concave"].append(r)
            # ---- convex case: A = +uu^T, alpha negative so f* < 0
            A2 = np.outer(u, u)
            alpha2 = -10.0
            r2 = analyse(A2, B, alpha2, beta, M, n)
            r2.update(n=n, trial=trial, kind="convex")
            out["convex_case"].append(r2)

    for key in ("lemma_S_concave", "convex_case"):
        sub = out[key]
        print("\n=== %s (%d instances) ===" % (key, len(sub)))
        print("  concave=%d  convex=%d  in_cand=%d  max_inner_gap=%.3e"
              % (sum(r["concave"] for r in sub), sum(r["convex"] for r in sub),
                 sum(r["in_cand"] for r in sub),
                 max(r["inner_gap"] for r in sub)))
        for r in sub:
            print("   n=%2d t=%d  f*=%9.4f  in_cand=%-5s  gap=%9.3e  d=%s"
                  % (r["n"], r["trial"], r["f_star"], r["in_cand"],
                     r["inner_gap"], ["%.2f" % t for t in r["dvec"]]))
    return out


def part_d():
    rng = np.random.default_rng(4242)
    out = []
    for n in (8, 10):
        for trial in range(10):
            u = rng.normal(size=n)
            v = rng.normal(size=n)
            v2 = rng.normal(size=n)
            u2 = rng.normal(size=n)
            alpha = float(rng.normal())
            beta = float(abs(rng.normal()) + 1.0)
            fams = [
                ("T1", -np.outer(u, u), np.outer(v, v), np.vstack([u, v])),
                ("T2", -np.outer(u, u), np.outer(v, v) + np.outer(v2, v2),
                 np.vstack([u, v, v2])),
                ("T3", -np.outer(u, u) - np.outer(u2, u2), np.outer(v, v),
                 np.vstack([u, u2, v])),
                ("T4", np.outer(u, u), np.outer(v, v), np.vstack([u, v])),
            ]
            for kind, A, B, M in fams:
                r = analyse(A, B, alpha, beta, M, n)
                r.update(n=n, trial=trial, kind=kind)
                out.append(r)
    print("\n=== Part D: T1..T4, 20 instances each ===")
    for kind in ("T1", "T2", "T3", "T4"):
        sub = [r for r in out if r["kind"] == kind]
        print("%s: in_cand=%2d/%2d  concave=%2d  convex=%2d  max_gap=%.3e"
              % (kind, sum(r["in_cand"] for r in sub), len(sub),
                 sum(r["concave"] for r in sub), sum(r["convex"] for r in sub),
                 max(r["inner_gap"] for r in sub)))
    return out


def main():
    res = {}
    res["part_a"] = part_a()
    res["part_bc"] = part_bc()
    res["part_d"] = part_d()
    path = os.path.join(HERE, "results_zonotope_theorem.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print("\nsaved", path)


if __name__ == "__main__":
    main()
