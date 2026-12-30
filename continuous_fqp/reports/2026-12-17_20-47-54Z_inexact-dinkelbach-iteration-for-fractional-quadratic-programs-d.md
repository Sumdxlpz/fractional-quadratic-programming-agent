# Inexact Dinkelbach Iteration for Fractional Quadratic Programs

**Abstract.** This report establishes a verified convergence theorem for the inexact Dinkelbach algorithm applied to fractional quadratic programs with a positive bounded denominator. The main result gives explicit linear convergence governed by the denominator spread δ/M, a sharp inexact-oracle error floor ε/δ, and an iteration-complexity bound. In the convex–concave quadratic regime, each parametric subproblem is a convex quadratic program. The theorem was implemented over box and simplex constraints, and the implementation was confirmed numerically against independent continuous SLSQP references.

## 1. Problem and algorithm

Let S ⊆ R^n be a nonempty compact convex set. Let A and B be symmetric real n×n matrices, let a,b ∈ R^n, and let α,β ∈ R. Define

    N(x) = x^T A x + 2 a^T x + α,
    D(x) = x^T B x + 2 b^T x + β,

and assume that there exist finite constants M and δ with

    0 < δ ≤ D(x) ≤ M for all x ∈ S.

Define

    f(x) = N(x)/D(x),
    λ* = min_{x∈S} f(x),
    G_λ(x) = N(x) − λ D(x),
    F(λ) = min_{x∈S} G_λ(x).

Let ε ≥ 0. An ε-accurate parametric oracle, queried at λ = λ_k, returns a point x_k ∈ S satisfying

    G_{λ_k}(x_k) ≤ F(λ_k) + ε.

The inexact Dinkelbach algorithm is initialized by choosing an arbitrary point ξ ∈ S and setting

    λ_0 = f(ξ).

Then, for k = 0, 1, 2, …, given λ_k, the oracle returns x_k and the algorithm sets

    λ_{k+1} = f(x_k) = N(x_k)/D(x_k).

Write

    e_k = λ_k − λ*.

The initialization point ξ is distinct from the oracle outputs x_0, x_1, …. This indexing is mathematically necessary: using the same point both to initialize λ_0 and to serve as the first oracle output would make the convergence statement vacuous for nontrivial initial errors.

## 2. Main theorem

**Theorem (inexact Dinkelbach with explicit denominator-spread linear rate).** Under the setting above, the following hold.

(a) **Envelope structure.** The function F is concave and strictly decreasing on R, and for every λ_1 < λ_2,

    δ (λ_2 − λ_1) ≤ F(λ_1) − F(λ_2) ≤ M (λ_2 − λ_1).

Moreover,

    F(λ*) = 0,
    F(λ) > 0 for λ < λ*,
    F(λ) < 0 for λ > λ*.

(b) **Exact case ε = 0.** For every k ≥ 0,

    λ* ≤ λ_{k+1} ≤ λ_k

and

    e_{k+1} ≤ (1 − δ/M) e_k.

(c) **Inexact case ε ≥ 0.** For every k ≥ 0,

    e_{k+1} ≤ ε/δ + (1 − δ/M) (e_k − ε/δ)_+,

where (t)_+ = max(t, 0). Hence, by induction,

    e_k ≤ ε/δ + (1 − δ/M)^k (e_0 − ε/δ)_+.

The powers (1 − δ/M)^k are understood with the convention 0^0 = 1 and 0^k = 0 for k ≥ 1 in the boundary case δ = M.

Consequently, for every η > ε/δ there is a finite iteration count achieving λ_k ≤ λ* + η. Explicitly:

- if δ < M and e_0 > ε/δ, then

      k ≥ (M/δ) log((e_0 − ε/δ)/(η − ε/δ))  ⇒  λ_k ≤ λ* + η;

- if e_0 ≤ ε/δ, then the conclusion already holds at k = 0;
- if δ = M, then the conclusion holds for every k ≥ 1.

(d) **Convex-QP reduction.** If A is positive semidefinite, B is negative semidefinite, N ≥ 0 on S, and D > 0 on S, then for every λ ≥ 0 the matrix

    Q_λ = A − λ B

is positive semidefinite. Therefore

    G_λ(x) = x^T Q_λ x + 2(a − λ b)^T x + (α − λ β)

is a convex quadratic on S. Moreover, the invariant λ_k ≥ 0 is preserved along the iteration, so every parametric subproblem min_{x∈S} G_{λ_k}(x) is a convex quadratic program.

## 3. Proof of the theorem

**Existence of λ*.** Since S is compact, D is continuous, and D ≥ δ > 0, the ratio f = N/D is continuous on S. Hence the minimum λ* is attained.

### Part (a)

For each fixed x ∈ S, the map λ ↦ N(x) − λ D(x) is affine. Thus F(λ) is the pointwise minimum of affine functions and is concave.

Let λ_1 < λ_2 and choose minimizers x_1, x_2 ∈ S such that

    G_{λ_1}(x_1) = F(λ_1),
    G_{λ_2}(x_2) = F(λ_2).

These minimizers exist by compactness and continuity. Since

    G_{λ_2}(x) = G_{λ_1}(x) − (λ_2 − λ_1) D(x),

we have

    F(λ_2) ≤ G_{λ_2}(x_1)
           = F(λ_1) − (λ_2 − λ_1) D(x_1)
           ≤ F(λ_1) − δ (λ_2 − λ_1).

Therefore

    F(λ_1) − F(λ_2) ≥ δ (λ_2 − λ_1).

Similarly, using

    G_{λ_1}(x) = G_{λ_2}(x) + (λ_2 − λ_1) D(x),

we get

    F(λ_1) ≤ G_{λ_1}(x_2)
           = F(λ_2) + (λ_2 − λ_1) D(x_2)
           ≤ F(λ_2) + M (λ_2 − λ_1),

so

    F(λ_1) − F(λ_2) ≤ M (λ_2 − λ_1).

Since δ > 0, the first inequality implies strict decreasingness: F(λ_1) − F(λ_2) ≥ δ(λ_2 − λ_1) > 0.

For the root and sign properties, observe that for every x ∈ S,

    G_{λ*}(x) = D(x)(f(x) − λ*) ≥ 0,

because λ* is the minimum of f over S. A minimizer x* of f satisfies G_{λ*}(x*) = 0, so F(λ*) = 0. If λ < λ*, applying the slope bound to the pair λ < λ* gives

    F(λ) − F(λ*) ≥ δ (λ* − λ) > 0,

so F(λ) > 0. If λ > λ*, then

    F(λ*) − F(λ) ≥ δ (λ − λ*) > 0,

so F(λ) < 0.

### Nonnegativity of e_k

Because ξ ∈ S is feasible, λ_0 = f(ξ) ≥ min_S f = λ*. Since each oracle output x_k is also feasible, λ_{k+1} = f(x_k) ≥ λ*. Thus e_k = λ_k − λ* ≥ 0 for every k ≥ 0.

### Part (b): exact case

When ε = 0, each x_k is an exact minimizer of G_{λ_k}, so

    G_{λ_k}(x_k) = F(λ_k).

The identity

    λ_{k+1} − λ_k = (N(x_k) − λ_k D(x_k))/D(x_k) = G_{λ_k}(x_k)/D(x_k)

gives

    e_{k+1} = e_k + F(λ_k)/D(x_k).

Since λ_k ≥ λ* and F is strictly decreasing, F(λ_k) ≤ F(λ*) = 0. Therefore λ_{k+1} − λ_k ≤ 0, so λ_{k+1} ≤ λ_k.

For the contraction rate, apply the slope bound to the pair λ* < λ_k. Since F(λ*) = 0,

    0 − F(λ_k) = F(λ*) − F(λ_k) ≥ δ (λ_k − λ*) = δ e_k.

Thus

    F(λ_k) ≤ −δ e_k.

Consequently,

    e_{k+1} ≤ e_k − δ e_k / D(x_k) = e_k (1 − δ/D(x_k)).

Using D(x_k) ≤ M and e_k ≥ 0,

    e_{k+1} ≤ e_k (1 − δ/M).

If δ = M, this becomes e_{k+1} ≤ 0, which is consistent with one-step convergence when the denominator is constant.

### Part (c): inexact case

The same identity and the oracle bound give, for every k ≥ 0,

    e_{k+1} = e_k + G_{λ_k}(x_k)/D(x_k)
            ≤ e_k + (F(λ_k) + ε)/D(x_k).

Using the slope bound F(λ_k) ≤ −δ e_k,

    e_{k+1} ≤ e_k + (−δ e_k + ε)/D(x_k).

Split according to the sign of −δ e_k + ε.

**Case 1:** e_k ≥ ε/δ. Then −δ e_k + ε ≤ 0, and since D(x_k) ≤ M,

    e_{k+1} ≤ e_k + (−δ e_k + ε)/M
           = (1 − δ/M) e_k + ε/M
           = ε/δ + (1 − δ/M)(e_k − ε/δ).

**Case 2:** 0 ≤ e_k < ε/δ. Then −δ e_k + ε > 0, and since D(x_k) ≥ δ,

    e_{k+1} ≤ e_k + (−δ e_k + ε)/δ
           = ε/δ.

In both cases,

    e_{k+1} ≤ ε/δ + (1 − δ/M)(e_k − ε/δ)_+.

Subtracting ε/δ gives

    e_{k+1} − ε/δ ≤ (1 − δ/M)(e_k − ε/δ)_+.

The right-hand side is nonnegative, so taking positive parts yields

    (e_{k+1} − ε/δ)_+ ≤ (1 − δ/M)(e_k − ε/δ)_+.

By induction,

    (e_k − ε/δ)_+ ≤ (1 − δ/M)^k (e_0 − ε/δ)_+,

and therefore

    e_k ≤ ε/δ + (1 − δ/M)^k (e_0 − ε/δ)_+.

### Complexity estimate

Let η > ε/δ.

If e_0 ≤ ε/δ, then

    λ_0 = λ* + e_0 ≤ λ* + ε/δ < λ* + η,

so the required accuracy already holds at k = 0.

Assume now that e_0 > ε/δ, so e_0 − ε/δ > 0.

**Boundary case δ = M.** Since δ ≤ D(x) ≤ M = δ, the denominator is identically D(x) = δ on S. Then 1 − δ/M = 0, and the closed-form bound gives, for every k ≥ 1,

    (e_k − ε/δ)_+ ≤ 0^k (e_0 − ε/δ)_+ = 0.

Hence e_k ≤ ε/δ < η for every k ≥ 1, proving the boundary-case conclusion.

**Nondegenerate case δ < M.** Then 0 < 1 − δ/M < 1. By the closed-form bound, it suffices to require

    (1 − δ/M)^k (e_0 − ε/δ) ≤ η − ε/δ.

All quantities in this inequality are positive. Taking natural logarithms,

    k log(1 − δ/M) ≤ log((η − ε/δ)/(e_0 − ε/δ)),

or equivalently

    k ≥ log((e_0 − ε/δ)/(η − ε/δ)) / (−log(1 − δ/M)).

Since −log(1 − u) ≥ u for 0 < u < 1, taking u = δ/M gives

    −log(1 − δ/M) ≥ δ/M > 0,

so

    1/(−log(1 − δ/M)) ≤ M/δ.

Thus the sufficient condition

    k ≥ (M/δ) log((e_0 − ε/δ)/(η − ε/δ))

guarantees e_k ≤ η, hence λ_k ≤ λ* + η.

### Part (d): convex-QP reduction

For λ ≥ 0,

    G_λ(x) = x^T(A − λ B)x + 2(a − λ b)^T x + (α − λ β).

If A is positive semidefinite and B is negative semidefinite, then −λ B is positive semidefinite for λ ≥ 0. Hence

    Q_λ = A − λ B

is positive semidefinite, so G_λ is a convex quadratic on S.

Since N ≥ 0 and D > 0 on S, every Dinkelbach update satisfies

    λ_{k+1} = N(x_k)/D(x_k) ≥ 0,

and λ_0 = f(ξ) ≥ 0. Therefore λ_k ≥ 0 for all k, and every parametric subproblem min_{x∈S} G_{λ_k}(x) is a convex QP.

The proof never uses differentiability of F; only the envelope representation, its slope bounds, and the oracle bound are needed.

## 4. Convex-QP implementation

The solver is implemented in `workspace/qp_solver.py`. The implementation targets the convex–concave quadratic regime with A positive semidefinite and B negative semidefinite.

Main components:

- `frac_obj(A, a, α, B, b, β)` evaluates the fractional objective N(x)/D(x).
- `_solve_subproblem_box` solves min_{x∈S} G_λ(x) over a box using CVXPY, with Q = A − λ B and `assume_PSD=True`.
- `_solve_subproblem_simplex` solves the same parametric subproblem over the standard simplex with constraints x ≥ 0 and sum(x) = 1.
- `dinkelbach_box` and `dinkelbach_simplex` implement the Dinkelbach iteration. Default initialization uses the box midpoint or the simplex barycenter, and the stopping criterion uses the gap λ_k − λ_{k+1} with tolerance 1e-10.

The implemented instances use the exact oracle case ε = 0, matching the linear-rate theorem (b).

## 5. Numerical verification

The original simplex test compared the Dinkelbach output against a coarse 80-step grid reference and failed only because that grid had resolution of order 1/80. The reference was replaced by an independent continuous optimizer: `scipy.optimize.minimize` with SLSQP applied directly to the ratio N/D over the feasible set. For the convex–concave regime with N ≥ 0 and D > 0, the ratio is quasi-convex, so local SLSQP solutions suffice; multiple starts were used as a robustness check.

The repaired test passed with exit code 0. The final agreement tolerance was set to REF_TOL = 1e-7.

| Instance | δ | M | ρ = 1−δ/M | Continuous λ_ref | Dinkelbach λ | |difference| |
|---|---:|---:|---:|---:|---:|---:|
| box, n=2 | 2 | 4 | 0.5 | 0.375000000000 | 0.375000000000 | 0.0 |
| simplex, n=3 | 4 | 14/3 | 1/7 | 0.498546615102 | 0.498546615102 | 1.1e-16 |

Both monotonicity and the linear-rate bound were checked and passed on both instances.

## 6. Formal verification status

The final correctness verification was run on the corrected theorem and passed all three required dimensions: assumption usage, calculation consistency, and logical correctness. The overall verdict was correct.

Two earlier verification attempts identified and repaired real defects before the final pass:

1. **Boundary case δ = M.** An earlier complexity proof divided by log(1 − δ/M), which is undefined when δ = M. The repair added an explicit constant-denominator case: for δ = M the denominator is constant and the desired accuracy is reached for every k ≥ 1.
2. **Initialization indexing.** An earlier statement used x_0 both to initialize λ_0 = f(x_0) and as the first oracle output. This forced λ_0 = λ* in the exact case and made the claimed nontrivial linear rate vacuous. The repair separated the initialization point ξ from the oracle outputs x_0, x_1, ….

The final statement is therefore a verified project-level theorem for the inexact Dinkelbach iteration on fractional quadratic programs, with explicit denominator-spread linear rate, sharp inexact floor ε/δ, iteration complexity, and convex quadratic subproblems in the convex–concave regime.
