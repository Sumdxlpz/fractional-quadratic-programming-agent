"""next_prompt5.md tasks 3 and 4.

Task 3  A more general criterion for exactness of zonotope vertex enumeration.

        Setting: A = M^T D_A M, B = M^T D_B M with M in R^{d x n}, D_A, D_B
        symmetric d x d, alpha, beta in R, den(x) = x^T B x + beta > 0 on
        {-1,1}^n, f* = min f, Q = D_A - f* D_B, q(y) = y^T Q y + c with
        c = alpha - f* beta, Y = {M x : x in {-1,1}^n}, Z = conv(Y).

        Lemma T (sufficient condition, proved here):
            if min_{y in Z} q(y) is attained at a vertex of Z, then
                min_{y in Y} q(y) = min_{v in V(Z)} q(v),
            i.e. vertex enumeration is exact.
            Proof: V(Z) subset Y subset Z gives
                min_Z q <= min_Y q <= min_V q <= min_Z q.

        Proposition S (i) shows the condition is NOT necessary (there
        min_Z q = -2 at an edge interior, min_V q = -1, yet min_Y q = 0).

        This script tests both directions numerically for d = 2 (where
        min_Z q can be computed exactly: vertices + edges + interior).

Task 4  p1 (basin fraction) for n = 14, 16 (exact enumeration) and n = 18
        (sampling), and comparison of the prediction 1 - (1-p1)^R with
        observed nested-restart success rates.

Outputs: workspace/results_tasks34.json
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, local_search, make_instance
from run_restarts import local_search2

HERE = os.path.dirname(os.path.abspath(__file__))


# ==========================================================================
# Task 3
# ==========================================================================
def hull_vertices_2d(pts, tol=1e-12):
    """Indices of the extreme points of conv(pts) in CCW order."""
    pts = np.asarray(pts, float)
    order = np.lexsort((pts[:, 1], pts[:, 0]))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for i in order:
        while len(lower) >= 2 and cross(pts[lower[-2]], pts[lower[-1]], pts[i]) <= tol:
            lower.pop()
        lower.append(int(i))
    upper = []
    for i in order[::-1]:
        while len(upper) >= 2 and cross(pts[upper[-2]], pts[upper[-1]], pts[i]) <= tol:
            upper.pop()
        upper.append(int(i))
    return lower[:-1] + upper[:-1]


def point_in_convex(p, poly, tol=1e-9):
    """poly: CCW list of vertices.  Returns True if p is inside or on boundary."""
    m = len(poly)
    for i in range(m):
        a = poly[i]
        b = poly[(i + 1) % m]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cr < -tol:
            return False
    return True


def min_q_over_polygon(Q, c, poly):
    """Exact min of q(y) = y^T Q y + c over the convex polygon `poly` (CCW).

    Returns (value, location) with location in {'vertex', 'edge', 'interior'}.
    """
    poly = np.asarray(poly, float)
    m = len(poly)
    best = np.inf
    where = None
    # vertices
    for v in poly:
        val = float(v @ Q @ v + c)
        if val < best:
            best, where = val, "vertex"
    # edges
    for i in range(m):
        a = poly[i]
        b = poly[(i + 1) % m]
        d = b - a
        # q(a + t d) = t^2 (d^T Q d) + t (2 a^T Q d) + a^T Q a + c
        A2 = float(d @ Q @ d)
        B1 = float(2.0 * a @ Q @ d)
        if abs(A2) > 1e-14:
            t = -B1 / (2.0 * A2)
            if 0.0 < t < 1.0:
                y = a + t * d
                val = float(y @ Q @ y + c)
                if val < best - 1e-12:
                    best, where = val, "edge"
    # interior: gradient 2 Q y = 0
    if abs(np.linalg.det(Q)) > 1e-12:
        y0 = np.zeros(2)
        if point_in_convex(y0, poly):
            val = float(c)
            if val < best - 1e-12:
                best, where = val, "interior"
    return best, where


def task3():
    print("=" * 70)
    print("TASK 3: Lemma T (argmin_Z q at a vertex => vertex enumeration exact)")
    rng = np.random.default_rng(31337)
    rows = []
    n = 4
    X = all_vertices(n)
    n_trials = 400
    for trial in range(n_trials):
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

        Y = X @ M.T                      # (2^n, 2)
        qY = np.einsum("mi,ij,mj->m", Y, Q, Y) + c
        min_Y = float(qY.min())

        vidx = hull_vertices_2d(Y)
        poly = Y[vidx]
        qV = np.einsum("mi,ij,mj->m", poly, Q, poly) + c
        min_V = float(qV.min())

        min_Z, where = min_q_over_polygon(Q, c, poly)

        exact = bool(abs(min_Y - min_V) <= 1e-9 * max(1.0, abs(min_Y)))
        at_vertex = bool(where == "vertex")
        rows.append(dict(trial=trial, f_star=fstar, min_Y=min_Y, min_V=min_V,
                         min_Z=min_Z, where=where, exact=exact,
                         at_vertex=at_vertex, n_vertices=len(vidx)))

    n_exact = sum(r["exact"] for r in rows)
    n_at_vertex = sum(r["at_vertex"] for r in rows)
    # Lemma T: at_vertex => exact
    viol_T = [r for r in rows if r["at_vertex"] and not r["exact"]]
    # necessity: exact => at_vertex ?
    not_nec = [r for r in rows if r["exact"] and not r["at_vertex"]]
    print("trials=%d  exact=%d  argmin_Z_at_vertex=%d" % (n_trials, n_exact, n_at_vertex))
    print("Lemma T violations (at_vertex but not exact): %d" % len(viol_T))
    print("exact but argmin_Z NOT at vertex (necessity fails): %d" % len(not_nec))
    if viol_T:
        for r in viol_T[:5]:
            print("   VIOLATION", r)
    if not_nec:
        for r in not_nec[:5]:
            print("   not-necessary example: min_Z=%.6f at %s, min_V=%.6f, min_Y=%.6f"
                  % (r["min_Z"], r["where"], r["min_V"], r["min_Y"]))
    return dict(n_trials=n_trials, n_exact=n_exact, n_at_vertex=n_at_vertex,
                lemma_T_violations=len(viol_T),
                exact_without_vertex_argmin=len(not_nec),
                rows=rows)


# ==========================================================================
# Task 4
# ==========================================================================
def basin_fraction(M, c, F_exact, ls, X, tol=1e-6):
    n_ok = 0
    for x0 in X:
        x = ls(x0, M)
        if float(x @ M @ x + c - F_exact) <= tol:
            n_ok += 1
    return n_ok / float(len(X))


def basin_fraction_sampled(M, c, F_exact, ls, n_samples, rng, tol=1e-6):
    n = M.shape[0]
    n_ok = 0
    for _ in range(n_samples):
        x0 = rng.choice([-1.0, 1.0], size=n)
        x = ls(x0, M)
        if float(x @ M @ x + c - F_exact) <= tol:
            n_ok += 1
    return n_ok / float(n_samples)


def nested_restart_rates(M, c, F_exact, ls, x_spec, Rs, n_trials, rng, tol=1e-6):
    """Nested restarts: draw 40 starts once per trial, take prefixes."""
    Rmax = max(Rs)
    n = M.shape[0]
    succ = {R: 0 for R in Rs}
    for _ in range(n_trials):
        starts = rng.choice([-1.0, 1.0], size=(Rmax, n))
        vals = []
        for k in range(Rmax):
            x = ls(starts[k], M)
            vals.append(float(x @ M @ x + c - F_exact))
        base = float(ls(x_spec, M) @ M @ ls(x_spec, M) + c - F_exact)
        for R in Rs:
            if R == 0:
                ok = base <= tol
            else:
                ok = base <= tol or min(vals[:R]) <= tol
            succ[R] += int(ok)
    return {R: succ[R] / float(n_trials) for R in Rs}


def task4():
    print("=" * 70)
    print("TASK 4: p1 for n = 14, 16 (exact) and n = 18 (sampled)")
    Rs = (1, 5, 10, 20, 40)
    out = []
    for n, mode in ((14, "exact"), (16, "exact"), (18, "sampled")):
        inst = make_instance(n, 4242, "random")
        A, B = inst["A"], inst["B"]
        alpha, beta = inst["alpha"], inst["beta"]
        X = all_vertices(n)
        f_star, _, _ = exact_optimum(inst)
        M = A - f_star * B
        c = alpha - f_star * beta
        F_exact = float(np.min(quad_vals(M, X) + c))
        w, V = np.linalg.eigh(M)
        x_spec = np.where(V[:, 0] >= 0.0, 1.0, -1.0)
        print("\n=== n=%d  f*=%.6f  F(f*)=%.3e  mode=%s ===" % (n, f_star, F_exact, mode))

        for variant, ls in (("ls1", local_search), ("ls2", local_search2)):
            t0 = time.perf_counter()
            if mode == "exact":
                p1 = basin_fraction(M, c, F_exact, ls, X)
            else:
                rng = np.random.default_rng(999)
                p1 = basin_fraction_sampled(M, c, F_exact, ls, 30000, rng)
            t_p1 = time.perf_counter() - t0
            spec_gap = float(ls(x_spec, M) @ M @ ls(x_spec, M) + c - F_exact)
            spec_ok = bool(spec_gap <= 1e-6)

            rng = np.random.default_rng(20240 + n)
            obs = nested_restart_rates(M, c, F_exact, ls, x_spec, Rs, 40, rng)
            pred = {R: (1.0 if spec_ok else 1.0 - (1.0 - p1) ** R) for R in Rs}
            diffs = [abs(pred[R] - obs[R]) for R in Rs]
            print("  %s: p1=%.6f (%.2fs)  spectral_ok=%s" % (variant, p1, t_p1, spec_ok))
            for R in Rs:
                print("     R=%2d  pred=%.4f  obs=%.4f  diff=%.4f"
                      % (R, pred[R], obs[R], abs(pred[R] - obs[R])))
            out.append(dict(n=n, mode=mode, variant=variant, p1=p1,
                            t_p1=t_p1, spectral_ok=spec_ok,
                            predicted=pred, observed=obs,
                            max_diff=float(max(diffs)),
                            mean_diff=float(np.mean(diffs))))
    diffs = [r["max_diff"] for r in out]
    print("\n--- summary ---")
    print("max |pred-obs| over all rows = %.4f" % max(diffs))
    return out


def main():
    res = dict(task3=task3(), task4=task4())
    path = os.path.join(HERE, "results_tasks34.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
