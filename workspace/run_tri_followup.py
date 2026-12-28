"""Follow-up experiments for the certified-gap line (open items from last turn).

Part A: strict re-check of the F4 n=8 s=3 row where the triangle-strengthened
        SDP returned L_tri = 1.02e-06 > F(f*) = -8.5e-14 with status
        "optimal_inaccurate".  Re-solve with tighter solver settings.
Part B: does the triangle-inequality SDP close the certified gap for the
        rank-1 PSD (number partitioning) family F1?  Compute
            m(a)     = min{ a^T X a : X >= 0, diag X = 1 }
            m_tri(a) = same + triangle inequalities
        and compare with r^2, where r = min_x |a^T x|.
        Includes the explicit witness X = (n/(n-1)) I - (1/(n-1)) J for a = 1.
Part C: timing of the triangle SDP at n = 12, 14.

Numerical experiment only; no proof claim is made here.
"""
import json
import time

import numpy as np
import cvxpy as cp

import fqp_core as core


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def tri_constraints(X, n):
    """Triangle (metric) inequalities valid for X = x x^T, x in {-1,1}^n."""
    cons = []
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                xij, xjk, xik = X[i, j], X[j, k], X[i, k]
                cons += [
                    xij + xjk + xik >= -1,
                    xij - xjk - xik >= -1,
                    -xij + xjk - xik >= -1,
                    -xij - xjk + xik >= -1,
                ]
    return cons


def sdp_min(M, c, triangle=False, solver="CLARABEL", **kw):
    """min tr(M X) + c  s.t.  X >= 0, diag X = 1 (+ triangle inequalities)."""
    n = M.shape[0]
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    if triangle:
        cons += tri_constraints(X, n)
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) + c), cons)
    t0 = time.perf_counter()
    try:
        prob.solve(solver=solver, **kw)
    except Exception as e:  # noqa: BLE001
        return None, "fail:%r" % (e,), time.perf_counter() - t0
    t = time.perf_counter() - t0
    if X.value is None:
        return None, prob.status, t
    Xv = 0.5 * (X.value + X.value.T)
    return float(np.trace(M @ Xv) + c), prob.status, t


def sdp_min_aXa(a, triangle=False, solver="CLARABEL", **kw):
    """min a^T X a  s.t.  X >= 0, diag X = 1 (+ triangle inequalities)."""
    n = len(a)
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    if triangle:
        cons += tri_constraints(X, n)
    prob = cp.Problem(cp.Minimize(cp.quad_form(a, X)), cons)
    t0 = time.perf_counter()
    try:
        prob.solve(solver=solver, **kw)
    except Exception as e:  # noqa: BLE001
        return None, "fail:%r" % (e,), time.perf_counter() - t0
    t = time.perf_counter() - t0
    if X.value is None:
        return None, prob.status, t
    Xv = 0.5 * (X.value + X.value.T)
    return float(a @ Xv @ a), prob.status, t


def gen_f4(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2.0
    np.fill_diagonal(A, -rng.uniform(0.5, 2.0, size=n))
    B = rng.normal(size=(n, n))
    B = (B + B.T) / 2.0
    np.fill_diagonal(B, rng.uniform(0.5, 2.0, size=n))
    X = core.all_vertices(n)
    beta = float(max(1.0, -core.quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=0.0, beta=beta,
                kind="F4_diag_sign_only", seed=seed)


# --------------------------------------------------------------------------
# Part A: strict re-check of the F4 n=8 s=3 row
# --------------------------------------------------------------------------
def part_a():
    inst = gen_f4(8, 3)
    n = inst["n"]
    A, B = inst["A"], inst["B"]
    alpha, beta = inst["alpha"], inst["beta"]
    X = core.all_vertices(n)
    den = core.quad_vals(B, X) + beta
    num = core.quad_vals(A, X) + alpha
    fstar = float((num / den).min())
    d_min = float(den.min())
    M = A - fstar * B
    c = alpha - fstar * beta
    F_at = float(np.min(core.quad_vals(M, X) + c))

    out = dict(f_star=fstar, d_min=d_min, F_at_fstar=F_at)
    settings = [
        ("CLARABEL_default", "CLARABEL", {}),
        ("CLARABEL_tight", "CLARABEL",
         dict(tol_gap_abs=1e-10, tol_gap_rel=1e-10, tol_feas=1e-10)),
        ("SCS_eps1e-9", "SCS", dict(eps=1e-9, max_iters=200000)),
    ]
    for name, solver, kw in settings:
        Ls, st_s, t_s = sdp_min(M, c, triangle=False, solver=solver, **kw)
        Lt, st_t, t_t = sdp_min(M, c, triangle=True, solver=solver, **kw)
        out[name] = dict(
            L_shor=Ls, status_shor=st_s, t_shor=t_s,
            L_tri=Lt, status_tri=st_t, t_tri=t_t,
            tri_minus_F=(None if Lt is None else Lt - F_at),
            tri_valid=(None if Lt is None else bool(Lt <= F_at + 1e-9)),
        )
    return out


# --------------------------------------------------------------------------
# Part B: does the triangle SDP close the gap for F1 (rank-1 PSD)?
# --------------------------------------------------------------------------
def part_b():
    rows = []

    def add(tag, a):
        a = np.asarray(a, dtype=float)
        n = len(a)
        X = core.all_vertices(n)
        r = float(np.min(np.abs(X @ a)))
        m, st_m, t_m = sdp_min_aXa(a, triangle=False)
        mt, st_t, t_t = sdp_min_aXa(a, triangle=True)
        row = dict(tag=tag, n=n, a=[float(v) for v in a], r=r, r2=r * r,
                   m_shor=m, status_shor=st_m, t_shor=t_m,
                   m_tri=mt, status_tri=st_t, t_tri=t_t)
        if m is not None and mt is not None:
            row["gap_shor"] = (r * r - m) / (1.0 + r * r) ** 2
            row["gap_tri"] = (r * r - mt) / (1.0 + r * r) ** 2
            row["tri_helps"] = bool(mt > m + 1e-6)
            row["tri_closes"] = bool(abs(r * r - mt) <= 1e-6)
        rows.append(row)
        print(json.dumps(row))

    # (i) a = ones, n = 4..10  (explicit witness X = n/(n-1) I - 1/(n-1) J)
    for n in range(4, 11):
        add("ones_n%d" % n, np.ones(n))

    # (ii) random non-dominant a ~ U(0.5, 3)
    for n in (4, 6, 8, 10):
        rng = np.random.default_rng(700 + n)
        add("rand_nondom_n%d" % n, rng.uniform(0.5, 3.0, size=n))

    # (iii) dominant a = (10, 1, ..., 1)
    for n in (4, 6, 8):
        a = np.ones(n)
        a[0] = 10.0
        add("dominant_n%d" % n, a)

    # (iv) explicit witness check for a = ones, n = 5 and n = 7
    wit = {}
    for n in (5, 7):
        Xw = (n / (n - 1.0)) * np.eye(n) - (1.0 / (n - 1.0)) * np.ones((n, n))
        ev = np.linalg.eigvalsh(Xw)
        a = np.ones(n)
        # check triangle inequalities on the witness
        worst = np.inf
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    xij, xjk, xik = Xw[i, j], Xw[j, k], Xw[i, k]
                    worst = min(worst, xij + xjk + xik, xij - xjk - xik,
                                -xij + xjk - xik, -xij - xjk + xik)
        wit["n%d" % n] = dict(
            min_eig=float(ev.min()), diag_err=float(np.abs(np.diag(Xw) - 1).max()),
            aXa=float(a @ Xw @ a), worst_tri=float(worst),
            feasible=bool(ev.min() > -1e-12 and worst >= -1 - 1e-12),
        )
    return dict(rows=rows, witness=wit)


# --------------------------------------------------------------------------
# Part C: timing of the triangle SDP at n = 12, 14
# --------------------------------------------------------------------------
def part_c():
    out = []
    for n in (10, 12, 14):
        rng = np.random.default_rng(900 + n)
        a = rng.uniform(0.5, 3.0, size=n)
        m, st_m, t_m = sdp_min_aXa(a, triangle=False)
        mt, st_t, t_t = sdp_min_aXa(a, triangle=True)
        row = dict(n=n, n_triples=n * (n - 1) * (n - 2) // 6,
                   m_shor=m, status_shor=st_m, t_shor=t_m,
                   m_tri=mt, status_tri=st_t, t_tri=t_t,
                   ratio_time=(t_t / t_m if t_m > 0 else None))
        out.append(row)
        print(json.dumps(row))
    return out


def main():
    print("=== Part A: strict re-check F4 n=8 s=3 ===")
    a = part_a()
    print(json.dumps(a, indent=1))

    print("=== Part B: triangle SDP on F1 (rank-1 PSD) ===")
    b = part_b()

    print("=== Part C: timing ===")
    c = part_c()

    with open("results_tri_followup.json", "w") as fh:
        json.dump(dict(part_a=a, part_b=b, part_c=c), fh, indent=1)
    print("saved results_tri_followup.json")


if __name__ == "__main__":
    main()
