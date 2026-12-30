"""Fractional quadratic programming via inexact Dinkelbach iteration.

Regime (convex-concave):
    N(x) = x^T A x + 2 a^T x + alpha   with A >= 0,
    D(x) = x^T B x + 2 b^T x + beta    with B <= 0 and D(x) >= delta > 0,
    N(x) >= 0 on the feasible set.

Then every parametric subproblem
    min  N(x) - lambda D(x)  over  x in S
is a convex QP for lambda >= 0, so the Dinkelbach iteration can be implemented
with cvxpy as the subproblem oracle.
"""

import numpy as np
import cvxpy as cp


def frac_obj(x, A, a, alpha, B, b, beta):
    x = np.asarray(x, dtype=float)
    num = x @ A @ x + 2.0 * a @ x + alpha
    den = x @ B @ x + 2.0 * b @ x + beta
    return num / den


def _solve_subproblem_box(A, B, a, b, alpha, beta, lam, lower, upper):
    n = len(lower)
    Q = A - lam * B            # PSD for lam >= 0 under A >= 0, B <= 0
    q = 2.0 * (a - lam * b)
    x = cp.Variable(n)
    objective = cp.quad_form(x, Q, assume_PSD=True) + q @ x
    constraints = [x >= lower, x <= upper]
    prob = cp.Problem(cp.Minimize(objective), constraints)
    prob.solve()
    if prob.status not in ("optimal", "optimal_inaccurate"):
        raise RuntimeError(f"subproblem status: {prob.status}")
    return np.asarray(x.value, dtype=float)


def _solve_subproblem_simplex(A, B, a, b, alpha, beta, lam):
    n = len(a)
    Q = A - lam * B
    q = 2.0 * (a - lam * b)
    x = cp.Variable(n)
    objective = cp.quad_form(x, Q, assume_PSD=True) + q @ x
    constraints = [x >= 0, cp.sum(x) == 1]
    prob = cp.Problem(cp.Minimize(objective), constraints)
    prob.solve()
    if prob.status not in ("optimal", "optimal_inaccurate"):
        raise RuntimeError(f"subproblem status: {prob.status}")
    return np.asarray(x.value, dtype=float)


def dinkelbach_box(A, B, a, b, alpha, beta, lower, upper,
                   lam0=None, tol=1e-10, max_iter=2000):
    """Exact Dinkelbach iteration over a box. Returns (lam_star, x_star, hist)."""
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)
    n = len(a)

    if lam0 is None:
        x0 = (lower + upper) / 2.0
        lam0 = frac_obj(x0, A, a, alpha, B, b, beta)

    lam = float(lam0)
    x = None
    hist = []
    for k in range(max_iter):
        x = _solve_subproblem_box(A, B, a, b, alpha, beta, lam, lower, upper)
        lam_next = frac_obj(x, A, a, alpha, B, b, beta)
        gap = lam - lam_next  # = -F(lam)/D(x) >= 0 in exact arithmetic
        hist.append((k, lam, lam_next, float(gap), np.array(x)))
        if abs(gap) <= tol * max(1.0, abs(lam)):
            lam = lam_next
            break
        lam = lam_next
    return lam, x, hist


def dinkelbach_simplex(A, B, a, b, alpha, beta, lam0=None, tol=1e-10, max_iter=2000):
    """Exact Dinkelbach iteration over the standard simplex."""
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    n = len(a)

    if lam0 is None:
        x0 = np.full(n, 1.0 / n)
        lam0 = frac_obj(x0, A, a, alpha, B, b, beta)

    lam = float(lam0)
    x = None
    hist = []
    for k in range(max_iter):
        x = _solve_subproblem_simplex(A, B, a, b, alpha, beta, lam)
        lam_next = frac_obj(x, A, a, alpha, B, b, beta)
        gap = lam - lam_next
        hist.append((k, lam, lam_next, float(gap), np.array(x)))
        if abs(gap) <= tol * max(1.0, abs(lam)):
            lam = lam_next
            break
        lam = lam_next
    return lam, x, hist
