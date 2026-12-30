## 1. Prior verified baseline and scope of the extension

The previous report established a verified convergence theory for the inexact Dinkelbach iteration on fractional quadratic programs. For a nonempty compact convex set S, symmetric matrices A and B, vectors a and b, and scalars α and β, it considered N(x) = x^T A x + 2 a^T x + α, D(x) = x^T B x + 2 b^T x + β, and f(x) = N(x)/D(x), under 0 < δ ≤ D(x) ≤ M on S. With λ* = min_S f, G_λ(x) = N(x) − λ D(x), F(λ) = min_S G_λ(x), and an ε-accurate oracle G_{λ_k}(x_k) ≤ F(λ_k) + ε, the algorithm sets λ_0 = f(ξ) for an initialization point ξ ∈ S and λ_{k+1} = f(x_k). The earlier theorem proved: F is concave and strictly decreasing with slope bounds δ ≤ (F(λ_1) − F(λ_2))/(λ_2 − λ_1) ≤ M for λ_1 < λ_2, with F(λ*) = 0 and the corresponding sign properties; in the exact case λ* ≤ λ_{k+1} ≤ λ_k and e_{k+1} = λ_{k+1} − λ* ≤ (1 − δ/M)e_k; in the inexact case e_{k+1} ≤ ε/δ + (1 − δ/M)(e_k − ε/δ)_+ and e_k ≤ ε/δ + (1 − δ/M)^k (e_0 − ε/δ)_+, with the iteration-complexity estimate k ≥ (M/δ) log((e_0 − ε/δ)/(η − ε/δ)) for η > ε/δ, including the boundary case δ = M. In the convex–concave quadratic regime A ⪰ 0 and B ⪯ 0, the subproblem matrix Q_λ = A − λ B is positive semidefinite, so every parametric subproblem is a convex quadratic program. The earlier report also recorded numerical agreement with independent continuous SLSQP references on box and simplex instances and a passed final verification.

The present extension has two components. First, the convergence theory is sharpened by replacing the worst-case denominator lower level δ by the denominator level D̂ attained on the optimal set: D̂ = max{D(x) : f(x) = λ*}. This produces a denominator-adaptive recursion, an unconditional asymptotic floor formula, exact-oracle rigidity and superlinearity, a relative-accuracy variant, a computable error sandwich, and two sharpness instances. Second, the extension reports stress tests of the Dinkelbach bound on convex–concave random instances, controlled ε-oracle floors, and nonconvex or B-not-negative-semidefinite instances, together with documented oracle failures and hypothesis violations.

## 2. Setting and the final verified denominator-adaptive theorem

The final verified extension theorem uses the following setting. Let S ⊂ R^n be compact, let N, D : S → R be continuous, and suppose 0 < δ ≤ D(x) ≤ M for all x ∈ S. Set f = N/D, let λ* = min_{x∈S} f(x), assume λ* is attained, and let X* = argmin_S f. Define D̂ = max_{x∈X*} D(x), which is attained because X* is compact and D is continuous. Assume λ_0 ≥ λ*. The iterates x_k ∈ S satisfy G_{λ_k}(x_k) ≤ F(λ_k) + ε_k where G_λ(x) = N(x) − λ D(x) and F(λ) = min_{x∈S} G_λ(x). Set λ_{k+1} = f(x_k), e_k = λ_k − λ* ≥ 0, and d_k = D(x_k). No convexity of N or D is assumed anywhere in the convergence theorem.

The verified conclusions are as follows.

(A) One-step inequality: e_{k+1} ≤ e_k(1 − D̂/d_k) + ε_k/d_k.

(B) Sharpened linear bound: if ε_k ≡ ε, then with ρ̂ = 1 − D̂/M, e_k ≤ ε/δ + ρ̂^k (e_0 − ε/δ)_+ for all k ≥ 0.

(C) Unconditional asymptotic floor: for constant oracle error ε_k ≡ ε,

    limsup_{k→∞} e_k ≤ ε / min(D̂, liminf_k d_k).

In particular limsup e_k ≤ ε/δ always.

(D) Exact oracle (ε_k ≡ 0, so x_k ∈ argmin_S G_{λ_k}). Either e_k = 0 for some k, and then e_j = 0 for all j ≥ k; or e_k > 0 for all k, and then d_k ≥ D̂ for all k, every limit point x̄ of the sequence (x_k) satisfies f(x̄) = λ* and D(x̄) = D̂, consequently d_k → D̂, and e_{k+1}/e_k → 0. Thus exact-oracle Dinkelbach iteration is o-linear, or superlinear, without any uniqueness or selection-rate hypothesis.

(E) Relative-accuracy oracle. Let 0 ≤ γ_k ≤ δ/2 with γ_k → 0, and assume ε_k ≤ γ_k e_k for all k. Then e_k → 0. Moreover, with the same dichotomy as in (D): either e_k = 0 for some k and then e_j = 0 for all j ≥ k, with no assertion on d_j in that branch; or e_k > 0 for all k, and then d_k → D̂ and e_{k+1}/e_k → 0.

(F) Computable sandwich and admissible rule. For all k, F(λ_k) ≤ 0 and

    −F(λ_k)/M ≤ e_k ≤ −F(λ_k)/δ.

Consequently, for any sequence 0 ≤ γ_k ≤ δ/2, the implementable rule ε_k = (γ_k/M)(−F(λ_k)) yields a nonnegative ε_k satisfying ε_k ≤ γ_k e_k, so it is admissible for (E).

(G) Sharpness on S = [0,1] with D(x) = 1 + x, so δ = 1 and M = 2.

(G)(i) Let N(x) = x(1 + x) and f(x) = x, so λ* = 0, X* = {0}, and D̂ = 1. Take ε ∈ (0,1) and λ_0 ∈ (ε,1], with λ_0 > ε strict; the degenerate start λ_0 = ε is excluded and would give the constant orbit e_k ≡ ε. Define the saturating ε-oracle by (1 + x_k)(x_k − λ_k) = −λ_k + ε. Then λ_{k+1} = g(λ_k), where g(λ) = [−(1 − λ) + sqrt((1 − λ)^2 + 4ε)]/2. The iterates satisfy λ_k ↓ ε, so e_k ↓ ε = ε/δ, and e_k > ε for every k. The secant ratio (e_{k+1} − ε)/(e_k − ε) converges to g'(ε) = ε/(1 + ε). Hence for every c > 1 = δ and every ρ ∈ (0,1), any bound of the form e_k ≤ ε/c + ρ^k(e_0 − ε/c)_+ fails for all large k on this instance. Thus ε/δ is the sharp uniform floor.

(G)(ii) Let N(x) = 2 + x − x^2 = (1 + x)(2 − x) and f(x) = 2 − x, so λ* = 1, X* = {1}, and D̂ = D(1) = 2. Restrict to ε ∈ (0,1/2] and λ_0 ∈ [1,2], equivalently e_0 ∈ [0,1]. Define φ_ε(e) = [(2 + e) − sqrt((2 + e)^2 − 4ε)]/2 on [0,1]. Then φ_ε maps [0,1] into [0,1], is strictly decreasing, satisfies |φ_ε'(e)| ≤ (1 − sqrt(1 − ε))/(2 sqrt(1 − ε)) ≤ 0.208 < 1 on [0,1], and has the unique fixed point ε/2. The oracle x_k = 1 − φ_ε(e_k) is admissible with G_{λ_k}(x_k) = F(λ_k) + ε, and e_{k+1} = φ_ε(e_k) → ε/2 = ε/D̂ < ε = ε/δ.

This theorem is the final project-level extension result and passed final-scope verification on the fourth submission, with assumption use, calculation correctness, and logical correctness all accepted.

## 3. Proof of the denominator-adaptive theorem

### Preliminaries

For x ∈ X*, N(x) = λ* D(x), so

    G_{λ_k}(x) = N(x) − λ_k D(x) = (λ* − λ_k)D(x) = −e_k D(x).

Hence F(λ_k) ≤ −e_k D(x) for every x ∈ X*. Taking the maximum over X* gives

    (P1)  F(λ_k) ≤ −e_k D̂ ≤ −δ e_k.

On the other hand, for every x ∈ S, G_{λ_k}(x) = D(x)(f(x) − λ_k) ≥ D(x)(λ* − λ_k) = −e_k D(x) ≥ −e_k M, so

    (P2)  F(λ_k) ≥ −e_k M.

In particular F(λ_k) ≤ 0. Also e_k ≥ 0, since λ_0 ≥ λ* and λ_{k+1} = f(x_k) ≥ λ*.

### Proof of (A)

Since λ_{k+1} = N(x_k)/D(x_k), we have G_{λ_k}(x_k) = N(x_k) − λ_k D(x_k) = d_k(λ_{k+1} − λ_k). Therefore e_{k+1} = e_k + G_{λ_k}(x_k)/d_k. By the oracle inequality and (P1),

    e_{k+1} ≤ e_k + (F(λ_k) + ε_k)/d_k
             ≤ e_k + (−e_k D̂ + ε_k)/d_k
             = e_k(1 − D̂/d_k) + ε_k/d_k.

This proves (A).

### Proof of (B)

Assume ε_k ≡ ε and put E = ε/D̂. Since D̂ ≥ δ, E ≤ ε/δ. The identity

    (1 − D̂/d_k)(e_k − E) + E = e_k(1 − D̂/d_k) + E D̂/d_k
                                  = e_k(1 − D̂/d_k) + ε/d_k

gives e_{k+1} − E ≤ (1 − D̂/d_k)(e_k − E). There are four cases.

Case (i): e_k ≥ ε/δ and d_k ≥ D̂. Then 0 ≤ 1 − D̂/d_k ≤ 1 − D̂/M = ρ̂, so

    e_{k+1} ≤ ρ̂ e_k + E(1 − ρ̂) ≤ ρ̂ e_k + (ε/δ)(1 − ρ̂)
             = ε/δ + ρ̂(e_k − ε/δ).

Case (ii): e_k ≥ ε/δ and d_k < D̂. Then e_{k+1} ≤ ε/d_k ≤ ε/δ ≤ ε/δ + ρ̂(e_k − ε/δ).

Case (iii): e_k ≤ ε/δ and d_k ≥ D̂. Then

    e_{k+1} ≤ (ε/δ)(1 − D̂/d_k) + ε/d_k
             = ε/δ + (ε/d_k)(1 − D̂/δ) ≤ ε/δ,

because D̂ ≥ δ.

Case (iv): e_k ≤ ε/δ and d_k < D̂. Then e_{k+1} ≤ ε/d_k ≤ ε/δ.

Thus in all cases e_{k+1} ≤ ε/δ + ρ̂(e_k − ε/δ)_+. Induction with b_k = ε/δ + ρ̂^k(e_0 − ε/δ)_+ gives e_k ≤ b_k: if e_k ≤ ε/δ, then e_{k+1} ≤ ε/δ ≤ b_{k+1}; if e_k > ε/δ, then e_{k+1} ≤ ε/δ + ρ̂(e_k − ε/δ) ≤ ε/δ + ρ̂(b_k − ε/δ) = b_{k+1}. This proves (B).

### Proof of (C)

Let d_- = liminf_k d_k ≥ δ. Fix ρ ∈ (0,d_-) and η > 0. Put L = max(ε/D̂, ε/(d_- − ρ)) and c = L + η.

Descent. If e_k ≥ c, then by (A) with ε_k ≡ ε,

    e_{k+1} ≤ e_k + (ε − e_k D̂)/d_k ≤ e_k + (ε − cD̂)/d_k ≤ e_k − η D̂/M,

because c ≥ ε/D̂ + η and d_k ≤ M. Hence each step with e_k ≥ c decreases e_k by at least η D̂/M > 0, so e_k ≥ c can occur only finitely often.

Invariance. Choose k large enough that d_k ≥ d_- − ρ and e_k ≤ c. If d_k ≥ D̂, then e_{k+1} ≤ c(1 − D̂/d_k) + ε/d_k = c + (ε − cD̂)/d_k ≤ c since c > ε/D̂. If d_k < D̂, then e_k(1 − D̂/d_k) ≤ 0, so e_{k+1} ≤ ε/d_k ≤ ε/(d_- − ρ) ≤ L < c. Hence e_k ≤ c for all large k, and limsup e_k ≤ c. Letting η ↓ 0 and then ρ ↓ 0 gives

    limsup e_k ≤ max(ε/D̂, ε/d_-) = ε/min(D̂, d_-) ≤ ε/δ,

because D̂ ≥ δ and d_- ≥ δ. This proves (C).

### Proof of (D)

If e_k = 0 for some k, then λ_k = λ*, F(λ_k) = 0, and exactness gives G_{λ_k}(x_k) = F(λ_k) = 0. Hence x_k ∈ X* and λ_{k+1} = f(x_k) = λ*, so e_j = 0 for all j ≥ k.

Otherwise e_k > 0 for all k. From (A) with ε_k = 0,

    0 ≤ e_{k+1} ≤ e_k(1 − D̂/d_k),

so d_k ≥ D̂ for every k. By (B) with ε = 0, e_k ≤ ρ̂^k e_0 → 0, so λ_k → λ*. Since |G_λ − G_μ| ≤ M|λ − μ| on S and the minimum over the compact set S is continuous, F is continuous and F(λ_k) → F(λ*) = 0. For a convergent subsequence x_{k_j} → x̄ ∈ S, exactness gives G_{λ_{k_j}}(x_{k_j}) = F(λ_{k_j}) → 0, hence G_{λ*}(x̄) = 0. As D(x̄) ≥ δ > 0, this means f(x̄) = λ*, so x̄ ∈ X* and D(x̄) ≤ D̂. On the other hand D(x̄) = lim_j d_{k_j} ≥ D̂. Thus D(x̄) = D̂ for every subsequential limit of the bounded sequence (d_k), so d_k → D̂. Finally,

    e_{k+1}/e_k ≤ 1 − D̂/d_k = (d_k − D̂)/d_k → 0.

This proves (D).

### Proof of (E)

Assume ε_k ≤ γ_k e_k with 0 ≤ γ_k ≤ δ/2 and γ_k → 0. By (A),

    e_{k+1} ≤ e_k(1 − D̂/d_k) + γ_k e_k/d_k
             = e_k(1 − (D̂ − γ_k)/d_k)
             ≤ e_k(1 − (D̂ − γ_k)/M).

Since γ_k ≤ δ/2 ≤ D̂/2, we have D̂ − γ_k ≥ D̂/2 ≥ δ/2 > 0, hence e_{k+1} ≤ e_k(1 − δ/(2M)) and e_k → 0.

If e_k = 0 for some k, then λ_k = λ*, F(λ_k) = 0, and G_{λ_k}(x_k) ≤ F(λ_k) + γ_k e_k = 0, so x_k ∈ X* and e_{k+1} = 0; by induction e_j = 0 for all j ≥ k. No statement is made about d_j in this branch, because X* may contain points with D < D̂.

In the branch e_k > 0 for all k, every limit point x̄ of (x_k) satisfies

    G_{λ*}(x̄) ≤ lim_j (F(λ_{k_j}) + γ_{k_j} e_{k_j}) = 0,

so x̄ ∈ X* and D(x̄) ≤ D̂. From (A) and ε_k ≤ γ_k e_k,

    0 ≤ d_k e_{k+1} ≤ e_k(d_k − D̂) + γ_k e_k = e_k(d_k − D̂ + γ_k).

Because e_k > 0, this forces d_k ≥ D̂ − γ_k, so liminf d_k ≥ D̂. Combined with D(x̄) ≤ D̂ for every subsequential limit, this yields d_k → D̂. Then

    e_{k+1}/e_k ≤ 1 − (D̂ − γ_k)/d_k → 0.

This proves (E).

### Proof of (F)

By (P1) with D̂ ≥ δ, F(λ_k) ≤ −δ e_k, hence e_k ≤ −F(λ_k)/δ. By (P2), F(λ_k) ≥ −M e_k, hence e_k ≥ −F(λ_k)/M. Also F(λ_k) ≤ 0. Therefore, for 0 ≤ γ_k ≤ δ/2,

    ε_k = (γ_k/M)(−F(λ_k))

satisfies ε_k ≥ 0 and ε_k = γ_k(−F(λ_k)/M) ≤ γ_k e_k. Thus the rule is admissible for (E).

### Proof of (G)(i)

Let S = [0,1], D(x) = 1 + x, N(x) = x(1 + x), and f(x) = x. Then λ* = 0, X* = {0}, D̂ = D(0) = 1 = δ, and M = 2. The parametric function is G_λ(x) = (1 + x)(x − λ). For λ ∈ [0,1], ∂_x G_λ(x) = 2x + 1 − λ ≥ 0 on [0,1], so F(λ) = G_λ(0) = −λ.

Take ε ∈ (0,1) and λ_0 ∈ (ε,1]. Let x_k be the unique root in (0,1] of p(x) = x^2 + (1 − λ_k)x − ε = 0:

    x_k = g(λ_k) = [−(1 − λ_k) + sqrt((1 − λ_k)^2 + 4ε)]/2.

Since p(0) = −ε < 0 and p(1) = 2 − λ_k − ε > 0, x_k ∈ (0,1]. Moreover G_{λ_k}(x_k) = (1 + x_k)(x_k − λ_k) = −λ_k + ε = F(λ_k) + ε, so the oracle inequality holds with equality, and λ_{k+1} = f(x_k) = x_k = g(λ_k).

Differentiating the quadratic relation gives

    g'(λ) = (1/2)[1 − (1 − λ)/sqrt((1 − λ)^2 + 4ε)] > 0,

because sqrt((1 − λ)^2 + 4ε) > |1 − λ| ≥ 1 − λ. Also g(ε) = ε. For λ > ε, the inequality g(λ) ≤ λ is equivalent to 4ε ≤ 4λ, so ε < g(λ) < λ. By induction, ε < λ_k < λ_{k−1} ≤ 1 for all k ≥ 1. Since g has no fixed point in [ε,1] other than ε, λ_k ↓ ε. Hence e_k = λ_k ↓ ε = ε/δ and e_k > ε for every k.

Because g is C^1 near ε,

    (e_{k+1} − ε)/(e_k − ε) = (g(e_k) − g(ε))/(e_k − ε) → g'(ε).

Using sqrt((1 − ε)^2 + 4ε) = 1 + ε, we obtain g'(ε) = (1/2)[1 − (1 − ε)/(1 + ε)] = ε/(1 + ε). Note that g''(λ) = 2ε/((1 − λ)^2 + 4ε)^{3/2} > 0, so g is strictly convex and the secant ratio exceeds g'(ε) for e_k > ε; only the limit statement is claimed.

For sharpness, if a bound e_k ≤ ε/c + ρ^k(e_0 − ε/c)_+ with c > 1 = δ and ρ ∈ (0,1) held, taking k → ∞ would give lim e_k ≤ ε/c < ε, contradicting lim e_k = ε. Thus no uniform floor constant ε/c with c > δ can hold. The excluded start λ_0 = ε gives the constant orbit e_k ≡ ε and no secant ratio.

### Proof of (G)(ii)

Let S = [0,1], D(x) = 1 + x, N(x) = (1 + x)(2 − x), and f(x) = 2 − x. Then λ* = 1, X* = {1}, δ = 1, M = 2, and D̂ = D(1) = 2. The subproblem function is

    G_λ(x) = (1 + x)(2 − x − λ) = 2 − λ + x(1 − λ) − x^2,

which is concave in x. Its minimum over [0,1] is therefore attained at an endpoint: G_λ(0) = 2 − λ and G_λ(1) = 2 − 2λ. For λ ≥ 0, F(λ) = 2 − 2λ = −2e where e = λ − 1 ≥ 0, consistent with (P1).

Take ε ∈ (0,1/2] and e_0 ∈ [0,1]. Define

    φ_ε(e) = [(2 + e) − sqrt((2 + e)^2 − 4ε)]/2

on [0,1], the smaller root t of t^2 − (2 + e)t + ε = 0. The discriminant is at least 4 − 2 = 2 > 0. Also φ_ε(e) ≥ 0, and φ_ε(e) ≤ 1 is equivalent to sqrt((2 + e)^2 − 4ε) ≥ e, hence to 4 + 4e ≥ 4ε, which holds because ε ≤ 1/2 and e ≥ 0. Thus φ_ε maps [0,1] into [0,1].

The derivative is φ_ε'(e) = (1/2)[1 − (2 + e)/sqrt((2 + e)^2 − 4ε)] = −φ_ε(e)/sqrt((2 + e)^2 − 4ε) < 0, so φ_ε is strictly decreasing. Moreover,

    |φ_ε'(e)| = φ_ε(e)/sqrt((2 + e)^2 − 4ε)
               ≤ φ_ε(0)/sqrt(4 − 4ε)
               = (1 − sqrt(1 − ε))/(2 sqrt(1 − ε)).

With s = sqrt(1 − ε) ≥ 1/sqrt(2), this bound is at most 0.2071, hence strictly below 1. Therefore φ_ε is a strict contraction of [0,1]. Its fixed point satisfies φ_ε(e) = e iff 2e = ε, so e = ε/2; directly, (2 + ε/2)^2 − 4ε = (2 − ε/2)^2 and 2 − ε/2 > 0, so φ_ε(ε/2) = ε/2.

Set x_k = 1 − t_k with t_k = φ_ε(e_k) ∈ [0,1]. Then 1 + x_k = 2 − t_k and 2 − x_k − λ_k = t_k − e_k, so

    G_{λ_k}(x_k) = (2 − t_k)(t_k − e_k)
                  = −2e_k + t_k(2 + e_k) − t_k^2
                  = −2e_k + ε = F(λ_k) + ε,

using t_k^2 − (2 + e_k)t_k + ε = 0. Also λ_{k+1} = f(x_k) = 2 − x_k = 1 + t_k, i.e. e_{k+1} = t_k = φ_ε(e_k). Banach's fixed point theorem gives e_k → ε/2 = ε/D̂ for every e_0 ∈ [0,1], and ε/2 < ε = ε/δ. This proves (G)(ii).

## 4. Refuted intermediate claims, boundary corrections, and counterexamples

Several natural strengthenings arose during the extension and were found to be false as stated; their corrections are embedded in the verified theorem.

First, in the relative-accuracy branch, it is not true without a termination dichotomy that d_k = D(x_k) always converges to D̂. The counterexample is S = {0,1}, D(0) = 1, D(1) = 2, N ≡ 0, λ_0 = 0, ε_k = 0, with oracle choices x_k = 0 for all k. Then f ≡ 0, λ* = 0, X* = S, D̂ = 2, and e_k = 0 for all k. The relative oracle condition holds because ε_k = 0 ≤ γ_k e_k = 0, and G_{λ_k}(x_k) = F(λ_k) = 0. But d_k = D(0) = 1 does not converge to D̂ = 2, and e_{k+1}/e_k is undefined. This is why (E) asserts denominator convergence and ratio convergence only in the branch e_k > 0 for all k.

Second, the one-sided secant inequality e_{k+1} − ε ≤ (ε/(1 + ε))(e_k − ε) in the first sharpness instance is false. Since g''(λ) = 2ε/((1 − λ)^2 + 4ε)^{3/2} > 0, g is strictly convex, so the secant ratio exceeds g'(ε) for e_k > ε. Numerically, with ε = 1/2 and λ_k = 0.6, g(0.6) ≈ 0.534849, so e_{k+1} − ε ≈ 0.034849, whereas (ε/(1 + ε))(e_k − ε) = (1/3)(0.1) ≈ 0.033333. The verified statement therefore retains only the limit (e_{k+1} − ε)/(e_k − ε) → ε/(1 + ε); the sharpness conclusion uses only lim e_k = ε.

Third, the boundary start λ_0 = ε in (G)(i) produces the constant orbit λ_k ≡ ε, e_k ≡ ε, for which the secant ratio is 0/0. The final theorem therefore requires ε ∈ (0,1) and λ_0 ∈ (ε,1], with λ_0 > ε strict, and proves ε < λ_k < λ_{k−1} ≤ 1 by induction.

Fourth, for the second sharpness instance, the map φ_ε was initially called an increasing contraction on an unrestricted parameter range. In fact φ_ε'(e) = −φ_ε(e)/sqrt((2 + e)^2 − 4ε) < 0, so φ_ε is decreasing, and the domain restrictions ε ∈ (0,1/2], e_0 ∈ [0,1] are necessary to keep the discriminant positive and the invariant interval [0,1] under control. Under those restrictions, the global contraction bound is at most 0.2071, and the unique fixed point is ε/2.

Fifth, an attempted hypothesis-free floor limsup e_k ≤ ε/D̂ is false in general. Its natural invariance argument needs a level c satisfying both c ≥ ε/D̂ and c ≥ ε/d_k. The first sharpness instance has D̂ = δ = 1, saturating oracle e_k ↓ ε, and d_k → 1 + ε, so liminf d_k = 1 + ε > D̂ while ε/liminf d_k = ε/(1 + ε) < ε = limsup e_k. Thus no bound depending only on ε/liminf d_k can hold. The correct unconditional formulation is (C), namely limsup e_k ≤ ε/min(D̂, liminf d_k), which reduces to ε/D̂ when liminf d_k ≥ D̂ and always implies ε/δ.

## 5. Exact, relative, and absolute oracle accuracy

The verified statements separate three regimes.

With an exact oracle (ε_k ≡ 0), the method is rigid and superlinear. Every non-terminated step satisfies d_k ≥ D̂; every limit point is an optimizer that maximizes D over X*; hence d_k → D̂ and e_{k+1}/e_k → 0. This conclusion uses only compactness, continuity, and 0 < δ ≤ D ≤ M, not convexity, differentiability, or uniqueness of the optimizer.

With relative oracle accuracy ε_k ≤ γ_k e_k, 0 ≤ γ_k ≤ δ/2, γ_k → 0, the same asymptotic rigidity and superlinearity survive in the non-terminated branch. The rule ε_k = (γ_k/M)(−F(λ_k)) implements this relative accuracy without knowing λ*: it follows from the sandwich −F(λ_k)/M ≤ e_k ≤ −F(λ_k)/δ.

With absolute accuracy ε_k ≡ ε, the residual has the floor described by (B) and (C). The uniform floor ε/δ is sharp: (G)(i) attains it when D̂ = δ. When D̂ > δ and the oracle keeps liminf d_k ≥ D̂, the sharper asymptotic floor ε/D̂ is obtained; (G)(ii) attains ε/D̂ = ε/2 < ε/δ. Thus ε/δ is the unconditional worst-case constant, while ε/D̂ is the per-instance asymptotic constant under denominator control.

No convexity enters the convergence arguments (A)–(F). In the original quadratic setting, A ⪰ 0 and B ⪯ 0 are used only to make the parametric subproblems convex quadratic programs via Q_λ = A − λ B ⪰ 0, i.e. through part (d) of the earlier report, not through the convergence recursion.

## 6. Empirical stress tests

Three empirical batches were executed in the extension workspace.

Batch 1 was a convex–concave random sweep on box instances, varying dimension, the denominator ratio δ/M, and the initialization point. The batch artifact exp_batch1.json contains 12 rows. The runner reports that every row satisfies the complexity comparison K_obs ≤ K_th, where K_th is the theoretical iteration count, and that the per-step contraction e_{k+1} ≤ ρ e_k with ρ = 1 − δ/M holds at every step. The observed slack K_th/K_obs > 1 is systematic and is consistent with the conservative step −log(1 − δ/M) ≥ δ/M used in the complexity derivation. The initial error e_0 is the dominant factor in K_obs, consistently with the logarithmic dependence in the stated bound. These batch results are runner-reported; an independent re-derivation directly from the artifact was prepared but is not recorded as executed.

Batch 2 tested controlled ε-oracle error at levels ε ∈ {10^-8, 10^-6, 10^-4} on instances with δ = 2, so the predicted floors ε/δ were {5·10^-9, 5·10^-7, 5·10^-5}. The batch artifact exp_batch2.json contains 15 rows. The runner reports that the terminal error plateaus at or below the predicted floor and that the iteration count required to reach λ_k ≤ λ* + η grows without bound as η decreases toward ε/δ. This agrees with the forward invariance of the floor region. Because the certified bisected-ray oracle realizes slightly different errors at different steps, the empirical comparisons require the running maximum ε̄_k = max_{i<k} ε_i; the corresponding substitution into the verified recursion is e_k ≤ ρ^k(e_0 − ε̄_k/δ)_+ + ε̄_k/δ.

An auxiliary safety check in Batch 2 initially returned safety_pass = false on some rows. The flagged rows occurred only in an auxiliary variant driven at ε_safety = 10^-3 while the check divided by the nominal ε/δ. The exceedance ratio grew with ε, excluding numerical feasibility drift d_k < δ, which would inflate the floor by an ε-independent factor δ/(δ − ν). The safety invariant itself is exactly the second branch of the verified recursion: with d_k ∈ [δ,M], e_{k+1} ≤ e_k(1 − δ/d_k) + ε/d_k implies e_k ≤ ε/δ ⇒ e_{k+1} ≤ ε/δ. Hence the failure was a check-side bookkeeping artifact, not a mathematical counterexample.

Batch 3 tested nonconvex and B-not-negative-semidefinite instances. The batch artifact exp_batch3.json contains 5 rows, covering indefinite A with B = −I, positive semidefinite B with positive denominator lower bound, indefinite B, and a control where D can vanish. With the exact global box face-enumeration oracle, the nonconvex instances still converged monotonically at rate ρ = 1 − δ/M and satisfied the linear bound. This confirms the convexity-free scope of (A)–(C): convexity is needed only for tractability of the subproblem, not for convergence. Failures occurred only in oracle modes that did not respect the global subproblem inequality: cvxpy with assume_PSD = True applied to an indefinite Q_λ, and single-start local solvers stalling at non-global stationary points. The δ = 0 control violated the hypothesis δ > 0, giving ρ = 1 and a vacuous complexity bound; it is a hypothesis violation and must not be counted as an algorithmic failure of Dinkelbach.

Oracle certification was recorded as follows. The exact global box oracle uses 3^n face enumeration and reproduced cvxpy values to machine precision on random positive semidefinite test instances. The certified ε-oracle, constructed by bisecting along a feasible ray from the exact minimizer, realized ε_max/ε ∈ [0.877, 0.932], so every measured oracle suboptimality satisfied G_λ(x) − F(λ) ≤ ε. The λ* reference obtained by sign-bisection of F satisfied |F(λ*)| ≤ 10^-12. The bisection reference is legitimate for nonconvex instances because it uses only that F is strictly decreasing with F(λ*) = 0, not quasi-convexity of N/D.

## 7. Documented failed paths

Five distinct failed paths were identified and should remain distinguished.

1. Unsound convex relaxation. Calling cvxpy with assume_PSD = True on an indefinite Q_λ = A − λ B silently solves a different problem from min_S G_λ. The oracle inequality G_{λ_k}(x_k) ≤ F(λ_k) + ε is violated. This is an oracle failure, not a counterexample to the verified theorem.

2. Local solver at a non-global stationary point. A single-start SLSQP or L-BFGS-B method can return a point at a non-global stationary point, again violating the global oracle inequality. This mechanism differs from the invalid PSD assumption.

3. Batch-2 safety-check artifact. The check compared e_k against nominal ε/δ while the oracle was driven at ε_safety = 10^-3. This is a measurement artifact of the check, not a failure of the Dinkelbach recursion.

4. δ = 0 control. Allowing D to vanish violates 0 < δ ≤ D; then ρ = 1, the complexity bound is vacuous, and λ* may fail to exist. This is a hypothesis violation, not an algorithmic failure.

5. False hypothesis-free floor claim. The unconditional statement limsup e_k ≤ ε/D̂, or any bound using only ε/liminf d_k, is false. The sharpness instance of (G)(i) refutes it, and the verified unconditional statement is (C).

## 8. Status and conclusions

The extension establishes a verified denominator-adaptive refinement of the earlier inexact Dinkelbach theorem. The earlier bound with rate 1 − δ/M and floor ε/δ is the special case D̂ = δ. The refined results are: the one-step inequality with D̂; the sharpened per-instance rate ρ̂ = 1 − D̂/M; the unconditional asymptotic floor ε/min(D̂, liminf D(x_k)); exact-oracle rigidity and superlinearity; relative-accuracy preservation of superlinearity; the computable sandwich and implementable relative rule; and two sharpness instances showing that ε/δ is the sharp uniform floor while ε/D̂ can be attained below it when D̂ > δ. No convexity is used in any convergence argument; in the quadratic setting, positive semidefinite and negative semidefinite assumptions affect only subproblem tractability.

The empirical batches are consistent with these conclusions: the convex–concave sweep reports satisfaction of the complexity and contraction bounds; the controlled ε-oracle runs report plateaus at the predicted floor; and the nonconvex runs separate exact-global-oracle convergence from oracle-induced failures. The remaining outstanding items are non-theoretical: independent artifact re-derivation, final per-batch record appending, and reproducible runner updates. No additional project-level theorem is claimed beyond the verified extension theorem stated above.
