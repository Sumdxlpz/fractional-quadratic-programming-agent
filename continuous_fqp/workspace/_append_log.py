"""Append 4 failed_path records + 1 research_note (Batch-2 rerun) to
memory/research_log.jsonl and memory/research_log.md.

Idempotent: a record is skipped if a record with the same title already exists.
"""

import datetime
import io
import json
import os
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG_JSONL = os.path.join(ROOT, "memory", "research_log.jsonl")
LOG_MD = os.path.join(ROOT, "memory", "research_log.md")

SESSION = "session-65224bed54"
ROUND = "sessions/session-65224bed54/turns/round-bdc2bffd4689.json.gz"
SOURCE_REFS = [
    ROUND,
    "sessions/session-65224bed54/messages.jsonl",
    "sessions/session-65224bed54/tool_events.jsonl",
]

NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

RECORDS = [
    {
        "type": "failed_path",
        "title": "delta=0 D_vanishing control: ZeroDivisionError in lambda* corner bracketing (hypothesis violation, not algorithmic failure)",
        "content": (
            "Attempted route: compute the upper bracket of lambda* in `lambda_star` of "
            "workspace/exp_dinkelbach_ext.py as the minimum of f = N/D over the 2^n box corners. "
            "Failure: on the Batch-3 control (d) D_vanishing (B = I, b = 0, beta = 0, so D(x) = ||x||^2 "
            "on [0,1]^n and delta = 0), the corner x = 0 has D(0) = 0, so f(0) = alpha/0 is undefined and "
            "the run aborted with ZeroDivisionError at line 137 (`hi = min(hi, f_val(inst, np.array(bits)))`), "
            "called from run_batch3. The three main nonconvex kinds had already completed, so the crash was "
            "confined to the control. "
            "Mechanism and classification: this is a hypothesis violation (the verified theorem requires "
            "0 < delta <= D(x) <= M on S), not an algorithmic failure of Dinkelbach and not a counterexample "
            "to the verified theorem. With delta = 0 one has rho = 1 - delta/M = 1, so the complexity bound "
            "k >= (M/delta) log(...) is vacuous. "
            "Repair applied: workspace/_patch_ext2.py replaced the corner loop by one that skips corners with "
            "D_val(inst, x_c) <= 0.0 before updating hi; this is a no-op for every instance with delta > 0. "
            "After the repair the control ran and converged monotonically in 6 iterations to machine precision "
            "(lambda* = 0.692054, terminal_e = -1.11e-16), an observation of robust behaviour outside the "
            "theorem's assumptions. "
            "Lesson: delta > 0 is needed not only for the rate proof but also for numerically bracketing lambda*; "
            "delta = 0 rows must be recorded separately from algorithmic failures."
        ),
    },
    {
        "type": "failed_path",
        "title": "Batch-2 inv_ok compared against nominal eps/delta instead of the realised eps_max/delta",
        "content": (
            "Attempted checking route: in run_batch2 of workspace/exp_dinkelbach_ext.py, the pass/fail booleans "
            "`bound_ok` and `inv_ok` compared the iterate errors errs[k] against the NOMINAL floor "
            "floor_th = eps/delta, while the certified bisected-ray eps-oracle actually runs at cap = 0.9*eps and "
            "realises a step-dependent suboptimality eps_k <= eps with eps_max = max_k eps_k. "
            "Failure: rows whose realised error approached the realised floor eps_max/delta could report "
            "inv_ok = False even though the verified recursion holds with the running maximum eps_bar_k "
            "(equivalently with the certified bound -F(lambda_k)/delta). The row dict already computed "
            "floor_meas = eps_max/delta and ratio_median_over_realised_floor, but the booleans did not use them. "
            "Mechanism: check-side bookkeeping mismatch (nominal versus realised oracle accuracy), not an "
            "experimental counterexample to the verified recursion. The invariant itself is the second branch of "
            "the verified positive-part contraction: with d_k := D(x_k) in [delta, M], "
            "e_{k+1} <= e_k(1 - delta/d_k) + eps/d_k, so e_k <= eps/delta implies e_{k+1} <= eps/delta; it uses "
            "only d_k >= delta > 0 and no convexity. "
            "Repair applied: workspace/_patch_b2.py rewrote the booleans to use floor_meas = eps_max/delta and "
            "replaced the blanket assertion errs[k] <= floor for all k >= 1 by forward invariance from the first "
            "index k_floor with errs[k_floor] <= floor_meas + tol, recording k_floor in the row. "
            "Lesson: any floor comparison must use the eps actually realised on that row (the running maximum "
            "eps_bar_k, or the certified -F(lambda_k)/delta), never a nominal or auxiliary value."
        ),
    },
    {
        "type": "failed_path",
        "title": "cvxpy assume_PSD=True on indefinite Q_lambda: SolverError(OSQPException(4)) rather than a silently wrong point",
        "content": (
            "Attempted oracle mode: `oracle_cvxpy` in workspace/exp_dinkelbach_ext.py builds "
            "cp.quad_form(x, Q, assume_PSD=True) + 2 c^T x with Q = A - lambda B over the box, i.e. it asserts "
            "that the parametric subproblem min_S G_lambda is convex when it need not be. "
            "Observed failure on the Batch-3 nonconvex instances (n = 3, seed 7, lambda_0 = 0.5*1): "
            "A_indef with min eig(Q_{lambda_0}) = -0.56 and B_indef with min eig(Q_{lambda_0}) = -0.24 both "
            "terminate with SolverError(OSQPException(4)); OSQP reports 'ERROR in LDL_factor ... The problem "
            "seems to be non-convex' and 'ERROR in osqp_setup: KKT matrix factorization. The problem seems to be "
            "non-convex.' These rows are recorded with an `error` field and appended to the run's failed_paths "
            "list, giving n_failed_paths = 2 in workspace/exp_results/batch3.json. "
            "B_psd (min eig(Q_{lambda_0}) = +0.03, i.e. Q_{lambda_0} positive semidefinite) solved normally in "
            "this mode with lam_final = lambda* = 0.277743 and max_oracle_gap = 0.0. "
            "Important qualification: on these instances the unsound PSD assumption was NOT silently accepted - "
            "the solver raised instead of returning a suboptimal point, so the predicted violation of the oracle "
            "inequality G_{lambda_k}(x_k) <= F(lambda_k) + eps was not realised numerically here. The failure is "
            "of the 'solver refuses / mode unusable on a nonconvex Q' type rather than 'silently wrong answer'. "
            "The theoretical obstruction stands: assume_PSD=True invalidates the oracle certification whenever "
            "Q_lambda is indefinite, and any row produced in this mode would have to be checked against the gap "
            "G_{lambda_k}(x_k) - F(lambda_k) before use. "
            "Lesson: nonconvex batches require a certified global oracle; the exact 3^n box face enumerator "
            "(validated against cvxpy to machine precision on random PSD instances) is the admissible box oracle."
        ),
    },
    {
        "type": "failed_path",
        "title": "Single-start SLSQP did not reproduce the anticipated non-global failure on the n=3 Batch-3 instances",
        "content": (
            "Attempted demonstration: the planned Batch-3 failed_path 'a local single-start solver stalls at a "
            "non-global stationary point, violating the oracle inequality G_{lambda_k}(x_k) <= F(lambda_k) + eps'. "
            "Outcome: the failure did NOT reproduce. `oracle_slsqp_local` (single start at the box midpoint, SLSQP "
            "with jac = 2(Qz + c), ftol = 1e-14, maxiter = 500) reached the global optimum on all three nonconvex "
            "kinds at n = 3, seed 7: A_indef lam_final = lambda* = 0.220993 with gap 2.78e-17 and "
            "max_oracle_gap 1.11e-16; B_psd lam_final = lambda* = 0.277743 with max_oracle_gap 4.22e-15; "
            "B_indef lam_final = lambda* = 0.325701 with gap 1.11e-16 and max_oracle_gap 1.87e-16. All three rows "
            "have violated = False. "
            "Mechanism: with n = 3 and a single start at the midpoint, local SQP happened to fall in the global "
            "basin of G_lambda at every step, so the mechanism (convergence to a non-global stationary point) was "
            "never exercised. "
            "Consequence for the record: Batch 3 produced only two failed_path rows (both cvxpy assume_PSD=True), "
            "not four. To exhibit the local-solver failure one would need instances where the midpoint basin is "
            "not the global basin - e.g. larger n, a rotated indefinite Q with a distant interior minimizer, or "
            "adversarial starts (a double-well A with two negative eigenvalues plus a linear term separating two "
            "local minima). "
            "Lesson: an anticipated failure mode that does not reproduce must be logged as a non-reproduction, "
            "not silently dropped; no claim is made that local SLSQP is a valid oracle - it simply was not "
            "falsified on these rows."
        ),
    },
    {
        "type": "research_note",
        "title": "Batch-2 rerun after the (a)(b)(c) measurement patches: D-hat floor attained at ratio 0.900-0.903; floor-sharpness tests pass",
        "content": (
            "Batch 2 of the extension was rerun after the three measurement-protocol patches (a) tail window "
            "excludes e0 via errs[1:], (b) floor-aware stopping indicator k_stop_flooraware derived from the "
            "lambda*-free identity G_{lambda_k}(x_k) = D(x_k)(lambda_{k+1} - lambda_k), (c) the tighter floor "
            "eps/D_hat computed and recorded (D_hat, D_hat_lb, floor_dhat). "
            "Run: `python workspace/exp_dinkelbach_ext.py batch2`, returncode 0, 9 rows, 0.553 s, output written "
            "to workspace/exp_results/batch2.json. SUMMARY: n_runs = 9, all_bound_ok = true, "
            "all_invariant_ok = true, ratio_median_range [0.15036, 0.45049], ratio_max_range [0.30805, 11258.01], "
            "ratio_median_over_dhat_floor_range [0.89999999, 0.90292]. Every row has inv_ok = True, "
            "bound_ok = True, and k_stop_flooraware in {1, 2} (never -1). "
            "Per-row data (r, delta, D_hat, e0; eps in {1e-8, 1e-6, 1e-4}): "
            "r = 0.5, delta = 3.000, D_hat = 5.995, e0 = 3.144e-1, eps_max = 0.9*eps, "
            "floor = eps/delta = 3.33e-9 / 3.33e-7 / 3.33e-5, term_med = 1.502e-9 / 1.501e-7 / 1.501e-5, "
            "ratio over eps/delta = 0.450, ratio over eps/D_hat = 0.900, k_stop = 2, iters = 4/4/4. "
            "r = 1/3, delta = 1.500, D_hat = 4.500, e0 = 8.341e-1, floor = 6.67e-9 / 6.67e-7 / 6.67e-5, "
            "term_med = 2.000e-9 / 2.000e-7 / 2.000e-5, ratio = 0.300, ratio_dhat = 0.900, "
            "k_stop = 2/2/1, iters = 3/4/4. "
            "r = 1/6, delta = 0.600, D_hat = 3.591, e0 = 7.255e-1, floor = 1.67e-8 / 1.67e-6 / 1.67e-4, "
            "term_med = 2.514e-9 / 2.506e-7 / 2.506e-5, ratio = 0.151/0.150/0.150, "
            "ratio_dhat = 0.903/0.900/0.900, k_stop = 2, iters = 4/4/5. "
            "Interpretation: the terminal error satisfies e_inf ~ 0.9*(eps/D_hat) uniformly across all three eps "
            "levels, i.e. the D-hat floor is attained at about 90% of the floor (consistent with the oracle cap "
            "0.9*eps) and is eps-independent, while the coarse eps/delta floor is loose by a factor of roughly "
            "2.2 to 6.7 (ratio 0.15 to 0.45). In every row D_hat > delta (5.995 vs 3.0; 4.500 vs 1.5; 3.591 vs "
            "0.6), so the D-hat sharpening is strictly active. "
            "Caveat: the residual ratio_max_range entry 11258 is a single-step maximum inside the tail (e0 is "
            "already excluded by errs[1:]), attributed to one oscillation step near the floor rather than a "
            "measurement artifact. "
            "Companion numerical check: workspace/test_qp_solver.py now contains the two floor-sharpness cases "
            "on S = [0,1], D(x) = 1 + x with a saturating 1-D eps-oracle, and `python workspace/test_qp_solver.py` "
            "returns returncode 0 with 'ALL NUMERICAL CHECKS PASSED'. Case A (N = x, f = x, lambda* = 0, "
            "delta = D_hat = 1): eps = 1e-6, e_inf = 1.000000e-06 = eps/D_hat = eps/delta, ratio 1.000000. "
            "Case B (N = 2 - x, f = 2 - x, lambda* = 1/2, delta = 1, D_hat = 2): eps = 1e-6, "
            "e_inf = 5.000000e-07 = eps/2 = eps/D_hat < eps/delta = 1e-6, ratio 1.000000, and "
            "e_inf < 0.75*eps/delta. The verified shifted inequality (star-star) "
            "e_{k+1} - eps/D_hat <= (e_k - eps/D_hat)(1 - D_hat/d_k) holds at every step of both trajectories. "
            "Status: numerical experiment outputs and a passing numerical test, not a formal verifier call; the "
            "previously passed verify_overall(scope='final') for the D-hat-sharpened inexact-Dinkelbach theorem "
            "is unchanged and no new theorem is claimed."
        ),
    },
]


def main():
    with io.open(LOG_JSONL, "r", encoding="utf-8") as fh:
        existing = [json.loads(ln) for ln in fh if ln.strip()]
    titles = set(r.get("title", "") for r in existing)
    print("existing records:", len(existing))

    new = []
    for spec in RECORDS:
        if spec["title"] in titles:
            print("SKIP (already present):", spec["title"][:80])
            continue
        rec = {
            "id": "rec-" + uuid.uuid4().hex[:16],
            "created_at": NOW,
            "project_slug": "fractional_qp",
            "session_id": SESSION,
            "round_id": ROUND,
            "type": spec["type"],
            "title": spec["title"],
            "content": spec["content"],
            "source_refs": list(SOURCE_REFS),
        }
        new.append(rec)

    if not new:
        print("nothing to append")
        return

    with io.open(LOG_JSONL, "a", encoding="utf-8", newline="\n") as fh:
        for rec in new:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with io.open(LOG_MD, "a", encoding="utf-8", newline="\n") as fh:
        for rec in new:
            fh.write("\n## %s UTC / %s / %s\n\n" % (rec["created_at"], rec["id"], rec["type"]))
            fh.write("Title: %s\n\n" % rec["title"])
            fh.write(rec["content"] + "\n\n")
            fh.write("Source refs:\n")
            for s in rec["source_refs"]:
                fh.write("- `%s`\n" % s)

    print("appended:", len(new))
    for rec in new:
        print("  ", rec["id"], rec["type"], "|", rec["title"][:90])

    with io.open(LOG_JSONL, "r", encoding="utf-8") as fh:
        after = [json.loads(ln) for ln in fh if ln.strip()]
    print("records now:", len(after))
    counts = {}
    for r in after:
        counts[r.get("type")] = counts.get(r.get("type"), 0) + 1
    print("type counts:", counts)


if __name__ == "__main__":
    main()
