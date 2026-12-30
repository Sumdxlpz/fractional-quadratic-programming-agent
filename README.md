# 分式QP优化智能体

基于 [Moonshine](https://github.com/DeepMathLLM/Moonshine) 智能体（底层模型 DeepSeek）的分式二次规划（fractional quadratic programming，FQP）研究项目。我们用 Moonshine 走完「问题设计 → 理论推导 → 数值实验 → 反例与失败记录 → 验证」的闭环，并在它上面做了分式 QP 的领域二次开发（求解、实验、验证、记录工具链）。

项目对应的华为难题揭榜题目是《分式QP优化问题快速稳定求解》（2025）。**我们做的不是整个工程问题的终局**，而是其中「内层求解器只给近似解」这一环：Dinkelbach 迭代还能否收敛、收敛多快、终值误差停在什么位置，以及能否利用最优解集的信息把误差上界进一步压低。

本仓库保存：
- 最终汇报材料（PPT / PDF）：`slides/`
- 研究主线（连续分式 QP：近似内层 Dinkelbach）的代码、结果、报告与研究记录：`continuous_fqp/`
- 附加研究（二元分式 QP 试点）的报告与代码：`reports/`、`workspace/`

---

## 一、主线研究：带近似内层的连续分式二次规划

### 1.1 问题定义

在非空紧凸集 $S \subset \mathbb{R}^n$ 上最小化分式目标

$$
f(x) = \frac{N(x)}{D(x)},\qquad
N(x)=x^\top A x + 2a^\top x + \alpha,\qquad
D(x)=x^\top B x + 2b^\top x + \beta,
$$

其中 $A,B$ 为实对称矩阵，且对一切 $x\in S$ 有 $0 < \delta \le D(x) \le M$。记

$$
\lambda^{\ast} = \min_{x\in S} f(x),\qquad
G_\lambda(x) = N(x) - \lambda D(x),\qquad
F(\lambda) = \min_{x\in S} G_\lambda(x).
$$

**非精确 Dinkelbach 迭代**：取初始点 $\xi\in S$ 令 $\lambda_0 = f(\xi)$；每一轮给定 $\lambda_k$，内层 $\varepsilon$-近似求解器返回 $x_k\in S$ 满足

$$
G_{\lambda_k}(x_k) \le F(\lambda_k) + \varepsilon_k,
$$

然后更新 $\lambda_{k+1} = f(x_k)$，记 $e_k = \lambda_k - \lambda^{\ast}$。固定 $\lambda$ 后的二次规划子问题就是「内层」，负责解它的 CVXPY / SLSQP / 精确枚举是内层求解器。

### 1.2 主要结论

**结论 1：收敛性与最坏误差上界（阶段一，3 轮验证，2 轮被打回后通过）**

- 包络 $F$ 为凹函数、严格递减，且对 $\lambda_1<\lambda_2$ 有斜率界
  $\delta(\lambda_2-\lambda_1) \le F(\lambda_1)-F(\lambda_2) \le M(\lambda_2-\lambda_1)$， $F(\lambda^{\ast})=0$；
- 精确内层（ $\varepsilon=0$）： $e_{k+1} \le (1-\delta/M)e_k$；
- 近似内层： $e_{k+1} \le \dfrac{\varepsilon}{\delta} + \left(1-\dfrac{\delta}{M}\right)\max\left(e_k-\dfrac{\varepsilon}{\delta},\,0\right)$，从而
  $e_k \le \dfrac{\varepsilon}{\delta} + \left(1-\dfrac{\delta}{M}\right)^k\max\left(e_0-\dfrac{\varepsilon}{\delta},\,0\right)$；
- 对任意 $\eta>\varepsilon/\delta$，达到 $\lambda_k\le\lambda^{\ast}+\eta$ 的迭代步数满足
  $k \ge \dfrac{M}{\delta}\log\dfrac{e_0-\varepsilon/\delta}{\eta-\varepsilon/\delta}$； $\delta=M$（分母为常值）单列处理；
- 凸 QP 归约：若 $A\succeq0$、 $B\preceq0$、 $N\ge0$、 $D>0$，则 $Q_\lambda=A-\lambda B\succeq0$，每个参数子问题都是凸二次规划。**收敛性证明本身不用凸性**，凸性只决定子问题好不好解。

**结论 2：分母自适应上界（阶段二，4 轮复核通过）**

定义最优解集 $X^{\ast}=\arg\min_S f$ 上的最大分母 $\widehat D=\max_{x\in X^{\ast}} D(x)$（它总满足 $\widehat D\ge\delta$），并记 $d_k=D(x_k)$、 $\widehat\rho=1-\widehat D/M$。最终结论包括：

- 单步不等式 $e_{k+1}\le e_k\bigl(1-\widehat D/d_k\bigr)+\varepsilon_k/d_k$；
- 常数误差 $\varepsilon_k\equiv\varepsilon$ 时，界用 $\widehat\rho$ 收缩，渐近误差底为
  $\limsup_{k\to\infty} e_k \le \varepsilon/\min(\widehat D,\liminf_k d_k) \le \varepsilon/\delta$；
  **把无条件界写成 $\varepsilon/\widehat D$ 不成立，必须保留 $\min$**；
- 精确内层时迭代超线性（ $e_{k+1}/e_k\to0$）；相对精度内层（ $\varepsilon_k\le\gamma_k e_k$， $\gamma_k\to0$）时 $e_k\to0$；
- 可计算夹逼 $-\dfrac{F(\lambda_k)}{M}\le e_k\le-\dfrac{F(\lambda_k)}{\delta}$，并给出可实现的停止规则；
- 两个具体实例说明 $\varepsilon/\delta$ 与 $\varepsilon/\widehat D$ 两种误差底都是可达的（尖锐性）。

**结论 3：凸性的角色**

$Q_\lambda=A-\lambda B\succeq0$ 时子问题是凸 QP，好解；否则只能用局部搜索或小规模枚举，且收敛证明不依赖凸性。

### 1.3 计算实验（三批）

| 批次 | 内容 | 规模 | 结果 |
|---|---|---|---|
| Batch1 | 凸–凹随机实例：规模、参数、初值变化，检查步数界 | $n=2$– $5$、4 组 $\delta/M$、3 种初值，共 72 个实例 | 全部通过；实测 1–3 步收敛，理论上界 24–199 步 |
| Batch2 | 控制内层误差，检查终值误差落在哪个界附近 | $n=3$， $\varepsilon=10^{-8},10^{-6},10^{-4}$，3 组 $\delta/M$（修正测量口径后 9 行结果） | 全部通过；终值约 $0.9\,\varepsilon/\widehat D$，相对旧上界 $\varepsilon/\delta$ 只有 0.15–0.45 |
| Batch3 | 越出凸–凹条件：非凸、不定情形，比较三种求解器 | $A$ 不定、 $B$ 半正定、 $B$ 不定等，共 10 行 | 精确枚举都收敛；CVXPY 强设半正定时有 2 个不定矩阵算例报错；SLSQP 这几个算例都通过（原先预想的局部失败没有出现） |

说明：
- 这些实例是**代码生成的合成测试实例**，不是从真实业务或外部数据集抽样；目的是分别控制 $\delta/M$、 $\varepsilon$ 和凸性，验证理论界。
- Batch3 中 $\delta=0$ 的例子是假设不成立，不是算法反例；这里的「通过」只指该次运行找到了解，不替代理论证明。
- Batch2 初版曾因协议错误得到 15 行，修正后为 9 行。
- 额外还有二元试点（见第二节）：「附加研究」。

### 1.4 工具链与复现

**数学方法 / 工具的关系**

- **Dinkelbach**：外层迭代，负责猜 $\lambda$、更新 $\lambda$，把比值问题变成一串二次子问题；
- **CVXPY**：Python 凸优化建模库，写模型后调用后端求解器（OSQP / CLARABEL / SCS 等），本身不是算法；
- **SLSQP**：SciPy 里的局部优化算法（Sequential Least Squares Programming，顺序最小二乘规划），只作连续参考与实验对照，不保证全局最优；
- **小规模精确枚举**：连续非凸/不定情形用 $3^n$ 面枚举做全局真值；二元试点用 $2^n$ 穷举。

**代码**（`continuous_fqp/workspace/`）

- `qp_solver.py`：`frac_obj`、子问题求解、`dinkelbach_box` / `dinkelbach_simplex`；
- `exp_dinkelbach_ext.py`：三批实验 `run_batch1` / `run_batch2` / `run_batch3`，`oracle_exact` / `oracle_eps` / `oracle_cvxpy` / `slsqp_local`、`lambda_star`、`F_val`、`denom_bounds`、`face_enum_box`；结果写到同目录的 `exp_results/*.json`；
- `test_qp_solver.py`：SLSQP 连续参考、逐轮检查收敛率与单调性；
- `_append_log.py` 等 `_*.py`：研究日志与研究过程中的内部辅助/修改记录脚本，一并保留以便追溯。

**实验环境**：Python 3.11、numpy、scipy、cvxpy。

```bash
py -3.11 -m pip install numpy scipy cvxpy
cd continuous_fqp/workspace
python test_qp_solver.py                       # 求解器与收敛率检查
python exp_dinkelbach_ext.py batch1            # 随机实例（默认 n=2,3；可选 n=4,5）
python exp_dinkelbach_ext.py batch2            # 控制内层误差
python exp_dinkelbach_ext.py batch3            # 非凸 / 不定情形
```

结果已随仓库提交：`continuous_fqp/workspace/exp_results/`（`batch1_ns2_3.json`、`batch1_ns4_5.json`、`batch2.json`、`batch3.json`、`validate.json`）。

### 1.5 研究过程与迭代记录

- **阶段一**：先过问题质量门（0.54），写第一版定理与步数界；验证门禁第 1 轮打回（ $\delta=M$ 时分母为常值需单列），第 2 轮打回（把起点和第一个输出写混），第 3 轮通过；数值参考也从 simplex 网格换成 SLSQP，差从 $1.5\times10^{-5}$ 降到 $1.1\times10^{-16}$。
- **阶段二**：初版把上界写得太满，被三个反例打回（无条件 $\varepsilon/\widehat D$、相对精度需分情况、单边割线只能写成极限），改成保留 $\min$ 的实例上界，4 轮复核通过。
- **阶段三**：三批计算实验，另有两轮实验协议/求解器问题的修正记录。
- **记录**：184 条 JSONL 研究记录、约 2410 行 `research_log.md`、26 条失败路径、49 条验证记录，均可回查。研究记录在 `continuous_fqp/memory/research_log.jsonl` 与 `continuous_fqp/workspace/blueprint.md`。

### 1.6 汇报材料

`slides/` 目录保存最终 14 页汇报的源文件与 PDF：

- `分式QP问题_智能体研究汇报.pptx`
- `分式QP问题_智能体研究汇报.pdf`

---

## 二、附加研究：二元分式二次规划试点

以下为早期（2026-12-29 上传）的二元试点内容，与主线相对独立：问题变量取 $x\in\{-1,1\}^n$，研究精确/启发式内层求解器、秩条件与 SDP 松弛等；共 7 轮，8 个结论通过项目内最终验证。代码在 `workspace/`，报告在 `reports/`。

### 2.1 实际完成的工作

#### 1. 基线：精确 Dinkelbach
- 对 n = 6, 8 的随机与最大割型实例，用穷举 2ⁿ 个点作为内层精确求解器（真值）。
- 精确 Dinkelbach 在 n = 6–14 上 1–5 步收敛，终值与穷举最优值的差距约 10⁻¹⁶；λ_k 序列非增。
- 最大割实例族最初用 A = −W 编码会退化（全 1 就是最优），改成 A = +W 后才得到非平凡实例。

#### 2. 策略搜索：启发式内层求解器
- 比较谱松弛取整、SDP 松弛取整、连续盒约束投影梯度取整。
- 不加局部搜索时，三者都在部分实例上违反内层误差界 Gλ(x) ≤ F(λ) + ε（纯谱取整的最大内层差距到 4.4–12.3）。
- 加 1-flip 贪心局部搜索后，在 n = 6, 8 的实例上误差界恢复到约 10⁻¹⁴；但 n = 10 seed 22 出现反例：1-flip 不够（差距 0.1378），2-flip 或 20 次随机重启 + 1-flip 可修复；n = 12 上 2-flip 也未修好，20 次重启可修复但慢 20–35 倍。
- 嵌套重启实验：成功率随重启次数单调上升（0→40 次）；1+2-flip 更省重启但单次约贵 1.5–3 倍；耗时随重启次数近似线性。

#### 3. 秩探索：秩条件与对角符号
- n = 12, 14 的 F1–F5 族探测（数值观察，不构成多项式算法）：F1（A = B = aaᵀ）符合 f* = r²/(1+r²) 预测（4/4）；F2（A = −aaᵀ, B = aaᵀ）sign(a) 最优（4/4）；F4（仅对角符号、满秩）ones_optimal = False（4/4）；F5（rank(A) = rank(B) = 2）认证间隙大。
- 与文献 [2] 条件核对：F1 的 A 对角元全正，不满足文献条件（等价数划分，NP-难）；F2 满足文献全部条件且实测易解（Shor 松弛精确），与文献一致；F4 不满足固定小秩条件。
- 低秩 zonotope 顶点枚举：证明了凹情形的充分性判据（Lemma S），并给出 rank(A) = rank(B) = 1、A_ii ≤ 0、B_ii ≥ 0 的 n = 4 精确反例：顶点像集漏掉内层极小点（G 值 100 对 0），受限 Dinkelbach 收敛到 −5/2 而非 f* = −25/2（命题 R）。

#### 4. 加速规则
- 相对 λ 停止条件从未触发；阻尼更新 θ = 0.5 使迭代数增到 33–37、耗时约 10 倍并违反内层误差界；相对内层容差在 n ≤ 12 无时间收益（换成 SDP 内层后仍无收益）。
- 结论：在当前小规模实例上这些加速规则没有收益。

### 2.2 主要理论结果（均已通过项目内 verify_overall 验证）

- **符号条件引理**（intermediate）：若 A_ij ≤ 0、B_ij ≥ 0（i ≠ j），分母处处为正，且 1ᵀA1 + α ≥ 0，则 x = 1 是全局极小点；三个条件均不可去。
- **Theorem A（认证括号定理，final）**：定义 Shor/SDP 松弛 L(λ) = min{tr((A−λB)X)+α−λβ : X ⪰ 0, diag X = 1}。则 L(λ) ≤ F(λ)，L 为凹函数；若 L(λ) ≥ 0 则 f* ≥ λ + L(λ)/D_max，若 L(λ) < 0 则 f* ≥ λ + L(λ)/d_min；在 λ = f* 处认证间隙 ≤ |L(f*)|/d_min。
- **命题 P（rank-1 PSD 的 Shor 松弛精确性二分，final）**：设 A = B = aaᵀ、α = 0、β = 1，f(x) = (aᵀx)²/((aᵀx)²+1)，r = min_x |aᵀx|。则 f* = r²/(1+r²)，m(a) = (max_i|a_i| − Σ_{j≠i}|a_j|)_+²；Shor 松弛精确当且仅当 a 有主导坐标或 r = 0；主导时最优解是贪心分割向量（x_{i*} = sign(a_{i*})、x_j = −sign(a_j)），不是 sign(a)。
- **命题 Q（三角形加强 SDP，final）**：a = (1,…,1)、n 为奇数时，即使加入全部三角形不等式，认证间隙仍恰为 1/4，不能闭合。
- **命题 R（低秩 zonotope 顶点枚举，final）**：Lemma S 给出凹情形（D_A − f*D_B ⪯ 0）顶点枚举充分的判据；并给出满足 rank(A) = rank(B) = 1、A_ii ≤ 0、B_ii ≥ 0 的精确反例，说明朴素的顶点枚举不成立。
- **命题 S（final）**：Lemma S 的凹性假设不必要（n = 3 精确反例）；重启成功率恰为 1 − (1 − p₁)^R，p₁ 为吸引域比例。
- **命题 T（final）**：显式构造的秩二实例族上，三角形加强 SDP 的认证间隙恰为 1/3，不能闭合。
- **Lemma T（final）**：若 min_{y∈Z} q(y) 在 Z 的某个顶点取到，则 min_{y∈Y} q(y) = min_{v∈V(Z)} q(v)，即顶点枚举精确。

#### 三角形加强 SDP 的效果（n = 12, 14 一般实例）
- random 与 F4 实例 8/8 认证间隙闭合到 10⁻⁹–10⁻⁷；F5（rank = 2）不闭合（仅缩小约 2–4 倍）；平均耗时约为 Shor 的 76.5 倍（0.43–0.79 s 对 0.006–0.012 s）。
- 有一行出现 CLARABEL 的 optimal_inaccurate，不能声称 L_tri ≤ F 在全部数值上都已确认。

### 2.3 二元试点目录结构

    reports/      七份最终研究报告（Markdown）与已验证定理文本
    workspace/    代码（fqp_core.py、run_*.py、verify_*.py）与结果 JSON（results_*.json）

### 2.4 二元试点运行方式

需要 Python 3.11 与 numpy、scipy、cvxpy：

    py -3.11 -m pip install numpy scipy cvxpy

在 workspace/ 目录下运行，例如：

    python run_pilot.py            # n=6,8 试点：精确 vs 谱/SDP/投影梯度
    python run_followup.py         # 最大割族修正
    python run_rank_probe.py       # 秩与对角结构探针
    python run_certified_v3.py     # 认证 Dinkelbach 与网格括号二分
    python verify_certified_theorem.py   # Theorem A 的数值审计

实际测试环境：Python 3.11.9、numpy 2.4.6、scipy 1.17.1、cvxpy 1.9.4（CLARABEL / SCS / SCIPY / HIGHS / OSQP）。

### 2.5 二元试点一句话结论

内层求解器带误差时，Dinkelbach 的迭代行为与认证下界已有严格结果；启发式内层（谱 / SDP / 投影梯度 + 局部搜索）在本试点中常有效但不保证；低秩并不带来易解性——rank-1 PSD 等价于数划分，Shor 松弛只在主导坐标或 r = 0 时精确；三角形加强 SDP 能闭合 random / F4 的间隙，但闭合不了 rank-1 PSD 与 F5 的间隙。

### 2.6 二元试点报告

完整研究报告见 [reports/](reports/) 目录。

---

## 三、二次开发与工具清单（基于 Moonshine 开源智能体）

**直接使用的平台能力**：文件读写（mcp_filesystem_read_file / write_file / list_directory / search_files）、代码执行（run_python_script）、验证门禁（verify_overall 及 verify_correctness_assumption / computation / logic）、问题质量门（assess_problem_quality）、研究记忆（research_log：problem / research_note / verification / failed_path / counterexample / project_result）、研究外壳（Moonshine shell、research-control-loop、research 模式）。

**自研领域脚本（workspace/，由智能体在研究过程中调用）**：

- 求解器：`qp_solver.py`（frac_obj、_solve_subproblem_box/simplex、dinkelbach_box/simplex）；`fqp_core.py`（make_instance、exact_optimum、inner_exact/spectral/sdp/cont、local_search、dinkelbach）
- 实验：`exp_dinkelbach_ext.py`（run_batch1/2/3、oracle_exact/eps/cvxpy/slsqp_local、lambda_star、F_val、denom_bounds、face_enum_box）；`run_pilot.py`、`run_followup.py`、`run_rank_probe.py`、`run_rank_cond.py`、`run_certified.py`、`run_certified_v2.py`、`run_certified_v3.py`、`run_tri_followup.py`、`run_tri_n1214.py`、`run_tri_witness.py` 等
- 验证与审计：`test_qp_solver.py`、`verify_certified_theorem.py`、`verify_prop_b.py`、`verify_prop_p_fix.py`、`verify_rank_analytic.py`、`verify_rank1_psd.py`、`verify_zonotope_*.py`、`verify_lemma_s_necessity.py`、`verify_tri_f5_theorem.py`、`verify_prop_T_general.py`、`verify_text_observations.py`
- 日志与检查：`analyze_*.py`、`check_*.py`、`_append_log.py`、`_verify_log.py`

**研究纪律**：每个问题先过质量门；结论按假设、计算、逻辑三维验证；失败必记 failed_path（卡在哪一步 / 精确数字 / 障碍类别）；counterexample 单独记账；数字以落盘 JSON 为准，没复现的写“未复现”。

规模：`workspace/` 92 个文件、7 份最终报告、153 条研究日志、8 个通过项目内最终验证的结论。

---

## 四、仓库结构总览

    .
    ├── README.md
    ├── LICENSE
    ├── slides/                      最终 14 页汇报（PPTX + PDF）
    ├── continuous_fqp/              主线：连续分式 QP（近似内层 Dinkelbach）
    │   ├── workspace/               代码（qp_solver.py、exp_dinkelbach_ext.py、test_qp_solver.py 等）
    │   │   ├── exp_results/         三批实验与校验结果 JSON
    │   │   └── blueprint.md         研究记录（约 2410 行）
    │   ├── reports/                 两份阶段最终报告（Markdown）
    │   └── memory/                  research_log.jsonl（184 条 JSONL 记录）
    ├── reports/                     二元试点报告（原有）
    └── workspace/                   二元试点代码与结果（原有）

---

## 五、参考文献

[1] Dinkelbach W. On nonlinear fractional programming. Management Science, 1967, 13(7): 492–498.

[2] 华为技术有限公司. 分式QP优化问题快速稳定求解. 华为难题揭榜平台, 2025.

[3] Yang M., Xia Y. A polynomially solvable case of unconstrained (−1,1)-quadratic fractional optimization. arXiv:2411.09190, 2024.

[4] Moonshine: autonomous mathematical research agent. https://github.com/DeepMathLLM/Moonshine
