"""Core utilities for the binary fractional quadratic programming pilot.

Problem:
    f(x) = (x^T A x + alpha) / (x^T B x + beta),  x in {-1, 1}^n,
    A, B symmetric, denominator > 0 on all feasible points.

Dinkelbach inner problem at parameter lam:
    G_lam(x) = x^T A x + alpha - lam (x^T B x + beta)
             = x^T (A - lam B) x + (alpha - lam beta).
"""
import time
import numpy as np


def all_vertices(n):
    """Return the (2^n, n) matrix whose rows are all vectors in {-1, 1}^n."""
    idx = np.arange(2 ** n)
    bits = ((idx[:, None] >> np.arange(n)) & 1).astype(np.float64)
    return 2.0 * bits - 1.0


def quad_vals(M, X):
    """Return x^T M x for every row x of X."""
    return np.einsum("mi,ij,mj->m", X, M, X)


def make_instance(n, seed, kind="random"):
    """Generate a random symmetric instance with strictly positive denominator."""
    rng = np.random.default_rng(seed)
    if kind == "random":
        A = rng.normal(size=(n, n))
        A = (A + A.T) / 2.0
        B = rng.normal(size=(n, n)) / np.sqrt(n)
        B = (B + B.T) / 2.0
        alpha = float(rng.uniform(-2.0, 2.0))
    elif kind == "maxcut":
        W = rng.uniform(0.0, 1.0, size=(n, n))
        W = (W + W.T) / 2.0
        np.fill_diagonal(W, 0.0)
        A = -W
        S = rng.normal(size=(n, n))
        S = (S + S.T) / 2.0
        B = np.eye(n) + 0.1 * S
        alpha = float(rng.uniform(-1.0, 1.0))
    else:
        raise ValueError(kind)
    X = all_vertices(n)
    bvals = quad_vals(B, X)
    beta = float(max(1.0, -bvals.min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind=kind, seed=seed)


def f_value(inst, x):
    A = np.asarray(inst["A"], dtype=float)
    B = np.asarray(inst["B"], dtype=float)
    return float((x @ A @ x + inst["alpha"]) / (x @ B @ x + inst["beta"]))


def exact_optimum(inst):
    """Enumerate all 2^n points; return (best_f, best_x, all_f)."""
    n = inst["n"]
    A = np.asarray(inst["A"], dtype=float)
    B = np.asarray(inst["B"], dtype=float)
    X = all_vertices(n)
    fvals = (quad_vals(A, X) + inst["alpha"]) / (quad_vals(B, X) + inst["beta"])
    i = int(np.argmin(fvals))
    return float(fvals[i]), X[i].copy(), fvals


# ---------------------------------------------------------------------------
# Inner solvers: each takes (M, c, X) and returns (x, g_val, info)
# where g_val = x^T M x + c and info is a dict of diagnostics.
# ---------------------------------------------------------------------------

def inner_exact(M, c, X):
    vals = quad_vals(M, X) + c
    i = int(np.argmin(vals))
    return X[i].copy(), float(vals[i]), {}


def local_search(x, M, max_steps=200):
    """Greedy 1-flip local search for min x^T M x over x in {-1,1}^n."""
    x = x.copy()
    diag = np.diag(M)
    for _ in range(max_steps):
        Mx = M @ x
        deltas = -4.0 * x * Mx + 4.0 * diag
        i = int(np.argmin(deltas))
        if deltas[i] < -1e-12:
            x[i] = -x[i]
        else:
            break
    return x


def inner_spectral(M, c, X, refine=False):
    w, V = np.linalg.eigh(M)
    v = V[:, 0]
    x = np.where(v >= 0.0, 1.0, -1.0)
    if refine:
        x = local_search(x, M)
    return x, float(x @ M @ x + c), {"eig_min": float(w[0])}


def inner_sdp(M, c, X, n_samples=200, seed=0, refine=False):
    import cvxpy as cp
    n = M.shape[0]
    Xv = cp.Variable((n, n), symmetric=True)
    cons = [Xv >> 0, cp.diag(Xv) == 1]
    prob = cp.Problem(cp.Minimize(cp.trace(M @ Xv)), cons)
    t0 = time.perf_counter()
    status = None
    try:
        prob.solve(solver=cp.CLARABEL)
        status = prob.status
    except Exception as e:
        status = "CLARABEL failed: %r" % (e,)
        try:
            prob.solve(solver=cp.SCS)
            status = prob.status
        except Exception as e2:
            status = "SCS failed: %r" % (e2,)
    t_solve = time.perf_counter() - t0
    Xval = Xv.value
    info = {"sdp_status": status, "t_solve": t_solve}
    if Xval is None:
        x, gval, _ = inner_spectral(M, c, X, refine=refine)
        info["fallback"] = "spectral"
        return x, gval, info
    Xval = 0.5 * (Xval + Xval.T)
    info["sdp_bound"] = float(np.trace(M @ Xval) + c)
    w, V = np.linalg.eigh(Xval)
    w = np.clip(w, 0.0, None)
    rng = np.random.default_rng(seed)
    cand = [np.where(V[:, -1] >= 0.0, 1.0, -1.0)]
    for _ in range(n_samples):
        g = rng.normal(size=n)
        z = V @ (np.sqrt(w) * g)
        cand.append(np.where(z >= 0.0, 1.0, -1.0))
    best_x = None
    best_val = np.inf
    for x in cand:
        if refine:
            x = local_search(x, M)
        val = float(x @ M @ x + c)
        if val < best_val:
            best_val = val
            best_x = x
    return best_x, best_val, info


def inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=False):
    """Projected gradient on the box relaxation [-1,1]^n, then sign rounding."""
    n = M.shape[0]
    L = 2.0 * np.linalg.norm(M, 2)
    step = 1.0 / max(L, 1e-12)
    rng = np.random.default_rng(seed)
    best_val = np.inf
    best_x = None
    for _ in range(n_restarts):
        x = rng.uniform(-1.0, 1.0, size=n)
        for _ in range(n_iter):
            g = 2.0 * (M @ x)
            x_new = np.clip(x - step * g, -1.0, 1.0)
            if np.max(np.abs(x_new - x)) < 1e-10:
                x = x_new
                break
            x = x_new
        val = float(x @ M @ x)
        if val < best_val:
            best_val = val
            best_x = x.copy()
    xr = np.where(best_x >= 0.0, 1.0, -1.0)
    if refine:
        xr = local_search(xr, M)
    return xr, float(xr @ M @ xr + c), {"cont_bound": float(best_val + c)}


# ---------------------------------------------------------------------------
# Dinkelbach outer loop
# ---------------------------------------------------------------------------

def dinkelbach(inst, inner_solver, lam0=None, max_iter=30, tol=1e-9, eps_inner=1e-6):
    n = inst["n"]
    A = np.asarray(inst["A"], dtype=float)
    B = np.asarray(inst["B"], dtype=float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = all_vertices(n)

    def f(x):
        return float((x @ A @ x + alpha) / (x @ B @ x + beta))

    if lam0 is None:
        lam0 = f(np.ones(n))
    lam = float(lam0)
    traj = []
    t0 = time.perf_counter()
    stop_reason = "max_iter"
    for k in range(max_iter):
        M = A - lam * B
        c = alpha - lam * beta
        t_in = time.perf_counter()
        x, gval, info = inner_solver(M, c, X)
        t_in = time.perf_counter() - t_in
        F_exact = float(np.min(quad_vals(M, X) + c))
        gap = float(gval - F_exact)
        fx = f(x)
        traj.append(dict(k=k, lam=lam, f_x=fx, g_val=float(gval), F_exact=F_exact,
                         gap=gap, inner_ok=bool(gap <= eps_inner),
                         t_inner=t_in, x=[float(v) for v in x], info=info))
        if gval >= -tol:
            stop_reason = "g_val >= -tol"
            break
        lam_new = fx
        if abs(lam_new - lam) <= 1e-12:
            stop_reason = "lambda_stagnation"
            break
        lam = lam_new
    total_t = time.perf_counter() - t0
    true_opt, _, _ = exact_optimum(inst)
    final_f = traj[-1]["f_x"]
    return dict(
        iterations=len(traj),
        total_time=total_t,
        final_f=final_f,
        true_opt_f=true_opt,
        final_gap_to_opt=float(final_f - true_opt),
        all_inner_ok=bool(all(t["inner_ok"] for t in traj)),
        max_inner_gap=float(max(t["gap"] for t in traj)),
        stop_reason=stop_reason,
        trajectory=traj,
    )
