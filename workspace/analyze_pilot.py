"""Analyze workspace/results_pilot.json: SDP statuses, integrality gaps, trajectories."""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import make_instance, all_vertices, quad_vals

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(HERE, "results_pilot.json")) as fh:
        R = json.load(fh)
    print("instances:", len(R["instances"]), "solvers:", R["meta"]["solvers"])
    for rec in R["instances"]:
        inst = make_instance(rec["n"], rec["seed"], rec["kind"])
        n = rec["n"]
        one = np.ones(n)
        f1 = float((one @ inst["A"] @ one + inst["alpha"]) /
                   (one @ inst["B"] @ one + inst["beta"]))
        lam = rec["true_opt_f"]
        M = inst["A"] - lam * inst["B"]
        off = M - np.diag(np.diag(M))
        print("=" * 78)
        print(f"{rec['name']}: n={n} kind={rec['kind']} true_opt_f={rec['true_opt_f']:.6f} "
              f"f(1)={f1:.6f} x=1_optimal={abs(f1 - rec['true_opt_f']) < 1e-9}")
        print(f"   at lam*: off-diag of M=A-lam*B: max={off.max():.4f} min={off.min():.4f} "
              f"all_offdiag<=0={bool(off.max() <= 1e-12)}")
        for sname, out in rec["solvers"].items():
            if out.get("error"):
                print(f"   {sname:12s} ERROR {out['error']}")
                continue
            traj = out["trajectory"]
            gaps = [round(t["gap"], 4) for t in traj]
            fx = [round(t["f_x"], 4) for t in traj]
            extra = ""
            st = [t["info"].get("sdp_status") for t in traj if "sdp_status" in t["info"]]
            if st:
                extra += f" sdp_status={st}"
            sub = [t for t in traj if "sdp_bound" in t["info"]]
            if sub:
                ig = [round(t["F_exact"] - t["info"]["sdp_bound"], 4) for t in sub]
                extra += f" sdp_integrality_gap={ig}"
            print(f"   {sname:12s} it={out['iterations']} f={out['final_f']:.6f} "
                  f"gap_opt={out['final_gap_to_opt']:.3e} inner_ok={out['all_inner_ok']} "
                  f"max_inner_gap={out['max_inner_gap']:.3e} t={out['total_time']:.4f} "
                  f"stop={out['stop_reason']}")
            print(f"       f_x={fx} inner_gap={gaps}{extra}")


if __name__ == "__main__":
    main()
