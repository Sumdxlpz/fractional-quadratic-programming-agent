# Proposition R — final verified statement

**Status:** `verify_overall(scope="final")` PASSED, `overall_verdict = correct`,
assumption / computation / logic all correct, `repair_targets = []`
(reviewed 2026-12-28T20:22:20Z).

## Setup

n = 4, u = (3,0,2,0), v = (0,2,2,−3) ∈ ℝ⁴, A = −uuᵀ, B = vvᵀ, α = 0, β = 1.
M = [uᵀ; vᵀ] ∈ ℝ^{2×4}, D_A = diag(−1,0), D_B = diag(0,1), so A = MᵀD_A M, B = MᵀD_B M.
num(x) = xᵀAx + α, den(x) = xᵀBx + β, f(x) = num(x)/den(x), f* = min_{x∈{−1,1}⁴} f(x),
G_λ(x) = num(x) − λ·den(x), Y = {Mx}, Z = conv(Y), V(Z) = vertices of Z,
R(λ) = min{G_λ(x) : Mx ∈ V(Z)}.

## Part I (Lemma S, concave case)

Let m ≥ 1, A', B' symmetric m×m, α', β' ∈ ℝ, den'(x) = xᵀB'x + β' > 0 on {−1,1}^m,
f'(x) = (xᵀA'x + α')/den'(x), f'* = min f', G'_λ(x) = xᵀA'x + α' − λ·den'(x).
If A' = M'ᵀD'_A M', B' = M'ᵀD'_B M' and D'_A − f'*D'_B ⪯ 0, then

    min_{x∈{−1,1}^m} G'_{f'*}(x) = min{ G'_{f'*}(x) : M'x ∈ V(Z') }.

Proof: G'_{f'*}(x) = q(M'x) + c with q(y) = yᵀ(D'_A − f'*D'_B)y concave and c = α' − f'*β'.
V(Z') ⊆ Y' ⊆ Z' = conv(V(Z')); concavity gives q(Σλ_i v_i) ≥ Σλ_i q(v_i) ≥ min_i q(v_i).

## Part II (counterexample to vertex enumeration)

(a) rank(A) = rank(B) = 1; A_ii = −u_i² ≤ 0; B_ii = v_i² ≥ 0; den(x) = (vᵀx)² + 1 ≥ 1 > 0.
(b) f* = −25/2, minimisers exactly ±(1,1,1,1).
(c) V(Z) = {(−5,3), (−1,7), (5,7), (5,−3), (1,−7), (−5,−7)}.
(d) M(−1,−1,−1,−1) = (−5,−1) ∉ V(Z); M(1,1,1,1) = (5,1) ∉ V(Z).
(e) min_x G_{f*}(x) = 0, but R(f*) = 100.
(f) Restricted Dinkelbach: λ₀ = −25/2, λ₁ = λ₂ = −5/2 → converges to −5/2, distance 10 from f*.
(g) Q = D_A − f*D_B = diag(−1, 25/2) is indefinite (e₁ᵀQe₁ = −1 < 0, e₂ᵀQe₂ = 25/2 > 0);
    equivalently A − f*B = MᵀQM = −uuᵀ + (25/2)vvᵀ is indefinite
    (vᵀ(A−f*B)v = 3596.5 > 0, wᵀ(A−f*B)w = −(205/17)² < 0, w = u − (4/17)v).
    Hence the hypothesis of Part I fails for this instance.

## Conclusion

Even under rank(A) = rank(B) = 1, A_ii ≤ 0, B_ii ≥ 0, the inner problem min_x G_{f*}(x)
is NOT attained on the zonotope vertex image set: vertex-restricted minimum 100 vs true 0,
and vertex-restricted Dinkelbach converges to −5/2 instead of −25/2.

## Verification history

1. First final submission FAILED: Part II (g) conflated the 2×2 Q = D_A − f*D_B with the
   4×4 A − f*B = MᵀQM (4-dimensional vectors used to evaluate Q's quadratic form; D_A
   described both as −uuᵀ and as diag(−1,0)).
2. Repair: Q computed directly as diag(−1, 25/2); 4-dimensional computations explicitly
   labelled as quadratic forms of A − f*B = MᵀQM; indefiniteness of Q also follows from the
   contrapositive of "Q ⪯ 0 ⇒ MᵀQM ⪯ 0".
3. Resubmission PASSED (assumption 0.95, computation 0.99, logic 1.00; no errors).

## Supporting exact computation

`workspace/verify_zonotope_prop.py` (exact rational arithmetic, `fractions.Fraction`)
returned ALL_OK = True for (a)–(f):
f* = −25/2, V(Z) = 6 points, y* = (−5,−1), g_exact = 0, g_vertex = 100,
f_restricted = −5/2, restricted_gap = 10, trajectory [−25/2, −5/2, −5/2].
Output: `workspace/results_zonotope_prop.json`.
