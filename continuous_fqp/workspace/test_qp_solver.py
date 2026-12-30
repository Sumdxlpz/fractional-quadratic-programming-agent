"""Numerical verification of the Dinkelbach linear-rate theorem.

Convex-concave quadratic regime:
    A >= 0, B = -I, N >= 0, D = beta - ||x||^2 >= delta > 0.

Independent continuous reference for lambda* = min N/D:
    scipy.optimize.minimize (SLSQP) applied to the ratio N/D, multi-start.
In this regime the ratio N/D is quasi-convex (its sublevel sets
{x : N(x) - t D(x) <= 0} are convex), so a local minimizer is global;
multi-start only guards against solver non-convergence.

Checks:
  (i)   Dinkelbach iterates are nonincreasing;
  (ii)  e_{k+1} <= (1 - delta/M) e_k  (exact case eps = 0);
  (iii) final Dinkelbach lambda agrees with the continuous reference
        within the reference oracle's accuracy (REF_TOL).
"""

import numpy as np
from scipy.optimize import minimize

from qp_solver import dinkelbach_box, dinkelbach_simplex, frac_obj

# Final-agreement tolerance. scipy SLSQP with ftol=1e-12 resolves the
# smooth 2-D/3-D ratio minimizers to roughly 1e-8, so 1e-7 is a safe margin.
REF_TOL = 1e-7


def _make_instance(n, seed):
    """Return (A, a, alpha, B, b, beta) with A >= 0, B = -I, D > 0."""
    rng = np.random.default_rng(seed)
    B = -np.eye(n)
    b = np.zeros(n)
    beta = float(n + 2)                       # D = beta - ||x||^2 > 0
    V = rng.normal(size=(n, n))
    A = V @ V.T + 0.25 * np.eye(n)            # A >= 0
    a = np.zeros(n)
    alpha = 1.5
    return A, a, alpha, B, b, beta


def _denom_bounds_box(n, beta):
    # D = beta - ||x||^2 on [0,1]^n: min at the all-ones corner, max at origin.
    return beta - float(n), beta


def _denom_bounds_simplex(n, beta):
    # D = beta - ||x||^2 on the simplex: ||x||^2 in [1/n, 1].
    return beta - 1.0, beta - 1.0 / n


def _minimize_ratio(A, a, alpha, B, b, beta, bounds, simplex, n_starts=80, seed=7):
    """Continuous reference for min N/D via scipy SLSQP, multi-start."""
    def f(x):
        return float(frac_obj(x, A, a, alpha, B, b, beta))

    cons = ()
    if simplex:
        cons = ({'type': 'eq', 'fun': lambda x: float(np.sum(x) - 1.0)},)

    n = len(a)
    rng = np.random.default_rng(seed)
    starts = []
    if simplex:
        # vertices
        for i in range(n):
            s = np.zeros(n)
            s[i] = 1.0
            starts.append(s)
        # barycenter
        starts.append(np.full(n, 1.0 / n))
        # edge midpoints
        for i in range(n):
            for j in range(i + 1, n):
                s = np.zeros(n)
                s[i] = s[j] = 0.5
                starts.append(s)
        # random Dirichlet interior points
        for _ in range(n_starts):
            starts.append(rng.dirichlet(np.ones(n)))
    else:
        lo = np.array([bnd[0] for bnd in bounds])
        hi = np.array([bnd[1] for bnd in bounds])
        starts.append((lo + hi) / 2.0)
        starts.append(lo)
        starts.append(hi)
        for _ in range(n_starts):
            starts.append(rng.uniform(lo, hi))

    best = None
    for s0 in starts:
        res = minimize(f, s0, method='SLSQP', bounds=bounds, constraints=cons,
                       options={'ftol': 1e-12, 'maxiter': 5000, 'disp': False})
        if best is None or res.fun < best.fun:
            best = res
    return float(best.fun), np.asarray(best.x), bool(best.success), int(best.status)


def run_box_test(seed=0, n=2, verbose=True):
    A, a, alpha, B, b, beta = _make_instance(n, seed)
    bounds = [(0.0, 1.0)] * n
    lower = np.zeros(n)
    upper = np.ones(n)
    delta, M = _denom_bounds_box(n, beta)

    lam_ref, x_ref, ok, status = _minimize_ratio(
        A, a, alpha, B, b, beta, bounds, simplex=False)

    lam, x, hist = dinkelbach_box(A, B, a, b, alpha, beta, lower, upper)
    lam0 = hist[0][1]

    errors = []
    for (k, lam_k, lam_next, gap, _) in hist:
        e_k = lam_k - lam_ref
        e_next = lam_next - lam_ref
        errors.append((e_k, e_next))
        assert lam_next <= lam_k + 1e-12, "iterates not nonincreasing"

    rho = 1.0 - delta / M
    rate_ok = all(
        e_next <= rho * e_k + 1e-9
        for e_k, e_next in errors if e_k > 1e-10
    )

    agree = abs(lam - lam_ref)
    if verbose:
        print("BOX TEST")
        print(f"  n={n}, delta={delta:.9f}, M={M:.9f}, rho=1-delta/M={rho:.9f}")
        print(f"  lambda_ref={lam_ref:.12f} (SLSQP ok={ok}, status={status})")
        print(f"  dinkelbach={lam:.12f}")
        print(f"  lambda0={lam0:.12f}, iterations={len(hist)}")
        print(f"  |lam - lam_ref|={agree:.3e}")
        print(f"  first errors: {[f'{e:.2e}' for e, _ in errors[:6]]}")
        print(f"  rate bound satisfied: {rate_ok}")

    return {
        "lam_ref": lam_ref, "lam": lam, "delta": delta, "M": M,
        "rho": rho, "errors": errors, "rate_ok": rate_ok,
        "iterations": len(hist), "agree": agree,
    }


def run_simplex_test(seed=1, n=3, verbose=True):
    A, a, alpha, B, b, beta = _make_instance(n, seed)
    bounds = [(0.0, 1.0)] * n
    delta, M = _denom_bounds_simplex(n, beta)

    lam_ref, x_ref, ok, status = _minimize_ratio(
        A, a, alpha, B, b, beta, bounds, simplex=True)

    lam, x, hist = dinkelbach_simplex(A, B, a, b, alpha, beta)
    lam0 = hist[0][1]

    errors = []
    for (k, lam_k, lam_next, gap, _) in hist:
        errors.append((lam_k - lam_ref, lam_next - lam_ref))

    rho = 1.0 - delta / M
    rate_ok = all(
        e_next <= rho * e_k + 1e-8
        for e_k, e_next in errors if e_k > 1e-10
    )

    agree = abs(lam - lam_ref)
    if verbose:
        print("SIMPLEX TEST")
        print(f"  n={n}, delta={delta:.9f}, M={M:.9f}, rho={rho:.9f}")
        print(f"  lambda_ref={lam_ref:.12f} (SLSQP ok={ok}, status={status})")
        print(f"  dinkelbach={lam:.12f}")
        print(f"  lambda0={lam0:.12f}, iterations={len(hist)}")
        print(f"  |lam - lam_ref|={agree:.3e}")
        print(f"  rate bound satisfied: {rate_ok}")

    return {
        "lam_ref": lam_ref, "lam": lam, "delta": delta, "M": M,
        "rho": rho, "errors": errors, "rate_ok": rate_ok,
        "iterations": len(hist), "agree": agree,
    }



# ---------------------------------------------------------------------------
# Floor-sharpness tests for the inexact (eps-oracle) Dinkelbach iteration.
#
# Verified intermediate result (star-star): with an eps-oracle,
#     G_{lam_k}(x_k) <= F(lam_k) + eps,
# the error e_k = lam_k - lam* satisfies
#     e_{k+1} - eps/D_hat <= (e_k - eps/D_hat) * (1 - D_hat/d_k),
# where D_hat = max{D(x) : x in X*}.  Hence the floor is eps/D_hat, which can
# be strictly smaller than the coarse floor eps/delta.
#
# Case A: N(x) = x,     D(x) = 1 + x on [0,1].  lam* = 0,   delta = 1, D_hat = 1.
#         floor = eps/D_hat = eps = eps/delta  (the two floors coincide).
# Case B: N(x) = 2 - x, D(x) = 1 + x on [0,1].  lam* = 1/2, delta = 1, D_hat = 2.
#         floor = eps/D_hat = eps/2 < eps = eps/delta  (strict sharpness).
# ---------------------------------------------------------------------------


def _eps_oracle_1d(a, b, lam, eps):
    """1-D eps-oracle for an affine G_lam (A = B = 0).

    G_lam(x) = 2(a - lam b) x + (alpha - lam beta) is affine on [0,1] with
    slope s = 2(a - lam b).  The exact minimizer is x* = 0 if s > 0 else 1;
    returning x = x* + eps/s gives G_lam(x) = F(lam) + eps exactly.
    """
    s = 2.0 * (a - lam * b)
    x_star = 0.0 if s > 0.0 else 1.0
    return x_star + eps / s


def run_floor_sharpness_test(kind, eps=1e-6, n_iter=400, verbose=True):
    """Check that the eps-oracle floor is eps/D_hat and that (star-star) holds."""
    if kind == "A":
        A = np.zeros((1, 1)); a = np.array([0.5]); alpha = 0.0
        B = np.zeros((1, 1)); b = np.array([0.5]); beta = 1.0
        lam_star, D_hat = 0.0, 1.0
    elif kind == "B":
        A = np.zeros((1, 1)); a = np.array([-0.5]); alpha = 2.0
        B = np.zeros((1, 1)); b = np.array([0.5]); beta = 1.0
        lam_star, D_hat = 0.5, 2.0
    else:
        raise ValueError(kind)

    lower = np.zeros(1)
    upper = np.ones(1)
    delta, M = 1.0, 2.0

    # independent check of lambda* via the exact Dinkelbach solver
    lam_exact, x_exact, _ = dinkelbach_box(A, B, a, b, alpha, beta, lower, upper)
    assert abs(lam_exact - lam_star) < 1e-9, (
        f"case {kind}: exact Dinkelbach gave {lam_exact:.12f}, expected {lam_star}")

    # eps-oracle iteration
    lam = float(frac_obj(np.array([0.5]), A, a, alpha, B, b, beta))
    errs, dks = [], []
    for _ in range(n_iter):
        x = _eps_oracle_1d(a[0], b[0], lam, eps)
        x = min(max(x, 0.0), 1.0)
        xv = np.array([x])
        d = float(xv @ B @ xv + 2.0 * b @ xv + beta)
        lam_next = float(frac_obj(np.array([x]), A, a, alpha, B, b, beta))
        errs.append(lam - lam_star)
        dks.append(d)
        lam = lam_next
    errs.append(lam - lam_star)

    floor_dhat = eps / D_hat
    floor_delta = eps / delta
    e_inf = errs[-1]

    # (star-star): e_{k+1} - eps/D_hat <= (e_k - eps/D_hat)(1 - D_hat/d_k)
    bound_ok = all(
        errs[k + 1] - floor_dhat
        <= (errs[k] - floor_dhat) * (1.0 - D_hat / dks[k]) + 1e-14 + 1e-9 * abs(errs[k] - floor_dhat)
        for k in range(len(dks))
    )

    if verbose:
        print(f"FLOOR-SHARPNESS TEST {kind}")
        print(f"  eps={eps:.1e}, delta={delta}, M={M}, D_hat={D_hat}")
        print(f"  lambda*={lam_star} (exact Dinkelbach: {lam_exact:.12f})")
        print(f"  floor eps/D_hat={floor_dhat:.6e}, coarse eps/delta={floor_delta:.6e}")
        print(f"  e_inf={e_inf:.6e}, e_inf/(eps/D_hat)={e_inf / floor_dhat:.6f}")
        print(f"  (star-star) bound satisfied: {bound_ok}")

    return {
        "kind": kind, "eps": eps, "lam_star": lam_star, "D_hat": D_hat,
        "delta": delta, "floor_dhat": floor_dhat, "floor_delta": floor_delta,
        "e_inf": e_inf, "ratio": e_inf / floor_dhat, "bound_ok": bound_ok,
    }


if __name__ == "__main__":
    box = run_box_test(verbose=True)
    simplex = run_simplex_test(verbose=True)

    assert box["rate_ok"], "box rate bound violated"
    assert simplex["rate_ok"], "simplex rate bound violated"
    assert box["agree"] < REF_TOL, f"box final agreement {box['agree']:.3e} >= {REF_TOL}"
    assert simplex["agree"] < REF_TOL, f"simplex final agreement {simplex['agree']:.3e} >= {REF_TOL}"

    fa = run_floor_sharpness_test("A", eps=1e-6, verbose=True)
    fb = run_floor_sharpness_test("B", eps=1e-6, verbose=True)

    # both floors are attained: e_inf -> eps/D_hat
    assert abs(fa["ratio"] - 1.0) < 1e-3, f"case A floor not attained: ratio={fa['ratio']:.6f}"
    assert abs(fb["ratio"] - 1.0) < 1e-3, f"case B floor not attained: ratio={fb['ratio']:.6f}"
    # case B: the D_hat-floor is strictly sharper than the coarse delta-floor
    assert fb["e_inf"] < 0.75 * fb["floor_delta"], (
        f"case B: e_inf={fb['e_inf']:.3e} not below 0.75*eps/delta="
        f"{0.75 * fb['floor_delta']:.3e}")
    # (star-star) holds along both trajectories
    assert fa["bound_ok"], "case A: (star-star) bound violated"
    assert fb["bound_ok"], "case B: (star-star) bound violated"

    print("ALL NUMERICAL CHECKS PASSED")
