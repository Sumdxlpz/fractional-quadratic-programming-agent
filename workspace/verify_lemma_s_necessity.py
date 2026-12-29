"""Task 3 of next_prompt4.md: is the concavity hypothesis Q <= 0 (Lemma S)
NECESSARY for zonotope vertex enumeration to be exact?

Part A: exact rational counterexample (n=3, d=2, rank(A)=2, rank(B)=1,
        A_ii <= 0, B_ii >= 0, den > 0) where Q = D_A - f* D_B is INDEFINITE
        yet min_{x} G_{f*}(x) = min_{v in V(Z)} G_{f*}(v).
Part B: random scan of the same family: how often is Q indefinite yet the
        enumeration exact?

Outputs: workspace/results_lemma_s_necessity.json
"""
import json
import os
import sys
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def matmul(X, Y):
    m, k = len(X), len(X[0])
    k2, n = len(Y), len(Y[0])
    assert k == k2
    return [[sum(X[i][t] * Y[t][j] for t in range(k)) for j in range(n)]
            for i in range(m)]


def transpose(X):
    return [list(r) for r in zip(*X)]


def quad(M, x):
    n = len(x)
    return sum(M[i][j] * x[i] * x[j] for i in range(n) for j in range(n))


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull2d(pts):
    """Exact 2D convex hull (Andrew monotone chain, CCW), collinear dropped."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def inside_convex_ccw(V, y):
    """Exact test: y in conv(V) for V given in CCW order."""
    m = len(V)
    if m == 1:
        return y == V[0]
    if m == 2:
        a, b = V
        if cross(a, b, y) != 0:
            return False
        return (min(a[0], b[0]) <= y[0] <= max(a[0], b[0]) and
                min(a[1], b[1]) <= y[1] <= max(a[1], b[1]))
    for i in range(m):
        a, b = V[i], V[(i + 1) % m]
        if cross(a, b, y) < 0:
            return False
    return True


def part_a():
    n = 3
    M = [[Fr(1), Fr(1), Fr(0)], [Fr(1), Fr(1), Fr(1)]]
    DA = [[Fr(1), Fr(0)], [Fr(0), Fr(-1)]]
    DB = [[Fr(1), Fr(0)], [Fr(0), Fr(0)]]
    alpha, beta = Fr(0), Fr(1)

    A = matmul(transpose(M), matmul(DA, M))
    B = matmul(transpose(M), matmul(DB, M))

    diagA = [A[i][i] for i in range(n)]
    diagB = [B[i][i] for i in range(n)]
    rankA = int(np.linalg.matrix_rank(np.array(A, dtype=float)))
    rankB = int(np.linalg.matrix_rank(np.array(B, dtype=float)))

    xs = []
    for mask in range(1 << n):
        x = [Fr(1) if (mask >> i) & 1 else Fr(-1) for i in range(n)]
        xs.append(x)

    fvals = []
    for x in xs:
        fvals.append((quad(A, x) + alpha) / (quad(B, x) + beta))
    f_star = min(fvals)
    minimisers = [xs[i] for i in range(len(xs)) if fvals[i] == f_star]

    Q = [[DA[i][j] - f_star * DB[i][j] for j in range(2)] for i in range(2)]
    q11, q22 = Q[0][0], Q[1][1]
    indefinite = bool(q11 > 0 and q22 < 0) or bool(q11 < 0 and q22 > 0)

    Y = []
    for x in xs:
        Y.append((sum(M[0][i] * x[i] for i in range(n)),
                  sum(M[1][i] * x[i] for i in range(n))))
    Yset = sorted(set(Y))
    V = hull2d(Yset)

    G = {}
    for i, x in enumerate(xs):
        G[Y[i]] = quad(A, x) + alpha - f_star * (quad(B, x) + beta)
    g_exact = min(G.values())
    g_vertex = min(G[v] for v in V)

    def q(y):
        return Q[0][0] * y[0] * y[0] + 2 * Q[0][1] * y[0] * y[1] + Q[1][1] * y[1] * y[1]

    # exact min of q over Z: q is a quadratic, so on each edge it is a 1-D
    # quadratic; the minimum over the polygon is attained on the boundary
    # (or at a vertex).  Enumerate edges and solve exactly.
    best_q, best_y, best_where = None, None, None
    m = len(V)
    for i in range(m):
        a, b = V[i], V[(i + 1) % m]
        # y(t) = a + t (b - a), t in [0,1]
        d = (b[0] - a[0], b[1] - a[1])
        # q(a + t d) = c0 + c1 t + c2 t^2
        c0 = q(a)
        c1 = (2 * Q[0][0] * a[0] * d[0] + 2 * Q[0][1] * (a[0] * d[1] + a[1] * d[0])
              + 2 * Q[1][1] * a[1] * d[1])
        c2 = q(d)
        cands = [(Fr(0), a), (Fr(1), b)]
        if c2 != 0:
            t = -c1 / (2 * c2)
            if 0 < t < 1:
                cands.append((t, (a[0] + t * d[0], a[1] + t * d[1])))
        for t, y in cands:
            val = q(y)
            if best_q is None or val < best_q:
                best_q, best_y = val, y
                best_where = "vertex" if y in V else "edge-interior"
    # also check the interior critical point (0,0) if it lies in Z
    if inside_convex_ccw(V, (Fr(0), Fr(0))):
        if q((Fr(0), Fr(0))) < best_q:
            best_q, best_y, best_where = q((Fr(0), Fr(0))), (Fr(0), Fr(0)), "interior"

    out = dict(
        n=n,
        M=[[str(v) for v in row] for row in M],
        A=[[str(v) for v in row] for row in A],
        B=[[str(v) for v in row] for row in B],
        alpha=str(alpha), beta=str(beta),
        diagA=[str(v) for v in diagA],
        diagB=[str(v) for v in diagB],
        rankA=rankA, rankB=rankB,
        A_diag_nonpos=bool(all(v <= 0 for v in diagA)),
        B_diag_nonneg=bool(all(v >= 0 for v in diagB)),
        den_positive=bool(all(quad(B, x) + beta > 0 for x in xs)),
        f_star=str(f_star),
        minimisers=[[str(v) for v in x] for x in minimisers],
        Q=[[str(v) for v in row] for row in Q],
        Q_indefinite=indefinite,
        Y=[[str(v) for v in y] for y in Yset],
        V_Z=[[str(v) for v in y] for y in V],
        n_Y=len(Yset), n_V=len(V),
        g_exact=str(g_exact), g_vertex=str(g_vertex),
        enumeration_exact=bool(g_exact == g_vertex),
        min_Z_q=str(best_q), min_Z_q_at=[str(best_y[0]), str(best_y[1])],
        min_Z_q_where=best_where,
        min_Z_q_at_vertex=bool(best_where == "vertex"),
    )
    print("=== Part A: exact counterexample to necessity ===")
    for k in ("rankA", "rankB", "A_diag_nonpos", "B_diag_nonneg", "den_positive",
              "f_star", "Q", "Q_indefinite", "n_Y", "n_V", "g_exact", "g_vertex",
              "enumeration_exact", "min_Z_q", "min_Z_q_at", "min_Z_q_where",
              "min_Z_q_at_vertex"):
        print("  %-22s %s" % (k, out[k]))
    print("  V(Z) =", out["V_Z"])
    print("  minimisers =", out["minimisers"])
    return out


def part_b():
    """Random scan: how often is Q indefinite yet the enumeration exact?"""
    rng = np.random.default_rng(2024)
    rows = []
    for trial in range(400):
        n = 4
        m1 = rng.integers(-2, 3, size=n).astype(float)
        m2 = rng.integers(1, 4, size=n).astype(float) * rng.choice([-1.0, 1.0], size=n)
        M = np.vstack([m1, m2])
        if abs(np.linalg.det(M[:, :2])) < 1e-9:
            continue
        DA = np.diag([1.0, -1.0])
        DB = np.diag([1.0, 0.0])
        A = M.T @ DA @ M
        B = M.T @ DB @ M
        alpha = float(rng.integers(-2, 3))
        beta = 1.0
        X = np.array([[1.0 if (mask >> i) & 1 else -1.0 for i in range(n)]
                      for mask in range(1 << n)])
        num = np.einsum("ij,jk,ik->i", X, A, X) + alpha
        den = np.einsum("ij,jk,ik->i", X, B, X) + beta
        if den.min() <= 0:
            continue
        f = num / den
        f_star = float(f.min())
        Q = DA - f_star * DB
        ev = np.linalg.eigvalsh(Q)
        indefinite = bool(ev.min() < -1e-9 and ev.max() > 1e-9)
        Y = X @ M.T
        Yint = [tuple(int(round(v)) for v in y) for y in Y]
        V = hull2d(Yint)
        G = np.einsum("ij,jk,ik->i", X, A - f_star * B, X) + alpha - f_star * beta
        g_exact = float(G.min())
        gmap = {}
        for i, y in enumerate(Yint):
            gmap[y] = min(gmap.get(y, np.inf), float(G[i]))
        g_vertex = min(gmap[v] for v in V)
        rows.append(dict(trial=trial, n=n, f_star=f_star,
                         Q_eigs=[float(ev[0]), float(ev[1])],
                         indefinite=indefinite,
                         n_Y=len(set(Yint)), n_V=len(V),
                         g_exact=g_exact, g_vertex=g_vertex,
                         exact=bool(abs(g_exact - g_vertex) <= 1e-9)))
    n_ind = sum(r["indefinite"] for r in rows)
    n_ind_exact = sum(1 for r in rows if r["indefinite"] and r["exact"])
    n_def = sum(1 for r in rows if not r["indefinite"])
    n_def_exact = sum(1 for r in rows if (not r["indefinite"]) and r["exact"])
    print("\n=== Part B: random scan (n=4, d=2, A_ii<=0, B_ii>=0) ===")
    print("  instances            : %d" % len(rows))
    print("  Q indefinite         : %d   (of which exact: %d)" % (n_ind, n_ind_exact))
    print("  Q negative semidef   : %d   (of which exact: %d)" % (n_def, n_def_exact))
    return dict(rows=rows, n_instances=len(rows), n_indefinite=n_ind,
                n_indefinite_exact=n_ind_exact, n_nsd=n_def, n_nsd_exact=n_def_exact)


def main():
    a = part_a()
    b = part_b()
    out = dict(part_a=a, part_b=b)
    path = os.path.join(HERE, "results_lemma_s_necessity.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nsaved", path)


if __name__ == "__main__":
    main()
