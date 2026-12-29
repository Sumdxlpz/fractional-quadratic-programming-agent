# Lemma T (final, verified)

**Status**: `verify_overall(scope="final")` passed — overall_verdict = correct,
assumption (0.86) / computation (0.99) / logic (1.00), repair_targets = [],
reviewed_at 2026-12-29T02:55:37Z.

## Statement

Let n >= 1, d >= 1, M in R^{d x n}. Set Y = {Mx : x in {-1,1}^n}, Z = conv(Y),
and let V(Z) be the set of vertices (extreme points) of the polytope Z.
Let Q in R^{d x d} be symmetric and q(y) = y^T Q y. If min_{y in Z} q(y) is
attained at some point of V(Z), then

    min_{y in Y} q(y) = min_{v in V(Z)} q(v).

## Proof

Since {-1,1}^n is finite and nonempty, Y is finite and nonempty, so Z = conv(Y)
is a nonempty polytope in R^d.

**Step 1 (V(Z) subset Y).** Let v in V(Z). Since v in Z = conv(Y) and Y is
finite, v = sum_i lambda_i y_i with y_i in Y, lambda_i >= 0, sum_i lambda_i = 1.
If two distinct points y_i, y_j carried positive weight, then
v = lambda_i y_i + lambda_j y_j + (1 - lambda_i - lambda_j) w with w in Z and
lambda_i, lambda_j > 0, so v would be a nontrivial convex combination of points
of Z and hence not extreme. Therefore v = y_i for some i, i.e. v in Y.

**Step 2.** Y subset Z by definition of Z = conv(Y). Hence V(Z) subset Y subset Z.

**Step 3.** Taking minima over nested sets gives
    min_{y in Z} q(y) <= min_{y in Y} q(y) <= min_{v in V(Z)} q(v).

**Step 4.** By hypothesis there is v_0 in V(Z) with q(v_0) = min_{y in Z} q(y).
Since v_0 in V(Z), min_{v in V(Z)} q(v) <= q(v_0) = min_{y in Z} q(y).

Combining Steps 3 and 4 forces equality throughout:
    min_{y in Y} q(y) = min_{v in V(Z)} q(v).  QED

## Remark (recovering Proposition R Part I)

If Q is negative semidefinite then q is concave on the polytope Z, and a concave
function on a polytope attains its minimum at an extreme point, so the hypothesis
of Lemma T holds automatically. Lemma T is strictly more general: the numerical
audit (`workspace/results_lemmaT_general.json`, 400 random d=2, n=4 instances)
found 38 instances where min_Z q is attained at a vertex, of which only 6 have Q
negative semidefinite and 32 have indefinite Q; Lemma T had 0 violations.

## Numerical audit

`workspace/check_lemmaT_general.py` -> `workspace/results_lemmaT_general.json`:
trials=400, argmin_Z at vertex: 38 (NSD 6, NOT NSD 32), NSD trials: 6 (all
exact), Lemma T violations: 0, example at_vertex with Q NOT NSD: trial=18
eig=(-0.2597, 2.4544), min_Z=0, min_V=0, min_Y=0.
