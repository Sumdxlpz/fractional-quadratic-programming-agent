"""Task 2 of next_prompt2.md: relative-tolerance rules with an EXPENSIVE inner solver.

Earlier (run_accel.py) the inner solver was exact enumeration (0.0001-0.0015 s),
so relative-tolerance rules had nothing to save.  Here the inner solver is the
SDP relaxation + rounding + 1-flip local search (inner_sdp, refine=True), which
costs ~10-500 ms per call at n=10-12.

Key point: the earlier V5/V6 needed F(lambda) (brute force) to decide whether to
escalate.  Here we use a COMPUTABLE surrogate.  With
    L(lam) = SDP bound <= F(lam) <= g(x_hat),
we have  gap = g(x_hat) - F(lam) <= g(x_hat) - L(lam) =: gap_hat,
so the rule  "accept if gap_hat <= gamma * max(-L(lam), 0)"  is implementable
without enumeration.  Escalation to the exact inner solver happens only when
the rule fails.

Variants (all with the same outer Dinkelbach loop, max_iter=30, tol=1e-9):
  V1 exact inner, absolute stop                       (baseline)
  V2 SDP inner, absolute inner tolerance 1e-6
  V3 SDP inner, relative tolerance gamma=0.5 + escalation to exact
  V4 SDP inner, decreasing schedule gamma_k = 1/(k+2) + escalation
  V5 SDP inner, no escalation (pure SDP, for reference)

Diagnostics are always measured against the EXACT F(lam) (brute force), which
is only used for reporting, never for the decisions in V3/V4.

Outputs: workspace/results_accel_expensive.json
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, inner_exact, inner_sdp

HERE = os.path.dirname(os.path.abspath(__file__))


def make_inst(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta)


def sdp_inner(M, c, X, n_samples=200, seed=0):
    return inner_sdp(M, c, X, n_samples=n_samples, seed=seed, refine=True)


def run_variant(inst, variant, max_iter=30, tol=1e-9, eps_inner=1e-6,
                gamma=0.5, n_samples=200):
    n = inst["n"]
    A = np.asarray(inst["A"], float)
    B = np.asarray(inst["B"], float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = all_vertices(n)

    def f(x):
        return float((x @ A @ x + alpha) / (x @ B @ x + beta))

    lam = f(np.ones(n))
    rows = []
    t0 = time.perf_counter()
    escalations = 0
    sdp_calls = 0
    exact_calls = 0
    stop_reason = "max_iter"
    for k in range(max_iter):
        M = A - lam * B
        c = alpha - lam * beta
        F_exact = float(np.min(quad_vals(M, X) + c))   # reporting only
        if variant == "V1":
            x, gval, info = inner_exact(M, c, X)
            exact_calls += 1
            L = None
        else:
            x, gval, info = sdp_inner(M, c, X, n_samples=n_samples, seed=0)
            sdp_calls += 1
            L = info.get("sdp_bound")
            if variant in ("V3", "V4"):
                g = gamma if variant == "V3" else 1.0 / (k + 2.0)
                gap_hat = float(gval - L) if L is not None else np.inf
                thresh = g * max(-float(L), 0.0) if L is not None else 0.0
                if gap_hat > thresh:
                    x, gval, info2 = inner_exact(M, c, X)
                    exact_calls += 1
                    escalations += 1
                    info = dict(info); info["escalated"] = True
        gap = float(gval - F_exact)
        fx = f(x)
        rows.append(dict(k=k, lam=lam, f_x=fx, g_val=float(gval),
                         F_exact=F_exact, gap=gap,
                         inner_ok=bool(gap <= eps_inner),
                         L=(None if L is None else float(L)),
                         sdp_status=info.get("sdp_status")))
        if gval >= -tol:
            stop_reason = "g_val >= -tol"
            break
        if abs(fx - lam) <= 1e-12:
            stop_reason = "lambda_stagnation"
            break
        lam = fx
    total_t = time.perf_counter() - t0
    true_opt, _, _ = exact_optimum(inst)
    final_f = rows[-1]["f_x"]
    return dict(variant=variant, n=n, iterations=len(rows),
                total_time=total_t, final_f=final_f, true_opt_f=true_opt,
                final_gap_to_opt=float(final_f - true_opt),
                all_inner_ok=bool(all(r["inner_ok"] for r in rows)),
                max_inner_gap=float(max(r["gap"] for r in rows)),
                escalations=escalations, sdp_calls=sdp_calls,
                exact_calls=exact_calls, stop_reason=stop_reason,
                rows=rows)


def main():
    out = []
    for n, seed in [(10, 11), (10, 22), (12, 11), (12, 22)]:
        inst = make_inst(n, seed)
        print(f"\n=== n={n} seed={seed} ===")
        for variant in ["V1", "V2", "V3", "V4", "V5"]:
            r = run_variant(inst, variant)
            r["seed"] = seed
            out.append(r)
            print(f"{variant}: it={r['iterations']} t={r['total_time']:.4f}s "
                  f"final_gap_opt={r['final_gap_to_opt']:.3e} "
                  f"inner_ok={r['all_inner_ok']} max_gap={r['max_inner_gap']:.3e} "
                  f"esc={r['escalations']} sdp={r['sdp_calls']} "
                  f"exact={r['exact_calls']} stop={r['stop_reason']}")

    path = os.path.join(HERE, "results_accel_expensive.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
