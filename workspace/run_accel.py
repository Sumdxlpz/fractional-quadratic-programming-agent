"""Acceleration / relative-error rule probe for the binary fractional QP.

Variants compared on the same instances (all with the same outer loop):
  V1  exact inner + absolute stopping            (baseline)
  V2  spectral+ls inner + absolute stopping      (current heuristic)
  V3  spectral+ls inner + relative lambda-change stopping
  V4  spectral+ls inner + damped update theta=0.5
  V5  relative inner tolerance: accept the cheap inner candidate if
      gap <= gamma * (-F(lam)), else escalate (exact)
  V6  relative inner tolerance with decreasing schedule gamma_k = 1/(k+2)

NOTE (fix from previous round): the maxcut instance now uses the CORRECTED
family A = +W (W >= 0 off-diagonal, zero diagonal), i.e. min x^T W x <=>
max-cut.  The old fqp_core.make_instance(kind="maxcut") used A = -W which is
degenerate (x = 1 trivially optimal, 1 iteration).

For every variant we record iterations, per-step objective values, inner
gaps, escalation counts, total time and the final gap to the brute-force
optimum.

Outputs: workspace/results_accel.json
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, make_instance,
                      inner_exact, inner_spectral, local_search)

HERE = os.path.dirname(os.path.abspath(__file__))


def gen_maxcut_fixed(n, seed):
    """Corrected max-cut family: A = +W, so min x^T A x <=> max cut."""
    rng = np.random.default_rng(seed)
    W = rng.uniform(0.0, 1.0, size=(n, n))
    W = (W + W.T) / 2.0
    np.fill_diagonal(W, 0.0)
    A = W
    S = rng.normal(size=(n, n))
    S = (S + S.T) / 2.0
    B = np.eye(n) + 0.1 * S
    alpha = float(rng.uniform(-1.0, 1.0))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta,
                kind="maxcut_fixed", seed=seed)


INSTANCES = [
    ("n6_random_s1", 6, 101, "random"),
    ("n6_random_s2", 6, 202, "random"),
    ("n8_random_s4", 8, 404, "random"),
    ("n8_random_s5", 8, 505, "random"),
    ("n8_maxcut_s6", 8, 606, "maxcut_fixed"),
    ("n10_random_s7", 10, 707, "random"),
]


def build_instance(name, n, seed, kind):
    if kind == "maxcut_fixed":
        return gen_maxcut_fixed(n, seed)
    return make_instance(n, seed, kind)


def run_variant(inst, variant, max_iter=40, tol=1e-9, gamma=0.5, theta=0.5,
                tol_rel=1e-6):
    n = inst["n"]
    A = np.asarray(inst["A"], dtype=float)
    B = np.asarray(inst["B"], dtype=float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = all_vertices(n)

    def f(x):
        return float((x @ A @ x + alpha) / (x @ B @ x + beta))

    lam = f(np.ones(n))
    traj = []
    escalations = 0
    t0 = time.perf_counter()
    stop = "max_iter"
    for k in range(max_iter):
        M = A - lam * B
        c = alpha - lam * beta
        F_exact = float(np.min(quad_vals(M, X) + c))
        t_in = time.perf_counter()
        if variant == "V1":
            x, gval, info = inner_exact(M, c, X)
        else:
            x, gval, info = inner_spectral(M, c, X, refine=True)
            if variant in ("V5", "V6"):
                g = gamma if variant == "V5" else 1.0 / (k + 2.0)
                gap_now = gval - F_exact
                if gap_now > g * max(-F_exact, 0.0):
                    escalations += 1
                    x, gval, info = inner_exact(M, c, X)
        t_in = time.perf_counter() - t_in
        gap = float(gval - F_exact)
        fx = f(x)
        traj.append(dict(k=k, lam=float(lam), f_x=float(fx), g_val=float(gval),
                         F_exact=float(F_exact), gap=gap, t_inner=t_in))
        if gval >= -tol:
            stop = "g_val>=-tol"
            break
        if variant == "V3" and abs(fx - lam) <= tol_rel * max(1.0, abs(lam)):
            stop = "rel_lambda_change"
            break
        lam_new = fx if variant != "V4" else lam + theta * (fx - lam)
        if abs(lam_new - lam) <= 1e-12:
            stop = "lambda_stagnation"
            break
        lam = lam_new
    total_t = time.perf_counter() - t0
    true_opt, _, _ = exact_optimum(inst)
    final_f = traj[-1]["f_x"]
    return dict(
        variant=variant,
        iterations=len(traj),
        total_time=total_t,
        final_f=float(final_f),
        true_opt_f=float(true_opt),
        final_gap_to_opt=float(final_f - true_opt),
        max_inner_gap=float(max(t["gap"] for t in traj)),
        all_inner_ok=bool(all(t["gap"] <= 1e-6 for t in traj)),
        escalations=escalations,
        stop_reason=stop,
        f_trajectory=[t["f_x"] for t in traj],
        lam_trajectory=[t["lam"] for t in traj],
        gap_trajectory=[t["gap"] for t in traj],
    )


def main():
    variants = ["V1", "V2", "V3", "V4", "V5", "V6"]
    out = {"instances": [], "meta": {"variants": variants,
                                     "maxcut_family": "A=+W (corrected)"}}
    for name, n, seed, kind in INSTANCES:
        inst = build_instance(name, n, seed, kind)
        rec = {"name": name, "n": n, "seed": seed, "kind": kind, "variants": {}}
        print("=" * 78)
        print(f"instance {name} n={n} kind={kind}")
        for v in variants:
            try:
                r = run_variant(inst, v)
                r["error"] = None
            except Exception as e:
                r = {"error": repr(e)}
            rec["variants"][v] = r
            if r.get("error"):
                print(f"  {v}: ERROR {r['error']}")
            else:
                print(f"  {v}: it={r['iterations']:2d} final_f={r['final_f']:.6f} "
                      f"gap_opt={r['final_gap_to_opt']:.3e} "
                      f"max_inner_gap={r['max_inner_gap']:.3e} "
                      f"esc={r['escalations']} time={r['total_time']:.4f}s "
                      f"stop={r['stop_reason']}")
        out["instances"].append(rec)
    path = os.path.join(HERE, "results_accel.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
