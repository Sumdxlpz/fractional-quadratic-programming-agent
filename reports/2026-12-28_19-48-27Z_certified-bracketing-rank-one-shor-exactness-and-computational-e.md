## 1. 先前研究进展摘要

本项目研究二进制分式二次规划

f(x) = (xᵀAx + α)/(xᵀBx + β),  x ∈ {−1,1}ⁿ,

其中 A、B 为实对称矩阵，α、β ∈ ℝ，且所有可行点满足 xᵀBx + β > 0。该问题一般 NP-难，并包含 max-cut 特例。先前研究完成了两部分工作。

第一，计算试点研究。对 n = 6、8 的随机与 max-cut 型实例，以穷举 {−1,1}ⁿ 作为精确内层求解器与真值，比较了精确 Dinkelbach、谱松弛加舍入、SDP 松弛加舍入、连续盒约束投影梯度加舍入。精确 Dinkelbach 在试点实例上 1–4 步收敛，最终与穷举最优值的差距约 10⁻¹⁶；λ_k 序列非增。未加局部搜索时，谱舍入、投影梯度和 SDP 舍入均在某些实例上违反内层误差界 G_λ(x) ≤ F(λ) + ε；加入 1-flip 贪心局部搜索后，在 n = 6、8 的测试实例上内层误差界经验性恢复，最终目标与穷举最优一致。SDP 整性间隙非零，Shor 界不紧。max-cut 编码最初使用 A = −W 导致退化，修正为 A = +W 后才得到非平凡 max-cut 实例。秩与对角结构探测表明低秩本身不保证易解性。

第二，理论结果。已证明并验证符号条件引理：若 A_ij ≤ 0、B_ij ≥ 0（i ≠ j），xᵀBx + β > 0 对所有 x ∈ {−1,1}ⁿ 成立，且 1ᵀA1 + α ≥ 0，则 x = 1 是 f 在 {−1,1}ⁿ 上的全局极小点；三个条件均不可去。该引理为 intermediate 结果。

已证明并最终验证 Theorem A（认证括号定理）：定义 den(x) = xᵀBx + β > 0，num(x) = xᵀAx + α，f* = min_x f(x)，d_min = min_x den(x) > 0，D_max = max_x den(x) > 0，G_λ(x) = num(x) − λ den(x)，F(λ) = min_x G_λ(x)，以及 Shor/SDP 松弛

L(λ) = min{ tr((A − λB)X) + α − λβ : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }.

则 L(λ) ≤ F(λ)；L 为凹函数，S = {λ : L(λ) ≥ 0} 为区间且 S ⊆ (−∞, f*]；若 L(λ) ≥ 0，则 f* ≥ λ + L(λ)/D_max；若 L(λ) < 0，则 f* ≥ λ + L(λ)/d_min；在 λ = f* 处 F(f*) = 0，若 L(f*) < 0，则认证下界为 f* + L(f*)/d_min，认证间隙至多 |L(f*)|/d_min。S 可以为空。数值审计支持该定理，但认证间隙受 λ = f* 处 Shor 整性间隙控制，可能很大。

## 2. 本轮研究概述

本轮在既有已验证结论基础上推进了三类工作：一是相对误差与加速规则的实验比较；二是 n = 10–14 的精确 Dinkelbach 基线与 n = 10 的启发式内层求解器测试；三是秩条件与对角元符号条件的实例探测及解析审计。本轮还发现并修正了整性间隙定义错误，给出了 1-flip 局部搜索不保证内层误差界的数值反例，并最终证明、验证了秩一 PSD 分式二次规划的 Shor 松弛精确性二分（命题 P）。

## 3. 计算扩展

### 3.1 相对误差与加速规则实验

在 6 个实例（n6_random_s1、n6_random_s2、n8_random_s4、n8_random_s5、n8_maxcut_s6、n10_random_s7）上比较了六个变体：V1 精确内层加绝对停止；V2 spectral+ls 内层加绝对停止；V3 spectral+ls 加相对 λ 变化停止 |f(x) − λ| ≤ tol_rel·max(1, |λ|)，tol_rel = 10⁻⁶；V4 阻尼更新 λ_new = λ + θ(f(x) − λ)，θ = 0.5；V5 相对内层容差，若 gap ≤ γ·max(−F(λ), 0)（γ = 0.5）则接受廉价内层候选，否则升级到精确内层；V6 递减调度 γ_k = 1/(k + 2)。max-cut 实例使用修正编码 A = +W。

主要结果如下。V1 与 V2 的迭代数均为 2, 2, 2, 4, 3, 3，V2 的 max_inner_gap 最大约 2.13×10⁻¹⁴。V3 的相对停止条件在所有实例上从未触发，stop_reason 均为 g_val ≥ −tol，迭代数与 V2 完全相同；原因是精确或谱加局部搜索内层在 2–4 步内已精确收敛，没有慢收敛阶段可供截断。V4 的阻尼更新使迭代数增至 33, 34, 36, 37, 37, 37，运行时间约增至 10 倍，并在 n8_maxcut_s6 上出现 max_inner_gap = 6.135×10⁻¹，违反内层误差界；尽管最终目标仍与穷举真值一致。V5/V6 在 4/6 实例触发 1 次升级到精确内层，max_inner_gap 为 0 或约 3.55×10⁻¹⁵，但无时间收益：在 n10_random_s7 上 V5 为 0.0010 s、V6 为 0.0009 s，均慢于 V2 的 0.0007 s。此外，V5/V6 当前实现每轮仍用穷举计算 F_exact 来决定是否升级，因此并非纯加速实现。

结论：在当前小规模实例上，相对 λ 停止准则无收益；θ = 0.5 阻尼更新有害；相对内层容差在 n ≤ 10 时无法体现加速，因为精确内层本身仅需 0.0001–0.0015 s。

### 3.2 更大维度的精确基线与 n = 10 启发式

对 n = 10, 12, 14 与 seeds 11, 22, 33 的随机实例运行精确 Dinkelbach（max_iter = 50，tol = 10⁻⁹）。迭代数分别为：n = 10 为 5, 3, 4；n = 12 为 4, 4, 4；n = 14 为 3, 4, 3。耗时分别为：n = 10 为 0.0021, 0.0013, 0.0016 s；n = 12 为 0.0078, 0.0081, 0.0076 s；n = 14 为 0.0288, 0.0390, 0.0300 s。最终与穷举最优值的差距约 10⁻¹⁵ 至 2.2×10⁻¹³。迭代数稳定在 3–5，增长很慢；耗时每增加 2 维约乘 4，与 2ⁿ 穷举一致。

对 n = 10 的两个随机实例（seeds 11, 22）比较了 7 个内层求解器。seed 11：exact 迭代 3，final_f = −2.948519，gap_opt = −1.332×10⁻¹⁵，inner_ok = True；spectral 迭代 3，final_f = −2.842227，gap_opt = 0.1063，inner_ok = False，max_inner_gap = 0.7113；spectral+ls 迭代 3，inner_ok = True，max_inner_gap = 0；sdp 迭代 3，inner_ok = True，耗时 0.8672 s；sdp+ls 迭代 3，inner_ok = True，耗时 0.0227 s；cont 迭代 3，inner_ok = False，max_inner_gap = 0.2746；cont+ls 迭代 3，inner_ok = True，max_inner_gap = 0。seed 22：exact 迭代 3，final_f = −2.179074，gap_opt = −4.441×10⁻¹⁶；spectral 迭代 1，final_f = −1.474837，gap_opt = 0.7042，inner_ok = False，max_inner_gap = 4.391；spectral+ls 迭代 2，final_f = −2.160284，gap_opt = 0.01879，inner_ok = False，max_inner_gap = 0.1378；sdp 迭代 3，inner_ok = True，max_inner_gap = 1.066×10⁻¹⁴，耗时 0.0203 s；sdp+ls 迭代 3，inner_ok = True，max_inner_gap = 1.066×10⁻¹⁴，耗时 0.0232 s；cont 与 cont+ls 均迭代 2，final_f = −2.160284，gap_opt = 0.01879，inner_ok = False，max_inner_gap = 0.1378。

这里出现了一个重要反例，反驳了先前在 n = 6、8 上形成的经验性说法“加入 1-flip 贪心局部搜索后内层误差界均恢复”。在 n = 10 seed 22 上，spectral+ls 与 cont+ls 均未恢复内层误差界，最终目标也未达到穷举真值。进一步测试表明：spectral+ls2（先 1-flip 再贪心 2-flip）迭代 3，final_f = −2.179074，gap_opt ≈ 0，inner_ok = True，max_inner_gap = 0；cont+ls2 同样恢复；spectral+ls1 加 20 次随机重启也恢复，迭代 3，final_f = −2.179074，inner_ok = True，max_inner_gap = 0。因此 1-flip 局部搜索只是经验上常有效，不是保证；2-flip 或多次随机重启在该实例上可修复，但其在更大 n 的代价未评估。

### 3.3 秩条件与对角元符号条件探测

对 5 个族共 32 个实例进行了探测。F1（rank1_psd_same，A = B = aaᵀ，α = 0，β = 1）：8/8 实例 prediction_matches = True，即 f* = r²/(r² + 1)，其中 r = min_x |aᵀx|；划分残差 0.0001–0.1934；ones_opt = False 8/8。F2（rank1_nsd_same，A = −aaᵀ，B = aaᵀ）：6/6 sign_a_opt = True，ones_opt = True。F3（rank2_mixed，A = a₁a₁ᵀ − a₂a₂ᵀ，B = I）：6/6 ones_opt = False。F4（diag_sign_only，A_ii ≤ 0，B_ii ≥ 0，满秩随机非对角）：6/6 ones_opt = False；例如 n = 6 s = 1 有 true_opt_f = −3.453055，f(1) = −0.619013；n = 8 s = 3 有 true_opt_f = −5.609079，f(1) = −0.552351。F5（rank(A) = rank(B) = 2）：5/6 ones_opt = False。

F4 给出了数值反例：仅对角元符号条件不足以保证 x = 1 最优。该反例不反驳“秩条件加对角元符号条件”的完整说法；项目内未发现可查证的 README 文本，因此该说法只能作为待验证背景，不能声称得到多项式算法。

探测中发现并修正了一个计算错误：原脚本把 integrality_gap 记为 true_opt_f − L(f*)，这是错误的。在 λ = f* 处 F(f*) = 0，正确的 Shor 整性间隙应为 F(f*) − L(f*) = −L(f*) ≥ 0。重算结果如下：F1 的 8/8 实例有 L(f*) = −f*，真间隙 = f*，认证下界 = f*²（d_min = 1 + r²）；例如 n = 6 s = 1 有 f* = 0.036057，L(f*) = −0.036057，cert_lo = 0.001300。F2 的 6/6 实例有 L(f*) = 0，真间隙 0，认证间隙 0，即 Shor 松弛在 F2 上精确。F3 的 4/6 实例有 L(f*) = 0，两个非零值为 0.266253、0.523792，对应认证间隙 0.015662、0.024942。F4 的 5/6 实例有 L(f*) < 0，真间隙 0.031861–4.176551，认证间隙 0.006878–1.860844。F5 的 6/6 实例有 L(f*) < 0，真间隙 6.948371–24.129521，认证间隙 4.811475–23.609323。

对 F1 曾预测 L(f*) = (1 − f*)·resid² − f* = 0，但实测 L(f*) = −f*。原因在于 SDP 的 min_X aᵀXa 不等于组合残差 resid²，而由多边形不等式控制：m(a) = (max_i |a_i| − Σ_{j≠i} |a_j|)_+²。对 a ~ U(0.5, 3) 且 n ≥ 6，通常 max |a_i| 小于其余绝对值之和，故 m(a) = 0，于是 L(f*) = (1 − f*)·0 − f* = −f*，与实测一致。即 F1 的 Shor 界退化为 −f*，整性间隙恰为 f*，反映数划分难度。

## 4. 解析审计与秩一 PSD 情形

### 4.1 数值审计汇总

对多边形公式与秩一族的数值审计结果如下。verify_rank_analytic.py 的 Part A：A1 在 n = 4, 6, 8 各 6 个 trial 上全部落在多边形不等式成立分支（m = 0），SDP 值与预测均为 0，最大 abs_err = 5.77×10⁻⁸；A2 对 F1 族 8 个实例有 f_err ≤ 3.15×10⁻¹⁵，L_err ≤ 8.94×10⁻⁸，cert_err ≤ 8.94×10⁻⁸；A3 对 F2 族 8 个实例有 f_err = 0，L_err ≤ 2.07×10⁻¹⁴。

verify_prop_b.py：Part 1 对 m > 0 分支的 24 个 trial（dominant 与 mixed_sign，n = 4, 6, 8）全部 polygon_ok = False，SDP 与预测最大 abs_err = 3.40×10⁻⁸；Part 2 对 F1 带主导坐标的 9 个实例有 f_err ≤ 1.14×10⁻¹⁵，m_err ≤ 7.06×10⁻⁸，L(f*) = 0 与 cert_gap = 0 全部 9/9 成立；Part 3 中，对称 rank ≤ 1 且 A_ii ≤ 0 推出 A 为负半定，15/15 is_nsd = True，max_eig ≤ 1.79×10⁻¹⁵；Lemma C（A = −vvᵀ，B 对角且 B_ii ≥ 0）12/12 sign_v_optimal = True，|f(sign v) − f*| ≤ 3.55×10⁻¹⁵。

verify_rank1_psd.py 的 24 行审计（n = 4, 6, 8, 10，dominant 与非 dominant 交替）给出 max_f_err = 5.26×10⁻¹⁵，max_m_err = 5.53×10⁻⁸，max_gap_err = 9.75×10⁻⁸；dominant_all_gap_zero = True（12/12），dominant_all_r_eq_greedy = True（12/12），nondominant_all_gap_positive = True（12/12），nondominant_all_m_zero = True（12/12）。关键负面发现是 dominant_all_sign_a_opt = False（0/12）：在 dominant 情形，最优解不是 x = sign(a)，而是 x_{i*} = sign(a_{i*})、x_j = −sign(a_j)（j ≠ i*），给出 |aᵀx| = |a_{i*}| − Σ_{j≠i*}|a_j| = r；而 x = sign(a) 给出 |aᵀx| = Σ|a_i|，是最大值而非最小值。脚本中 m_equals_r2 的严格标志仅 2/9 为 True，是阈值 10⁻⁹ 严于 SDP 精度（约 10⁻⁸）造成的容差伪影；实质检查 L(f*) = 0 与 cert_gap = 0 均在 10⁻⁸ 内成立。

### 4.2 Claim A：多边形闭合引理

Claim A. 设 m ≥ 1，b_1, …, b_m ≥ 0，S := Σ_i b_i，b_max := max_i b_i，z ∈ ℝ² 满足 max(0, 2b_max − S) ≤ ‖z‖ ≤ S。则存在单位向量 v_1, …, v_m ∈ ℝ² 使 Σ_i b_i v_i = z。

证明（对 m 归纳）。m = 1 时条件给出 ‖z‖ = b_1；若 b_1 > 0 取 v_1 = z/b_1，若 b_1 = 0 则 z = 0 且任一单位向量均可。设 m ≥ 2。取 k 使 b_k = b_max，记 b_n := b_k，其余 m − 1 个数之和 S' := S − b_n，最大值 b'_max，注意 b_n ≥ b'_max。令 r := ‖z‖，L' := max(0, 2b'_max − S')。当 v_n 取遍单位圆时，‖z − b_n v_n‖ 取遍区间 [|r − b_n|, r + b_n] 中的一切值。验证该区间与 [L', S'] 相交：由 r ≤ S = S' + b_n 得 r − b_n ≤ S'；由 r ≥ max(0, 2b_max − S) = max(0, 2b_n − S) 得 r ≥ 2b_n − S = b_n − S'，故 |r − b_n| ≤ S'。又 r + b_n ≥ 0，且 b_n ≥ b'_max ≥ 2b'_max − S'，故 r + b_n ≥ L'。于是可取 t ∈ [|r − b_n|, r + b_n] ∩ [L', S'] 及单位向量 v_n 使 ‖z − b_n v_n‖ = t。令 z' := z − b_n v_n，则 ‖z'‖ = t ∈ [L', S']，由归纳假设对剩余 m − 1 项构造，补上 v_k := v_n 即得。∎

数值审计：多边形闭合 35 trials 最大残差 7.581×10⁻¹⁶；Claim A 一般目标 40 trials 最大残差 4.242×10⁻¹⁵。

### 4.3 命题 P：秩一 PSD 分式二次规划的 Shor 松弛精确性二分

命题 P. 设 n ≥ 1，a ∈ ℝⁿ，A = B = aaᵀ，α = 0，β = 1。对 x ∈ {−1,1}ⁿ 记 num(x) = (aᵀx)²，den(x) = (aᵀx)² + 1 > 0，f(x) = (aᵀx)²/((aᵀx)² + 1)，f* = min_x f(x)。记 r := min_{x∈{−1,1}ⁿ} |aᵀx|，d_min := min_x den(x)，L(λ) := min{ tr((A − λB)X) + α − λβ : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }，m(a) := min{ aᵀXa : X ∈ Sⁿ, X ⪰ 0, diag(X) = 1 }。称 a 有主导坐标，若存在 i* 使 |a_{i*}| ≥ Σ_{j≠i*} |a_j|。则：

(1) f* = r²/(1 + r²)。

(2) m(a) = (max_i |a_i| − Σ_{j≠i} |a_j|)_+²，其中 (t)_+ = max(t, 0)。

(3) 对 λ ≤ 1 有 L(λ) = (1 − λ)m(a) − λ；特别地 L(f*) = (m(a) − r²)/(1 + r²) ≤ 0。

(4) d_min = 1 + r²，且认证间隙 |L(f*)|/d_min = (r² − m(a))/(1 + r²)²。

(5) 二分：m(a) = r²（等价地 L(f*) = 0，即 Shor 松弛精确）当且仅当 [a 有主导坐标] 或 [r = 0]。更具体地：若 a 有主导坐标，则 r = max_i |a_i| − Σ_{j≠i*} |a_j| 且 m(a) = r²，认证间隙为 0，最优解为 x_{i*} = s_{i*}、x_j = −s_j（j ≠ i*），其中 s_i ∈ {−1,1} 满足 s_i a_i = |a_i|；若 a 无主导坐标且 r > 0，则 m(a) = 0 且认证间隙 = r²/(1 + r²)² = f*/(1 + r²) > 0。

证明。

(1) 令 g(t) = t/(t + 1)（t ≥ 0）。g'(t) = 1/(t + 1)² > 0，故 g 在 [0, ∞) 严格递增。因 f(x) = g((aᵀx)²) 且 (aᵀx)² ≥ 0，故 min_x f(x) = g(min_x (aᵀx)²) = g(r²) = r²/(1 + r²)。

(2) 记 D := |a_{i*}| − Σ_{j≠i*} |a_j|，其中 i* 使 |a_{i*}| = max_i |a_i|，并记 δ := max(D, 0)。对任意可行 X（X ⪰ 0，diag X = 1），存在 U ∈ ℝ^{n×n} 使 X = UUᵀ；记 u_i 为 U 的第 i 行，则 X_ij = u_i·u_j，X_ii = ‖u_i‖² = 1，且 aᵀXa = aᵀUUᵀa = ‖Uᵀa‖² = ‖Σ_i a_i u_i‖²。下界：由三角不等式，‖Σ_i a_i u_i‖ ≥ ‖a_{i*} u_{i*}‖ − ‖Σ_{j≠i*} a_j u_j‖ ≥ |a_{i*}| − Σ_{j≠i*} |a_j| = D；又 ‖Σ_i a_i u_i‖ ≥ 0，故 ‖Σ_i a_i u_i‖ ≥ max(D, 0) = δ，从而 aᵀXa ≥ δ²，于是 m(a) ≥ δ²。上界分两种情形。情形 D ≥ 0：取单位向量 e，令 u_{i*} = s_{i*} e，u_j = −s_j e（j ≠ i*），其中 s_i ∈ {−1,1} 满足 s_i a_i = |a_i|（若 a_i = 0 任取 s_i = 1）。则 ‖u_i‖ = 1 且 Σ_i a_i u_i = (|a_{i*}| − Σ_{j≠i*} |a_j|)e = D e，其范数为 D = δ，故对应 X = UUᵀ（U 的行为 u_i）满足 X ⪰ 0，diag X = 1 且 aᵀXa = δ²。情形 D < 0：此时 δ = 0。令 b_i := |a_i|，S := Σ b_i，b_max := max b_i。则 2b_max − S = D < 0，故 max(0, 2b_max − S) = 0 ≤ ‖0‖ ≤ S，由 Claim A（取 z = 0）存在单位向量 v_1, …, v_n ∈ ℝ² 使 Σ_i b_i v_i = 0。令 u_i := s_i v_i（s_i 同上），则 ‖u_i‖ = 1 且 Σ_i a_i u_i = Σ_i s_i a_i v_i = Σ_i b_i v_i = 0，故对应 X = UUᵀ 满足 X ⪰ 0，diag X = 1 且 aᵀXa = 0 = δ²。两种情形均得 m(a) ≤ δ²。合并得 m(a) = δ²（n = 1 时 m(a) = a_1² = δ² 亦成立）。

(3) 由 A = B = aaᵀ，α = 0，β = 1 得 tr((A − λB)X) + α − λβ = (1 − λ)aᵀXa − λ。当 λ ≤ 1 时 1 − λ ≥ 0，故 L(λ) = (1 − λ) min_X aᵀXa − λ = (1 − λ)m(a) − λ。代入 λ = f* = r²/(1 + r²) < 1，用 1 − f* = 1/(1 + r²)，得 L(f*) = m(a)/(1 + r²) − r²/(1 + r²) = (m(a) − r²)/(1 + r²)。又取 x 为 r 的极小点，X = xxᵀ 满足 X ⪰ 0，diag X = 1 且 aᵀXa = (aᵀx)² = r²，故 m(a) ≤ r²，于是 L(f*) ≤ 0。注：λ > 1 时 1 − λ < 0，此时 L(λ) = (1 − λ)M(a) − λ，其中 M(a) = max_X aᵀXa = (Σ_i |a_i|)²；本命题只需 λ = f* < 1。

(4) den(x) = (aᵀx)² + 1，故 d_min = min_x den(x) = r² + 1。由 Theorem A，L(f*) < 0 时认证下界为 f* + L(f*)/d_min，认证间隙为 |L(f*)|/d_min = (r² − m(a))/((1 + r²)(1 + r²)) = (r² − m(a))/(1 + r²)²。

(5) 由 (2)，m(a) = δ²。若 a 有主导坐标，即 D ≥ 0，则对一切 x ∈ {−1,1}ⁿ 有 |aᵀx| = |Σ_i a_i x_i| ≥ |a_{i*}| − Σ_{j≠i*} |a_j| = D（三角不等式），而取 x_{i*} = s_{i*}、x_j = −s_j（j ≠ i*）时 aᵀx = |a_{i*}| − Σ_{j≠i*} |a_j| = D，故 r = D = δ，从而 m(a) = δ² = r²，认证间隙 (r² − m(a))/(1 + r²)² = 0。若 a 无主导坐标，则 D < 0，δ = 0，故 m(a) = 0；此时 m(a) = r² 当且仅当 r = 0，而 r > 0 时认证间隙 = r²/(1 + r²)² = f*/(1 + r²) > 0。综上 m(a) = r² 当且仅当 [a 有主导坐标] 或 [r = 0]；又由 (3) L(f*) = (m(a) − r²)/(1 + r²)，故 L(f*) = 0 当且仅当 m(a) = r²。∎

### 4.4 证明发展与最终验证

命题 P 的最终验证经过三次提交。第一次失败指出三处缺陷：非主导情形 D < 0 时共线构造给出 ‖Σ a_i u_i‖ = |D| ≠ 0 = δ；L(λ) = (1 − λ)m(a) − λ 对 λ > 1 不成立；sign(0) 未定义。修复后第二次提交仅剩一处缺陷：写 X = UᵀU 却把 u_i 定义为 U 的第 i 行，行与列方向不一致。第三次提交改为 X = UUᵀ、u_i 为 U 的第 i 行，于是 X_ij = u_i·u_j、X_ii = ‖u_i‖² = 1、aᵀXa = ‖Σ_i a_i u_i‖²，与数值脚本 X = U @ U.T 一致；最终验证通过，assumption、computation、logic 三个维度均为 correct，无剩余修复项。

命题 P 的数值审计（verify_prop_p_fix.py）给出：(A) 多边形闭合 35 trials 最大残差 7.581×10⁻¹⁶；(B) Claim A 一般目标 40 trials 最大残差 4.242×10⁻¹⁵；(C) m(a) = δ² 共 30 行（22 dominant、8 non-dominant），max |m_sdp − δ²| = 6.537×10⁻⁸，显式构造 max |aᵀXa − δ²| = 9.548×10⁻¹⁵，diag_ok = True；(D) λ ≤ 1 时 max |L − ((1 − λ)m − λ)| = 5.021×10⁻⁸，λ > 1 时 max |L − ((1 − λ)M − λ)| = 1.057×10⁻⁶，示例 a = (1, 1)、λ = 2 给出 L = −6.000000，而错误公式 (1 − λ)m − λ = −2.000000；(E) a = (0, 0, 1) 时 s = (1, 1, 1) 全在 {−1,1}，m_sdp = 1.0 = δ²。

## 5. 综合结论、限制与开放问题

本轮最终验证通过的项目级结果包括：符号条件引理（intermediate）、Theorem A 认证括号定理（final）以及命题 P（final）。命题 P 表明，秩一 PSD 分式二次规划等价于数划分（NP-难），Shor 松弛仅在 a 有主导坐标或 r = 0 时精确；无主导坐标且 r > 0 时 m(a) = 0，认证间隙为 f*/(1 + r²) > 0，松弛不提供信息。这严格解释了 F1 族实测 L(f*) = −f* 的现象，并与符号条件引理、Theorem A 一起支持“低秩不带来易解性，易解性取决于符号或主导结构”的判断。

计算方面，精确 Dinkelbach 在 n = 10–14 上仍保持 3–5 次迭代，耗时随 2ⁿ 增长；n = 10 上纯谱、纯投影梯度仍违反内层误差界，SDP 保持内层界但求解时间方差大；1-flip 局部搜索不保证内层误差界，2-flip 或 20 次随机重启在 n = 10 seed 22 上可修复。相对 λ 停止准则无收益，阻尼更新有害，相对内层容差在 n ≤ 10 无时间收益且当前实现仍依赖穷举 F_exact。

限制与开放问题：一般二进制分式二次规划仍为 NP-难；秩与对角探测是数值观察，不构成多项式算法；项目内无可查证的 README 支持“rank(A) ≤ r_a、rank(B) ≤ r_b 且对角元符号条件可多项式时间求解”的说法，该说法只能作为待验证猜想。未完成 n > 12 的秩条件测试，也未评估 2-flip 局部搜索在 n = 12 上的代价。
