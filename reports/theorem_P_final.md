# 命题 P（秩一 PSD 分式二次规划的 Shor 松弛精确性二分）— FINAL VERIFIED

验证状态：`verify_overall(scope="final")` **passed**，`overall_verdict = correct`，
assumption / computation / logic 三维全部 correct，`repair_targets = []`（2026-12-28T19:46:50Z）。

## 陈述

设 n ≥ 1，a ∈ ℝⁿ，A = B = aaᵀ，α = 0，β = 1。对 x ∈ {−1,1}ⁿ 记
- num(x) = xᵀAx + α = (aᵀx)²，den(x) = xᵀBx + β = (aᵀx)² + 1 > 0，
- f(x) = num(x)/den(x) = (aᵀx)²/((aᵀx)²+1)，f* = min_{x∈{−1,1}ⁿ} f(x)，
- r := min_{x∈{−1,1}ⁿ} |aᵀx|，d_min := min_x den(x)，
- Shor 松弛 L(λ) := min{ tr((A−λB)X) + α − λβ : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }，
- m(a) := min{ aᵀXa : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }。

称 a **有主导坐标**，若存在 i* 使 |a_{i*}| ≥ Σ_{j≠i*} |a_j|。则：

1. f* = r²/(1+r²)。
2. m(a) = (max_i |a_i| − Σ_{j≠i} |a_j|)_+²，其中 (t)_+ = max(t,0)。
3. 对 λ ≤ 1 有 L(λ) = (1−λ)m(a) − λ；特别地 L(f*) = (m(a) − r²)/(1+r²) ≤ 0。
4. d_min = 1 + r²，且认证间隙 |L(f*)|/d_min = (r² − m(a))/(1+r²)²。
5. **二分**：m(a) = r²（等价地 L(f*) = 0，即 Shor 松弛精确）当且仅当
   [a 有主导坐标] 或 [r = 0]。更具体地：
   - 若 a 有主导坐标，则 r = max_i|a_i| − Σ_{j≠i*}|a_j|，m(a) = r²，认证间隙为 0，
     最优解为 x_{i*} = s_{i*}，x_j = −s_j (j ≠ i*)，其中 s_i ∈ {−1,1} 满足 s_i a_i = |a_i|；
   - 若 a 无主导坐标且 r > 0，则 m(a) = 0，认证间隙 = r²/(1+r²)² = f*/(1+r²) > 0。

## 证明

### Claim A（多边形闭合引理）
设 m ≥ 1，b_1,…,b_m ≥ 0，S := Σ_i b_i，b_max := max_i b_i，z ∈ ℝ² 满足
max(0, 2b_max − S) ≤ ‖z‖ ≤ S。则存在单位向量 v_1,…,v_m ∈ ℝ² 使 Σ_i b_i v_i = z。

**证明（对 m 归纳）**。m = 1：条件给出 b_1 ≤ ‖z‖ ≤ b_1，故 ‖z‖ = b_1；若 b_1 > 0 取
v_1 = z/b_1，若 b_1 = 0 则 z = 0 且任一单位向量均可。设 m ≥ 2。取 k 使 b_k = b_max，
记 b_n := b_k，其余 m−1 个数记为 b'_1,…,b'_{m−1}，其和 S' := S − b_n，最大值 b'_max
（注意 b_n ≥ b'_max）。令 r := ‖z‖，L' := max(0, 2b'_max − S')。当 v_n 取遍单位圆时，
‖z − b_n v_n‖ 取遍区间 [|r − b_n|, r + b_n] 中的一切值。验证该区间与 [L', S'] 相交：
- |r − b_n| ≤ S'：由 r ≤ S = S' + b_n 得 r − b_n ≤ S'；由 r ≥ max(0, 2b_max − S)
  = max(0, 2b_n − S) 得 r ≥ 2b_n − S = b_n − S'，故 b_n − r ≤ S'。
- r + b_n ≥ L'：显然 r + b_n ≥ 0；又 b_n ≥ b'_max ≥ 2b'_max − S'（因 b'_max ≤ S'），
  故 r + b_n ≥ L'。

故可取 t ∈ [|r − b_n|, r + b_n] ∩ [L', S'] 及单位向量 v_n 使 ‖z − b_n v_n‖ = t。
令 z' := z − b_n v_n，则 ‖z'‖ = t ∈ [L', S']，由归纳假设存在单位向量 v'_1,…,v'_{m−1}
使 Σ_{i≠k} b_i v'_i = z'。补上 v_k := v_n 即得 Σ_i b_i v_i = z。∎

### (1)
令 g(t) = t/(t+1) (t ≥ 0)。g'(t) = 1/(t+1)² > 0，故 g 在 [0,∞) 严格递增。
因 f(x) = g((aᵀx)²) 且 (aᵀx)² ≥ 0，故 min_x f(x) = g(min_x (aᵀx)²) = g(r²) = r²/(1+r²)。

### (2)
记 D := |a_{i*}| − Σ_{j≠i*}|a_j|（i* 使 |a_{i*}| = max_i |a_i|），δ := max(D, 0)。
对任意可行 X（X ⪰ 0, diag X = 1），存在 U ∈ ℝ^{n×n} 使 X = U Uᵀ；记 u_i 为 U 的第 i 行，
则 X_ij = u_i·u_j，X_ii = ‖u_i‖² = 1，且
aᵀXa = aᵀU Uᵀ a = ‖Uᵀ a‖² = ‖Σ_i a_i u_i‖²（因 Uᵀa = Σ_i a_i u_iᵀ）。

**下界**：由三角不等式，‖Σ_i a_i u_i‖ ≥ ‖a_{i*} u_{i*}‖ − ‖Σ_{j≠i*} a_j u_j‖
≥ |a_{i*}| − Σ_{j≠i*}|a_j| = D；又 ‖Σ_i a_i u_i‖ ≥ 0，故 ‖Σ_i a_i u_i‖ ≥ max(D,0) = δ，
从而 aᵀXa ≥ δ²，于是 m(a) ≥ δ²。

**上界**：分两种情形。
- 情形 D ≥ 0：取单位向量 e，令 u_{i*} = s_{i*} e，u_j = −s_j e (j ≠ i*)，其中
  s_i ∈ {−1,1} 满足 s_i a_i = |a_i|（若 a_i = 0 任取 s_i = 1）。则 ‖u_i‖ = 1 且
  Σ_i a_i u_i = (|a_{i*}| − Σ_{j≠i*}|a_j|) e = D e，其范数为 D = δ，故对应 X = U Uᵀ
  （U 的行为 u_i）满足 X ⪰ 0, diag X = 1 且 aᵀXa = δ²。
- 情形 D < 0：此时 δ = 0。令 b_i := |a_i|，S := Σ b_i，b_max := max b_i。则
  2b_max − S = D < 0，故 max(0, 2b_max − S) = 0 ≤ ‖0‖ ≤ S，由 Claim A（取 z = 0）
  存在单位向量 v_1,…,v_n ∈ ℝ² 使 Σ_i b_i v_i = 0。令 u_i := s_i v_i（s_i 同上），
  则 ‖u_i‖ = 1 且 Σ_i a_i u_i = Σ_i s_i a_i v_i = Σ_i b_i v_i = 0，故对应 X = U Uᵀ
  满足 X ⪰ 0, diag X = 1 且 aᵀXa = 0 = δ²。

两种情形均得 m(a) ≤ δ²。合并得 m(a) = δ²。（n = 1 时 m(a) = a_1² = δ² 亦成立。）

### (3)
由 A = B = aaᵀ, α = 0, β = 1 得 tr((A−λB)X) + α − λβ = (1−λ) aᵀXa − λ。
当 λ ≤ 1 时 1−λ ≥ 0，故 L(λ) = (1−λ) min_X aᵀXa − λ = (1−λ) m(a) − λ。
代入 λ = f* = r²/(1+r²) < 1，用 1 − f* = 1/(1+r²)：
L(f*) = m(a)/(1+r²) − r²/(1+r²) = (m(a) − r²)/(1+r²)。
又取 x 为 r 的极小点，X = xxᵀ 满足 X ⪰ 0, diag X = 1 且 aᵀXa = (aᵀx)² = r²，
故 m(a) ≤ r²，于是 L(f*) ≤ 0。
（注：λ > 1 时 1−λ < 0，此时 L(λ) = (1−λ)M(a) − λ，其中 M(a) = max_X aᵀXa = (Σ_i |a_i|)²；
本命题只需 λ = f* < 1。）

### (4)
den(x) = (aᵀx)² + 1，故 d_min = min_x den(x) = r² + 1。由 Theorem A (iv)，
L(f*) < 0 时认证下界为 f* + L(f*)/d_min，认证间隙为
|L(f*)|/d_min = (r² − m(a))/((1+r²)(1+r²)) = (r² − m(a))/(1+r²)²。

### (5)
由 (2)，m(a) = δ²。若 a 有主导坐标（D ≥ 0），则对一切 x ∈ {−1,1}ⁿ 有
|aᵀx| = |Σ_i a_i x_i| ≥ |a_{i*}| − Σ_{j≠i*}|a_j| = D（三角不等式），而取
x_{i*} = s_{i*}, x_j = −s_j (j ≠ i*) 时 aᵀx = |a_{i*}| − Σ_{j≠i*}|a_j| = D，
故 r = D = δ，从而 m(a) = δ² = r²，认证间隙 (r²−m(a))/(1+r²)² = 0。
若 a 无主导坐标，则 D < 0，δ = 0，故 m(a) = 0；此时 m(a) = r² 当且仅当 r = 0，
而 r > 0 时认证间隙 = r²/(1+r²)² = f*/(1+r²) > 0。
综上 m(a) = r² ⟺ [a 有主导坐标] ∨ [r = 0]；又由 (3) L(f*) = (m(a)−r²)/(1+r²)，
故 L(f*) = 0 ⟺ m(a) = r²。∎

## 依赖
Theorem A（认证括号定理，final 已通过）：L(λ) ≤ F(λ)；L 凹；L(λ) ≥ 0 ⇒
f* ≥ λ + L(λ)/D_max；L(λ) < 0 ⇒ f* ≥ λ + L(λ)/d_min；λ = f* 处 F(f*) = 0，
故认证间隙 ≤ |L(f*)|/d_min。

## 数值审计（全部 returncode 0）
- `workspace/verify_prop_p_fix.py`：
  - (A) 多边形闭合 35 trials，max_residual = 7.581e−16
  - (B) Claim A 一般目标 40 trials，max_residual = 4.242e−15
  - (C) m(a) = δ²：30 rows（22 dominant，8 non-dominant），max|m_sdp − δ²| = 6.537e−08，
    显式构造 max|aᵀXa − δ²| = 9.548e−15，diag_ok = True（构造用 X = U @ U.T）
  - (D) λ ≤ 1：max|L − ((1−λ)m − λ)| = 5.021e−08；λ > 1：max|L − ((1−λ)M − λ)| = 1.057e−06；
    demo a=(1,1), λ=2：L = −6.000000，naive = −2.000000，correct = −6.000000
  - (E) a=(0,0,1)：s=(1,1,1) 全在 {−1,1}，m_sdp = 1.0 = δ²
- `workspace/verify_rank_analytic.py`、`verify_prop_b.py`、`verify_rank1_psd.py`（24 行）：
  max_f_err = 5.26e−15，max_m_err = 5.53e−8，max_gap_err = 9.75e−8，
  dominant_all_gap_zero = True (12/12)，nondominant_all_gap_positive = True (12/12)，
  nondominant_all_m_zero = True (12/12)。

## 验证历史（三次 final 提交，两次失败）
1. **第一次 final 失败**（computation + logic）：(2) 非主导情形的共线构造给出
   ‖Σ a_i u_i‖ = |D| ≠ 0 = δ；(3) 的 L(λ) = (1−λ)m(a) − λ 对 λ > 1 不成立；
   sign(0) 未定义。
2. **第二次 final 失败**（computation）：(2) 中 X = UᵀU 却把 u_i 当行，行/列方向不一致。
   assumption 与 logic 已通过。
3. **第三次 final 通过**：改为 X = U Uᵀ、u_i 为 U 的第 i 行，三维全部 correct，
   repair_targets = []。

## 意义
- 秩一 PSD 情形（A = B = aaᵀ）下，问题等价于数划分（NP-难），而 Shor 松弛**仅在
  a 有主导坐标时精确**；无主导坐标时 m(a) = 0，认证间隙 = f*/(1+r²) > 0，
  即松弛不提供任何信息。这解释了此前 F1 族实测 L(f*) = −f* 的现象。
- 与已通过的符号条件引理、Theorem A 一起，构成「低秩不带来易解性，易解性取决于
  符号/主导结构」这一判断的严格支撑。
