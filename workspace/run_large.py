"""Larger-dimension probe: exact Dinkelbach baseline for n = 10..14,
plus heuristic inner solvers at n = 10.

Records iterations, per-step objective values, inner gaps, wall-clock time
and the final gap to the brute-force optimum.

Outputs: workspace/results_large.json
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, make_instance,
                      dinkelbach, inner_exact, inner_spectral, inner_sdp,
                      inner_cont)

HERE = os.path.dirname(os.path.abspath(__file__))

SOLVERS = {
    "exact": inner_exact,
    "spectral": lambda M, c, X: inner_spectral(M, c, X, refine=False),
    "spectral+ls": lambda M, c, X: inner_spectral(M, c, X, refine=True),
    "sdp": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=False),
    "sdp+ls": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=True),
    "cont": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=False),
    "cont+ls": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=True),
}


def part_exact_scaling():
    rows = []
    for n in [10, 12, 14]:
        for seed in [11, 22, 33]:
            inst = make_instance(n, 2000 + 13 * seed + n, "random")
            t0 = time.perf_counter()
            out = dinkelbach(inst, inner_exact, max_iter=50, tol=1e-9)
            wall = time.perf_counter() - t0
            row = dict(n=n, seed=seed, iterations=out["iterations"],
                       total_time=out["total_time"], wall_time=wall,
                       final_f=out["final_f"], true_opt_f=out["true_opt_f"],
                       final_gap_to_opt=out["final_gap_to_opt"],
                       max_inner_gap=out["max_inner_gap"],
                       stop_reason=out["stop_reason"],
                       f_trajectory=[t["f_x"] for t in out["trajectory"]],
                       lam_trajectory=[t["lam"] for t in out["trajectory"]])
            rows.append(row)
            print(f"exact n={n:2d} seed={seed:2d} it={out['iterations']:2d} "
                  f"final_f={out['final_f']:.6f} gap_opt={out['final_gap_to_opt']:.3e} "
                  f"time={out['total_time']:.4f}s stop={out['stop_reason']}")
    return rows


def part_heuristics_n10():
    recs = []
    for seed in [11, 22]:
        inst = make_instance(10, 3000 + seed, "random")
        rec = dict(n=10, seed=seed, solvers={})
        print("=" * 78)
        print(f"n=10 random seed={seed}")
        for sname, solver in SOLVERS.items():
            t0 = time.perf_counter()
            try:
                out = dinkelbach(inst, solver, max_iter=30, tol=1e-9, eps_inner=1e-6)
                rec["solvers"][sname] = dict(
                    iterations=out["iterations"],
                    total_time=out["total_time"],
                    final_f=out["final_f"],
                    true_opt_f=out["true_opt_f"],
                    final_gap_to_opt=out["final_gap_to_opt"],
                    all_inner_ok=out["all_inner_ok"],
                    max_inner_gap=out["max_inner_gap"],
                    stop_reason=out["stop_reason"],
                    f_trajectory=[t["f_x"] for t in out["trajectory"]],
                    gap_trajectory=[t["gap"] for t in out["trajectory"]],
                )
                o = rec["solvers"][sname]
                print(f"  {sname:12s} it={o['iterations']:2d} final_f={o['final_f']:.6f} "
                      f"gap_opt={o['final_gap_to_opt']:.3e} inner_ok={o['all_inner_ok']} "
                      f"max_inner_gap={o['max_inner_gap']:.3e} time={o['total_time']:.4f}s")
            except Exception as e:
                rec["solvers"][sname] = dict(error=repr(e))
                print(f"  {sname:12s} ERROR {e!r}")
        recs.append(rec)
    return recs


def main():
    out = {"exact_scaling": part_exact_scaling(),
           "heuristics_n10": part_heuristics_n10()}
    path = os.path.join(HERE, "results_large.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
