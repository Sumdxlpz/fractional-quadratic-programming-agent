# Theorem A — FINAL VERIFICATION PASSED (verify_overall, scope="final", 2026-12-28T19:29:24Z)

overall_verdict = correct; assumption_correct, calculation_correct, logic_correct; repair_targets = [].

## Statement

Let n >= 1, A, B real symmetric n x n, alpha, beta in R, and x^T B x + beta > 0 for all x in {-1,1}^n.
den(x) := x^T B x + beta > 0, num(x) := x^T A x + alpha, f(x) := num(x)/den(x), f* := min_x f(x),
d_min := min_x den(x) > 0, D_max := max_x den(x) > 0.
G_lam(x) := num(x) - lam*den(x), F(lam) := min_x G_lam(x),
L(lam) := min{ tr((A - lam B)X) + alpha - lam*beta : X in S^n, X >= 0, diag(X) = 1 },
S := {lam : L(lam) >= 0}, t* := sup S (sup empty = -inf).

1. L(lam) <= F(lam) for all lam.
2. L is concave; S is convex hence an interval (possibly empty); S subset (-inf, f*]; t* <= f*.
3. For all lam: if L(lam) >= 0 then f* >= lam + L(lam)/D_max; if L(lam) < 0 then f* >= lam + L(lam)/d_min.
4. f* >= max{ t*, sup_{L<0}(lam + L(lam)/d_min), sup_{L>=0}(lam + L(lam)/D_max) }, and f* <= f(x_hat)
   for every x_hat in {-1,1}^n. At lam = f*: F(f*) = 0, and if L(f*) < 0 the certified lower bound is
   f* + L(f*)/d_min, so certified gap <= |L(f*)|/d_min.

## Proof

(1) X = x x^T is feasible (X >= 0, diag = 1) and tr((A - lam B)X) + alpha - lam beta = G_lam(x);
    minimize over x.
(2) Feasible set X-set = {X in S^n : X >= 0, diag(X) = 1} is nonempty (contains 11^T) and independent
    of lam; L is a pointwise infimum of affine functions of lam, hence concave; S = {L >= 0} convex.
    If lam in S then F(lam) >= L(lam) >= 0; F(lam) = min_x den(x)(f(x) - lam) with den > 0 forces
    lam <= f(x) for all x, so lam <= f*. Hence S subset (-inf, f*] and t* <= f*.
(3) For all x: f(x) - lam = G_lam(x)/den(x) >= F(lam)/den(x), i.e. (*) f(x) >= lam + F(lam)/den(x).
    Case A (F(lam) >= 0): 0 < den(x) <= D_max gives f* >= lam + F(lam)/D_max >= lam.
    Case B (F(lam) < 0): den(x) >= d_min > 0 gives f* >= lam + F(lam)/d_min.
    Now split on sign of L(lam).
      L(lam) >= 0: F(lam) >= L(lam) >= 0, Case A gives f* >= lam + F(lam)/D_max >= lam + L(lam)/D_max.
      L(lam) < 0: if F(lam) < 0, Case B gives f* >= lam + F(lam)/d_min >= lam + L(lam)/d_min;
                  if F(lam) >= 0, Case A gives f* >= lam > lam + L(lam)/d_min (since L(lam) < 0, d_min > 0).
(4) Combine (2) with (3) over all lam; f* <= f(x_hat) by definition. At lam = f*, F(f*) = 0 (attained
    at a minimizer x* of f, den(x*) > 0), so if L(f*) < 0 then f* >= f* + L(f*)/d_min. QED

## Verification history

- First final submission FAILED: all three dimensions flagged the same defect: in (3) the bound
  f* >= lam + F(lam)/d_min was derived only under F(lam) < 0 but applied in the branch L(lam) < 0,
  which does not imply F(lam) < 0 (only F(lam) >= L(lam) is known).
- Repair: (3) now splits explicitly on the sign of F(lam) first (Cases A, B), then on the sign of
  L(lam), with subcase L(lam) < 0 <= F(lam) handled via f* >= lam > lam + L(lam)/d_min.
- Resubmission PASSED (assumption / computation / logic all correct, repair_targets = []).

## Sharpness / counterexamples (numerically confirmed)

- Unconditional f* >= lam + F(lam)/D_max is FALSE: n=2, A=[[0,1],[1,0]], alpha=0, B=[[0,1],[1,0]],
  beta=3: d_min=1, D_max=5, f*=-2; at lam=f(1)=0.4, F(lam)=-2.4, so lam+F/D_max = -0.08 > -2 = f*,
  while lam+F/d_min = -2 = f*.
- "Upper bound" lam + G_lam(x_hat)/d_min is invalid (3 random n=3 instances where it is < f*);
  the only valid upper bound used is f(x_hat) for feasible x_hat.
- S may be empty (A=-I, alpha=0, B=adjacency of C_5, beta=7 gives L(lam) < 0 for all lam, t* = -inf).

## Numerical audit (supporting evidence)

workspace/verify_certified_theorem.py: 18 instances (random n=4,5,6; varying-denominator n=4,5,6;
maxcut n=5,6), 13-point lam grid, L(lam) by SDP (CLARABEL), F(lam) by exhaustive enumeration; all six
assertions passed, maximal violation <= 1.81e-07 (tolerance 1e-6).

## Related verified intermediate result (separate)

Sign-condition lemma (verify_overall scope="intermediate", passed): if A_ij <= 0 and B_ij >= 0 for
i != j, den(x) > 0 on {-1,1}^n, and 1^T A 1 + alpha >= 0, then x = 1 is a global minimizer of f on
{-1,1}^n. All three hypotheses are necessary (counterexamples recorded in memory/research_log.md).
