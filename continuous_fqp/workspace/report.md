# Final Verified Report — Inexact Dinkelbach Iteration for Fractional Quadratic Programs

Project: `fractional_qp`
Date: 2026-12-17
Status: **VERIFIED** (final gate passed)

---

## 1. Status summary

`verify_overall(scope="final")` returned `overall_verdict = "correct"`. All three
independent pessimistic review dimensions passed:

| Dimension        | Verdict             |
|------------------|---------------------|
| assumption       | assumption_correct  |
| computation      | calculation_correct |
| logic            | logic_correct       |

The numerical test `workspace/test_qp_solver.py` now exits with code 0, using a
continuous reference (`scipy.optimize.minimize`, SLSQP) instead of the previous
coarse simplex grid.

---

## 2. Problem setting (corrected)

Let `S ⊆ R^n` be a nonempty compact convex set and define

```
N(x) = xᵀA x + 2aᵀx + α,      D(x) = xᵀB x + 2bᵀx + β,
```

with symmetric `A, B`, and `0 < δ ≤ D(x) ≤ M` for all `x ∈ S`. Let

```
f(x) = N(x)/D(x),   λ* = min_{x∈S} f(x),
G_λ(x) = N(x) − λ D(x),   F(λ) = min_{x∈S} G_λ(x).
```

The **inexact Dinkelbach** algorithm is:

1. **Initialize** `λ₀ = f(ξ)` for an arbitrary `ξ ∈ S` (so `λ₀ ≥ λ*`).
2. For `k = 0,1,2,…`, given `λ_k`, an ε-accurate oracle returns `x_k ∈ S` with
   `G_{λ_k}(x_k) ≤ F(λ_k) + ε`, and set `λ_{k+1} = f(x_k)`.

Write `e_k = λ_k − λ*`.

> Note on indexing: the initialization point `ξ` is **distinct** from the oracle
> outputs `x_0, x_1, …`. An earlier draft conflated the two (`λ₀ = f(x₀)` with `x₀`
> also the first oracle output), which is circular and makes the linear-rate claim
> vacuous. This report uses the corrected formulation.

---

## 3. Main theorem (verified)

**(a) Envelope structure.** `F` is concave and strictly decreasing on `R`, and for
every `λ₁ < λ₂`,

```
δ (λ₂ − λ₁) ≤ F(λ₁) − F(λ₂) ≤ M (λ₂ − λ₁).
```

Moreover `F(λ*) = 0`, `F(λ) > 0` for `λ < λ*`, and `F(λ) < 0` for `λ > λ*`.

**(b) Exact case (`ε = 0`).** For all `k ≥ 0`,

```
λ* ≤ λ_{k+1} ≤ λ_k     and     e_{k+1} ≤ (1 − δ/M) e_k.
```

**(c) Inexact case (`ε ≥ 0`).** For all `k ≥ 0`,

```
e_{k+1} ≤ ε/δ + (1 − δ/M) (e_k − ε/δ)_+,
```

hence by induction

```
e_k ≤ ε/δ + (1 − δ/M)^k (e₀ − ε/δ)_+,
```

where `(t)_+ = max(t, 0)` (with `0⁰ = 1`, `0^k = 0` for `k ≥ 1`). Consequently for
every `η > ε/δ` there is a finite iteration count achieving `λ_k ≤ λ* + η`.
Explicitly, if `δ < M` and `e₀ > ε/δ`, then

```
k ≥ (M/δ) log( (e₀ − ε/δ)/(η − ε/δ) )  ⟹  λ_k ≤ λ* + η;
```

if `e₀ ≤ ε/δ` the conclusion holds at `k = 0`; in the boundary case `δ = M`
(constant denominator) it holds for every `k ≥ 1`.

**(d) Convex-QP reduction.** If `A ⪰ 0`, `B ⪯ 0`, `N ≥ 0`, `D > 0` on `S`, then for
every `λ ≥ 0` the matrix `Q_λ := A − λB` is PSD, so `G_λ` is a convex quadratic on
`S`; the invariant `λ_k ≥ 0` is preserved, so every parametric subproblem is a
convex QP.

---

## 4. Proof outline

- **Existence:** `S` compact, `D ≥ δ > 0` ⟹ `f = N/D` continuous ⟹ `λ*` attained.
- **Concavity:** `F(λ) = min_x [N(x) − λD(x)]` is a pointwise minimum of affine
  functions of `λ`, hence concave.
- **Slope bounds:** compare minimizers `x₁` (at `λ₁`) and `x₂` (at `λ₂`) via
  `G_{λ₂} = G_{λ₁} − (λ₂−λ₁)D` and `G_{λ₁} = G_{λ₂} + (λ₂−λ₁)D`, using `D ∈ [δ, M]`.
- **Root/sign:** `G_{λ*}(x) = D(x)(f(x) − λ*) ≥ 0`, with equality at a minimizer.
- **Iterate identity:** `λ_{k+1} − λ_k = G_{λ_k}(x_k)/D(x_k)`, so
  `e_{k+1} = e_k + G_{λ_k}(x_k)/D(x_k)`.
- **Exact rate:** `F(λ_k) ≤ F(λ*) − δ e_k = −δ e_k` (slope bound) gives
  `e_{k+1} ≤ e_k(1 − δ/D(x_k)) ≤ e_k(1 − δ/M)`.
- **Inexact rate:** oracle bound gives `e_{k+1} ≤ e_k + (−δ e_k + ε)/D(x_k)`; split on
  `e_k ≥ ε/δ` (use `D ≤ M`) vs `0 ≤ e_k < ε/δ` (use `D ≥ δ`), yielding the
  positive-part contraction and the sharp floor `ε/δ`.
- **Complexity:** `−log(1 − δ/M) ≥ δ/M`; boundary `δ = M` handled separately
  (constant denominator, one-step/`k ≥ 1` convergence).
- **Convexity:** `A − λB ⪰ 0` for `λ ≥ 0` under `A ⪰ 0, B ⪯ 0`.

---

## 5. Numerical verification

Independent continuous reference: `scipy.optimize.minimize` (SLSQP) applied to the
ratio `N/D`, multi-start. In the convex–concave regime the ratio is quasi-convex
(sublevel sets `{x : N(x) − t D(x) ≤ 0}` are convex), so a local minimizer is global.

| Instance  | δ | M | ρ = 1−δ/M | λ_ref (SLSQP)     | Dinkelbach         | |Δ|        | rate bound |
|-----------|---|---|-----------|-------------------|--------------------|-----------|------------|
| box, n=2   | 2 | 4 | 0.5       | 0.375000000000    | 0.375000000000     | 0.0       | passed     |
| simplex, n=3 | 4 | 14/3 | 1/7 ≈ 0.1429 | 0.498546615102 | 0.498546615102 | 1.1e-16 | passed     |

Both monotonicity (`λ_{k+1} ≤ λ_k`) and the linear-rate bound
`e_{k+1} ≤ (1−δ/M)e_k` were checked. The continuous simplex reference agrees with
the Dinkelbach output to machine precision, confirming that the earlier
`~1.5×10⁻⁵` discrepancy was purely the coarse 80-step grid reference.

---

## 6. Files

- `workspace/qp_solver.py` — cvxpy-based `dinkelbach_box` / `dinkelbach_simplex`.
- `workspace/test_qp_solver.py` — continuous SLSQP reference + rate/monotonicity checks.
- `workspace/blueprint_verified.md` — verified theorem blueprint.
- `workspace/problem.md` — active problem statement (indexing corrected).

---

## 7. Verification history

1. **Pass 1 — failed (computation + logic):** complexity derivation divided by
   `log(1 − δ/M) = 0` in the boundary case `δ = M`.
2. **Pass 2 — failed (logic):** initialization circularity (`λ₀ = f(x₀)` with `x₀`
   also the first oracle output).
3. **Pass 3 — passed (`correct`):** after (i) explicit `δ = M` boundary-case split and
   (ii) separating initialization `ξ` from oracle outputs `x_k`.
