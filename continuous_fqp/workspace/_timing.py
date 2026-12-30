"""Timing benchmark: cvxpy vs scipy L-BFGS-B vs enumerative box QP."""
import time
import numpy as np
import cvxpy as cp
from scipy.optimize import minimize

rng = np.random.default_rng(0)


def bench_cvxpy(n, trials=15):
    V = rng.normal(size=(n, n))
    H = V @ V.T + 0.1 * np.eye(n)
    c = rng.normal(size=n)
    x = cp.Variable(n)
    t0 = time.time()
    for _ in range(trials):
        obj = cp.quad_form(x, H, assume_PSD=True) + 2 * c @ x
        prob = cp.Problem(cp.Minimize(obj), [x >= 0, x <= 1])
        prob.solve()
    t1 = time.time()
    return (t1 - t0) / trials, x.value


def bench_lbfgsb(n, trials=15):
    V = rng.normal(size=(n, n))
    H = V @ V.T + 0.1 * np.eye(n)
    c = rng.normal(size=n)
    t0 = time.time()
    for _ in range(trials):
        f = lambda z: float(z @ H @ z + 2 * c @ z)
        g = lambda z: 2 * (H @ z + c)
        res = minimize(f, np.full(n, 0.5), jac=g, bounds=[(0, 1)] * n,
                       method="L-BFGS-B", options={"ftol": 0, "gtol": 1e-14, "maxiter": 5000, "maxfun": 50000})
    t1 = time.time()
    return (t1 - t0) / trials, res.x, res.fun


def face_enum_box(H, c, l, u, tol=1e-11):
    """Exact global minimiser of x^T H x + 2 c^T x over box [l,u] by 3^n faces."""
    import itertools
    n = len(c)
    best_val = np.inf
    best_x = None
    states = list(itertools.product((0, 1, 2), repeat=n))  # 0 free, 1 lower, 2 upper
    for st in states:
        fixed = np.array([i for i in range(n) if st[i] != 0], dtype=int)
        free = np.array([i for i in range(n) if st[i] == 0], dtype=int)
        x = np.zeros(n)
        for i in fixed:
            x[i] = l[i] if st[i] == 1 else u[i]
        if len(free) > 0:
            Hff = H[np.ix_(free, free)]
            rhs = c[free] + H[np.ix_(free, fixed)] @ x[fixed]
            w, Q = np.linalg.eigh(Hff)
            if w[0] < -tol:
                continue
            w_pos = np.where(w > tol, w, np.inf)
            # pseudo-inverse solve
            coeff = Q.T @ (-rhs)
            sol = np.zeros(len(free))
            for j, wj in enumerate(w):
                if wj > tol:
                    sol += Q[:, j] * (coeff[j] / wj)
            residual = Hff @ sol + rhs
            if np.linalg.norm(residual) > 1e-8 * (1 + np.linalg.norm(rhs)):
                # linear term has component in null space -> unbounded on face
                continue
            x[free] = sol
            if np.any(sol < l[free] - 1e-9) or np.any(sol > u[free] + 1e-9):
                continue
            x[free] = np.clip(sol, l[free], u[free])
        val = float(x @ H @ x + 2 * c @ x)
        if val < best_val:
            best_val = val
            best_x = x
    return best_x, best_val


if __name__ == "__main__":
    for n in (2, 4, 6, 8):
        t_c, _ = bench_cvxpy(n)
        t_l, x_l, f_l = bench_lbfgsb(n)
        print(f"n={n}: cvxpy {t_c*1e3:.2f} ms/solve, L-BFGS-B {t_l*1e3:.2f} ms/solve")
    # accuracy check of L-BFGS-B vs cvxpy and face enum for n<=4
    for n in (2, 3, 4):
        V = rng.normal(size=(n, n))
        H = V @ V.T + 0.1 * np.eye(n)
        c = rng.normal(size=n)
        x_c = None
        xv = cp.Variable(n)
        prob = cp.Problem(cp.Minimize(cp.quad_form(xv, H, assume_PSD=True) + 2 * c @ xv), [xv >= 0, xv <= 1])
        prob.solve()
        f_c = float(prob.value)
        _, x_l, f_l = bench_lbfgsb(n, trials=1)
        t0 = time.time()
        x_e, f_e = face_enum_box(H, c, np.zeros(n), np.ones(n))
        t_e = time.time() - t0
        print(f"n={n}: cvxpy {f_c:.12f}  lbfgsb {f_l:.12f}  enumerate {f_e:.12f}  (enum time {t_e*1e3:.1f} ms)")
    for n in (6, 8):
        V = rng.normal(size=(n, n))
        H = V @ V.T + 0.1 * np.eye(n)
        c = rng.normal(size=n)
        t0 = time.time()
        x_e, f_e = face_enum_box(H, c, np.zeros(n), np.ones(n))
        print(f"n={n}: enumerate time {(time.time()-t0)*1e3:.0f} ms, val {f_e:.10f}")
