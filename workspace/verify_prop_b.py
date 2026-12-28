"""Audit of the polygon-inequality branch and of the rank-1 / diagonal-sign lemma.

Part 1 (A1, nonzero branch).  For a in R^n,
    m(a) := min{ a^T X a : X >= 0, diag(X) = 1 }
          = ( max_i |a_i| - sum_{j != i} |a_j| )_+^2 .
The earlier audit (verify_rank_analytic.py) only exercised the branch where the
polygon inequality holds (m = 0).  Here we force a dominant coordinate so that
m > 0, and also allow negative entries so that |a_i| matters.

Part 2 (F1 family with dominant coordinate).  A = B = a a^T, alpha = 0, beta = 1.
    f(x) = (a^T x)^2 / ((a^T x)^2 + 1),  f* = r^2/(1+r^2),  r = min_x |a^T x|,
    L(f*) = (1 - f*) * m(a) - f*,   d_min = 1 + r^2,
    certified lower bound (Theorem A) = f* + L(f*)/d_min,
    certified gap = |L(f*)| / d_min.
Prediction: the certified gap shrinks as m(a) grows, and vanishes iff m(a) = r^2.

Part 3 (Lemma C).  If A is symmetric with rank(A) <= 1 and A_ii <= 0 for all i,
then A = -v v^T for some v (i.e. A is negative semidefinite).  If in addition B
is diagonal with B_ii >= 0 and x^T B x + beta > 0 on {-1,1}^n, then x = sign(v)
is a global minimizer of f.

Outputs: workspace/results_prop_b.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_min_aXa(a):
    import cvxpy as cp
    n = len(a)
    Xv = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize(cp.quad_form(a, Xv)),
                      [Xv >> 0, cp.diag(Xv) == 1])
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.SCS)
    if Xv.value is None:
        return None, prob.status
    return float(a @ Xv.value @ a), prob.status


def polygon_formula(a):
    aa = np.abs(a)
    imax = int(np.argmax(aa))
    rest = float(np.sum(aa) - aa[imax])
    return max(0.0, float(aa[imax]) - rest) ** 2


def part1():
    rows = []
    rng = np.random.default_rng(11)
    for n in [4, 6, 8]:
        for trial in range(4):
            # dominant coordinate -> polygon inequality violated -> m > 0
            a = rng.uniform(0.5, 1.0, size=n)
            a[0] = float(np.sum(a[1:]) + rng.uniform(0.5, 2.0))
            val, st = sdp_min_aXa(a)
            pred = polygon_formula(a)
            rows.append(dict(n=n, trial=trial, kind="dominant", sdp=val,
                             pred=pred, abs_err=abs(val - pred), status=st,
                             polygon_ok=bool(pred == 0.0)))
        for trial in range(4):
            # mixed signs, dominant magnitude
            a = rng.uniform(0.5, 1.0, size=n) * rng.choice([-1.0, 1.0], size=n)
            a[0] = float(np.sum(np.abs(a[1:])) + rng.uniform(0.5, 2.0))
            val, st = sdp_min_aXa(a)
            pred = polygon_formula(a)
            rows.append(dict(n=n, trial=trial, kind="mixed_sign", sdp=val,
                             pred=pred, abs_err=abs(val - pred), status=st,
                             polygon_ok=bool(pred == 0.0)))
    return rows


def part2():
    rows = []
    rng = np.random.default_rng(23)
    for n in [6, 8, 10]:
        for trial in range(3):
            a = rng.uniform(0.5, 1.0, size=n)
            a[0] = float(np.sum(a[1:]) + rng.uniform(0.5, 2.0))
            X = all_vertices(n)
            r = float(np.min(np.abs(X @ a)))
            A = np.outer(a, a)
            inst = dict(n=n, A=A, B=A.copy(), alpha=0.0, beta=1.0)
            fstar, _, _ = exact_optimum(inst)
            m, st = sdp_min_aXa(a)
            L_pred = (1.0 - fstar) * m - fstar
            d_min = 1.0 + r ** 2
            cert_lo = fstar + L_pred / d_min
            gap = abs(L_pred) / d_min
            rows.append(dict(n=n, trial=trial, r=r, f_star=fstar,
                             f_pred=r ** 2 / (1.0 + r ** 2),
                             f_err=abs(fstar - r ** 2 / (1.0 + r ** 2)),
                             m=m, m_pred=polygon_formula(a),
                             m_err=abs(m - polygon_formula(a)),
                             L_at_fstar=L_pred, d_min=d_min,
                             cert_lo=cert_lo, cert_gap=gap,
                             gap_le_fstar=bool(gap <= fstar + 1e-12),
                             m_equals_r2=bool(abs(m - r ** 2) < 1e-9),
                             status=st))
    return rows


def part3():
    rows = []
    rng = np.random.default_rng(31)
    # (a) rank-1 symmetric with A_ii <= 0 must be NSD
    for n in [4, 6, 8]:
        for trial in range(5):
            v = rng.normal(size=n)
            A = -np.outer(v, v)
            ev = np.linalg.eigvalsh(A)
            rows.append(dict(check="rank1_diag_neg_is_nsd", n=n, trial=trial,
                             max_eig=float(ev.max()),
                             diag_max=float(np.max(np.diag(A))),
                             is_nsd=bool(ev.max() <= 1e-12)))
    # (b) Lemma C: A = -v v^T, B diagonal >= 0, x = sign(v) optimal
    for n in [6, 8, 10]:
        for trial in range(4):
            v = rng.normal(size=n)
            A = -np.outer(v, v)
            d = rng.uniform(0.0, 2.0, size=n)
            B = np.diag(d)
            alpha = float(rng.uniform(-1.0, 1.0))
            X = all_vertices(n)
            bvals = quad_vals(B, X)
            beta = float(max(1.0, -bvals.min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=alpha, beta=beta)
            fstar, xstar, _ = exact_optimum(inst)
            xs = np.where(v >= 0.0, 1.0, -1.0)
            fs = float((xs @ A @ xs + alpha) / (xs @ B @ xs + beta))
            rows.append(dict(check="lemma_C", n=n, trial=trial,
                             f_star=fstar, f_sign_v=fs,
                             gap=abs(fs - fstar),
                             sign_v_optimal=bool(fs <= fstar + 1e-12)))
    return rows


def main():
    p1 = part1()
    p2 = part2()
    p3 = part3()
    print("--- Part 1: polygon formula, nonzero branch ---")
    for r in p1:
        print(f"n={r['n']} {r['kind']:10s} t={r['trial']} sdp={r['sdp']:.6f} "
              f"pred={r['pred']:.6f} err={r['abs_err']:.2e} "
              f"polygon_ok={r['polygon_ok']}")
    print("\n--- Part 2: F1 with dominant coordinate ---")
    for r in p2:
        print(f"n={r['n']} t={r['trial']} r={r['r']:.4f} f*={r['f_star']:.6f} "
              f"f_err={r['f_err']:.2e} m={r['m']:.6f} m_err={r['m_err']:.2e} "
              f"L={r['L_at_fstar']:+.6f} cert_gap={r['cert_gap']:.6f} "
              f"gap<=f*={r['gap_le_fstar']} m==r^2={r['m_equals_r2']}")
    print("\n--- Part 3: rank-1 / diagonal-sign lemma ---")
    for r in p3:
        if r["check"] == "rank1_diag_neg_is_nsd":
            print(f"n={r['n']} t={r['trial']} max_eig={r['max_eig']:+.2e} "
                  f"diag_max={r['diag_max']:+.2e} is_nsd={r['is_nsd']}")
        else:
            print(f"n={r['n']} t={r['trial']} f*={r['f_star']:.6f} "
                  f"f(sign v)={r['f_sign_v']:.6f} gap={r['gap']:.2e} "
                  f"sign_v_optimal={r['sign_v_optimal']}")
    path = os.path.join(HERE, "results_prop_b.json")
    with open(path, "w") as fh:
        json.dump(dict(part1=p1, part2=p2, part3=p3), fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
