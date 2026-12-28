"""Pilot experiment 1: exact Dinkelbach baseline + heuristic inner solvers.

Run:  python workspace/run_pilot.py
Outputs: workspace/results_pilot.json  (full trajectories)
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (make_instance, exact_optimum, dinkelbach,
                      inner_exact, inner_spectral, inner_sdp, inner_cont,
                      all_vertices, quad_vals)

HERE = os.path.dirname(os.path.abspath(__file__))

INSTANCES = [
    ("n6_random_s1", 6, 101, "random"),
    ("n6_random_s2", 6, 202, "random"),
    ("n6_maxcut_s3", 6, 303, "maxcut"),
    ("n8_random_s4", 8, 404, "random"),
    ("n8_random_s5", 8, 505, "random"),
    ("n8_maxcut_s6", 8, 606, "maxcut"),
]

SOLVERS = {
    "exact": inner_exact,
    "spectral": lambda M, c, X: inner_spectral(M, c, X, refine=False),
    "spectral+ls": lambda M, c, X: inner_spectral(M, c, X, refine=True),
    "sdp": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=False),
    "sdp+ls": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=True),
    "cont": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=False),
    "cont+ls": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=True),
}


def main():
    results = {"instances": [], "meta": {"n_instances": len(INSTANCES),
                                         "solvers": list(SOLVERS.keys())}}
    for name, n, seed, kind in INSTANCES:
        inst = make_instance(n, seed, kind)
        X = all_vertices(n)
        bmin = float(quad_vals(inst["B"], X).min())
        opt_f, opt_x, _ = exact_optimum(inst)
        rec = {
            "name": name, "n": n, "seed": seed, "kind": kind,
            "alpha": inst["alpha"], "beta": inst["beta"],
            "min_denominator": float(bmin + inst["beta"]),
            "true_opt_f": opt_f,
            "true_opt_x": [float(v) for v in opt_x],
            "solvers": {},
        }
        print("=" * 78)
        print(f"instance {name}: n={n} kind={kind} alpha={inst['alpha']:.4f} "
              f"beta={inst['beta']:.4f} min_denom={bmin + inst['beta']:.4f} "
              f"true_opt_f={opt_f:.6f}")
        for sname, solver in SOLVERS.items():
            t0 = time.perf_counter()
            try:
                out = dinkelbach(inst, solver, max_iter=30, tol=1e-9, eps_inner=1e-6)
                out["error"] = None
            except Exception as e:
                out = {"error": repr(e), "iterations": None, "total_time": time.perf_counter() - t0}
            rec["solvers"][sname] = out
            if out.get("error"):
                print(f"  {sname:12s} ERROR {out['error']}")
            else:
                print(f"  {sname:12s} iters={out['iterations']:2d} "
                      f"final_f={out['final_f']:.6f} gap_to_opt={out['final_gap_to_opt']:.3e} "
                      f"all_inner_ok={out['all_inner_ok']} max_inner_gap={out['max_inner_gap']:.3e} "
                      f"time={out['total_time']:.4f}s stop={out['stop_reason']}")
        results["instances"].append(rec)

    out_path = os.path.join(HERE, "results_pilot.json")
    with open(out_path, "w") as fh:
        json.dump(results, fh, indent=1)
    print("\nSaved:", out_path)


if __name__ == "__main__":
    main()
