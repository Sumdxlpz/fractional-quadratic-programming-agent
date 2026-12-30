"""Extension experiments for the verified inexact-Dinkelbach theorem.

The theorem under test (already verified, not re-proved here):
    e_k = lambda_k - lambda* <= eps/delta + rho^k (e_0 - eps/delta)_+,
    rho = 1 - delta/M,
with the complexity implication k >= (M/delta) log((e_0-eps/delta)/(eta-eps/delta))
=> lambda_k <= lambda* + eta for eta > eps/delta.

Commands
    validate        oracle cross-check: 3^n face enumeration vs cvxpy vs SLSQP
    batch1 [ns..]   convex-concave random sweep (n, delta/M, initial point)
    batch2          epsilon-oracle floor experiments (eps = 1e-8, 1e-6, 1e-4)
    batch3          nonconvex / B not NSD instances and failure paths

Exact global box oracle: minimize x^T H x + 2 c^T x over [l,u] by enumerating
all 3^n faces (per coordinate: free / at lower bound / at upper bound).  A
global minimizer over a box is attained on a face where H restricted to the
free coordinates is PSD, so skipping faces with a negative eigenvalue loses
nothing; faces whose linear term has a null-space component are skipped too,
because their minimum is attained on a lower-dimensional sub-face that is
enumerated separately.  This oracle is exact (up to round-off) for convex AND
indefinite quadratics, which is what Batch 3 needs.
"""

import itertools
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES_DIR = os.path.join(HERE, "exp_results")


# --------------------------------------------------------------------------
# exact global box oracle:  min_{x in [l,u]} x^T H x + 2 c^T x
# --------------------------------------------------------------------------
def face_enum_box(H, c, l, u):
    H = np.asarray(H, dtype=float)
    c = np.asarray(c, dtype=float)
    n = len(c)
    l = np.asarray(l, dtype=float)
    u = np.asarray(u, dtype=float)
    hscale = max(1.0, float(np.max(np.abs(H)))) if n else 1.0
    eig_tol = 1e-10 * hscale
    best_val = np.inf
    best_x = None
    for st in itertools.product((0, 1, 2), repeat=n):
        x = np.zeros(n)
        free = []
        for i in range(n):
            if st[i] == 1:
                x[i] = l[i]
            elif st[i] == 2:
                x[i] = u[i]
            else:
                free.append(i)
        if free:
            F = np.array(free, dtype=int)
            fixed = np.array([i for i in range(n) if st[i] != 0], dtype=int)
            Hff = H[np.ix_(F, F)]
            rhs = c[F].copy()
            if fixed.size:
                rhs = rhs + H[np.ix_(F, fixed)] @ x[fixed]
            w, Q = np.linalg.eigh(Hff)
            if w[0] < -eig_tol:          # no relative-interior local minimum
                continue
            good = w > eig_tol
            z = np.zeros(F.size)
            if good.any():
                z = Q[:, good] @ ((-(Q[:, good].T @ rhs)) / w[good])
            res = Hff @ z + rhs
            if np.linalg.norm(res) > 1e-8 * (1.0 + np.linalg.norm(rhs)):
                # linear term along a null direction: minimum is on a sub-face
                continue
            if np.any(z < l[F] - 1e-9) or np.any(z > u[F] + 1e-9):
                continue
            x[F] = np.clip(z, l[F], u[F])
        val = float(x @ H @ x + 2.0 * c @ x)
        if val < best_val:
            best_val = val
            best_x = x.copy()
    return best_x, best_val


# --------------------------------------------------------------------------
# generic quadratic-fraction machinery
# --------------------------------------------------------------------------
def N_val(inst, x):
    return float(x @ inst["A"] @ x + 2.0 * inst["a"] @ x + inst["alpha"])


def D_val(inst, x):
    return float(x @ inst["B"] @ x + 2.0 * inst["b"] @ x + inst["beta"])


def f_val(inst, x):
    return N_val(inst, x) / D_val(inst, x)


def G_coeffs(inst, lam):
    Q = inst["A"] - lam * inst["B"]
    c = inst["a"] - lam * inst["b"]
    const = inst["alpha"] - lam * inst["beta"]
    return Q, c, const


def G_val(inst, lam, x):
    return N_val(inst, x) - lam * D_val(inst, x)


def F_val(inst, lam, l, u):
    """F(lam) = min_x G_lam(x) and a minimiser, via the exact box oracle."""
    Q, c, const = G_coeffs(inst, lam)
    x, v = face_enum_box(Q, c, l, u)
    return float(v + const), x


def denom_bounds(inst, l, u):
    """Exact delta = min D and M = max D over the box."""
    _, vlo = face_enum_box(inst["B"], inst["b"], l, u)
    _, vhi = face_enum_box(-inst["B"], -inst["b"], l, u)
    return float(vlo + inst["beta"]), float(-vhi + inst["beta"])


def lambda_star(inst, l, u, iters=70):
    """lambda* = min_S f via bisection on the sign of F(lam); convexity-free."""
    n = inst["n"]
    _, vNmin = face_enum_box(inst["A"], inst["a"], l, u)
    Nmin = float(vNmin + inst["alpha"])
    delta, M = denom_bounds(inst, l, u)
    hi = np.inf
    for bits in itertools.product((0.0, 1.0), repeat=n):
        _xc = np.array(bits)
        if D_val(inst, _xc) <= 0.0:      # D vanishes here (delta = 0 control)
            continue
        hi = min(hi, f_val(inst, _xc))
    lo = Nmin / M - 1.0 - abs(hi)
    Flo, _ = F_val(inst, lo, l, u)
    while Flo <= 0.0:
        lo -= max(1.0, abs(hi))
        Flo, _ = F_val(inst, lo, l, u)
    Fhi, _ = F_val(inst, hi, l, u)
    if Fhi > 0.0:                       # should not happen: hi is attained value
        hi += max(1.0, abs(hi))
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:
            break
        Fm, _ = F_val(inst, mid, l, u)
        if Fm > 0.0:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-16 * (1.0 + abs(mid)):
            break
    return 0.5 * (lo + hi)


# --------------------------------------------------------------------------
# oracles
# --------------------------------------------------------------------------
def oracle_exact(inst, lam, l, u):
    Fv, x = F_val(inst, lam, l, u)
    return x, G_val(inst, lam, x), 0.0


def oracle_eps(inst, lam, l, u, eps, rng):
    """Certified eps-oracle: returns x with G_lam(x) - F(lam) <= 0.9 eps.

    The exact minimiser is perturbed along a random feasible direction until
    the suboptimality saturates at 0.9*eps.  The realised suboptimality is
    returned and re-verified below, so the oracle inequality is certified by
    construction and cannot be violated by solver noise.
    """
    Fv, xstar = F_val(inst, lam, l, u)
    if eps <= 0.0:
        return xstar, G_val(inst, lam, xstar), 0.0
    cap = 0.9 * eps
    t = rng.uniform(l, u)
    d = t - xstar

    def h(s):
        return G_val(inst, lam, xstar + s * d) - Fv

    if h(1.0) <= cap:
        s = 1.0
    else:
        a, b = 0.0, 1.0
        for _ in range(60):
            m = 0.5 * (a + b)
            if h(m) <= cap:
                a = m
            else:
                b = m
        s = a
    xh = xstar + s * d
    Gx = G_val(inst, lam, xh)
    e_act = Gx - Fv
    if e_act > eps:                    # safety clamp (should not trigger)
        xh = xstar
        Gx = Fv
        e_act = 0.0
    return xh, Gx, max(0.0, float(e_act))


def oracle_cvxpy(inst, lam, l, u):
    """Unsound oracle for indefinite Q: cvxpy quad_form with assume_PSD=True."""
    import cvxpy as cp
    n = inst["n"]
    Q, c, const = G_coeffs(inst, lam)
    xv = cp.Variable(n)
    obj = cp.quad_form(xv, Q, assume_PSD=True) + 2.0 * c @ xv
    prob = cp.Problem(cp.Minimize(obj), [xv >= l, xv <= u])
    prob.solve()
    if xv.value is None:
        raise RuntimeError("cvxpy status %s" % prob.status)
    x = np.clip(np.asarray(xv.value, dtype=float), l, u)
    return x, G_val(inst, lam, x), 0.0


def oracle_slsqp_local(inst, lam, l, u, x0=None):
    """Single-start local solver: can return a non-global stationary point."""
    from scipy.optimize import minimize
    n = inst["n"]
    Q, c, const = G_coeffs(inst, lam)

    def f(z):
        return float(z @ Q @ z + 2.0 * c @ z + const)

    def g(z):
        return 2.0 * (Q @ z + c)

    if x0 is None:
        x0 = 0.5 * (l + u)
    res = minimize(f, x0, jac=g, bounds=list(zip(l, u)), method="SLSQP",
                   options={"ftol": 1e-14, "maxiter": 500})
    x = np.clip(np.asarray(res.x, dtype=float), l, u)
    return x, f(x), 0.0


# --------------------------------------------------------------------------
# Dinkelbach driver
# --------------------------------------------------------------------------
def dinkelbach(inst, lam0, oracle, max_iter=600, stop_tol=1e-14):
    lam = float(lam0)
    hist = []
    for _ in range(max_iter):
        x, Gx, e_act = oracle(lam)
        lam_next = f_val(inst, x)
        hist.append((lam, x, lam_next, Gx, e_act))
        if abs(lam_next - lam) <= stop_tol * max(1.0, abs(lam)):
            lam = lam_next
            break
        lam = lam_next
    return lam, hist


# --------------------------------------------------------------------------
# instance factories
# --------------------------------------------------------------------------
def make_convex_instance(n, r, seed):
    """B = -I, b = 0, beta = n/(1-r): delta/M = r exactly; A >= 0; N >= 1."""
    rng = np.random.default_rng(seed)
    B = -np.eye(n)
    b = np.zeros(n)
    beta = n / (1.0 - r)
    V = rng.normal(size=(n, n))
    A = V @ V.T + 0.3 * np.eye(n)
    a = 0.3 * rng.normal(size=n)
    l, u = np.zeros(n), np.ones(n)
    _, vmin = face_enum_box(A, a, l, u)
    alpha = 1.0 - float(vmin)          # ensures min_box N = 1 > 0
    return dict(n=n, A=A, a=a, alpha=alpha, B=B, b=b, beta=float(beta))


def make_nonconvex_instance(kind, n=3, seed=7):
    rng = np.random.default_rng(seed)
    Q, _ = np.linalg.qr(rng.normal(size=(n, n)))
    l, u = np.zeros(n), np.ones(n)
    if kind == "A_indef":
        w = np.array([2.0, -1.0, 0.7, 0.4])[:n]
        A = Q @ np.diag(w) @ Q.T
        B = -np.eye(n)
        b = np.zeros(n)
        beta = 2.0 * n                 # delta = n, M = 2n for b = 0
        a = 0.2 * rng.normal(size=n)
    elif kind == "B_psd":
        V = rng.normal(size=(n, n))
        A = V @ V.T + 0.3 * np.eye(n)
        B = 0.5 * np.eye(n)
        b = np.array([0.4, 0.2, 0.1, 0.05])[:n]
        beta = 2.0
        a = 0.2 * rng.normal(size=n)
    elif kind == "B_indef":
        V = rng.normal(size=(n, n))
        A = V @ V.T + 0.3 * np.eye(n)
        w = np.array([1.0, -0.5, 0.2, 0.1])[:n]
        B = Q @ np.diag(w) @ Q.T
        b = 0.2 * rng.normal(size=n)
        _, mg = face_enum_box(B, b, l, u)
        beta = 1.0 - float(mg)         # forces min_box D = 1
        a = 0.2 * rng.normal(size=n)
    elif kind == "D_vanishing":
        V = rng.normal(size=(n, n))
        A = V @ V.T + 0.3 * np.eye(n)
        B = np.eye(n)
        b = np.zeros(n)
        beta = 0.0                     # D = ||x||^2, vanishes at x = 0
        a = 0.2 * rng.normal(size=n)
    else:
        raise ValueError(kind)
    _, vmin = face_enum_box(A, a, l, u)
    alpha = 1.0 - float(vmin)
    return dict(n=n, A=A, a=a, alpha=alpha, B=B, b=b, beta=float(beta))


def slsqp_reference(inst):
    from test_qp_solver import _minimize_ratio
    n = inst["n"]
    lam, x, ok, status = _minimize_ratio(
        inst["A"], inst["a"], inst["alpha"], inst["B"], inst["b"], inst["beta"],
        [(0.0, 1.0)] * n, False, n_starts=40, seed=3)
    return lam


# --------------------------------------------------------------------------
# batch 0: validation of the exact oracle
# --------------------------------------------------------------------------
def validate():
    import cvxpy as cp
    rng = np.random.default_rng(0)
    rows = []
    t0 = time.time()
    for n in (2, 3, 4, 5):
        max_diff = 0.0
        for _ in range(10):
            V = rng.normal(size=(n, n))
            H = V @ V.T + 0.3 * np.eye(n)
            c = rng.normal(size=n)
            l, u = np.zeros(n), np.ones(n)
            x_e, v_e = face_enum_box(H, c, l, u)
            xv = cp.Variable(n)
            prob = cp.Problem(cp.Minimize(cp.quad_form(xv, H, assume_PSD=True)
                                          + 2.0 * c @ xv), [xv >= 0, xv <= 1])
            prob.solve()
            v_c = float(prob.value)
            max_diff = max(max_diff, abs(v_e - v_c))
        # indefinite check: verify enumeration beats random sampling massively
        H = rng.normal(size=(n, n))
        H = 0.5 * (H + H.T)
        c = rng.normal(size=n)
        x_e, v_e = face_enum_box(H, c, l, u)
        samp = rng.uniform(0, 1, size=(20000, n))
        v_s = np.min(np.einsum("ij,jk,ik->i", samp, H, samp) + 2 * samp @ c)
        rows.append(dict(n=n, max_abs_diff_vs_cvxpy=max_diff,
                         indef_enum_value=float(v_e),
                         indef_best_of_20000_samples=float(v_s),
                         enum_not_worse=bool(v_e <= v_s + 1e-12)))
    out = dict(rows=rows, elapsed=time.time() - t0)
    print(json.dumps(out, indent=1, default=float))
    print("saved:", dump("validate.json", out))


def dump(name, obj):
    os.makedirs(RES_DIR, exist_ok=True)
    path = os.path.join(RES_DIR, name)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=float)
    return path


# --------------------------------------------------------------------------
# batch 1: convex-concave random sweep
# --------------------------------------------------------------------------
def run_batch1(ns):
    rows = []
    t0 = time.time()
    etas = (1e-6, 1e-9)
    for n in ns:
        seeds = [11, 12] if n <= 3 else [11]
        for r in (0.5, 1.0 / 3.0, 1.0 / 6.0, 1.0 / 11.0):
            for seed in seeds:
                inst = make_convex_instance(n, r, seed + 100 * n)
                l, u = np.zeros(n), np.ones(n)
                delta, M = denom_bounds(inst, l, u)
                rho = 1.0 - delta / M
                lam_star = lambda_star(inst, l, u)
                ref = slsqp_reference(inst) if n <= 3 else None
                rng = np.random.default_rng(seed * 7 + 1)
                xis = {
                    "mid": np.full(n, 0.5),
                    "corner": np.ones(n),
                    "rand": rng.uniform(0.05, 0.95, size=n),
                }
                for name, xi in xis.items():
                    lam0 = f_val(inst, xi)
                    e0 = lam0 - lam_star
                    oracle = (lambda lam, _i=inst, _l=l, _u=u:
                              oracle_exact(_i, lam, _l, _u))
                    lam_fin, hist = dinkelbach(inst, lam0, oracle,
                                               max_iter=600, stop_tol=1e-14)
                    lams = [lam0] + [h[2] for h in hist]
                    errs = [x - lam_star for x in lams]
                    # per-step rate check (ignore noise-level errors)
                    rate_ok = True
                    for k in range(len(errs) - 1):
                        if errs[k] > 1e-9:
                            if errs[k + 1] > rho * errs[k] + 1e-12 * (1 + abs(lam_star)):
                                rate_ok = False
                    monoton = all(errs[k + 1] <= errs[k] + 1e-12
                                  for k in range(len(errs) - 1))
                    row = dict(n=n, r_target=r, seed=seed, delta=delta, M=M, rho=rho,
                               lam_star=lam_star, lam0=lam0, e0=e0, init=name,
                               n_iter=len(hist), terminal_e=errs[-1],
                               rate_ok=bool(rate_ok), monotone=bool(monoton),
                               slsqp_diff=(None if ref is None else abs(ref - lam_star)))
                    for eta in etas:
                        ks = [k for k, e in enumerate(errs) if e <= eta]
                        K_obs = ks[0] if ks else None
                        if e0 <= eta:
                            K_th = 0
                        else:
                            K_th = int(math.ceil((M / delta) * math.log(e0 / eta)))
                        row["K_obs_%g" % eta] = K_obs
                        row["K_th_%g" % eta] = K_th
                        row["bound_ok_%g" % eta] = bool(
                            (K_obs is not None) and (K_obs <= K_th))
                    rows.append(row)
                    print("n=%d r=%.4f s=%d init=%-6s delta=%.3f M=%.3f rho=%.4f "
                          "e0=%.3e Kobs(1e-6)=%s Kth=%s ok=%s rate=%s"
                          % (n, r, seed, name, delta, M, rho, e0,
                             row["K_obs_1e-06"], row["K_th_1e-06"],
                             row["bound_ok_1e-06"], rate_ok), flush=True)
    # aggregate
    n_rows = len(rows)
    all_bound = all(row["bound_ok_1e-06"] and row["bound_ok_1e-09"] for row in rows)
    all_rate = all(row["rate_ok"] for row in rows)
    all_mono = all(row["monotone"] for row in rows)
    sl_diffs = [row["slsqp_diff"] for row in rows if row["slsqp_diff"] is not None]
    slacks = [row["K_th_1e-06"] / max(1, row["K_obs_1e-06"]) for row in rows
              if row["K_obs_1e-06"] is not None]
    summary = dict(n_runs=n_rows, all_bound_ok=bool(all_bound),
                   all_rate_ok=bool(all_rate), all_monotone=bool(all_mono),
                   max_slsqp_lamstar_diff=(max(sl_diffs) if sl_diffs else None),
                   slack_Kth_over_Kobs_min=min(slacks), slack_median=float(np.median(slacks)),
                   slack_max=max(slacks), elapsed=time.time() - t0)
    out = dict(rows=rows, summary=summary)
    print("\nSUMMARY:", json.dumps(summary, indent=1, default=float))
    print("saved:", dump("batch1_ns%s.json" % "_".join(str(x) for x in ns), out))


# --------------------------------------------------------------------------
# batch 2: epsilon-oracle floor
# --------------------------------------------------------------------------
def run_batch2():
    rows = []
    t0 = time.time()
    n = 3
    eps_list = (1e-8, 1e-6, 1e-4)
    for r in (0.5, 1.0 / 3.0, 1.0 / 6.0):
        inst = make_convex_instance(n, r, 301 + int(round(100 * r)))
        l, u = np.zeros(n), np.ones(n)
        delta, M = denom_bounds(inst, l, u)
        rho = 1.0 - delta / M
        lam_star = lambda_star(inst, l, u)
        lam0 = f_val(inst, np.full(n, 0.5))
        e0 = lam0 - lam_star

        # ---- (c) D-hat = max{ D(x) : x in argmin_S G_{lam*} } -------------
        # (star-star) gives the sharper floor eps/D-hat <= eps/delta.
        Fstar, x_hat = F_val(inst, lam_star, l, u)
        D_hat_lb = D_val(inst, x_hat)          # rigorous lower bound on D-hat
        grid = np.linspace(0.0, 1.0, 41)
        G = np.stack(np.meshgrid(*([grid] * n), indexing="ij"), -1).reshape(-1, n)
        Gv = (np.einsum("ij,jk,ik->i", G, inst["A"], G) + 2.0 * G @ inst["a"]
              + inst["alpha"]
              - lam_star * (np.einsum("ij,jk,ik->i", G, inst["B"], G)
                            + 2.0 * G @ inst["b"] + inst["beta"]))
        Dv = (np.einsum("ij,jk,ik->i", G, inst["B"], G) + 2.0 * G @ inst["b"]
              + inst["beta"])
        zero = Gv <= 1e-10 * (1.0 + abs(lam_star))
        D_hat_grid = float(np.max(Dv[zero])) if zero.any() else D_hat_lb
        D_hat = max(D_hat_lb, D_hat_grid)

        for eps in eps_list:
            rng = np.random.default_rng(4242)
            oracle = (lambda lam, _i=inst, _l=l, _u=u, _e=eps, _r=rng:
                      oracle_eps(_i, lam, _l, _u, _e, _r))
            lam_fin, hist = dinkelbach(inst, lam0, oracle,
                                       max_iter=400, stop_tol=1e-16)
            lams = [lam0] + [h[2] for h in hist]
            errs = [x - lam_star for x in lams]
            eps_acts = [h[4] for h in hist]
            eps_max = max(eps_acts)
            floor_th = eps / delta                 # theorem floor with cap eps
            floor_meas = eps_max / delta           # floor with realised oracle error
            floor_dhat = eps / D_hat               # (star-star) sharper floor
            tol = 1e-13
            bound_ok = all(
                errs[k] <= floor_meas + (rho ** k) * max(e0 - floor_meas, 0.0) + tol
                for k in range(len(errs)))
            _hits = [k for k in range(len(errs)) if errs[k] <= floor_meas + tol]
            k_floor = _hits[0] if _hits else None
            inv_ok = (k_floor is not None) and all(
                errs[k] <= floor_meas + tol for k in range(k_floor, len(errs)))

            # ---- (a) tail must exclude e0 ---------------------------------
            tail = errs[-20:] if len(errs) >= 20 else errs[1:]
            if not tail:
                tail = errs[-1:]
            term_med = float(np.median(tail))
            term_max = float(np.max(tail))
            term_min = float(np.min(tail))

            # ---- (b) floor-aware stopping rule (lambda*-free) -------------
            # G_{lam_k}(x_k) = D(x_k) (lam_{k+1} - lam_k), so
            #   |G_{lam_k}(x_k)| <= eps  <=>  |lam_{k+1} - lam_k| <= eps/D(x_k).
            # Below that scale the oracle error dominates the step and no
            # further decrease of e_k can be certified.
            Gxs = [abs(h[3]) for h in hist]
            _ks = [k for k, g in enumerate(Gxs) if g <= eps]
            k_stop = _ks[0] if _ks else None
            e_at_stop = errs[k_stop + 1] if k_stop is not None else None

            row = dict(n=n, r_target=r, delta=delta, M=M, rho=rho, lam_star=lam_star,
                       eps=eps, eps_max_realised=eps_max, e0=e0,
                       D_hat=D_hat, D_hat_lb=D_hat_lb,
                       floor_theory=floor_th, floor_realised=floor_meas,
                       floor_dhat=floor_dhat,
                       terminal_median=term_med, terminal_max=term_max,
                       terminal_min=term_min,
                       ratio_median_over_theory_floor=term_med / floor_th,
                       ratio_max_over_theory_floor=term_max / floor_th,
                       ratio_median_over_dhat_floor=term_med / floor_dhat,
                       ratio_median_over_realised_floor=(term_med / floor_meas
                                                         if floor_meas > 0 else None),
                       bound_ok=bool(bound_ok), invariant_ok=bool(inv_ok),
                       k_floor=(k_floor if k_floor is not None else -1),
                       k_stop_flooraware=(k_stop if k_stop is not None else -1),
                       e_at_stop=e_at_stop,
                       ratio_e_at_stop_over_theory_floor=(e_at_stop / floor_th
                                                          if e_at_stop is not None else None),
                       ratio_e_at_stop_over_dhat_floor=(e_at_stop / floor_dhat
                                                        if e_at_stop is not None else None),
                       n_iter=len(hist),
                       reached_below_half_floor=bool(term_med <= 0.5 * floor_th))
            rows.append(row)
            print("r=%.4f delta=%.3f eps=%.0e eps_max=%.2e floor=%.2e Dhat=%.3f "
                  "e0=%.3e term_med=%.3e ratio=%.3f ratio_dhat=%.3f k_stop=%s "
                  "inv_ok=%s bound_ok=%s iters=%d"
                  % (r, delta, eps, eps_max, floor_th, D_hat, e0, term_med,
                     row["ratio_median_over_theory_floor"],
                     row["ratio_median_over_dhat_floor"],
                     row["k_stop_flooraware"], inv_ok, bound_ok, len(hist)),
                  flush=True)
    summary = dict(n_runs=len(rows),
                   all_bound_ok=all(x["bound_ok"] for x in rows),
                   all_invariant_ok=all(x["invariant_ok"] for x in rows),
                   ratio_median_range=(min(x["ratio_median_over_theory_floor"] for x in rows),
                                       max(x["ratio_median_over_theory_floor"] for x in rows)),
                   ratio_max_range=(min(x["ratio_max_over_theory_floor"] for x in rows),
                                    max(x["ratio_max_over_theory_floor"] for x in rows)),
                   ratio_median_over_dhat_floor_range=(
                       min(x["ratio_median_over_dhat_floor"] for x in rows),
                       max(x["ratio_median_over_dhat_floor"] for x in rows)),
                   elapsed=time.time() - t0)
    out = dict(rows=rows, summary=summary)
    print("\nSUMMARY:", json.dumps(summary, indent=1, default=float))
    print("saved:", dump("batch2.json", out))


# --------------------------------------------------------------------------
# batch 3: nonconvex / B not NSD
# --------------------------------------------------------------------------
def run_batch3():
    import cvxpy as cp
    rows = []
    failures = []
    t0 = time.time()
    n = 3
    l, u = np.zeros(n), np.ones(n)

    for kind in ("A_indef", "B_psd", "B_indef"):
        inst = make_nonconvex_instance(kind, n=n, seed=7)
        delta, M = denom_bounds(inst, l, u)
        rho = 1.0 - delta / M
        lam_star = lambda_star(inst, l, u)
        lam0 = f_val(inst, np.full(n, 0.5))
        e0 = lam0 - lam_star
        # is Q_lam indefinite at lam0?
        Q0 = inst["A"] - lam0 * inst["B"]
        eigh_Q0 = float(np.linalg.eigvalsh(Q0)[0])

        # --- mode (i): exact global enumeration oracle ---
        oracle = (lambda lam, _i=inst: oracle_exact(_i, lam, l, u))
        lam_fin, hist = dinkelbach(inst, lam0, oracle, max_iter=800, stop_tol=1e-14)
        lams = [lam0] + [h[2] for h in hist]
        errs = [x - lam_star for x in lams]
        rate_ok = all(errs[k + 1] <= rho * errs[k] + 1e-12 * (1 + abs(lam_star))
                      for k in range(len(errs) - 1) if errs[k] > 1e-9)
        mono = all(errs[k + 1] <= errs[k] + 1e-12 for k in range(len(errs) - 1))
        eta = 1e-6
        ks = [k for k, e in enumerate(errs) if e <= eta]
        K_obs = ks[0] if ks else None
        K_th = 0 if e0 <= eta else int(math.ceil((M / delta) * math.log(e0 / eta)))
        rows.append(dict(kind=kind, mode="exact_global_enum", delta=delta, M=M,
                         rho=rho, lam_star=lam_star, lam0=lam0, e0=e0,
                         min_eig_Q_at_lam0=eigh_Q0, n_iter=len(hist),
                         terminal_e=errs[-1], monotone=bool(mono), rate_ok=bool(rate_ok),
                         **{"K_obs_1e-6": K_obs, "K_th_1e-6": K_th,
                            "bound_ok": bool(K_obs is not None and K_obs <= K_th)}))
        print("[%s] exact-enum: delta=%.3f M=%.3f rho=%.4f lam*=%.6f e0=%.3e "
              "Kobs=%s Kth=%s rate_ok=%s mono=%s minEig(Q_lam0)=%.2f"
              % (kind, delta, M, rho, lam_star, e0, K_obs, K_th, rate_ok, mono, eigh_Q0),
              flush=True)

        # --- mode (ii): cvxpy with assume_PSD=True on possibly indefinite Q ---
        try:
            def oracle_c(lam, _i=inst):
                return oracle_cvxpy(_i, lam, l, u)
            lam_c, hist_c = dinkelbach(inst, lam0, oracle_c, max_iter=200,
                                       stop_tol=1e-14)
            gaps = []
            for (lam_k, x_k, lam_nx, Gx, _e) in hist_c:
                Fk, _ = F_val(inst, lam_k, l, u)
                gaps.append(Gx - Fk)
            max_gap = max(gaps)
            lam_c_star_gap = lam_c - lam_star
            viol = max_gap > 1e-8 * (1 + abs(lam0))
            rows.append(dict(kind=kind, mode="cvxpy_assume_PSD", delta=delta, M=M,
                             lam_star=lam_star, lam_final=lam_c,
                             lam_final_minus_lamstar=lam_c_star_gap,
                             max_oracle_gap=max_gap, n_iter=len(hist_c),
                             terminal_e=abs(lam_c - lam_star),
                             oracle_inequality_violated=bool(viol)))
            print("[%s] cvxpy assume_PSD: lam_final=%.6f lam*=%.6f gap=%.3e "
                  "max_oracle_gap=%.3e violated=%s"
                  % (kind, lam_c, lam_star, lam_c_star_gap, max_gap, viol),
                  flush=True)
            if viol:
                failures.append(dict(
                    kind=kind, mode="cvxpy_assume_PSD",
                    mechanism=("cvxpy quad_form with assume_PSD=True on an "
                               "indefinite Q_lam = A - lam B solves a convex "
                               "relaxation the true problem does not have; the "
                               "returned point violates the oracle inequality "
                               "G_lam(x) <= F(lam) + eps"),
                    max_oracle_gap=float(max_gap),
                    lam_final_minus_lamstar=float(lam_c_star_gap),
                    lam_star=float(lam_star)))
        except Exception as exc:
            rows.append(dict(kind=kind, mode="cvxpy_assume_PSD",
                             error=repr(exc)))
            failures.append(dict(kind=kind, mode="cvxpy_assume_PSD",
                                 mechanism="cvxpy raised: " + repr(exc),
                                 lam_star=float(lam_star)))
            print("[%s] cvxpy assume_PSD raised: %r" % (kind, exc), flush=True)

        # --- mode (iii): single-start local SLSQP oracle ---
        try:
            def oracle_l(lam, _i=inst):
                return oracle_slsqp_local(_i, lam, l, u)
            lam_l, hist_l = dinkelbach(inst, lam0, oracle_l, max_iter=200,
                                       stop_tol=1e-14)
            gaps = []
            for (lam_k, x_k, lam_nx, Gx, _e) in hist_l:
                Fk, _ = F_val(inst, lam_k, l, u)
                gaps.append(Gx - Fk)
            max_gap = max(gaps)
            viol = max_gap > 1e-8 * (1 + abs(lam0))
            rows.append(dict(kind=kind, mode="slsqp_local_single_start",
                             delta=delta, M=M, lam_star=lam_star,
                             lam_final=lam_l,
                             lam_final_minus_lamstar=lam_l - lam_star,
                             max_oracle_gap=max_gap, n_iter=len(hist_l),
                             terminal_e=abs(lam_l - lam_star),
                             oracle_inequality_violated=bool(viol)))
            print("[%s] local SLSQP: lam_final=%.6f lam*=%.6f gap=%.3e "
                  "max_oracle_gap=%.3e violated=%s"
                  % (kind, lam_l, lam_star, lam_l - lam_star, max_gap, viol),
                  flush=True)
            if viol:
                failures.append(dict(
                    kind=kind, mode="slsqp_local_single_start",
                    mechanism=("single-start local SQP on a nonconvex QP can "
                               "return a non-global stationary point; the "
                               "oracle inequality fails"),
                    max_oracle_gap=float(max_gap),
                    lam_final_minus_lamstar=float(lam_l - lam_star),
                    lam_star=float(lam_star)))
        except Exception as exc:
            rows.append(dict(kind=kind, mode="slsqp_local_single_start",
                             error=repr(exc)))
            failures.append(dict(kind=kind, mode="slsqp_local_single_start",
                                 mechanism="SLSQP raised: " + repr(exc),
                                 lam_star=float(lam_star)))
            print("[%s] local SLSQP raised: %r" % (kind, exc), flush=True)

    # --- control (d): D vanishing on the box: hypothesis delta > 0 violated ---
    inst = make_nonconvex_instance("D_vanishing", n=n, seed=7)
    delta_d, M_d = denom_bounds(inst, l, u)
    lam0 = f_val(inst, np.full(n, 0.5))
    # lambda* by bisection still works (D > 0 on the region where f is finite)
    lam_star_d = lambda_star(inst, l, u)
    oracle = (lambda lam: oracle_exact(inst, lam, l, u))
    lam_fin, hist = dinkelbach(inst, lam0, oracle, max_iter=800, stop_tol=1e-14)
    lams = [lam0] + [h[2] for h in hist]
    errs = [x - lam_star_d for x in lams]
    rows.append(dict(kind="D_vanishing", mode="exact_global_enum",
                     delta=delta_d, M=M_d, lam_star=lam_star_d, lam0=lam0,
                     n_iter=len(hist), terminal_e=errs[-1],
                     monotone=bool(all(errs[k + 1] <= errs[k] + 1e-12
                                       for k in range(len(errs) - 1))),
                     note=("delta=0: hypothesis violated, rho=1, complexity "
                           "formula k >= (M/delta)log(...) is infinite; "
                           "iteration nevertheless converged monotonically, "
                           "no rate bound testable")))
    print("[D_vanishing] delta=%.3e M=%.3f lam*=%.6f terminal_e=%.2e iters=%d "
          "(hypothesis delta>0 violated; no rate guarantee)"
          % (delta_d, M_d, lam_star_d, errs[-1], len(hist)), flush=True)

    summary = dict(n_rows=len(rows), n_failed_paths=len(failures),
                   exact_enum_all_converged=all(
                       r.get("bound_ok", True) and r.get("rate_ok", True) for r in rows),
                   elapsed=time.time() - t0)
    out = dict(rows=rows, failed_paths=failures, summary=summary)
    print("\nSUMMARY:", json.dumps(summary, indent=1, default=float))
    print("saved:", dump("batch3.json", out))


# --------------------------------------------------------------------------
if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate":
        validate()
    elif cmd == "batch1":
        ns = [int(x) for x in sys.argv[2:]] or [2, 3, 4, 5]
        run_batch1(ns)
    elif cmd == "batch2":
        run_batch2()
    elif cmd == "batch3":
        run_batch3()
    else:
        raise SystemExit("unknown command " + cmd)
