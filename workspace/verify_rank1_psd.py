"""Audit of the rank-1 PSD proposition (Shor relaxation exact iff dominant).

Proposition P.  Let a in R^n, A = B = a a^T, alpha = 0, beta = 1.  Then
  (i)   f(x) = (a^T x)^2 / ((a^T x)^2 + 1) is strictly increasing in (a^T x)^2,
        so f* = r^2/(1+r^2) with r = min_x |a^T x|  (number partitioning);
  (ii)  m(a) := min{ a^T X a : X >= 0, diag X = 1 }
              = ( max_i |a_i| - sum_{j != i} |a_j| )_+^2 ;
  (iii) L(f*) = (1 - f*) m(a) - f* = (m(a) - r^2)/(1 + r^2) <= 0 ;
  (iv)  d_min = 1 + r^2, so the Theorem-A certified gap is
              |L(f*)| / d_min = (r^2 - m(a)) / (1 + r^2)^2 ;
  (v)   hence the Shor relaxation is exact (gap 0) iff the polygon inequality is
        violated (a dominant coordinate), in which case r = max|a_i| - sum_{j!=i}|a_j|
        and x = sign(a) is optimal; otherwise m(a) = 0 and the certified gap is
        r^2/(1+r^2)^2 = f*/(1+r^2), i.e. the relaxation adds nothing.

Outputs: workspace/results_rank1_psd.json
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


def polygon(a):
    aa = np.abs(a)
    imax = int(np.argmax(aa))
    rest = float(np.sum(aa) - aa[imax])
    return max(0.0, float(aa[imax]) - rest) ** 2, float(aa[imax]) - rest


def main():
    rng = np.random.default_rng(101)
    rows = []
    for n in [4, 6, 8, 10]:
        for trial in range(6):
            dominant = (trial % 2 == 0)
            a = rng.uniform(0.5, 1.5, size=n) * rng.choice([-1.0, 1.0], size=n)
            if dominant:
                a[0] = float(np.sum(np.abs(a[1:])) + rng.uniform(0.2, 1.5))
            X = all_vertices(n)
            r = float(np.min(np.abs(X @ a)))
            A = np.outer(a, a)
            inst = dict(n=n, A=A, B=A.copy(), alpha=0.0, beta=1.0)
            fstar, xstar, _ = exact_optimum(inst)
            m, st = sdp_min_aXa(a)
            m_pred, greedy = polygon(a)
            f_pred = r ** 2 / (1.0 + r ** 2)
            L_pred = (1.0 - fstar) * m - fstar
            d_min = 1.0 + r ** 2
            gap_pred = (r ** 2 - m) / (1.0 + r ** 2) ** 2
            gap_actual = abs(L_pred) / d_min
            xs = np.where(a >= 0.0, 1.0, -1.0)
            fs = float((xs @ A @ xs) / (xs @ A @ xs + 1.0))
            rows.append(dict(
                n=n, trial=trial, dominant=dominant,
                r=r, r_greedy=greedy,
                r_eq_greedy=bool(abs(r - max(0.0, greedy)) < 1e-9),
                f_star=fstar, f_pred=f_pred, f_err=abs(fstar - f_pred),
                m=m, m_pred=m_pred, m_err=abs(m - m_pred),
                L_at_fstar=L_pred, d_min=d_min,
                gap_pred=gap_pred, gap_actual=gap_actual,
                gap_err=abs(gap_pred - gap_actual),
                gap_is_zero=bool(abs(gap_actual) < 1e-7),
                sign_a_optimal=bool(fs <= fstar + 1e-12),
                status=st,
            ))
    for r in rows:
        print(f"n={r['n']:2d} t={r['trial']} dom={str(r['dominant']):5s} "
              f"r={r['r']:.4f} r==greedy={r['r_eq_greedy']} "
              f"f_err={r['f_err']:.1e} m={r['m']:.4f} m_err={r['m_err']:.1e} "
              f"gap={r['gap_actual']:.6f} gap_err={r['gap_err']:.1e} "
              f"gap0={r['gap_is_zero']} sign_a_opt={r['sign_a_optimal']}")
    # summary of the dichotomy
    dom = [r for r in rows if r["dominant"]]
    non = [r for r in rows if not r["dominant"]]
    summary = dict(
        n_rows=len(rows),
        max_f_err=max(r["f_err"] for r in rows),
        max_m_err=max(r["m_err"] for r in rows),
        max_gap_err=max(r["gap_err"] for r in rows),
        dominant_all_gap_zero=all(r["gap_is_zero"] for r in dom),
        dominant_all_r_eq_greedy=all(r["r_eq_greedy"] for r in dom),
        dominant_all_sign_a_opt=all(r["sign_a_optimal"] for r in dom),
        nondominant_all_gap_positive=all(not r["gap_is_zero"] for r in non),
        nondominant_all_m_zero=all(r["m"] < 1e-7 for r in non),
    )
    print("\nSUMMARY:", json.dumps(summary, indent=1))
    path = os.path.join(HERE, "results_rank1_psd.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)
    print("Saved:", path)


if __name__ == "__main__":
    main()
