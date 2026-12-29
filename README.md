# 分式QP优化智能体

一个用于研究二元分式二次规划（fractional quadratic programming，FQP）的迭代式智能体项目。我们用 Moonshine 智能体走完「问题设计 → 理论推导 → 数值实验 → 反例与失败记录 → 验证」的闭环，本仓库保存最终报告、已验证定理、代码与实验结果。

## 问题定义

最小化

    f(x) = (xᵀAx + α) / (xᵀBx + β),    x ∈ {−1,1}ⁿ

其中 A、B 为实对称矩阵，所有可行点满足 xᵀBx + β > 0。

该问题在一般情况下是 NP-难的（包含最大割问题作为特例）。文献 [2] 给出一个多项式可解的特殊情形：当 rank(A) ≤ r_a、rank(B) ≤ r_b，且 A 的对角元全非正、B 的对角元全非负时，可用加速 Newton–Dinkelbach 方法在 O(n^{r_a+r_b+1} log² n) 内求解。

## 智能体迭代循环（原计划）

1. **基线** —— 标准 Dinkelbach 算法，测量收敛性。
2. **策略搜索** —— 尝试不同的子问题求解器（谱分解、SDP、梯度投影）。
3. **秩探索** —— 构造带秩约束的实例，测试多项式可解性。
4. **加速** —— 基于误差模式改进更新规则。

每轮记录：迭代次数、目标函数下降值、运行时间。

## 实际完成的工作

### 1. 基线：精确 Dinkelbach
- 对 n = 6, 8 的随机与最大割型实例，用穷举 2ⁿ 个点作为内层精确求解器（真值）。
- 精确 Dinkelbach 在 n = 6–14 上 1–5 步收敛，终值与穷举最优值的差距约 10⁻¹⁶；λ_k 序列非增。
- 最大割实例族最初用 A = −W 编码会退化（全 1 就是最优），改成 A = +W 后才得到非平凡实例。

### 2. 策略搜索：启发式内层求解器
- 比较谱松弛取整、SDP 松弛取整、连续盒约束投影梯度取整。
- 不加局部搜索时，三者都在部分实例上违反内层误差界 Gλ(x) ≤ F(λ) + ε（纯谱取整的最大内层差距到 4.4–12.3）。
- 加 1-flip 贪心局部搜索后，在 n = 6, 8 的实例上误差界恢复到约 10⁻¹⁴；但 n = 10 seed 22 出现反例：1-flip 不够（差距 0.1378），2-flip 或 20 次随机重启 + 1-flip 可修复；n = 12 上 2-flip 也未修好，20 次重启可修复但慢 20–35 倍。
- 嵌套重启实验：成功率随重启次数单调上升（0→40 次）；1+2-flip 更省重启但单次约贵 1.5–3 倍；耗时随重启次数近似线性。

### 3. 秩探索：秩条件与对角符号
- n = 12, 14 的 F1–F5 族探测（数值观察，不构成多项式算法）：F1（A = B = aaᵀ）符合 f* = r²/(1+r²) 预测（4/4）；F2（A = −aaᵀ, B = aaᵀ）sign(a) 最优（4/4）；F4（仅对角符号、满秩）ones_optimal = False（4/4）；F5（rank(A) = rank(B) = 2）认证间隙大。
- 与文献 [2] 条件核对：F1 的 A 对角元全正，不满足文献条件（等价数划分，NP-难）；F2 满足文献全部条件且实测易解（Shor 松弛精确），与文献一致；F4 不满足固定小秩条件。
- 低秩 zonotope 顶点枚举：证明了凹情形的充分性判据（Lemma S），并给出 rank(A) = rank(B) = 1、A_ii ≤ 0、B_ii ≥ 0 的 n = 4 精确反例：顶点像集漏掉内层极小点（G 值 100 对 0），受限 Dinkelbach 收敛到 −5/2 而非 f* = −25/2（命题 R）。

### 4. 加速规则
- 相对 λ 停止条件从未触发；阻尼更新 θ = 0.5 使迭代数增到 33–37、耗时约 10 倍并违反内层误差界；相对内层容差在 n ≤ 12 无时间收益（换成 SDP 内层后仍无收益）。
- 结论：在当前小规模实例上这些加速规则没有收益。

## 主要理论结果（均已通过项目内 verify_overall 验证）

- **符号条件引理**（intermediate）：若 A_ij ≤ 0、B_ij ≥ 0（i ≠ j），分母处处为正，且 1ᵀA1 + α ≥ 0，则 x = 1 是全局极小点；三个条件均不可去。
- **Theorem A（认证括号定理，final）**：定义 Shor/SDP 松弛 L(λ) = min{tr((A−λB)X)+α−λβ : X ⪰ 0, diag X = 1}。则 L(λ) ≤ F(λ)，L 为凹函数；若 L(λ) ≥ 0 则 f* ≥ λ + L(λ)/D_max，若 L(λ) < 0 则 f* ≥ λ + L(λ)/d_min；在 λ = f* 处认证间隙 ≤ |L(f*)|/d_min。
- **命题 P（rank-1 PSD 的 Shor 松弛精确性二分，final）**：设 A = B = aaᵀ、α = 0、β = 1，f(x) = (aᵀx)²/((aᵀx)²+1)，r = min_x |aᵀx|。则 f* = r²/(1+r²)，m(a) = (max_i|a_i| − Σ_{j≠i}|a_j|)_+²；Shor 松弛精确当且仅当 a 有主导坐标或 r = 0；主导时最优解是贪心分割向量（x_{i*} = sign(a_{i*})、x_j = −sign(a_j)），不是 sign(a)。
- **命题 Q（三角形加强 SDP，final）**：a = (1,…,1)、n 为奇数时，即使加入全部三角形不等式，认证间隙仍恰为 1/4，不能闭合。
- **命题 R（低秩 zonotope 顶点枚举，final）**：Lemma S 给出凹情形（D_A − f*D_B ⪯ 0）顶点枚举充分的判据；并给出满足 rank(A) = rank(B) = 1、A_ii ≤ 0、B_ii ≥ 0 的精确反例，说明朴素的顶点枚举不成立。
- **命题 S（final）**：Lemma S 的凹性假设不必要（n = 3 精确反例）；重启成功率恰为 1 − (1 − p₁)^R，p₁ 为吸引域比例。
- **命题 T（final）**：显式构造的秩二实例族上，三角形加强 SDP 的认证间隙恰为 1/3，不能闭合。
- **Lemma T（final）**：若 min_{y∈Z} q(y) 在 Z 的某个顶点取到，则 min_{y∈Y} q(y) = min_{v∈V(Z)} q(v)，即顶点枚举精确。

### 三角形加强 SDP 的效果（n = 12, 14 一般实例）
- random 与 F4 实例 8/8 认证间隙闭合到 10⁻⁹–10⁻⁷；F5（rank = 2）不闭合（仅缩小约 2–4 倍）；平均耗时约为 Shor 的 76.5 倍（0.43–0.79 s 对 0.006–0.012 s）。
- 有一行出现 CLARABEL 的 optimal_inaccurate，不能声称 L_tri ≤ F 在全部数值上都已确认。

## 目录结构

    reports/      七份最终研究报告（Markdown）与已验证定理文本
    workspace/    代码（fqp_core.py、run_*.py、verify_*.py）与结果 JSON（results_*.json）

## 运行方式

需要 Python 3.11 与 numpy、scipy、cvxpy：

    py -3.11 -m pip install numpy scipy cvxpy

在 workspace/ 目录下运行，例如：

    python run_pilot.py            # n=6,8 试点：精确 vs 谱/SDP/投影梯度
    python run_followup.py         # 最大割族修正
    python run_rank_probe.py       # 秩与对角结构探针
    python run_certified_v3.py     # 认证 Dinkelbach 与网格括号二分
    python verify_certified_theorem.py   # Theorem A 的数值审计

实际测试环境：Python 3.11.9、numpy 2.4.6、scipy 1.17.1、cvxpy 1.9.4（CLARABEL / SCS / SCIPY / HIGHS / OSQP）。

## 结论（一句话）

内层求解器带误差时，Dinkelbach 的迭代行为与认证下界已有严格结果；启发式内层（谱 / SDP / 投影梯度 + 局部搜索）在本试点中常有效但不保证；低秩并不带来易解性——rank-1 PSD 等价于数划分，Shor 松弛只在主导坐标或 r = 0 时精确；三角形加强 SDP 能闭合 random / F4 的间隙，但闭合不了 rank-1 PSD 与 F5 的间隙。

## 二次开发（基于 Moonshine 开源智能体）

**直接使用的平台能力**：文件读写（mcp_filesystem_read_file / write_file / list_directory / search_files）、代码执行（run_python_script）、验证门禁（verify_overall 及 verify_correctness_assumption / computation / logic）、问题质量门（assess_problem_quality）、研究记忆（research_log：problem / research_note / verification / failed_path / counterexample / project_result）、研究外壳（Moonshine shell、research-control-loop、research 模式）。

**自研领域脚本（workspace/，由智能体在研究过程中调用）**：

- 求解器：`qp_solver.py`（frac_obj、_solve_subproblem_box/simplex、dinkelbach_box/simplex）；`fqp_core.py`（make_instance、exact_optimum、inner_exact/spectral/sdp/cont、local_search、dinkelbach）
- 实验：`exp_dinkelbach_ext.py`（run_batch1/2/3、oracle_exact/eps/cvxpy/slsqp_local、lambda_star、F_val、denom_bounds、face_enum_box）；`run_pilot.py`、`run_followup.py`、`run_rank_probe.py`、`run_rank_cond.py`、`run_certified.py`、`run_certified_v2.py`、`run_certified_v3.py`、`run_tri_followup.py`、`run_tri_n1214.py`、`run_tri_witness.py` 等
- 验证与审计：`test_qp_solver.py`、`verify_certified_theorem.py`、`verify_prop_b.py`、`verify_prop_p_fix.py`、`verify_rank_analytic.py`、`verify_rank1_psd.py`、`verify_zonotope_*.py`、`verify_lemma_s_necessity.py`、`verify_tri_f5_theorem.py`、`verify_prop_T_general.py`、`verify_text_observations.py`
- 日志与检查：`analyze_*.py`、`check_*.py`、`_append_log.py`、`_verify_log.py`

**研究纪律**：每个问题先过质量门；结论按假设、计算、逻辑三维验证；失败必记 failed_path（卡在哪一步 / 精确数字 / 障碍类别）；counterexample 单独记账；数字以落盘 JSON 为准，没复现的写“未复现”。

规模：`workspace/` 92 个文件、7 份最终报告、153 条研究日志、8 个通过项目内最终验证的结论。

## 参考文献

[1] Dinkelbach W. On nonlinear fractional programming. Management Science, 1967, 13(7): 492–498.

[2] 华为技术有限公司. 分式QP优化问题快速稳定求解. 华为难题揭榜平台, 2025.

[3] Yang M., Xia Y. A polynomially solvable case of unconstrained (−1,1)-quadratic fractional optimization. arXiv:2411.09190, 2024.

## 报告

完整研究报告见 [reports/](reports/) 目录。
