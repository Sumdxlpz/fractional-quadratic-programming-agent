# Certified Bracketing and Computational Pilot Study for Binary Fractional Quadratic Programming

## 1. Problem formulation and scope

We study the binary fractional quadratic program

f(x) = (xᵀAx + α)/(xᵀBx + β),  x ∈ {−1,1}ⁿ,

where A and B are real symmetric n×n matrices and α, β ∈ ℝ. All feasible points are required to satisfy xᵀBx + β > 0; in the computational instances this is enforced by choosing β sufficiently large. The general problem is NP-hard and contains the max-cut special case. Claims in background documentation about polynomial solvability under certain rank or diagonal-sign conditions were treated only as unverified background and were not used.

The pilot study had two components. First, for n = 6 and n = 8, random and max-cut-type instances were generated and solved by exhaustive enumeration over {−1,1}ⁿ, which served as the exact inner solver and ground truth. Standard Dinkelbach iterations were compared with spectral relaxation plus rounding, SDP relaxation plus rounding, and continuous box-constrained projected gradient plus rounding. Each method recorded iteration counts, objective values, running times, and whether the inner error bound G_λ(x) ≤ F(λ) + ε was satisfied. Second, structural probes on low-rank and diagonal instances were performed, and a certified bracketing theorem for the fractional problem was developed and verified.

## 2. Computational pilot

### 2.1 Protocol and solvers

For an instance (A, B, α, β), define

den(x) = xᵀBx + β,  num(x) = xᵀAx + α,  f(x) = num(x)/den(x),

and for λ ∈ ℝ define

G_λ(x) = num(x) − λ den(x),  F(λ) = min_{x∈{−1,1}ⁿ} G_λ(x).

The Dinkelbach baseline updates λ_{k+1} = f(x_k), where x_k minimizes G_{λ_k} over {−1,1}ⁿ. The exact inner solver used exhaustive enumeration. The heuristic inner solvers were:

- spectral relaxation: take the sign of a minimum eigenvector of A − λB;
- SDP relaxation: solve min{tr((A − λB)X) + α − λβ : X ⪰ 0, diag(X) = 1} with CVXPY, using CLARABEL with SCS fallback;
- continuous relaxation: projected gradient on [−1,1]ⁿ with step size 1/‖2(A − λB)‖₂ and five random restarts, followed by sign rounding;
- optional 1-flip greedy local search, with flip increments Δ = −4 x ⊙ (Mx) + 4 diag(M), where M = A − λB.

The inner error criterion was G_λ(x) ≤ F(λ) + ε with ε = 10⁻⁶. All SDP calls in the pilot returned status optimal under CLARABEL, with no timeout and no fallback.

### 2.2 Exact Dinkelbach behavior

On the pilot instances, exact Dinkelbach converged in 1–4 iterations with final gap to the exhaustive optimum about 10⁻¹⁶. Across n = 4, 6, 8, 10, 12, 14, the mean iteration counts were 2.00, 2.60, 3.00, 3.20, 3.40, 3.60, with maximum 5. The sequence λ_k is nonincreasing: λ₀ = f(1) is the largest value and subsequent values decrease. For example, n = 6, seed 0 gave λ sequence [3.1358, −0.291, −0.8637], and n = 8, seed 1 gave [0.1829, −1.7824, −2.0102, −2.5321]. Thus a check reporting monotone_increasing = False is the expected behavior, not an algorithmic failure.

### 2.3 Inner error violations and the role of local search

Without local search, all three heuristic inner solvers produced violations of the inner error bound on some instances:

- pure spectral rounding: max_inner_gap = 4.417 on n = 6 random seed 101, 5.556 on n = 8 random seed 404, and 12.268 on n = 8 random seed 505; final gaps to the optimum were 0.7512 and 4.908 on the latter two;
- pure projected gradient: max_inner_gap = 1.058 on n = 6 random seed 101 and 1.015 on n = 8 random seed 505;
- pure SDP rounding: violations of 0.3552 on rank1_B n = 6 seed 11, 0.08932 on maxcut_fixed n = 8 seed 303, 1.140×10⁻³ on rank1_psd n = 10 seed 2, and 9.028×10⁻⁴ on rank1_psd n = 10 seed 3.

After adding 1-flip greedy local search, the spectral, SDP, and projected-gradient methods all achieved max_inner_gap about 10⁻¹⁴ on the tested instances, and their final objectives matched the exhaustive optimum. Thus rounding alone is unreliable in this pilot, while local-search correction restored the inner error bound empirically.

The SDP integrality gap was nonzero. For example, n = 8 random seed 505 gave gaps [0.5941, 1.0935, 1.3995, 2.3651] across iterations; n = 8 random seed 404 gave 3.619; n = 6 random seed 101 gave 0.1336; and a diagonal-A instance reached 5.3148. Hence the Shor bound is not tight, and rounding frequently finds the optimum but does not guarantee it. SDP solve times were about 0.0068–1.0398 seconds, while exact inner solves took about 0.0001 seconds.

### 2.4 Max-cut encoding failure and correction

The original max-cut family used A = −W with W ≥ 0 and zero diagonal. This encoding is degenerate: minimizing xᵀ(−W)x corresponds to a minimum-cut problem, and x = 1 is trivially optimal. For n = 6 seed 303, true_opt_f = −2.180928 = f(1); for n = 8 seed 606, true_opt_f = −3.373990 = f(1). All seven solvers terminated in one step. The corrected encoding A = +W was tested on n = 6, 8 with seeds 303, 606, 707. All six instances had ones_optimal = False, exact Dinkelbach converged in 2–3 steps, and max-cut values ranged from 4.2937 to 9.0611. For example, n = 6 seed 303 gave true_opt_f = −0.8297, f(1) = 1.9330, maxcut = 4.5373; n = 8 seed 707 gave true_opt_f = −0.8543, f(1) = 3.4211, maxcut = 9.0611. The lesson is that the max-cut special case requires A = +W; A = −W degenerates to a trivial minimum-cut instance.

### 2.5 Rank and diagonal structure probes

These are observations, not theorems:

- rank(A) ≤ 1 with A positive semidefinite: A = aaᵀ, B = I, α = 0, β = n + 1 gives f(x) = (aᵀx)²/(n + 1), equivalent to number partitioning min |Σ a_i x_i|, which is NP-hard. For n = 6, 8, 10 and seeds 1, 2, 3, partition residuals were 0.0053–0.1934; exact Dinkelbach took 2 steps; SDP mostly hit the optimum but showed inner violations about 10⁻³ at n = 10 seeds 2 and 3.
- rank(A) ≤ 1 with A negative semidefinite: A = −aaᵀ, B = I, α = 0, β = n + 1 gives min −(aᵀx)², attained at x = sign(a); all 9 tested instances had sign_a_optimal = True.
- rank(B) ≤ 1: no clean structure was observed; SDP integrality gaps ranged from 0.1779 to 1.8132, and some solvers violated the inner error bound.
- A diagonal: xᵀAx = Σ A_ii is constant, so the problem reduces to a single quadratic program in xᵀBx, still generally NP-hard; ones_opt = False was observed, with SDP gaps up to 5.3148.
- B diagonal: the denominator is constant, reducing to min xᵀAx, still generally NP-hard; ones_opt = False was observed, with SDP gaps up to 1.896.
- rank(A) ≤ 1 and rank(B) ≤ 1: SDP gaps ranged from 0.0 to 0.1859.

The overall observation is that low rank alone does not imply tractability; for rank-one A, the sign of the rank-one factor determines whether the problem reduces to number partitioning or to a trivial sign choice.

## 3. Sign-condition lemma

### 3.1 Statement and proof

Lemma. Let n ≥ 1, let A and B be arbitrary real n×n matrices (symmetry is not assumed), and let α, β ∈ ℝ. Assume:

(a) A_ij ≤ 0 for all i ≠ j;
(b) B_ij ≥ 0 for all i ≠ j;
(c) xᵀBx + β > 0 for every x ∈ {−1,1}ⁿ;
(d) 1ᵀA1 + α ≥ 0, where 1 = (1, …, 1)ᵀ.

Then f(x) ≥ f(1) for every x ∈ {−1,1}ⁿ; that is, x = 1 is a global minimizer of f over {−1,1}ⁿ. No restriction is placed on the diagonal entries of A or B.

Proof. Let x ∈ {−1,1}ⁿ. Since x_i² = 1 and x_i x_j ≤ 1, expanding without symmetry gives

xᵀAx = Σ_i A_ii + Σ_{i≠j} A_ij x_i x_j ≥ Σ_i A_ii + Σ_{i≠j} A_ij = 1ᵀA1,

using (a). Hence num(x) = xᵀAx + α ≥ 1ᵀA1 + α = num(1) ≥ 0 by (d). Similarly, using (b),

xᵀBx = Σ_i B_ii + Σ_{i≠j} B_ij x_i x_j ≤ Σ_i B_ii + Σ_{i≠j} B_ij = 1ᵀB1,

so den(x) = xᵀBx + β ≤ 1ᵀB1 + β = den(1), and by (c), 0 < den(x) ≤ den(1). Therefore

f(x) = num(x)/den(x) ≥ num(1)/den(x) ≥ num(1)/den(1) = f(1),

where the second inequality uses num(1) ≥ 0 and 0 < den(x) ≤ den(1). ∎

### 3.2 Sharpness

Each of (a), (b), and (d) is necessary:

- Dropping (d): n = 2, A = [[0, −3/4], [−3/4, 0]], α = −7/2, B = [[0, 1], [1, 0]], β = 3. Then den(x) = 2x₁x₂ + 3 ∈ {1, 5}, so (a), (b), (c) hold, but 1ᵀA1 + α = −5 < 0 and f(1,1) = −1 > −2 = f(1,−1).
- Dropping (a): n = 2, A = [[0, 1], [1, 0]], α = 0, B = I, β = 3. Then f(x) = 2x₁x₂/5, so f(1) = 0.4 > −0.4 = f(1,−1).
- Dropping (b): n = 2, A = [[2, −1], [−1, 2]], α = 0, B = [[0, −1], [−1, 0]], β = 3. Then den(1) = 1, den(1,−1) = 5, num(1) = 2, num(1,−1) = 6, so f(1) = 2 > 6/5 = f(1,−1).

Numerical checks were consistent: for n = 4, 6, 8, 10 and 20 random matrices per n with nonpositive off-diagonal entries, max |min_x xᵀMx − 1ᵀM1| = 3.55×10⁻¹⁴; four sign-condition instances (n = 6, 8, seeds 11, 22) all had ones_optimal = True. The lemma passed intermediate verification after a redundant symmetry assumption was removed; the first submission failed because symmetry was never used in the proof. It is an intermediate result, not the project-level final theorem.

## 4. Certified bracketing theorem

### 4.1 Statement

Theorem A (Certified bracketing for binary fractional quadratic programming). Let n ≥ 1, let A and B be real symmetric n×n matrices, and let α, β ∈ ℝ. Assume xᵀBx + β > 0 for every x ∈ {−1,1}ⁿ. Define

den(x) = xᵀBx + β > 0,  num(x) = xᵀAx + α,  f(x) = num(x)/den(x),  f* = min_{x∈{−1,1}ⁿ} f(x),

d_min = min_{x∈{−1,1}ⁿ} den(x) > 0,  D_max = max_{x∈{−1,1}ⁿ} den(x) > 0.

For λ ∈ ℝ define

G_λ(x) = num(x) − λ den(x),  F(λ) = min_{x∈{−1,1}ⁿ} G_λ(x),

and let

L(λ) = min{ tr((A − λB)X) + α − λβ : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }

be the Shor/SDP relaxation of F(λ). Define S = {λ ∈ ℝ : L(λ) ≥ 0} and t* = sup S, with the convention sup ∅ = −∞. Then:

1. L(λ) ≤ F(λ) for every λ ∈ ℝ.
2. L is concave on ℝ; S is a convex subset of ℝ, hence an interval (possibly empty); S ⊆ (−∞, f*]; consequently t* ≤ f*.
3. For every λ ∈ ℝ: if L(λ) ≥ 0 then f* ≥ λ + L(λ)/D_max; if L(λ) < 0 then f* ≥ λ + L(λ)/d_min.
4. Consequently

f* ≥ max{ t*, sup_{λ∈ℝ, L(λ)<0} (λ + L(λ)/d_min), sup_{λ∈ℝ, L(λ)≥0} (λ + L(λ)/D_max) },

and for every x̂ ∈ {−1,1}ⁿ one has f* ≤ f(x̂). In particular, taking λ = f* in (3): F(f*) = 0, and if L(f*) < 0 then f* ≥ f* + L(f*)/d_min, so the certified lower bound at λ = f* is f* + L(f*)/d_min and the certified gap is at most |L(f*)|/d_min.

### 4.2 Proof

(1) Let x ∈ {−1,1}ⁿ and X = xxᵀ. Then X is symmetric, X ⪰ 0 because vᵀXv = (vᵀx)² ≥ 0, diag(X) = (x_i²)_i = 1, and

tr((A − λB)X) = tr((A − λB)xxᵀ) = xᵀ(A − λB)x = xᵀAx − λxᵀBx.

Hence tr((A − λB)X) + α − λβ = xᵀAx + α − λ(xᵀBx + β) = G_λ(x). Since X is feasible for the SDP defining L(λ), L(λ) ≤ G_λ(x). Taking the minimum over x gives L(λ) ≤ F(λ).

(2) The feasible set 𝒳 = {X ∈ Sⁿ : X ⪰ 0, diag(X) = 1} is nonempty (it contains 11ᵀ) and does not depend on λ. For each fixed X ∈ 𝒳, the map λ ↦ tr(AX) + α − λ(tr(BX) + β) is affine in λ. Hence L, being the pointwise infimum of a family of affine functions on ℝ, is concave. Therefore S = {λ : L(λ) ≥ 0}, the superlevel set of a concave function, is convex, i.e. an interval (possibly empty). If λ ∈ S, then F(λ) ≥ L(λ) ≥ 0 by (1). But F(λ) = min_x den(x)(f(x) − λ) and den(x) > 0 for all x, so F(λ) ≥ 0 forces f(x) − λ ≥ 0 for every x, i.e. λ ≤ f*. Hence S ⊆ (−∞, f*], and therefore t* = sup S ≤ f* (with sup ∅ = −∞).

(3) Fix λ ∈ ℝ. For every x ∈ {−1,1}ⁿ we have f(x) − λ = G_λ(x)/den(x) ≥ F(λ)/den(x), i.e.

(∗)  f(x) ≥ λ + F(λ)/den(x)  for all x ∈ {−1,1}ⁿ.

We first record two consequences of (∗), split by the sign of F(λ).

Case A: F(λ) ≥ 0. Since 0 < den(x) ≤ D_max, (∗) gives f(x) ≥ λ + F(λ)/D_max for all x, hence f* ≥ λ + F(λ)/D_max ≥ λ, where the last inequality uses F(λ) ≥ 0 and D_max > 0.

Case B: F(λ) < 0. Since den(x) ≥ d_min > 0, (∗) gives f(x) ≥ λ + F(λ)/d_min for all x, hence f* ≥ λ + F(λ)/d_min.

Now let λ ∈ ℝ be arbitrary and split on the sign of L(λ).

If L(λ) ≥ 0: by (1), F(λ) ≥ L(λ) ≥ 0, so Case A applies and gives f* ≥ λ + F(λ)/D_max ≥ λ + L(λ)/D_max.

If L(λ) < 0: split further on the sign of F(λ). If F(λ) < 0, Case B gives f* ≥ λ + F(λ)/d_min ≥ λ + L(λ)/d_min, using F(λ) ≥ L(λ) and d_min > 0. If F(λ) ≥ 0, Case A gives f* ≥ λ, and since L(λ) < 0 and d_min > 0 we have λ > λ + L(λ)/d_min, so f* ≥ λ + L(λ)/d_min as well. Hence in both subcases f* ≥ λ + L(λ)/d_min. This proves both assertions of (3).

(4) The first inequality is the combination of (2), giving f* ≥ t*, with the two bounds of (3) applied to all λ with L(λ) < 0 and all λ with L(λ) ≥ 0 respectively. The second inequality f* ≤ f(x̂) holds for every x̂ ∈ {−1,1}ⁿ by definition of f* as a minimum over {−1,1}ⁿ. Finally, at λ = f* we have F(f*) = min_x den(x)(f(x) − f*) = 0, attained at any minimizer x* of f since den(x*) > 0. Thus if L(f*) < 0, the second assertion of (3) yields f* ≥ f* + L(f*)/d_min; the certified lower bound at λ = f* is f* + L(f*)/d_min and the certified gap is f* − (f* + L(f*)/d_min) = −L(f*)/d_min = |L(f*)|/d_min. ∎

Theorem A passed final verification. An earlier final submission failed because part (3) applied the bound f* ≥ λ + F(λ)/d_min outside the case F(λ) < 0 in which it was derived; the repaired proof above splits explicitly on the sign of F(λ) before splitting on the sign of L(λ).

### 4.3 Sharpness and counterexamples

The sign choice in (3) is necessary. The unconditional bound f* ≥ λ + F(λ)/D_max is false. Take n = 2, A = [[0, 1], [1, 0]], α = 0, B = [[0, 1], [1, 0]], β = 3. Then den(x) = 2x₁x₂ + 3 ∈ {1, 5}, so d_min = 1 and D_max = 5, and f* = −2. At λ = f(1) = 0.4, F(λ) = −2.4. The incorrect bound gives λ + F(λ)/D_max = 0.4 − 2.4/5 = −0.08 > −2 = f*, while the correct bound gives λ + F(λ)/d_min = 0.4 − 2.4/1 = −2 = f*.

The analogous attempted upper bound λ + G_λ(x̂)/d_min is also invalid. Since U = G_λ(x̂) = den(x̂)(f(x̂) − λ), we have λ + U/d_min = λ + (den(x̂)/d_min)(f(x̂) − λ), which is strictly below f(x̂) when den(x̂) > d_min and f(x̂) < λ. Numerical search over n = 3 random instances found three explicit cases with bad_upper < f*: trial 0 had f* = −0.239669 and bad_upper = −0.345234; trial 3 had f* = −0.282465 and bad_upper = −5.140794; trial 7 had f* = −1.869689 and bad_upper = −6.547922. The only valid upper bound used is f(x̂) for a feasible x̂.

The set S can be empty. With A = −I, α = 0, B equal to the adjacency matrix of C₅, and β = 7, one has den(x) ∈ [1, 17] and L(λ) < 0 for all λ, so t* = −∞. Hence Theorem A deliberately does not claim S ≠ ∅.

### 4.4 Numerical audit and certified intervals

A numerical audit of Theorem A was performed on 18 instances (random n = 4, 5, 6; varying-denominator n = 4, 5, 6; max-cut n = 5, 6) over a 13-point λ grid, computing L(λ) by SDP with CLARABEL and F(λ) by exhaustive enumeration. The six assertions relaxation L ≤ F, concavity, the negative-L bound, the positive-L bound, t* ≤ f*, and the bound at λ = f* all passed, with maximal violations at most 1.81×10⁻⁷ against tolerance 10⁻⁶. On six instances L(f*) was approximately zero within solver precision, so the certified gap vanished there. This audit is supporting numerical evidence, not a substitute for the proof.

A certified Dinkelbach and grid-bracketed bisection implementation produced valid brackets on 11 of 11 tested instances. Merging the Dinkelbach and bisection bounds gave certified gaps with minimum 8.676×10⁻⁹, median 2.905×10⁻², and maximum 4.331. Representative merged intervals are:

| Instance | f* | Certified interval [lo, hi] | Gap | L(f*) |
|---|---:|---:|---:|---:|
| random n=6 s=101 | −0.825399 | [−0.854447, −0.825399] | 2.905×10⁻² | −0.133628 |
| random n=6 s=202 | −1.710076 | [−1.710076, −1.710076] | 2.259×10⁻⁸ | 0 |
| random n=8 s=404 | −3.784120 | [−5.290675, −3.784120] | 1.507 | −3.619017 |
| random n=8 s=505 | −7.119632 | [−8.926140, −7.119632] | 1.807 | −2.365142 |
| maxcut n=6 s=303 | −0.829737 | [−0.829737, −0.829737] | 8.676×10⁻⁹ | 0 |
| maxcut n=8 s=707 | −0.854260 | [−0.988031, −0.854260] | 1.338×10⁻¹ | −1.160214 |
| rank1_psd n=6 s=1 | 0.002877 | [−0.000000, 0.002877] | 2.877×10⁻³ | −0.037406 |
| rank1_psd n=8 s=2 | 0.000056 | [−0.000000, 0.000056] | 5.580×10⁻⁵ | −0.000948 |
| rank1_psd n=10 s=3 | 0.000011 | [−0.000000, 0.000011] | 1.080×10⁻⁵ | −0.000227 |
| varying_den n=6 s=11 | −3.831309 | [−5.457742, −3.831309] | 1.626 | −2.001029 |
| varying_den n=8 s=12 | −1.424385 | [−5.755826, −1.424385] | 4.331 | −4.779837 |

The structural observation is that at λ = f* one has F(f*) = 0, so when L(f*) < 0 the certified lower bound is f* + L(f*)/d_min and the certified gap is approximately |L(f*)|/d_min. The measured gaps are of the same order as this prediction; merging with bisection can tighten some instances. Thus certificate quality is governed by the Shor integrality gap at the optimal Dinkelbach parameter, consistent with the nonzero SDP integrality gaps observed in the pilot.

## 5. Failure modes, limitations, and open conditions

Several mathematical and computational pitfalls were identified and corrected:

- The original max-cut family A = −W was degenerate and did not test max-cut; the corrected family uses A = +W.
- Pure spectral, projected-gradient, and SDP rounding violated the inner error bound on some instances; adding 1-flip local search restored the bound empirically, but no global guarantee is claimed for the heuristic.
- The unconditional lower bound f* ≥ λ + L(λ)/D_max is false and produced inverted intervals on 6 of 9 instances; the correct denominator depends on the sign of F(λ).
- The attempted upper bound λ + G_λ(x̂)/d_min is invalid and produced inverted intervals on 8 of 11 instances; only feasible-point values f(x̂) are valid upper bounds.
- A bisection bracket assumption L(f_min − 1) ≥ 0 failed on 4 of 11 instances because the Shor bound can be negative even when F > 0; a grid scan of L was used instead.
- Random sign-condition instances did not expose the necessity of condition (d); explicit hand-constructed counterexamples were required.

The general binary fractional quadratic program remains NP-hard. The rank and diagonal probes are observations only and do not establish polynomial solvability under rank or sign conditions. Theorem A provides certified lower and upper bounds, but the certified gap is controlled by the Shor integrality gap at λ = f* and can be large; S may be empty. The sign-condition lemma is an intermediate verified result, while Theorem A is the final verified project result. No acceleration study of step-size or stopping-rule modifications was carried out.
