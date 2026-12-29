# Research Log

## 2026-12-28T19:14:12Z UTC / rec-3bee44ee806f1d3f / problem

Title: 二元分式二次规划试点问题与实验范围

研究二元分式二次规划试点问题：f(x)=(x^T A x+α)/(x^T B x+β)，x∈{-1,1}^n，A、B对称，要求所有可行点分母 x^T B x+β>0（实例生成时通过足够大的β或较小B保证）。一般情形NP-难（含最大割特例）；README声称某些秩条件与对角元符号条件下可多项式时间求解，但该声称在本项目中仅作为待查证背景，未证明前不得使用。试点目标不是完整解决或证明新定理，而是实际运行迭代实验：n=6或8，生成4–6个随机实例；用2^n穷举作为内层精确全局求解器，实现标准Dinkelbach基线（内层最小化 G_λ(x)=x^T A x+α−λ(x^T B x+β)，更新 λ_{k+1}=f(x_k)）；对同一批实例比较谱分解/谱松弛+取整、SDP松弛+取整（CVXPY，记录求解器错误/超时）、连续松弛投影梯度+取整；每个方法记录迭代次数、每步目标值、运行时间，并用穷举得到的F(λ)检查内层误差界 G_λ(x)≤F(λ)+ε，不满足时记录实际差距为failed_path；启发式不得声称证明或保证全局最优。可选：低秩实例（rank(A)≤1、rank(B)≤1或对角元符号条件）初探，仅作观察/猜想；可选加速初探（更新规则/步长/停止准则改动）。所有代码、结果、日志保存在workspace/，未实际运行不得写成已完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-44d6698c6862.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:14:12Z UTC / rec-df096ed766ced41a / research_note

Title: 环境检查与首次脚本调用失败

环境实测与工具失败记录：运行 workspace/check_env.py 得到 Python 3.11.9、numpy 2.4.6、scipy 1.17.1、cvxpy 1.9.4；sympy 缺失，报 ModuleNotFoundError: No module named 'sympy'（本试点暂不需要符号计算）；cvxpy 可用求解器为 ['CLARABEL','SCS','SCIPY','HIGHS','OSQP']，因此SDP松弛可用CLARABEL/SCS，无需降级。首次调用 run_python_script 运行 workspace/check_env.py 时脚本尚不存在，返回 FileNotFoundError: script does not exist: .../workspace/check_env.py；随后用 mcp_filesystem_write_file 写入 check_env.py 再运行成功（returncode 0）。这是工具使用层面的失败，不影响数学结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-44d6698c6862.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:14:12Z UTC / rec-ca7a916ee3d1022a / research_note

Title: 试点代码实现与待运行实验计划

已编写但尚未运行试点代码：workspace/fqp_core.py 实现 all_vertices(n)、quad_vals(M,X)、make_instance(n,seed,kind)（random与maxcut两类；β=max(1,−min_x x^T B x+1)以保证所有±1点分母>0）、exact_optimum(inst)（2^n穷举真值）、内层求解器 inner_exact、inner_spectral（最小特征向量取符号）、inner_sdp（CVXPY变量X≽0, diag(X)=1，最小化tr(MX)；CLARABEL失败回退SCS，再失败回退谱方法，记录sdp_status/sdp_bound/t_solve）、inner_cont（[-1,1]^n盒约束投影梯度，步长1/‖2M‖₂，5次随机重启后取符号取整），各求解器可选1-flip贪心local_search精修（翻转增量 deltas=-4*x*(Mx)+4*diag(M)）；dinkelbach(...)逐轮记录λ_k、f(x_k)、g_val、F_exact、gap=g_val−F_exact、inner_ok=(gap≤1e-6)、t_inner、x_k，并汇总迭代次数、总时间、最终f、与真值差距、all_inner_ok、max_inner_gap、停止原因（g_val≥−tol或λ停滞）。workspace/run_pilot.py 计划对6个实例（n6_random_s1 seed101、n6_random_s2 seed202、n6_maxcut_s3 seed303、n8_random_s4 seed404、n8_random_s5 seed505、n8_maxcut_s6 seed606）分别运行7个内层变体（exact、spectral、spectral+ls、sdp、sdp+ls、cont、cont+ls），输出 workspace/results_pilot.json。当前 run_pilot.py 尚未执行，因此尚无迭代次数、目标下降轨迹、运行时间或内层误差界判定；秩结构初探与加速初探均未做。下一步：运行 python workspace/run_pilot.py，读取 results_pilot.json，重点检查各启发式内层求解器的 all_inner_ok、max_inner_gap、final_gap_to_opt、stop_reason，并记录SDP状态/超时及失败路径。

Source refs:
- `sessions/session-30f7b2b392/turns/round-44d6698c6862.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-ab01cec02ccafac8 / research_note

Title: 试点实验首次运行结果：精确 Dinkelbach 与启发式内层求解器对比

试点实验首次实际运行完成：workspace/run_pilot.py 对 6 个实例（n6_random_s1 seed101、n6_random_s2 seed202、n6_maxcut_s3 seed303、n8_random_s4 seed404、n8_random_s5 seed505、n8_maxcut_s6 seed606）分别运行 exact、spectral、spectral+ls、sdp、sdp+ls、cont、cont+ls 共 7 个内层求解器，输出 workspace/results_pilot.json；workspace/analyze_pilot.py 进一步分析轨迹、内层误差与 SDP 整性间隙。所有 SDP 调用 CLARABEL 均返回 optimal，无超时、无回退。精确 Dinkelbach 基线在所有实例上 1–4 步收敛，final_gap_to_opt 约 1e-16。无局部搜索的启发式内层求解器出现内层误差界违反：纯谱取整在 n6_random_s1 的 max_inner_gap=4.417、final_gap_to_opt=0.7512，在 n8_random_s4 的 max_inner_gap=5.556，在 n8_random_s5 的 max_inner_gap=12.268、final_gap_to_opt=4.908；纯投影梯度在 n6_random_s1 的 max_inner_gap=1.058、final_gap_to_opt=0.2322，在 n8_random_s5 的 max_inner_gap=1.015。加 1-flip 局部搜索后，谱、SDP、投影梯度三类方法在全部试点实例上的 max_inner_gap 均降到约 1e-14，最终目标与穷举真值一致。SDP 整性间隙非零：n8_random_s5 各轮为 [0.5941,1.0935,1.3995,2.3651]，n8_random_s4 为 3.619，n6_random_s1 为 0.1336；说明 Shor 界不紧，取整仍常命中但不保证全局最优。SDP 单次求解时间约 0.0068–1.0398s，精确内层约 0.0001s。原 maxcut 族 n6_maxcut_s3 与 n8_maxcut_s6 均出现 x=1 平凡最优、1 步终止，已单独记为退化失败路径。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-9f6b46b2384018c3 / failed_path

Title: 失败路径：原 maxcut 族 A=-W 退化，未测试最大割

原 maxcut 族生成方式为 A=-W（W≥0、零对角），目标是测试最大割特例，但该编码退化：min x^T(-W)x 对应最小割，x=1 平凡最优。实测 n6_maxcut_s3 的 true_opt_f=-2.180928、f(1)=-2.180928、ones_optimal=True，所有 7 个求解器均 1 步终止；n8_maxcut_s6 的 true_opt_f=-3.373990、f(1)=-3.373990、ones_optimal=True，同样 1 步终止。因此原 maxcut 族未真正测试最大割。修正为 A=+W（W≥0、零对角）后，在 workspace/run_followup.py 中测试 n=6,8、seeds 303,606,707 共 6 个实例，全部 ones_optimal=False，精确 Dinkelbach 2–3 步收敛，最大割值 4.2937–9.0611；例如 n=6 seed303 的 true_opt_f=-0.8297、f(1)=1.9330、maxcut=4.5373，n=8 seed707 的 true_opt_f=-0.8543、f(1)=3.4211、maxcut=9.0611。教训：最大割特例必须用 A=+W，A=-W 会退化为平凡最小割。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-91112583ed4be25b / failed_path

Title: 失败路径：无局部搜索的启发式内层求解器违反内层误差界

目标是用启发式内层求解器满足 Dinkelbach 内层误差界 G_λ(x) ≤ F(λ)+ε（ε=1e-6）。单独使用谱取整、连续盒松弛投影梯度取整、SDP 取整均出现违反。谱取整：n6_random_s1 max_inner_gap=4.417，n8_random_s4 max_inner_gap=5.556，n8_random_s5 max_inner_gap=12.268；投影梯度：n6_random_s1 max_inner_gap=1.058，n8_random_s5 max_inner_gap=1.015；SDP 取整在 rank1_B n=6 s=11 违反 0.3552，在 maxcut_fixed n=8 s=303 违反 0.08932，在 rank1_psd n=10 s=2 违反 1.140e-3、n=10 s=3 违反 9.028e-4。加入 1-flip 贪心局部搜索（翻转增量 deltas=-4*x*(Mx)+4*diag(M)）后，谱、SDP、投影梯度三类方法在已测试实例上的 max_inner_gap 均降到约 1e-14，最终目标与穷举真值一致。结论：单纯取整不可靠，局部搜索修正是当前试点中恢复内层误差界的关键步骤。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-5c3ad890b236b7e1 / research_note

Title: 符号条件引理（未独立验证）与数值检查

提出并给出证明草图的符号条件引理（尚未经独立验证工具确认）：设 A、B 对称，A_ij≤0、B_ij≥0（i≠j），所有可行点分母 x^T B x+β>0，且 1^T A 1+α≥0，则 x=1 是 f(x)=(x^T A x+α)/(x^T B x+β) 在 {-1,1}^n 上的全局极小点。证明思路：对 x∈{-1,1}^n，由 A_ij≤0 与 x_i x_j≤1 得 x^T A x=Σ A_ii+Σ_{i≠j} A_ij x_i x_j ≥ Σ A_ii+Σ_{i≠j} A_ij=1^T A 1，故分子(x)≥分子(1)≥0；由 B_ij≥0 得 x^T B x≤1^T B 1，故 0<分母(x)≤分母(1)；两式相除得 f(x)≥f(1)。数值检查：check_sign_lemma 在 n=4,6,8,10、每 n 20 个随机 M（非对角≤0）上得到 max |min_x x^T M x - 1^T M 1|=3.55e-14；sign_cond 族 4 个实例（n=6,8，seeds 11,22）均 sign_cond_holds=True、ones_optimal=True。该引理目前仅为研究记录，未调用验证工具。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-2d0547d5e36cb84d / counterexample

Title: 反例：符号条件引理中 1^T A1+α≥0 的必要性

反例说明符号条件引理中的条件 1^T A 1+α≥0 不可去掉。取 n=2，A=[[0,-3/4],[-3/4,0]]，α=-7/2，B=[[0,1],[1,0]]，β=3。对 x∈{-1,1}^2，x^T B x=2x_1x_2，分母=2x_1x_2+3∈{1,5}，全部严格为正；A_ij≤0、B_ij≥0（i≠j）成立。但 1^T A 1+α=-3/2-7/2=-5<0。计算 f(1,1)=(-5)/(2+3)=-1，而 f(1,-1)=(-2)/( -2+3)=-2，故 f(1,-1)=-2 < -1=f(1,1)，x=1 不是全局极小点。该反例为手工构造；随机 sign_cond 族中 12 个 num(1)<0 实例仍全部 x=1 最优，未能自动暴露此反例，说明随机族太弱。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-863606bb6602b0b3 / research_note

Title: 秩与对角结构探针观察：低秩不保证易解

秩与对角结构探针（workspace/run_rank_probe.py，输出 workspace/results_rank_probe.json）给出以下观察，均非定理。rank1_A_psd：A=aa^T、B=I、α=0、β=n+1，则 f=(a^T x)^2/(n+1)，等价于数划分 min |Σ a_i x_i|，NP-难；n=6,8,10、seeds 1,2,3 实测划分残差 0.0053–0.1934，精确 Dinkelbach 2 步，SDP 多数命中但在 n=10 s=2,3 出现约 1e-3 的内层误差违反。rank1_A_nsd：A=-aa^T、B=I、α=0、β=n+1，min -(a^T x)^2 在 x=sign(a) 处取到，9/9 实例 sign_a_optimal=True。rank1_B：无干净结构，SDP 整性间隙 0.1779–1.8132，部分求解器违反内层误差界。diag_A：x^T A x=Σ A_ii 为常数，问题退化为单个 QP（优化 x^T B x），一般仍 NP-难，实测 ones_opt=False，SDP 间隙最高 5.3148。diag_B：分母为常数，退化为 min x^T A x，一般仍 NP-难，实测 ones_opt=False，SDP 间隙最高 1.896。rank1_both：SDP 间隙 0.0–0.1859。结论：低秩本身不带来易解性；rank-1 的 PSD 与 NSD 符号差异决定是否退化为数划分或平凡问题。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:17:14Z UTC / rec-b419766dade921ba / research_note

Title: 精确 Dinkelbach 迭代规模与 λ 单调性修正

精确 Dinkelbach 迭代规模与 λ 单调性检查。Part B 对 n=4,6,8,10,12,14 各 5 个随机实例运行 exact-Dinkelbach：迭代数均值分别为 2.00、2.60、3.00、3.20、3.40、3.60，最大 5，增长很慢。followup 的终止性实验对 n=6,8,10、seeds 0–3 共 12 个实例记录 λ_k 轨迹，迭代 3–4 步，final_gap_to_opt 约 1e-14；λ_k 实际为非增序列，例如 n=6 s=0 为 [3.1358,-0.291,-0.8637]，n=8 s=1 为 [0.1829,-1.7824,-2.0102,-2.5321]。因此代码中 monotone_increasing=False 是正确现象（λ_0=f(1) 最大，逐步下降），不是算法失败；精确 Dinkelbach 在这些实例上表现为有限终止并达到全局最优。

Source refs:
- `sessions/session-30f7b2b392/turns/round-1c14ce16d9eb.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:55Z UTC / rec-42780acd1a37f33f / verification

Title: 符号条件引理验证：首次因冗余对称假设失败，删除后通过

对符号条件引理提交 verify_overall(scope="intermediate") 两次。第一次声明假设 A、B 对称，结果 passed=false，overall_verdict=incorrect；assumption 维度失败（assumption-usage-reviewer，confidence 0.99），指出对称性在证明中从未使用：双和展开与逐项不等式无需对称，仅用非对角符号条件 (a)(b)；computation 与 logic 维度均通过（calculation-consistency-reviewer 与 logical-chain-reviewer 均 verdict=correct）。repair_targets 为 assumption_usage。删除对称假设后重新提交（A、B 为任意实 n×n 矩阵），verify_overall(scope="intermediate") passed=true，overall_verdict=correct；assumption、computation、logic 三维全部通过，repair_targets=[]。结论：引理在 intermediate scope 下通过验证；未调用 scope="final"，因此不是项目级最终结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:55Z UTC / rec-3639bd51a797ea66 / verified_conclusion

Title: 符号条件引理（不假设对称）

设 n≥1，A、B 为任意实 n×n 矩阵（不假设对称），α,β∈ℝ。若 (a) A_ij≤0 (i≠j)；(b) B_ij≥0 (i≠j)；(c) 对一切 x∈{−1,1}^n 有 x^T B x+β>0；(d) 1^T A 1+α≥0，其中 1=(1,...,1)^T。定义 f(x)=(x^T A x+α)/(x^T B x+β)。则对一切 x∈{−1,1}^n 有 f(x)≥f(1)，即 x=1 是 f 在 {−1,1}^n 上的全局极小点。对角元不受限制。证明：x_i^2=1，x_i x_j≤1；由 (a) 得 x^T A x=Σ A_ii+Σ_{i≠j} A_ij x_i x_j ≥ Σ A_ii+Σ_{i≠j} A_ij=1^T A 1，故 num(x)≥num(1)≥0（用 (d)）；由 (b) 得 x^T B x≤1^T B 1，故 0<den(x)≤den(1)（用 (c)）；于是 f(x)=num(x)/den(x)≥num(1)/den(x)≥num(1)/den(1)=f(1)。紧性：去掉 (d) 的反例 n=2, A=[[0,−3/4],[−3/4,0]], α=−7/2, B=[[0,1],[1,0]], β=3 给出 f(1,1)=−1>−2=f(1,−1)；去掉 (a) 的反例 A=[[0,1],[1,0]], B=I, β=3 给出 f=2x_1x_2/5，f(1)=0.4>−0.4；去掉 (b) 的反例 A=[[2,−1],[−1,2]], B=[[0,−1],[−1,0]], β=3 给出 f(1)=2>6/5。验证证据：verify_overall(scope="intermediate") 在删除冗余对称假设后 passed=true，assumption/computation/logic 三维均 correct；数值检查 check_sign_lemma 在 n=4,6,8,10 每 n 20 个随机 M（非对角≤0）上 max|min_x x^T M x−1^T M 1|=3.55e−14，sign_cond 族 4 个实例均 ones_optimal=True。范围限制：intermediate scope，不是项目级最终定理。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:56Z UTC / rec-ffc3dfc328e7ff43 / counterexample

Title: 紧性反例：去掉 (a) 或 (b) 时 x=1 不再最优

针对符号条件引理，除已记录的去掉 (d) 的反例外，本轮验证并数值确认去掉 (a) 或 (b) 的反例。去掉 (a)（允许 A_ij>0）：n=2，A=[[0,1],[1,0]]，α=0，B=I，β=3。则 f(x)=2x_1x_2/5；x=1 时 f(1)=2/5=0.4，而 x=(1,−1) 时 f=−2/5=−0.4，故 x=1 不是全局极小点。数值确认 f_opt=−0.4，ones_optimal=False。去掉 (b)（允许 B_ij<0）：n=2，A=[[2,−1],[−1,2]]，α=0，B=[[0,−1],[−1,0]]，β=3。则 den(1)=1，den(1,−1)=5，num(1)=2，num(1,−1)=6，故 f(1)=2>6/5=1.2=f(1,−1)，x=1 不是全局极小点。数值确认 f_opt=1.2，ones_optimal=False。这两个反例与去掉 (d) 的反例共同说明 (a)(b)(d) 三个假设均不可去。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:56Z UTC / rec-f53a6449f51feed0 / failed_path

Title: 失败路径：认证下界 f* ≥ λ + L(λ)/D_max 错误，导致倒置区间

目标：用 Shor/SDP 下界 L(λ) 与取整上界构造 f* 的认证区间。原脚本 workspace/run_certified.py 声称 f* ≥ λ + L(λ)/D_max（D_max=max_x den(x)）无条件成立，并据此输出 [λ+L(λ)/D_max, f(x_hat)]。首次运行（9 个实例）暴露该界错误：6/9 实例出现倒置区间 lo>hi，例如 random n=6 s=101 得 cert=[−0.513051,−0.825399]（f*=−0.825399），random n=8 s=505 得 [−1.542466,−2.758883]（f*=−7.119632），maxcut_fixed n=6 s=303 得 [−0.404854,−0.636744]（f*=−0.829737）。这不是数值噪声，而是公式错误。正确推导：F(λ)=min_x den(x)(f(x)−λ)。由 den(x)≥d_min>0 与 f(x)−λ≥f*−λ 得 F(λ)≥d_min(f*−λ)，即 f*≤λ+F(λ)/d_min（上界）；取 x* 得 f*=λ+G_λ(x*)/den(x*)，G_λ(x*)≥F(λ)，若 F(λ)≥0 可用 D_max 作分母，若 F(λ)<0 必须用 d_min，故 f*≥λ+F(λ)/d_min 恒成立，而 f*≥λ+F(λ)/D_max 仅在 F(λ)≥0 时成立。教训：认证下界必须按 F(λ) 的符号选择分母，不能无条件用 D_max。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:56Z UTC / rec-cf4d485adbba5b8a / counterexample

Title: 反例：错误认证下界 f* ≥ λ + F(λ)/D_max

手工反例反驳无条件下界 f* ≥ λ + F(λ)/D_max。取 n=2，A=[[0,1],[1,0]]，α=0，B=[[0,1],[1,0]]，β=3。对 x∈{−1,1}^2，den(x)=2x_1x_2+3∈{1,5}，故 d_min=1，D_max=5；f(x)=2x_1x_2/(2x_1x_2+3)，f*=min f=−2（在 x_1x_2=−1 处）。取 λ=f(1)=0.4，则 G_λ(x)=x^T A x−λ(x^T B x+3)，F(λ)=min_x G_λ(x)=−2.4。错误公式给出 λ+F(λ)/D_max=0.4−2.4/5=−0.08>−2=f*，不成立；正确公式 λ+F(λ)/d_min=0.4−2.4/1=−2=f*，成立。该反例已写入修正版 run_certified.py 的 sharpness_checks 中作为 wrong_bound_ce 检查（尚未运行）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:56Z UTC / rec-74d2ee58a8277bec / research_note

Title: 修正后的认证界与二分法 t* 推导（脚本已写未运行）

在发现错误界后，给出修正的认证界：记 d_min=min_x den(x)>0，D_max=max_x den(x)>0，G_λ(x)=num(x)−λ den(x)，F(λ)=min_x G_λ(x)，L(λ)=min{tr(MX)+c: X≽0, diag(X)=1}（M=A−λB, c=α−λβ）。有 (F1) L(λ)≤F(λ)；(F2) F(λ)≥d_min(f*−λ)，故 f*≤λ+F(λ)/d_min；(F3) f*≥λ+F(λ)/d_min 恒成立，且 f*≥λ+F(λ)/D_max 当 F(λ)≥0 时成立；(F4) F(λ)≥0 ⇔ λ≤f*；(F5) L(λ) 关于 λ 凹，故 {λ: L(λ)≥0} 是区间，t*:=sup{λ: L(λ)≥0}≤f*，可用二分法计算。修正版 workspace/run_certified.py 已写入：certified_dinkelbach 使用 L_safe=L−safety(1+|L|)（safety=1e−7），当 L_safe≥0 时 lo_cand=λ+L_safe/D_max，否则 lo_cand=λ+L_safe/d_min；上界 hi=min(hi, f(x_hat), λ+U/d_min)；另实现 certified_bisection（40 次二分）和 gen_varying_den（d_min 与 D_max 差异大的实例），并加入 wrong_bound_ce 检查。该脚本尚未运行，因此没有修正后的认证区间数值、二分法结果或 results_certified.json 新版本。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:20:56Z UTC / rec-ffa70b39ab3222b2 / research_note

Title: 首次认证 Dinkelbach 运行结果：6/9 倒置，rank1_psd 3/3 有效

首次运行 workspace/run_certified.py（错误界版本）输出：random n=6 s=101 f*=−0.825399, it=1, cert=[−0.513051,−0.825399], gap=−3.123e−01, brackets=False, max_relax_viol=6.45e−09；random n=6 s=202 f*=−1.710076, cert=[−0.308178,−1.710076], gap=−1.402, brackets=False, max_relax_viol=−2.55e−01；random n=8 s=404 f*=−3.784120, cert=[−1.358302,−3.784120], gap=−2.426, brackets=False, max_relax_viol=6.38e−08；random n=8 s=505 f*=−7.119632, cert=[−1.542466,−2.758883], gap=−1.216, brackets=False, max_relax_viol=−5.94e−01；maxcut_fixed n=6 s=303 f*=−0.829737, cert=[−0.404854,−0.636744], gap=−2.319e−01, brackets=False, max_relax_viol=−4.93e−01；maxcut_fixed n=8 s=707 f*=−0.854260, cert=[−0.506031,−0.854260], gap=−3.482e−01, brackets=False, max_relax_viol=−7.55e−01；rank1_psd n=6 s=1 f*=0.002877, it=2, cert=[0.000000,0.002877], gap=2.877e−03, brackets=True, max_relax_viol=−3.74e−02；rank1_psd n=8 s=2 f*=0.000056, it=2, cert=[0.000000,0.000056], gap=5.578e−05, brackets=True, max_relax_viol=−9.48e−04；rank1_psd n=10 s=3 f*=0.000011, it=2, cert=[0.000000,0.000011], gap=1.079e−05, brackets=True, max_relax_viol=−2.27e−04。所有 SDP 状态均为 optimal。观察：rank1_psd 三个实例的区间有效且包含 f*，但 gap 未达到 1e−9；其余 6 个实例因错误界出现倒置。该结果仅作为错误界诊断证据，不是修正后认证结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-726c2b48f038.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-303d15d9c071424a / failed_path

Title: 失败路径：认证上界 λ+U/d_min 无效导致 8/11 区间倒置

目标：用 Shor/SDP 下界 L(λ) 与取整上界构造 f* 的认证区间。v1 的 workspace/run_certified.py 在修正下界分母后仍使用 hi = min(hi, f(x_hat), λ + U/d_min)，其中 U = G_λ(x_hat)。在 11 个实例（4 个 random、2 个 maxcut_fixed、3 个 rank1_psd、2 个 varying_den）上运行后，8/11 出现 brackets=False（区间倒置），仅 3 个 rank1_psd 实例（d_min = D_max，分母恒定）正常。例：random n=6 s=101 得 f*=-0.825399, cert=[-0.959026,-4.138684], gap=-3.180；random n=8 s=404 得 f*=-3.784120, cert=[-7.403137,-23.781838], gap=-16.38；varying_den n=8 s=12 得 f*=-1.424385, cert=[-9.207279,-24.777780], gap=-15.57。代数诊断：U = G_λ(x_hat) = den(x_hat)(f(x_hat)-λ)，故 λ + U/d_min = λ + (den(x_hat)/d_min)(f(x_hat)-λ)，当 den(x_hat) > d_min 且 f(x_hat) < λ 时该值严格小于 f(x_hat)，不是 f* 的上界。唯一有效的上界是可行点目标值 f(x_hat)（以及初始 hi = f(1)）。教训：认证上界只能取可行点目标值，不能由 G_λ 值除以 d_min 构造。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-f9f25678268f60ce / failed_path

Title: 失败路径：二分法括号假设 L(f_min−1)≥0 在 4/11 实例失败

v1 的 certified_bisection 用 a = f_min - 1, b = f_max + 1 并假设 L(a) ≥ 0。运行 11 个实例时，random n=8 s=404、random n=8 s=505、varying_den n=6 s=11、varying_den n=8 s=12 共 4/11 返回 "bracket failed"。原因：L(λ) 是 Shor 界，即使 F(a) > 0 也可能 L(a) < 0（整性间隙），故不能由 f_min - 1 保证 L ≥ 0。v2 改为在 [f_min - 5, f_max + 5] 上取 41 点网格扫描 L 的符号，取最大正点与下一格点作括号；若无正点报告 vacuous，若右端仍正报告 bracket failed。修正后 v2 二分法 11/11 brackets=True。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-dc861384bc110a5f / research_note

Title: 修正版认证 Dinkelbach 与网格括号二分法：11/11 区间有效

workspace/run_certified_v2.py 修正两处（上界只用 f(x_hat)，二分法改用网格括号）后运行 11 个实例，全部 brackets=True。认证 Dinkelbach v2 结果：random n=6 s=101 f*=-0.825399, it=2, cert=[-0.959026,-0.825399], gap=1.336e-01, d_min=1.000, D_max=10.343, max_relax_viol=6.45e-09；random n=6 s=202 f*=-1.710076, it=2, cert=[-1.710076,-1.710076], gap=9.350e-08, d_min=1.000, D_max=13.187, max_relax_viol=6.50e-09；random n=8 s=404 f*=-3.784120, it=2, cert=[-7.403137,-3.784120], gap=3.619e+00, d_min=1.000, D_max=14.318, max_relax_viol=6.38e-08；random n=8 s=505 f*=-7.119632, it=4, cert=[-9.484774,-7.119632], gap=2.365e+00, d_min=1.000, D_max=13.649, max_relax_viol=-5.94e-01；maxcut_fixed n=6 s=303 f*=-0.829737, it=3, cert=[-0.829737,-0.829737], gap=9.740e-09, d_min=6.033, D_max=8.387, max_relax_viol=4.12e-08；maxcut_fixed n=8 s=707 f*=-0.854260, it=2, cert=[-1.020832,-0.854260], gap=1.666e-01, d_min=6.965, D_max=10.743, max_relax_viol=-7.55e-01；rank1_psd n=6 s=1 f*=0.002877, it=2, cert=[-0.000000,0.002877], gap=2.877e-03, d_min=13, D_max=13, max_relax_viol=-3.74e-02；rank1_psd n=8 s=2 f*=0.000056, it=2, cert=[-0.000000,0.000056], gap=5.580e-05, d_min=17, D_max=17, max_relax_viol=-9.48e-04；rank1_psd n=10 s=3 f*=0.000011, it=2, cert=[-0.000000,0.000011], gap=1.080e-05, d_min=21, D_max=21, max_relax_viol=-2.27e-04；varying_den n=6 s=11 f*=-3.831309, it=4, cert=[-5.832338,-3.831309], gap=2.001e+00, d_min=1.000, D_max=17.662, max_relax_viol=-1.12e+00；varying_den n=8 s=12 f*=-1.424385, it=5, cert=[-6.204223,-1.424385], gap=4.780e+00, d_min=1.000, D_max=36.251, max_relax_viol=-7.93e-01。网格括号二分法 v2 结果（均 brackets=True）：random n=6 s=101 t*=-0.854447, hi=-0.825399, gap=2.905e-02, grid_pos=15；random n=6 s=202 t*=-1.710076, hi=-1.710076, gap=2.259e-08, grid_pos=14；random n=8 s=404 t*=-5.290675, hi=-3.051962, gap=2.239e+00, grid_pos=6；random n=8 s=505 t*=-8.926140, hi=-6.811910, gap=2.114e+00, grid_pos=7；maxcut_fixed n=6 s=303 t*=-0.829737, hi=-0.829737, gap=8.676e-09, grid_pos=16；maxcut_fixed n=8 s=707 t*=-0.988031, hi=-0.854013, gap=1.340e-01, grid_pos=14；rank1_psd n=6 s=1 t*=-0.000000, hi=0.002877, gap=2.877e-03, grid_pos=11；rank1_psd n=8 s=2 t*=-0.000000, hi=0.000056, gap=5.580e-05, grid_pos=12；rank1_psd n=10 s=3 t*=-0.000000, hi=0.000011, gap=1.080e-05, grid_pos=11；varying_den n=6 s=11 t*=-5.457742, hi=-3.831309, gap=1.626e+00, grid_pos=10；varying_den n=8 s=12 t*=-5.755826, hi=1.519916, gap=7.276e+00, grid_pos=3。注意 varying_den n=8 s=12 的二分法上界 1.519916 较松，但区间仍包含 f*。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-955fa3f8eaf9e341 / research_note

Title: 合并认证区间与整性间隙诊断：certified_gap ≈ |L(f*)|/d_min

workspace/run_certified_v3.py 合并两类认证界：lo = max(lo_Dinkelbach, t*)，hi = min(hi_Dinkelbach, hi_bisection)。11/11 实例 brackets=True；certified gap 统计 min=8.676e-09, median=2.905e-02, max=4.331e+00。合并结果：random n=6 s=101 lo=-0.854447, hi=-0.825399, gap=2.905e-02, L(f*)=-0.133628, pred_gap=1.336e-01；random n=6 s=202 lo=-1.710076, hi=-1.710076, gap=2.259e-08, L(f*)=0, pred_gap=0；random n=8 s=404 lo=-5.290675, hi=-3.784120, gap=1.507, L(f*)=-3.619017, pred_gap=3.619；random n=8 s=505 lo=-8.926140, hi=-7.119632, gap=1.807, L(f*)=-2.365142, pred_gap=2.365；maxcut_fixed n=6 s=303 lo=-0.829737, hi=-0.829737, gap=8.676e-09, L(f*)=0, pred_gap=0；maxcut_fixed n=8 s=707 lo=-0.988031, hi=-0.854260, gap=1.338e-01, L(f*)=-1.160214, pred_gap=1.666e-01；rank1_psd n=6 s=1 lo=-0.000000, hi=0.002877, gap=2.877e-03, L(f*)=-0.037406, pred_gap=2.877e-03；rank1_psd n=8 s=2 lo=-0.000000, hi=0.000056, gap=5.580e-05, L(f*)=-0.000948, pred_gap=5.579e-05；rank1_psd n=10 s=3 lo=-0.000000, hi=0.000011, gap=1.080e-05, L(f*)=-0.000227, pred_gap=1.080e-05；varying_den n=6 s=11 lo=-5.457742, hi=-3.831309, gap=1.626, L(f*)=-2.001029, pred_gap=2.001；varying_den n=8 s=12 lo=-5.755826, hi=-1.424385, gap=4.331, L(f*)=-4.779837, pred_gap=4.780。结构性诊断（观察，非定理）：在 λ=f* 处 F(λ)=0，认证下界退化为 f* + L(f*)/d_min（当 L(f*)<0），故预测 certified_gap ≈ |L(f*)|/d_min。实测与预测同量级；合并二分法后部分实例实际 gap 更小（如 n=6 s=101 实际 0.02905 vs 预测 0.1336；n=8 s=404 实际 1.507 vs 预测 3.619）。结论：证书精度由最优 Dinkelbach 参数处的 Shor 整性间隙决定，与之前 SDP 整性间隙非零（最高 5.31）的观察一致。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-364145aa7cea3c22 / research_note

Title: 紧性与错误界反例的数值确认

同一次 v1 运行中的 sharpness_checks 数值确认了已记录的反例：drop_d 得 f_ones=-1.0, f_opt=-2.0, opt_x=[1.0,-1.0], ones_optimal=False；drop_a 得 f_ones=0.4, f_opt=-0.4, opt_x=[1.0,-1.0], ones_optimal=False；drop_b 得 f_ones=2.0, f_opt=1.2, opt_x=[1.0,-1.0], ones_optimal=False；wrong_bound_ce 得 d_min=1.0, D_max=5.0, f_star=-2.0, lam=0.4, F_lam=-2.4, wrong_lo=-0.08, correct_lo=-2.0, wrong_bound_valid=False。这些结果确认符号条件引理的 (a)(b)(d) 三个假设均不可去，并确认错误下界 λ+F(λ)/D_max 不成立。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:23:20Z UTC / rec-e3a8102963a343a3 / research_note

Title: 待运行反例搜索与日志更新计划

已写入 workspace/find_bad_upper.py 但尚未运行。该脚本在 n=3 随机实例（4000 trials, seed 7）中搜索满足 λ + U/d_min < f* 的具体数值反例，其中 λ=f(1), U=G_λ(x_hat), x_hat=argmin G_λ，输出 trial, d_min, D_max, f_star, lam, U, f_xhat, den_xhat, bad_upper。当前只有代数论证，尚无具体数值实例。另：v2/v3 的 11/11 有效区间、certified_gap ≈ |L(f*)|/d_min 诊断以及本轮发现的两个公式错误尚未写入 memory/research_log.md 与 research_log.jsonl；加速初探未做。下一步：运行 find_bad_upper.py 取得反例实例，并把 v2/v3 结果与错误诊断写入研究日志。

Source refs:
- `sessions/session-30f7b2b392/turns/round-57b3fc8e3f9f.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:25:09Z UTC / rec-bf4a6550201ae5ec / counterexample

Title: 数值反例：错误认证上界 λ+U/d_min 可低于 f*

在 workspace/find_bad_upper.py 中实际搜索错误认证上界 λ+U/d_min 的数值反例（returncode 0）。设定 n=3，4000 trials，seed=7；A、B 为对称正态随机矩阵，α~U(−2,2)，β=max(1,−min_x x^T B x+1) 以保证所有 ±1 点分母为正。取 λ=f(1)，x_hat=argmin_x G_λ(x)，U=G_λ(x_hat)，搜索满足 λ+U/d_min < f* 的实例，找到 3 个：trial 0 得 d_min=1.0, D_max=5.851313, f*=−0.239669, λ=−0.212858, U=−0.132377, f(x_hat)=−0.239669, den(x_hat)=4.937445, bad_upper=−0.345234；trial 3 得 d_min=1.0, D_max=8.752809, f*=−0.282465, λ=1.114308, U=−6.255102, f(x_hat)=−0.282465, den(x_hat)=4.478254, bad_upper=−5.140794；trial 7 得 d_min≈1.0, D_max=5.821740, f*=−1.869689, λ=0.672922, U=−7.220844, f(x_hat)=−0.567402, den(x_hat)=5.821740, bad_upper=−6.547922。三例均满足 bad_upper < f*，直接反驳“λ+U/d_min 是 f* 的上界”。代数机制：U=den(x_hat)(f(x_hat)−λ)，故 λ+U/d_min=λ+(den(x_hat)/d_min)(f(x_hat)−λ)，当 den(x_hat)>d_min 且 f(x_hat)<λ 时严格小于 f(x_hat)，从而不是上界；这解释了此前 v1 认证区间 8/11 倒置。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cadc8755340c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:25:09Z UTC / rec-7ae888a1d4bc8228 / verification

Title: 数值审计：认证括号定理六条断言在18实例全部通过

运行 workspace/verify_certified_theorem.py（returncode 0）对认证括号定理 Theorem A 做数值审计。审计 18 个实例：random n=4,5,6 seeds 401–403,501–503,601–603；varying n=4,5,6 seeds 801,802,1001,1002,1201,1202；maxcut n=5,6 seeds 305,306。对每个实例在 13 点 λ 网格 [f_min−2, f_max+2] 上计算 L(λ)（SDP，n_samples=60）与 F(λ)（穷举），检查六条断言：relaxation_L_le_F、concavity（二阶差分≤0）、bound_neg_case（L<0 时 λ+L/d_min≤f*）、bound_pos_case（L≥0 时 λ+L/D_max≤f*）、t_star_le_f_star、bound_at_f_star。结果 checks 全部 True，ALL PASS: True。最大违反量：viol_i=1.81e−07，viol_ii=1.15e−07，viol_iii_neg 与 viol_iii_pos 均为负（界成立且有裕量），viol_t 为负，viol_iv 最大 2.19e−09，均在 1e−6 容差内。附带观察：6 个实例（random n=4 s=402/403、n=5 s=502/503、varying n=4 s=801/802）在 λ=f* 处 L(f*)≈0（求解器精度内），此时认证间隙消失。范围限制：这是数值审计，不是 verify_overall 的形式验证；Theorem A 尚未通过 scope="final" 最终验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cadc8755340c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:25:09Z UTC / rec-3f344350e5862d73 / research_note

Title: 候选最终结果 Theorem A：认证括号定理的完整陈述与证明（尚未最终验证）

本轮给出候选最终结果 Theorem A（认证括号定理）的完整陈述与证明，但尚未调用 verify_overall(scope="final")，因此不是项目级最终结果。设定：A、B 为实对称 n×n 矩阵，α,β∈ℝ，且对一切 x∈{−1,1}^n 有 den(x):=x^T B x+β>0。记 d_min=min_x den(x)>0，D_max=max_x den(x)>0，G_λ(x)=x^T A x+α−λ den(x)，F(λ)=min_x G_λ(x)，L(λ)=min{tr((A−λB)X)+α−λβ: X⪰0, diag(X)=1}，f*=min_x f(x)，t*:=sup{λ: L(λ)≥0}。结论：(i) L(λ)≤F(λ) 对一切 λ 成立；(ii) L 关于 λ 凹，故 S={λ:L(λ)≥0} 是区间且 t*≤f*；(iii) 对任意 λ，若 L(λ)≥0 则 f*≥λ+L(λ)/D_max，若 L(λ)<0 则 f*≥λ+L(λ)/d_min；(iv) 因而 f*≥max(t*, sup_{L<0}[λ+L(λ)/d_min], sup_{L≥0}[λ+L(λ)/D_max])，且当 L(f*)<0 时该下界为 f*+L(f*)/d_min，即认证间隙≈|L(f*)|/d_min；上界取任意可行点值 f(x_hat)（或 f(1)）。证明要点：(i) 对任意 x∈{−1,1}^n，X=xx^T 满足 X⪰0, diag(X)=1，且 tr((A−λB)xx^T)=x^T(A−λB)x，故 L(λ)≤F(λ)；(ii) L(λ)=min_X{tr(AX)+α−λ(tr(BX)+β)} 是固定可行集上关于 λ 的仿射函数族的逐点下确界，故凹，S 为区间；对 λ∈S 有 F(λ)≥L(λ)≥0，而 F(λ)=min_x den(x)(f(x)−λ) 给出 d_min(f*−λ)≤F(λ)≤den(x*)(f*−λ)，故 F(λ)≥0⇔λ≤f*，从而 t*≤f*；(iii) 对任意 x，f(x)−λ=G_λ(x)/den(x)≥F(λ)/den(x)，即 f(x)≥λ+F(λ)/den(x)；若 F(λ)≥0 用 den(x)≤D_max 得 f(x)≥λ+F(λ)/D_max，若 F(λ)<0 用 den(x)≥d_min 得 f(x)≥λ+F(λ)/d_min；再用 L≤F 得 L(λ)≥0⇒f*≥λ+F(λ)/D_max≥λ+L(λ)/D_max，L(λ)<0⇒f*≥λ+F(λ)/d_min≥λ+L(λ)/d_min；(iv) 在 λ=f* 处 F(f*)=0（在 x* 取到），代入 (iii) 即得。验证状态：Theorem A 目前只有完整证明与 18 实例数值审计 ALL PASS，尚未通过 verify_overall(scope="final")；workspace/blueprint_verified.md 仍为占位文件（“published only after final verification succeeds”）。下一步：提交 verify_overall(scope="final") 审查 Theorem A 的完整独立陈述与证明；通过后写入 memory/research_log.md 与 research_log.jsonl 并发布 blueprint_verified.md，失败则按报告修复。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cadc8755340c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:30:12Z UTC / rec-bc900c9ba4389c68 / verification

Title: 最终验证首次失败：Theorem A 证明 (3) 中 F(λ)<0 情形假设越界

对候选最终结果 Theorem A（认证括号定理）提交 verify_overall(scope="final")，结果 passed=false，overall_verdict=incorrect。三个维度均失败并指向同一缺陷：在证明 (3) 中，不等式 f* ≥ λ + F(λ)/d_min 只在情形 F(λ)<0 下导出，但随后在分支 L(λ)<0 中直接使用；而 L(λ)<0 并不蕴含 F(λ)<0，因为只知 F(λ) ≥ L(λ)。若 L(λ)<0 且 F(λ)≥0，则此前只得到 f* ≥ λ + F(λ)/D_max，不能推出 f* ≥ λ + F(λ)/d_min。具体评审：assumption-usage-reviewer（confidence 0.9）指出情形假设越界；calculation-consistency-reviewer（confidence 0.99）指出链式不等式 f* ≥ λ + F(λ)/d_min ≥ λ + L(λ)/d_min 的第一项未在该分支成立；logical-chain-reviewer（confidence 0.99）指出 (3) 的 L(λ)<0 分支存在无效推理。repair_targets 包括 assumption_usage、calculation、logic，并给出修复方向：先按 F(λ) 的符号分情形；若 L(λ)<0 且 F(λ)≥0，则用 f* ≥ λ > λ + L(λ)/d_min（因 L(λ)<0、d_min>0）恢复结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-977438a3812d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:30:12Z UTC / rec-70bb027df77ff5db / verification

Title: 最终验证重提通过：Theorem A 三维全部 correct

修复 Theorem A 证明 (3) 后重新提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，repair_targets=[]。assumption 维度通过（assumption-usage-reviewer，confidence 0.95，verdict=correct）：所有实质假设均被使用，包括 den(x)>0、d_min>0、D_max>0、SDP 可行集非空、t* 的空集约定；A、B 对称性在推导中冗余但不构成假设使用错误。computation 维度通过（calculation-consistency-reviewer，confidence 0.99，verdict=correct）：所有代数变换、符号分情形不等式、分母界、迹恒等式与边界情形一致；先按 F(λ) 符号分情形再应用 d_min 界是有效的。logic 维度通过（logical-chain-reviewer，confidence 0.99，verdict=correct）：(1)-(4) 的逻辑蕴含、分情形与上确界结论均有效。修复后的关键步骤：对任意 x 有 f(x) ≥ λ + F(λ)/den(x)；若 F(λ)≥0 则 f* ≥ λ + F(λ)/D_max ≥ λ；若 F(λ)<0 则 f* ≥ λ + F(λ)/d_min；再按 L(λ) 符号分：L(λ)≥0 时 F(λ)≥L(λ)≥0，得 f* ≥ λ + L(λ)/D_max；L(λ)<0 时若 F(λ)<0 得 f* ≥ λ + L(λ)/d_min，若 F(λ)≥0 则 f* ≥ λ > λ + L(λ)/d_min。

Source refs:
- `sessions/session-30f7b2b392/turns/round-977438a3812d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:30:12Z UTC / rec-583885646b39a5cd / project_result

Title: 项目最终结果：Theorem A 认证括号定理（最终验证通过）

项目最终结果 Theorem A（二元分式二次规划的认证括号定理）已通过 verify_overall(scope="final")（2026-12-28T19:29:24Z，passed=true，overall_verdict=correct，assumption/computation/logic 三维全部 correct，repair_targets=[]）。设定：n≥1，A、B 为实对称 n×n 矩阵，α,β∈ℝ，且对一切 x∈{−1,1}ⁿ 有 xᵀBx+β>0。记 den(x):=xᵀBx+β>0，num(x):=xᵀAx+α，f(x):=num(x)/den(x)，f*:=min_x f(x)，d_min:=min_x den(x)>0，D_max:=max_x den(x)>0；对 λ∈ℝ 记 G_λ(x):=num(x)−λ·den(x)，F(λ):=min_x G_λ(x)，L(λ):=min{tr((A−λB)X)+α−λβ : X∈Sⁿ, X⪰0, diag(X)=1}（Shor/SDP 松弛），S:={λ:L(λ)≥0}，t*:=sup S（约定 sup∅=−∞）。结论：(1) L(λ)≤F(λ) 对一切 λ 成立；(2) L 在 ℝ 上凹，S 凸因而是区间（可为空），S⊆(−∞,f*]，故 t*≤f*；(3) 对任意 λ，若 L(λ)≥0 则 f*≥λ+L(λ)/D_max，若 L(λ)<0 则 f*≥λ+L(λ)/d_min；(4) f*≥max{t*, sup_{L<0}(λ+L(λ)/d_min), sup_{L≥0}(λ+L(λ)/D_max)}，且对任意可行 x̂ 有 f*≤f(x̂)；特别地，在 λ=f* 处 F(f*)=0，若 L(f*)<0 则认证下界为 f*+L(f*)/d_min，认证间隙≤|L(f*)|/d_min。证明要点：(1) 取 X=xxᵀ，X⪰0、diag(X)=1，且 tr((A−λB)X)+α−λβ=G_λ(x)，故 L(λ)≤G_λ(x)，对 x 取最小得 L≤F；(2) 可行集 𝒳={X∈Sⁿ:X⪰0,diag(X)=1} 非空（含 11ᵀ）且与 λ 无关，L 是仿射函数族的逐点下确界故凹，S={L≥0} 凸；若 λ∈S 则 F(λ)≥L(λ)≥0，而 F(λ)=min_x den(x)(f(x)−λ) 且 den>0，故 λ≤f(x) 对一切 x，即 λ≤f*；(3) 对一切 x 有 f(x)−λ=G_λ(x)/den(x)≥F(λ)/den(x)，即 f(x)≥λ+F(λ)/den(x)；若 F(λ)≥0 用 den(x)≤D_max 得 f*≥λ+F(λ)/D_max≥λ，若 F(λ)<0 用 den(x)≥d_min 得 f*≥λ+F(λ)/d_min；再按 L(λ) 符号分：L(λ)≥0 时 F(λ)≥L(λ)≥0，得 f*≥λ+F(λ)/D_max≥λ+L(λ)/D_max；L(λ)<0 时若 F(λ)<0 得 f*≥λ+F(λ)/d_min≥λ+L(λ)/d_min，若 F(λ)≥0 则 f*≥λ>λ+L(λ)/d_min（因 L(λ)<0、d_min>0）；(4) 合并 (2) 与 (3) 对一切 λ 的界，上界 f*≤f(x̂) 由定义；λ=f* 处 F(f*)=0（在极小点 x* 取到，den(x*)>0），故 L(f*)<0 时 f*≥f*+L(f*)/d_min。支撑证据：workspace/verify_certified_theorem.py 对 18 个实例（random n=4,5,6；变分母 n=4,5,6；maxcut n=5,6）在 13 点 λ 网格上以 SDP（CLARABEL）计算 L(λ)、以穷举计算 F(λ)，六条断言全部通过，最大违反≤1.81e−07（容差 1e−6）。紧性与反例：无条件界 f*≥λ+F(λ)/D_max 错误，n=2、A=[[0,1],[1,0]]、α=0、B=[[0,1],[1,0]]、β=3 给出 d_min=1、D_max=5、f*=−2，λ=f(1)=0.4 时 F(λ)=−2.4，错误界给 −0.08>−2=f*，正确界给 −2=f*；上界 λ+G_λ(x̂)/d_min 也无效（3 个随机 n=3 实例中严格小于 f*），唯一有效上界是可行点值 f(x̂)；S 可为空（A=−I、α=0、B 为 C₅ 邻接矩阵、β=7 时 L(λ)<0 对一切 λ，t*=−∞），故 (2) 不声称 S≠∅。范围限制：认证间隙由最优 Dinkelbach 参数处的 Shor 整性间隙决定；数值审计是支撑证据而非证明替代；符号条件引理是另一条已通过 intermediate 验证的独立结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-977438a3812d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:30:12Z UTC / rec-76f507263453fd3a / research_note

Title: 最终结果文件写入：blueprint_verified.md 被拦截，theorem_A_final.md 写入成功

最终结果文件发布尝试：用 mcp_filesystem_write_file 写 workspace/blueprint_verified.md 被研究模式拦截，返回错误「Research-mode write blocked: project memory files under memory/ and canonical research files such as workspace/problem.md are managed by Moonshine」。随后改写 workspace/theorem_A_final.md 成功（4251 字节），其中包含 Theorem A 的最终陈述、修复后证明、验证历史、紧性反例与数值审计摘要。因此 memory/research_log.md 与 memory/research_log.jsonl 的最终条目需由 Moonshine 侧写入；本轮已在响应中给出完整可入库内容。

Source refs:
- `sessions/session-30f7b2b392/turns/round-977438a3812d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-aaeab6c40f347a0e / research_note

Title: 续跑任务与实验约束

本轮读取 references/notes/next_prompt.md，确定在既有已验证结论基础上继续推进，不重证或改写已通过验证的结论。任务按优先级为：(1) 相对误差/加速规则初探：在离散分式 QP 上测试相对误差规则或更新规则的简单改动（例如 ε_k=(γ_k/M)(−F(λ_k)) 的思路，或步长/停止准则调整），与精确基线和当前启发式比较迭代次数、目标值下降轨迹和运行时间；若无收益或不好实现，如实记录。(2) 更大维度：在 2^n 穷举仍可承受范围内运行 n=10–14 的精确 Dinkelbach 基线，记录迭代次数、耗时、最终目标值；并观察启发式在 n=10 的表现。(3) 秩条件再探：结合 README 的“rank(A)≤r_a、rank(B)≤r_b 且对角元符号条件”说法做少量实例探测并记录观察；若查不到严格证明，只能写待验证猜想，不得声称得到多项式算法。(4) 整理：把新增结果追加到研究日志和报告，并用简短中文总结本轮实际工作、数据结果、失败或未达预期之处及下一步建议。约束：只做小规模、可复现实验，实际运行代码并记录结果；未运行或未证明的内容不得写成已完成；每轮实验记录迭代次数、目标函数下降值、运行时间；工具失败、求解器报错、超时均记录真实错误。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-bcd40a6c9ab24ca3 / research_note

Title: README 不可查证：秩条件说法只能作为待验证背景

本轮在项目根目录搜索 *README* 无任何匹配；项目根目录列表为 memory/、references/、reports/、workspace/、AGENTS.md、rules.md；references 下为 notes/、papers/、surveys/、index.jsonl，未发现可查证的 README 文本。因此任务书第 3 项所指“README 的 rank(A)≤r_a、rank(B)≤r_b 且对角元符号条件可多项式时间求解”的说法在本地没有可查证文件，只能依据 workspace/problem.md 中“README 声称……仅作为待查证背景，未证明前不得使用”的转述。结论：秩条件再探只能继续做实例探测并标注为待验证猜想，不能声称得到多项式算法。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-c94289813dd87507 / research_note

Title: 加速/相对误差规则探针脚本 run_accel.py 已写未运行

已写入 workspace/run_accel.py（5060 字节），但本轮尚未运行。脚本在同一外层循环下比较 6 个变体：V1 精确内层+绝对停止（基线）；V2 spectral+ls 内层+绝对停止（当前启发式）；V3 spectral+ls+相对 λ 变化停止，停止条件 |f(x)−λ|≤tol_rel·max(1,|λ|)，tol_rel=1e-6；V4 spectral+ls+阻尼更新 λ_new=λ+θ(f(x)−λ)，θ=0.5；V5 相对内层容差，若 gap≤γ·max(−F(λ),0)（γ=0.5）则接受廉价内层候选，否则升级到 inner_exact；V6 递减调度 γ_k=1/(k+2)。外层参数 max_iter=40、tol=1e-9。实例列表为 n6_random_s1 (n=6,seed=101,random)、n6_random_s2 (6,202,random)、n8_random_s4 (8,404,random)、n8_random_s5 (8,505,random)、n8_maxcut_s6 (8,606,maxcut)、n10_random_s7 (10,707,random)。逐轮记录 λ、f(x)、g_val、F_exact、gap、t_inner；汇总 iterations、total_time、final_f、true_opt_f、final_gap_to_opt、max_inner_gap、all_inner_ok（gap≤1e-6）、escalations、stop_reason 以及 f/λ/gap 轨迹；输出 workspace/results_accel.json。注意：V5/V6 当前实现每轮用穷举计算 F_exact 来决定是否升级，因此仍包含 2^n 枚举，并非纯加速实现。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-70c682f28013f5bc / research_note

Title: 更大维度探针脚本 run_large.py 已写未运行

已写入 workspace/run_large.py（4211 字节），但本轮尚未运行。Part 1 精确规模测试：对 n=10,12,14 与 seeds 11,22,33，用 make_instance(n, 2000+13·seed+n, "random") 生成实例，运行 dinkelbach(inner_exact, max_iter=50, tol=1e-9)，记录 iterations、total_time、wall_time、final_f、true_opt_f、final_gap_to_opt、max_inner_gap、stop_reason、f_trajectory、lam_trajectory。Part 2 n=10 启发式测试：对 seeds 11,22，用 make_instance(10, 3000+seed, "random")，运行 7 个内层求解器 exact、spectral、spectral+ls、sdp、sdp+ls、cont、cont+ls（sdp 参数 n_samples=200, seed=0；cont 参数 n_restarts=5, n_iter=500, seed=0；+ls 变体启用 1-flip 局部搜索），外层 dinkelbach(max_iter=30, tol=1e-9, eps_inner=1e-6)，记录 iterations、total_time、final_f、true_opt_f、final_gap_to_opt、all_inner_ok、max_inner_gap、stop_reason、f_trajectory、gap_trajectory，并捕获异常。输出 workspace/results_large.json。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-d07d793e4c21a5aa / research_note

Title: 已知缺陷：run_accel.py 的 maxcut 实例仍用退化编码 A=−W

本轮检查发现 fqp_core.make_instance(kind="maxcut") 仍使用 A=−W（W≥0、零对角），即前几轮已记录的退化族：min x^T(−W)x 对应最小割，x=1 平凡最优并 1 步终止。workspace/run_accel.py 的实例列表包含 ("n8_maxcut_s6", 8, 606, "maxcut")，若直接运行会再次得到退化结果。运行前必须改为 A=+W（或调用 run_followup.py 中的修正版生成器）。这是已知失败路径在新脚本中的未修复缺陷，不是新结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:34:19Z UTC / rec-b1ae95ca59e6efd0 / research_note

Title: 本轮执行状态与下一步技术目标

本轮未执行 workspace/run_accel.py 与 workspace/run_large.py，因此没有新的迭代次数、目标下降轨迹、运行时间、升级次数或 n=10–14 数据；任务 3 的秩条件再探（rank(A)≤r_a、rank(B)≤r_b 组合与对角元符号条件）未做新实例；新增结果未追加到 memory/research_log.md、research_log.jsonl 或报告（研究模式下 memory/ 与 canonical 文件由 Moonshine 侧写入）。下一步：(1) 将 run_accel.py 的 maxcut 实例改为 A=+W 后运行，读取 results_accel.json，重点检查 V5/V6 的 escalations 与 max_inner_gap 是否在减少精确内层调用次数的同时保持 all_inner_ok=True；若 V3/V4 无收益或发散，如实记为 failed_path。(2) 运行 run_large.py，记录 n=10–14 精确基线的迭代数与耗时，以及 n=10 上 SDP/投影梯度是否仍违反内层误差界。(3) 做秩条件小探测：r_a,r_b∈{1,2} 与对角元符号条件的组合，仅记录观察并标注“待验证猜想”。(4) 将实测数据与失败记录写入研究日志与报告。本轮没有新的定理或证明，已通过验证的仍是符号条件引理（intermediate）与 Theorem A（final），故不调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-cf54e73c6438.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-6d2fa35b71e13255 / research_note

Title: 加速/相对误差规则实验运行结果：V1/V2/V5/V6 对比

加速/相对误差规则实验已实际运行：先修正 workspace/run_accel.py 中 maxcut 实例的退化编码，改用 gen_maxcut_fixed 的 A=+W（W≥0、零对角），再运行 run_accel.py（returncode 0），对 6 个实例（n6_random_s1 seed101、n6_random_s2 seed202、n8_random_s4 seed404、n8_random_s5 seed505、n8_maxcut_s6 seed606、n10_random_s7 seed707）比较 V1–V6 六个变体，输出 workspace/results_accel.json。V1 精确内层+绝对停止的迭代数为 2,2,2,4,3,3，final_gap_to_opt 约 1e-16；V2 spectral+ls 内层+绝对停止的迭代数相同，max_inner_gap 最大约 2.13e-14；V5/V6 相对内层容差在 4/6 实例触发 1 次升级到精确内层（n6_random_s1、n8_random_s5、n8_maxcut_s6、n10_random_s7），在 n6_random_s2、n8_random_s4 不升级，max_inner_gap 为 0 或约 3.55e-15，但无时间收益（n10_random_s7：V5 0.0010s、V6 0.0009s，V2 0.0007s）。V3 相对 λ 停止从未触发，V4 阻尼更新导致迭代数暴涨并在 n8_maxcut_s6 违反内层误差界，分别记为 failed_path。注意 V5/V6 当前实现每轮仍用穷举计算 F_exact 来决定是否升级，因此不是纯加速实现。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-3e3fed80ea29a601 / failed_path

Title: 失败路径：V3 相对 λ 停止准则从未触发，无加速收益

目标：用相对 λ 变化停止准则减少 Dinkelbach 外层迭代。方法：V3 在 spectral+ls 内层下，若 |f(x)−λ| ≤ tol_rel·max(1,|λ|)（tol_rel=1e-6）则停止。实测 6 个实例（n6_random_s1、n6_random_s2、n8_random_s4、n8_random_s5、n8_maxcut_s6、n10_random_s7）的 stop_reason 全部为 g_val>=-tol，相对停止条件从未触发，迭代数与 V2 完全相同（2,2,2,4,3,3）。原因：精确/谱+ls 内层在 2–4 步内已精确收敛，没有慢收敛阶段可供截断。教训：在当前小规模实例上，相对 λ 停止准则无收益；若要测试其价值，需要构造外层收敛更慢或内层更廉价的场景。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-3b26b681236dd6fd / failed_path

Title: 失败路径：V4 阻尼更新 θ=0.5 使迭代数增至 33–37 且违反内层误差界

目标：用阻尼更新 λ_new=λ+θ(f(x)−λ)（θ=0.5）稳定 Dinkelbach 外层。实测 6 个实例的迭代数从 V1/V2 的 2–4 步增至 33,34,36,37,37,37 步，运行时间约增至 10 倍；在 n8_maxcut_s6 上 max_inner_gap=6.135e-01，违反内层误差界（all_inner_ok=False），尽管最终目标值仍与穷举真值一致（final_f=-1.017684，gap_opt=-2.220e-16）。其他实例 max_inner_gap 约 1e-14 至 3.55e-14。教训：θ=0.5 阻尼显著拖慢收敛，并可能在中间轮次放大内层误差；当前试点中不应采用该更新规则。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-5d4e9ae865350a61 / failed_path

Title: 失败路径：V5/V6 相对内层容差无时间收益且仍依赖穷举 F_exact

目标：用相对内层容差减少精确内层调用。方法：V5 接受 spectral+ls 候选若 gap ≤ γ·max(−F(λ),0)（γ=0.5），否则升级到 inner_exact；V6 用递减调度 γ_k=1/(k+2)。实测 6 个实例中 V5/V6 在 n6_random_s1、n8_random_s5、n8_maxcut_s6、n10_random_s7 各升级 1 次，在 n6_random_s2、n8_random_s4 不升级；max_inner_gap 为 0 或约 3.55e-15，内层误差界保持。但无时间收益：n10_random_s7 上 V5 0.0010s、V6 0.0009s，均慢于 V2 的 0.0007s；原因是 n≤10 时精确内层本身仅需 0.0001–0.0015s，升级代价可忽略。且当前实现每轮用穷举计算 F_exact 来决定是否升级，仍包含 2^n 枚举，并非纯加速实现。教训：在这些规模下相对内层容差无法体现加速；需要更大 n 或更廉价的精确/认证内层 oracle。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-47e138b82d3f6b4e / research_note

Title: 更大维度精确 Dinkelbach 基线：n=10–14 迭代数 3–5，耗时随 2^n 增长

更大维度精确 Dinkelbach 基线已实际运行：workspace/run_large.py（returncode 0）对 n=10,12,14 与 seeds 11,22,33 生成 random 实例（make_instance(n, 2000+13·seed+n, "random")），运行 dinkelbach(inner_exact, max_iter=50, tol=1e-9)，输出 workspace/results_large.json。迭代数：n=10 为 5,3,4；n=12 为 4,4,4；n=14 为 3,4,3。耗时：n=10 为 0.0021,0.0013,0.0016s；n=12 为 0.0078,0.0081,0.0076s；n=14 为 0.0288,0.0390,0.0300s。final_gap_to_opt 约 1e-15 至 2.2e-13，stop_reason 均为 g_val >= -tol。观察：迭代数稳定在 3–5，增长很慢；耗时每增加 2 维约 ×4，与 2^n 穷举一致。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-4c1440ac04deb993 / research_note

Title: n=10 启发式内层求解器对比：SDP 保持内层界但耗时方差大

n=10 启发式内层求解器已实际运行：workspace/run_large.py Part 2 对 n=10 random seeds 11,22（make_instance(10, 3000+seed, "random")）运行 7 个内层求解器，输出 workspace/results_large.json。seed 11：exact it=3, final_f=-2.948519, gap_opt=-1.332e-15, inner_ok=True；spectral it=3, final_f=-2.842227, gap_opt=0.1063, inner_ok=False, max_inner_gap=0.7113；spectral+ls it=3, inner_ok=True, max_inner_gap=0；sdp it=3, inner_ok=True, time=0.8672s；sdp+ls it=3, inner_ok=True, time=0.0227s；cont it=3, inner_ok=False, max_inner_gap=0.2746；cont+ls it=3, inner_ok=True, max_inner_gap=0。seed 22：exact it=3, final_f=-2.179074, gap_opt=-4.441e-16, inner_ok=True；spectral it=1, final_f=-1.474837, gap_opt=0.7042, inner_ok=False, max_inner_gap=4.391；spectral+ls it=2, final_f=-2.160284, gap_opt=0.01879, inner_ok=False, max_inner_gap=0.1378；sdp it=3, inner_ok=True, max_inner_gap=1.066e-14, time=0.0203s；sdp+ls it=3, inner_ok=True, max_inner_gap=1.066e-14, time=0.0232s；cont it=2, final_f=-2.160284, gap_opt=0.01879, inner_ok=False, max_inner_gap=0.1378；cont+ls it=2, final_f=-2.160284, gap_opt=0.01879, inner_ok=False, max_inner_gap=0.1378。观察：SDP 在 seed 11 耗时 0.8672s、seed 22 仅 0.0203s，n=10 已出现较大求解时间方差；纯 spectral 与纯 cont 在两个实例均违反内层误差界。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-6208c5fa9ee9b625 / counterexample

Title: 反例：n=10 seed 22 上 1-flip 局部搜索未恢复内层误差界

反例反驳前几轮的经验结论“加入 1-flip 贪心局部搜索后，谱、SDP、投影梯度三类启发式内层求解器的 max_inner_gap 均降到约 1e-14，最终目标与穷举真值一致”。在 n=10 random seed 22（make_instance(10, 3022, "random")）上，spectral+ls 得 it=2, final_f=-2.160284, true_opt_f=-2.179074, final_gap_to_opt=0.01879, max_inner_gap=0.1378, all_inner_ok=False；cont+ls 得相同结果（it=2, final_f=-2.160284, gap_opt=0.01879, max_inner_gap=0.1378, all_inner_ok=False）。即 1-flip 局部搜索在该实例上未能恢复内层误差界，最终目标也未达到穷举真值。范围：这是 n=10 单个实例的数值反例，说明 1-flip 局部搜索只是经验上常有效，不是保证；不能据此声称所有 n=6/8 观察在更大 n 上成立。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-b75f7799dc5dadba / research_note

Title: 秩条件探针脚本 run_rank_cond.py 已写未运行；README 说法仍无可查证来源

秩条件再探脚本已写入但尚未运行：workspace/run_rank_cond.py（8271 字节）包含 5 个族：F1 rank1_psd_same（A=B=aa^T, α=0, β=1，f(x)=(a^T x)^2/((a^T x)^2+1)，最小化等价于数划分 min|a^T x|，记录 partition_residual、predicted_opt_f 与 prediction_matches）；F2 rank1_nsd_same（A=-aa^T, B=aa^T，检验 x=sign(a) 是否最优）；F3 rank2_mixed（A=a1a1^T−a2a2^T, B=I）；F4 diag_sign_only（A_ii≤0, B_ii≥0，满秩随机非对角，检验仅对角元符号条件是否足够）；F5 rank2_both（rank(A)=rank(B)=2）。每个实例记录 rank(A)、rank(B)、对角元符号、穷举真值、ones_optimal、λ=f* 处的 Shor/SDP 界 L(f*) 与整性间隙，输出 workspace/results_rank_cond.json。本轮未执行该脚本，因此没有秩条件新数据。另再次确认项目内不存在可查证的 README 文件（references/papers、references/surveys、references/index.jsonl 均为空），任务书提到的“rank(A)≤r_a、rank(B)≤r_b 且对角元符号条件可多项式时间求解”只能作为待验证猜想，不能声称得到多项式算法。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:35:44Z UTC / rec-3b7ad6e069a04f49 / research_note

Title: 本轮验证状态与下一步技术目标

本轮没有新定理或新证明，未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）与 Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）。下一步技术目标：(1) 运行 python workspace/run_rank_cond.py，读取 results_rank_cond.json，重点检查 F1 的 prediction_matches 与 F4 的 ones_optimal；(2) 针对 n=10 seed 22 上 spectral+ls/cont+ls 的失败，测试 2-flip 或多次随机重启局部搜索能否恢复内层误差界，若不能则正式记录为 failed_path；(3) 将本轮 accel/large/rank_cond 数据与失败记录写入研究日志和报告。

Source refs:
- `sessions/session-30f7b2b392/turns/round-017ce51abc09.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-c6d7a4bb7fd1ada0 / research_note

Title: 秩条件探针 run_rank_cond.py 实际运行结果（32 实例，F1–F5）

秩条件探针实际运行：workspace/run_rank_cond.py（returncode 0）对 5 个族共 32 个实例运行，输出 workspace/results_rank_cond.json。F1 rank1_psd_same（A=B=aa^T, α=0, β=1, n=6,8,10,12, seeds 1,2）：8/8 实例 prediction_matches=True，即 f*=r²/(r²+1) 与穷举一致，其中 r=min_x|a^T x|；划分残差 0.0001–0.1934；ones_opt=False 8/8。F2 rank1_nsd_same（A=−aa^T, B=aa^T, n=6,8,10, seeds 1,2）：6/6 sign_a_opt=True，ones_opt=True。F3 rank2_mixed（A=a1a1^T−a2a2^T, B=I, β=n+1, n=6,8,10, seeds 1,2）：6/6 ones_opt=False。F4 diag_sign_only（A_ii≤0, B_ii≥0，满秩随机非对角，n=6,8, seeds 1,2,3）：6/6 ones_opt=False；例 n=6 s=1 true_opt_f=-3.453055, f(1)=-0.619013；n=8 s=3 true_opt_f=-5.609079, f(1)=-0.552351。F5 rank2_both（rank(A)=rank(B)=2, n=6,8,10, seeds 1,2）：5/6 ones_opt=False（n=6 s=1 为 ones_opt=True）。注意：该脚本记录的 integrality_gap 字段定义错误，见单独记录；上述均为数值观察，不是形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-bfe160c3bae33178 / research_note

Title: 计算错误与修正：integrality_gap 定义错误，重算 L(f*) 与认证下界

计算错误与修正：workspace/run_rank_cond.py 把 integrality_gap 记为 true_opt_f − L(f*)，这是错误的。在 λ=f* 处 Dinkelbach 内层最小值 F(f*)=0（在最优顶点取到），故 Shor 整性间隙应为 F(f*) − L(f*) = −L(f*) ≥ 0；run_rank_cond.py 输出中的负值（如 F2 的 −0.992、F3 的 −2.825）是定义错误造成的伪影。为此新写并运行 workspace/analyze_rank_cond.py（returncode 0，输出 workspace/results_rank_cond_analysis.json），对同一批实例重算 d_min、D_max、L(f*)、真间隙 −L(f*) 以及 Theorem A 的认证下界 f* + L(f*)/d_min（L(f*)<0 时有效）。结果：F1 8/8 有 L(f*)=−f*，真间隙=f*，认证下界=f*²（d_min=1+r²）；例 n=6 s=1 f*=0.036057, L(f*)=-0.036057, cert_lo=0.001300。F2 6/6 有 L(f*)=0，真间隙 0，认证间隙 0，即 Shor 松弛在 F2 上精确。F3 4/6 有 L(f*)=0，2 个非零（0.266253, 0.523792），对应认证间隙 0.015662, 0.024942。F4 5/6 有 L(f*)<0，真间隙 0.031861–4.176551，认证间隙 0.006878–1.860844。F5 6/6 有 L(f*)<0，真间隙 6.948371–24.129521，认证间隙 4.811475–23.609323。以上为数值观察，未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-4a1751838a7eef8c / failed_path

Title: 失败预测：F1 的 L(f*)=0 预测与实测 −f* 不符

失败预测：在 analyze_rank_cond.py 中对 F1（A=B=aa^T, α=0, β=1）预测 L(λ)=(1−λ)·min_X a^T X a − λ；若 min_X a^T X a = resid²（resid=min_x|a^T x|），则由 f*=resid²/(resid²+1) 得 L(f*)=(1−f*)resid²−f*=0。实测 8/8 F1 实例均为 L(f*)=−f*，L_matches_prediction 仅 n=12 s=2（f*≈0）为 True。候选解释（尚未验证）：SDP 的 min_X a^T X a 不等于 resid²，而等于多边形值 (max_i a_i − Σ_{j≠i} a_j)_+²；对 a~U(0.5,3)、n≥6，max a_i 小于其余之和，故该值为 0，于是 L(f*)=(1−f*)·0−f*=−f*，与实测一致。即 F1 的 Shor 界退化为 −f*，整性间隙恰为 f*，反映数划分难度。该候选公式将在 verify_rank_analytic.py 的 A1 中审计（尚未运行）。教训：a^T X a 的 SDP 松弛值不是组合残差，而由多边形不等式控制。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-3bc78104efa7df67 / counterexample

Title: 数值反例：仅对角元符号条件不足以保证 x=1 最优

数值反例：仅对角元符号条件不足以保证 x=1 最优。F4 diag_sign_only 族取 n=6,8、seeds 1,2,3；A 对称且 A_ii≤0（对角元 ~ −U(0.5,2)），B 对称且 B_ii≥0（对角元 ~ U(0.5,2)），非对角随机，β=max(1,−min_x x^T B x+1) 保证所有 ±1 点分母为正；A、B 均为满秩。6/6 实例 ones_optimal=False；例 n=6 s=1 true_opt_f=-3.453055, f(1)=-0.619013；n=8 s=3 true_opt_f=-5.609079, f(1)=-0.552351。该数值族反驳“仅对角元符号条件即可推出 x=1 为全局极小点”。范围限制：这是数值反例族，不是形式定理；不反驳 README 中“秩条件+对角元符号条件”的完整说法（该说法仍无可查证来源，且未证明）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-86a3ad0ac5337b26 / research_note

Title: verify_rank_analytic.py 已写未运行：A1/A2/A3 审计与 2-flip 修复测试

workspace/verify_rank_analytic.py（8137 字节）已写入但本轮未运行。Part A 计划审计三条解析断言：A1 对 a∈R^n，min{a^T X a: X⪰0, diag(X)=1} = (max_i a_i − Σ_{j≠i} a_j)_+²（当且仅当 |a_i| 构成闭合多边形时为 0）；A2 F1 族（A=B=aa^T, α=0, β=1）：f*=r²/(1+r²)（r=min_x|a^T x|），L(f*)=−f*，认证下界 f*²（d_min=1+r²）；A3 F2 族（A=−aa^T, B=aa^T, α=0, β=1）：f*=−S²/(S²+1)（S=Σ|a_i|），L(f*)=0 精确。Part B 针对 n=10 seed 22 的失败（make_instance(10,3022,"random")，此前 spectral+ls 与 cont+ls 得 max_inner_gap=0.1378、all_inner_ok=False）测试修复：比较 spectral、spectral+ls1、spectral+ls2（先 1-flip 再贪心 2-flip）、cont、cont+ls1、cont+ls2、spectral+ls1+restarts（20 次随机重启+1-flip）的 all_inner_ok 与 max_inner_gap。输出 workspace/results_rank_analytic.json。当前无 A1/A2/A3 审计数据，也无 2-flip/重启修复结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:38:07Z UTC / rec-63bc6fe6e71d6264 / research_note

Title: 本轮验证状态与下一步技术目标

本轮验证状态与未完成项：本轮没有新定理或新证明，未调用 verify_overall。已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）与 Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）。本轮新数据（results_rank_cond.json、results_rank_cond_analysis.json）尚未写入 memory/research_log.md 与 research_log.jsonl（研究模式下 memory/ 与 canonical 文件由 Moonshine 侧写入）。未做 n>12 的秩条件测试。下一步技术目标：(1) 运行 python workspace/verify_rank_analytic.py，检查 A1 的 abs_err 是否 ~1e−9、A2/A3 的 f_err/L_err/cert_err 是否 ~1e−9；(2) 读取 Part B 的 spectral+ls2、cont+ls2、spectral+ls1+restarts 的 all_inner_ok 与 max_inner_gap，若 2-flip 或重启恢复内层误差界则记录修正结论，若仍失败则正式记为 failed_path；(3) 将 rank_cond/rank_cond_analysis 数据、integrality_gap 定义错误与修正、F1 的 L(f*)=−f* 机制写入研究日志与报告。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fd87a043ae7c.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-19d2a8309bad28fa / verification

Title: 数值审计 verify_rank_analytic.py Part A：A1/A2/A3 三条解析断言通过

数值审计 verify_rank_analytic.py Part A（returncode 0，输出 workspace/results_rank_analytic.json）。检查三条解析断言：(A1) 对 a∈R^n，min{a^T X a: X⪰0, diag X=1} = (max_i a_i − Σ_{j≠i} a_j)_+^2；本次 n=4,6,8 各 6 个 trial（a~U(0.5,3)）全部落在多边形不等式成立分支（polygon_ok=True，m=0），SDP 值与预测均为 0，最大 abs_err=5.77e−8。注意：该次审计只覆盖 m=0 分支，m>0 分支由 verify_prop_b.py 另行审计。(A2) F1 族 A=B=aa^T, α=0, β=1：f*=r^2/(1+r^2)（r=min_x|a^T x|），L(f*)=−f*，认证下界 f*^2（d_min=1+r^2）；n=6,8,10,12 seeds 1,2 共 8 实例，f_err≤3.15e−15，L_err≤8.94e−8，cert_err≤8.94e−8。(A3) F2 族 A=−aa^T, B=aa^T, α=0, β=1：f*=−S^2/(S^2+1)（S=Σ|a_i|），L(f*)=0；8 实例 f_err=0，L_err≤2.07e−14。结论：三条断言在数值容差内通过；这是数值审计，不是 verify_overall 形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-7564440c30d0427b / research_note

Title: n=10 seed 22 内层误差界修复测试：2-flip 与多重启恢复，1-flip 不足

n=10 seed 22 内层误差界修复测试（verify_rank_analytic.py Part B，returncode 0）。实例 make_instance(10,3022,'random')，此前 spectral+ls1 与 cont+ls1 得 max_inner_gap=0.1378、all_inner_ok=False。本次比较：spectral it=1 final_f=−1.474837 gap_opt=0.704237 inner_ok=False max_gap=4.390560；spectral+ls1 it=2 final_f=−2.160284 gap_opt=0.018791 inner_ok=False max_gap=0.137810；cont it=2 同 spectral+ls1；cont+ls1 it=2 同；spectral+ls2（先1-flip再贪心2-flip）it=3 final_f=−2.179074 gap_opt≈0 inner_ok=True max_gap=0；cont+ls2 it=3 同；spectral+ls1+restarts（20次随机重启+1-flip）it=3 同。结论：1-flip 局部搜索在该实例不足；2-flip 局部搜索与20次随机重启+1-flip均恢复内层误差界并使最终目标达到穷举真值 −2.179074。范围：单个 n=10 实例的数值观察，不是保证；2-flip 在更大 n 的代价未评估。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-06ca88fcc383506b / verification

Title: 数值审计 verify_prop_b.py Part 1–2：多边形公式非零分支与 F1 dominant 精确性

数值审计 verify_prop_b.py Part 1–2（returncode 0，输出 workspace/results_prop_b.json）。Part 1 检查多边形公式 m(a)=min{a^T X a: X⪰0, diag X=1}=(max_i|a_i|−Σ_{j≠i}|a_j|)_+^2 的非零分支：n=4,6,8，每 n 4 个 dominant 与 4 个 mixed_sign 实例，共24个，全部 polygon_ok=False（m>0），SDP 与预测最大 abs_err=3.40e−8。Part 2 检查 F1 族 A=B=aa^T, α=0, β=1 在 dominant 坐标下：n=6,8,10 各3个实例，共9个，f_err≤1.14e−15，m_err≤7.06e−8，L(f*)=0 与 cert_gap=0 全部9/9成立（在约1e−8容差内）。注意：脚本中 m==r^2 的严格标志（阈值1e−9）仅2/9为True，是SDP精度与阈值不匹配的容差伪影；实质检查 L(f*)=0 与 cert_gap=0 均成立。结论：多边形公式在 m>0 分支数值通过；F1 dominant 时 Shor 松弛精确、认证间隙为0。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-95af016cf048f331 / verification

Title: 数值审计 verify_prop_b.py Part 3：rank-1 对角负 ⇒ NSD 与 Lemma C

数值审计 verify_prop_b.py Part 3（returncode 0，输出 workspace/results_prop_b.json）。检查两条：(a) 对称 rank≤1 且 A_ii≤0 ⇒ A 为负半定：n=4,6,8 各5个 A=−vv^T 实例，15/15 is_nsd=True，max_eig≤1.79e−15，diag_max<0。(b) Lemma C：A=−vv^T，B 为对角且 B_ii≥0，x^T B x+β>0 于 {-1,1}^n，则 x=sign(v) 为全局极小点；n=6,8,10 各4个实例，12/12 sign_v_optimal=True，|f(sign v)−f*|≤3.55e−15。结论：两条在数值上通过；这是数值审计，不是形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-3e1381f547439bdb / verification

Title: 数值审计 verify_rank1_psd.py：Shor 精确 ⇔ 主导坐标二分通过，但 sign(a) 最优说法被否定

数值审计 verify_rank1_psd.py（returncode 0，输出 workspace/results_rank1_psd.json）。对命题 P 的二分预测做24行审计：n=4,6,8,10，每 n 6个 trial，dominant 与非 dominant 交替。汇总：max_f_err=5.26e−15，max_m_err=5.53e−8，max_gap_err=9.75e−8；dominant_all_gap_zero=True（12/12），dominant_all_r_eq_greedy=True（12/12），nondominant_all_gap_positive=True（12/12），nondominant_all_m_zero=True（12/12）。关键负面发现：dominant_all_sign_a_opt=False（0/12）。原因：f 关于 (a^T x)^2 递增，最小化 f 等价于最小化 |a^T x|；dominant 时最优解是 x_{i*}=sign(a_{i*})、x_j=−sign(a_j)（j≠i*），给出 |a^T x|=|a_{i*}|−Σ_{j≠i*}|a_j|=r，而 x=sign(a) 给出 |a^T x|=Σ|a_i|（最大值），是最差而非最优。结论：二分预测（dominant ⇔ Shor精确/间隙0；非dominant ⇒ m=0、间隙 r^2/(1+r^2)^2>0）数值通过；但“dominant 时 x=sign(a) 最优”的说法被否定，应改为上述 greedy partition vector。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-acf4ad7e945220f9 / research_note

Title: 候选命题 P：rank-1 PSD 分式 QP 的 Shor 精确性二分（未验证）

候选命题 P（尚未经 verify_overall，仅完整证明与数值审计）。设 a∈R^n，A=B=aa^T，α=0，β=1。记 r:=min_{x∈{-1,1}^n}|a^T x|，m(a):=min{a^T X a: X⪰0, diag X=1}。结论：(i) f(x)=(a^T x)^2/((a^T x)^2+1) 关于 (a^T x)^2 严格递增，故 f*=r^2/(1+r^2)（等价于数划分）；(ii) m(a)=(max_i|a_i|−Σ_{j≠i}|a_j|)_+^2；(iii) L(f*)=(1−f*)m(a)−f*=(m(a)−r^2)/(1+r^2)≤0；(iv) d_min=1+r^2，Theorem A 的认证间隙=(r^2−m(a))/(1+r^2)^2；(v) 二分：Shor 松弛精确（间隙0）⇔ m(a)=r^2 ⇔ a 有主导坐标；此时 r=max|a_i|−Σ_{j≠i}|a_j|，最优解为 x_{i*}=sign(a_{i*})、x_j=−sign(a_j)（j≠i*）；否则 m(a)=0，认证间隙=r^2/(1+r^2)^2=f*/(1+r^2)，松弛不提供信息。证明要点：(ii) 写 X_ij=⟨u_i,u_j⟩（‖u_i‖=1），则 a^T X a=‖Σ a_i u_i‖^2；三角不等式给出 ≥ a_{i*}−Σ_{j≠i*} a_j，取 u_{i*}=e、u_j=−e 达到等号；一般符号由共轭 diag(sign a) 化归。(iii) L(λ)=min_X{(1−λ)a^T X a−λ}=(1−λ)m(a)−λ；代入 λ=f* 并用 1−f*=1/(1+r^2) 得 (m(a)−r^2)/(1+r^2)；X=xx^T（x 为 r 的极小点）给出 m(a)≤r^2，故 L(f*)≤0。(iv) d_min=min_x((a^T x)^2+1)=r^2+1，代入 Theorem A 的 |L(f*)|/d_min。(v) 间隙0 ⇔ m(a)=r^2；多边形不等式成立时 m=0 而 r>0，间隙 r^2/(1+r^2)^2>0。验证状态：仅24行数值审计（max_f_err 5.26e−15，max_m_err 5.53e−8，max_gap_err 9.75e−8，二分各项12/12），尚未调用 verify_overall(scope='final')；不得作为已验证结论引用。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:40:29Z UTC / rec-fba5999d53b981e5 / research_note

Title: 本轮验证状态与下一步技术目标

本轮验证状态与下一步。本轮未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）与 Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）。候选命题 P 尚未验证。本轮新数据文件 workspace/results_rank_analytic.json、workspace/results_prop_b.json、workspace/results_rank1_psd.json 尚未写入 memory/research_log.md 与 research_log.jsonl（研究模式下 memory/ 与 canonical 文件由 Moonshine 侧写入）。下一步：(1) 调用 verify_overall(scope='final') 提交命题 P 的完整独立陈述与证明，通过后写入研究日志与 workspace/blueprint_verified.md；(2) 入库三条新结论：2-flip/20-restart 可修复内层误差界而1-flip不可；F1 dominant 时最优解是 greedy partition vector 而非 sign(a)；Shor 精确 ⇔ 主导坐标的二分；(3) 在 n=12 上测 2-flip 的耗时，评估修复代价；n>12 的秩条件测试未做。

Source refs:
- `sessions/session-30f7b2b392/turns/round-afe55e204623.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-2e59d7df88ae7df6 / verification

Title: 最终验证首次失败：命题 P 证明 (2) 非主导构造、(3) λ>1 公式与 sign(0) 缺陷

对候选最终结果命题 P（秩一 PSD 分式二次规划的 Shor 松弛精确性二分）首次提交 verify_overall(scope=“final”)，结果 passed=false，overall_verdict=incorrect。assumption 维度通过（assumption-usage-reviewer，confidence 0.86，verdict=correct）。computation 维度失败（calculation-consistency-reviewer，confidence 0.99，3 条错误）：(1) (2) 中非主导情形的上界构造错误：令 D=|a_{i*}|−Σ_{j≠i*}|a_j|，构造的向量给出 Σ_i a_i u_i = D e，其范数为 |D| 而非 δ=max(D,0)；当 D<0 时 |D|≠0=δ，故 aᵀXa=D²≠δ²，m(a)≤δ² 未被证明；(2) (3) 中恒等式 L(λ)=(1−λ)m(a)−λ 仅在 1−λ≥0 时成立；λ>1 时 aᵀXa 的系数为负，最小值应为 (1−λ)max_X aᵀXa−λ，该恒等式作为一般陈述为假（在 λ=f*<1 处仍有效）；(3) sign(0) 未定义：若某 a_j=0，则 u_j=sign(a_j)e 可能不是单位向量，x_j=sign(a_j) 可能不在 {−1,1}；全零时 sign(a_{i*}) 无定义。logic 维度失败（logical-chain-reviewer，confidence 0.99，3 条错误）：δ 取正部后，当 D<0 时链式不等式 ‖Σ a_i u_i‖ ≥ D = δ 无效（右端为负）；非主导情形的共线构造不能给出 aᵀXa=δ²=0，需要非共线的多边形闭合构造；sign(0) 与 λ>1 问题同上。repair_targets 包括上述三条及 calculation、logic。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-0570274b9e5b8d57 / verification

Title: 最终验证第二次失败：仅剩 (2) 中 X=UᵀU 与行向量方向不一致

修复后第二次提交 verify_overall(scope=“final”)（修复内容：非主导情形改用多边形闭合引理 Claim A；显式限制 λ≤1；用 s_i∈{−1,1} 满足 s_i a_i=|a_i| 代替 sign(0)），结果 passed=false，overall_verdict=incorrect。assumption 维度通过（confidence 0.95），logic 维度通过（confidence 0.95，logical-chain-reviewer 认为 Claim A 归纳与 (1)-(5) 推理均有效）。computation 维度失败（calculation-consistency-reviewer，confidence 0.95，1 条错误）：(2) 中写 X=UᵀU 却把 u_i 定义为 U 的第 i 行，并声称 X_ii=‖u_i‖²、aᵀXa=‖Σ_i a_i u_i‖²；对行向量这是错误的——X=UᵀU 时 X_ii 是第 i 列的平方范数，aᵀXa=‖Ua‖²=‖Σ_i a_i(第 i 列)‖²；后续构造又用构造出的 u_i 令 X=UᵀU，行/列方向不一致。修复方向：声明 u_i 为列，或改用 X=UUᵀ（u_i 为行）。repair_targets 为该条与 calculation。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-ae7ce1f923d1a30c / verification

Title: 最终验证第三次提交通过：命题 P 三维全部 correct

将 (2) 的 Gram 分解改为 X=UUᵀ、u_i 为 U 的第 i 行（于是 X_ij=u_i·u_j、X_ii=‖u_i‖²=1、aᵀXa=aᵀUUᵀa=‖Uᵀa‖²=‖Σ_i a_i u_i‖²，与数值脚本 X=U@U.T 一致）后第三次提交 verify_overall(scope=“final”)，结果 passed=true，overall_verdict=correct，repair_targets=[]（reviewed_at 2026-12-28T19:46:50Z）。assumption 维度通过（assumption-usage-reviewer，confidence 0.98，verdict=correct）：n≥1、a∈ℝⁿ、A=B=aaᵀ、α=0、β=1、den>0、d_min>0、Claim A 假设、Gram 分解与 PSD/diag 约束、主导坐标与 r=0 两种情形均被使用或验证。computation 维度通过（calculation-consistency-reviewer，confidence 0.99，verdict=correct）：Claim A 的多边形闭合归纳（含边界情形）、m(a)=δ² 的推导、λ≤1 的 L(λ) 公式、d_min、认证间隙与 (5) 的二分均计算正确。logic 维度通过（logical-chain-reviewer，confidence 0.99，verdict=correct）：Claim A 归纳、Gram 矩阵上下界、Shor 松弛公式与 (5) 的等价性均逻辑有效。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-2564b4a7554a5884 / verification

Title: 数值审计 verify_prop_p_fix.py：多边形闭合、m(a)=δ²、λ≤1 公式与零坐标处理通过

数值审计 workspace/verify_prop_p_fix.py（对修复后命题 P 证明的数值检查）。首次运行 returncode=1：先输出 (A) 多边形闭合 35 trials max_residual=7.581e−16、(B) Claim A 一般目标 40 trials max_residual=4.242e−15，随后在 (C) 因 X=U.T@U 的维度不匹配报 ValueError（matmul: size 2 is different from 5）；改为 X=U@U.T（X_ij=u_i·u_j）后重跑 returncode=0。结果：(C) m(a)=δ² 共 30 行（22 dominant、8 non-dominant），max|m_sdp−δ²|=6.537e−08，显式构造 max|aᵀXa−δ²|=9.548e−15，diag_ok=True；(D) λ≤1 时 max|L−((1−λ)m−λ)|=5.021e−08，λ>1 时 max|L−((1−λ)M−λ)|=1.057e−06（M(a)=(Σ|a_i|)²），demo a=(1,1)、λ=2：L=−6.000000，naive=(1−λ)m−λ=−2.000000（错），correct=(1−λ)M−λ=−6.000000；(E) a=(0,0,1)：s=(1,1,1) 全在 {−1,1}，m_sdp=1.0=δ²。结论：修复后的多边形闭合构造、m(a)=δ²、λ≤1 公式与零坐标处理均在数值容差内通过；这是数值审计，不是形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-f1d03fc2c84904b9 / verified_conclusion

Title: Claim A 多边形闭合引理（已验证）

Claim A（多边形闭合引理，已随命题 P 通过 verify_overall(scope=“final”)）。设 m≥1，b_1,…,b_m≥0，S:=Σ_i b_i，b_max:=max_i b_i，z∈ℝ² 满足 max(0, 2b_max−S) ≤ ‖z‖ ≤ S。则存在单位向量 v_1,…,v_m∈ℝ² 使 Σ_i b_i v_i = z。证明（对 m 归纳）：m=1 时条件给出 ‖z‖=b_1，取 v_1=z/b_1（b_1=0 时任取单位向量）。m≥2 时取 k 使 b_k=b_max，记 b_n:=b_k，其余 m−1 个数之和 S':=S−b_n、最大值 b'_max（b_n≥b'_max），令 r:=‖z‖、L':=max(0, 2b'_max−S')。当 v_n 取遍单位圆时 ‖z−b_n v_n‖ 取遍 [|r−b_n|, r+b_n]；由 r≤S=S'+b_n 得 r−b_n≤S'，由 r≥max(0,2b_max−S)=max(0,2b_n−S) 得 r≥2b_n−S=b_n−S'，故 |r−b_n|≤S'；又 r+b_n≥0 且 b_n≥b'_max≥2b'_max−S'，故 r+b_n≥L'。于是 [|r−b_n|, r+b_n]∩[L',S'] 非空，取 t 及单位向量 v_n 使 ‖z−b_n v_n‖=t，令 z':=z−b_n v_n，则 ‖z'‖=t∈[L',S']，由归纳假设对剩余 m−1 项构造，补上 v_k:=v_n 即得。数值审计：workspace/verify_prop_p_fix.py (A) 35 trials max_residual=7.581e−16，(B) 40 trials max_residual=4.242e−15。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-2af21f991accfa12 / verified_conclusion

Title: Shor 松弛值公式 m(a)=(max|a_i|−Σ_{j≠i}|a_j|)_+²（已验证）

对任意 a∈ℝⁿ，记 m(a):=min{aᵀXa : X∈Sⁿ, X⪰0, diag(X)=1}，则 m(a) = (max_i|a_i| − Σ_{j≠i}|a_j|)_+²，其中 (t)_+=max(t,0)。该结果作为命题 P 的 (2) 已通过 verify_overall(scope=“final”)。证明：对可行 X 取 X=UUᵀ（u_i 为 U 的第 i 行），则 X_ii=‖u_i‖²=1 且 aᵀXa=‖Σ_i a_i u_i‖²。令 i* 使 |a_{i*}|=max_i|a_i|，D:=|a_{i*}|−Σ_{j≠i*}|a_j|，δ:=max(D,0)。下界：三角不等式给出 ‖Σ a_i u_i‖≥D，结合非负性得 ≥δ，故 aᵀXa≥δ²。上界：D≥0 时取 u_{i*}=s_{i*}e、u_j=−s_j e（j≠i*），其中 s_i∈{−1,1} 满足 s_i a_i=|a_i|（a_i=0 时任取 s_i=1），得 Σ a_i u_i=D e，范数 δ；D<0 时 δ=0，由 Claim A（取 z=0，因 2b_max−S=D<0）存在单位向量 v_i 使 Σ|a_i|v_i=0，令 u_i=s_i v_i 得 Σ a_i u_i=0。两种情形均给出可行 X=UUᵀ 达到 δ²。数值审计：30 行（22 dominant、8 non-dominant）max|m_sdp−δ²|=6.537e−08，显式构造 max|aᵀXa−δ²|=9.548e−15。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-ddca9ea2d9600595 / project_result

Title: 项目最终结果：命题 P 秩一 PSD 分式二次规划的 Shor 松弛精确性二分（最终验证通过）

本轮最终结果命题 P（秩一 PSD 分式二次规划的 Shor 松弛精确性二分）已通过 verify_overall(scope=“final”)（2026-12-28T19:46:50Z，passed=true，overall_verdict=correct，assumption/computation/logic 三维全部 correct，repair_targets=[]）。设定：n≥1，a∈ℝⁿ，A=B=aaᵀ，α=0，β=1；num(x)=(aᵀx)²，den(x)=(aᵀx)²+1>0，f(x)=(aᵀx)²/((aᵀx)²+1)，f*=min_{x∈{−1,1}ⁿ}f(x)，r:=min_x|aᵀx|，d_min:=min_x den(x)，L(λ):=min{tr((A−λB)X)+α−λβ : X∈Sⁿ, X⪰0, diag(X)=1}，m(a):=min{aᵀXa : X⪰0, diag(X)=1}。称 a 有主导坐标，若存在 i* 使 |a_{i*}|≥Σ_{j≠i*}|a_j|。结论：(1) f*=r²/(1+r²)；(2) m(a)=(max_i|a_i|−Σ_{j≠i}|a_j|)_+²；(3) 对 λ≤1 有 L(λ)=(1−λ)m(a)−λ，特别地 L(f*)=(m(a)−r²)/(1+r²)≤0（λ>1 时为 (1−λ)M(a)−λ，M(a)=(Σ|a_i|)²）；(4) d_min=1+r²，认证间隙 |L(f*)|/d_min=(r²−m(a))/(1+r²)²；(5) 二分：m(a)=r²（⟺L(f*)=0，即 Shor 松弛精确）⟺ [a 有主导坐标] 或 [r=0]；有主导坐标时 r=max_i|a_i|−Σ_{j≠i*}|a_j|、m(a)=r²、认证间隙 0、最优解 x_{i*}=s_{i*}、x_j=−s_j（j≠i*），其中 s_i∈{−1,1} 满足 s_i a_i=|a_i|；无主导坐标且 r>0 时 m(a)=0、认证间隙=r²/(1+r²)²=f*/(1+r²)>0。证明核心：Claim A 多边形闭合引理（对 m 归纳，区间 [|r−b_n|, r+b_n] 与 [L',S'] 相交）；(2) 用 X=UUᵀ（u_i 为行）得 aᵀXa=‖Σ a_i u_i‖²，下界用三角不等式+非负性，上界分 D≥0（共线）与 D<0（Claim A 取 z=0）；(3) λ≤1 时 1−λ≥0 才能交换 min；(4)(5) 代入已通过 final 验证的 Theorem A 的认证间隙公式并用三角不等式刻画 r。验证历史：三次 final 提交，前两次失败（第一次：非主导共线构造错误、λ>1 公式错误、sign(0) 未定义；第二次：X=UᵀU 与行向量方向不一致），第三次通过。数值审计：workspace/verify_prop_p_fix.py (A) 35 trials 7.581e−16、(B) 40 trials 4.242e−15、(C) 30 行 max|m_sdp−δ²|=6.537e−08、显式构造 9.548e−15、(D) λ≤1 5.021e−08、λ>1 1.057e−06、demo a=(1,1), λ=2: L=−6 vs naive −2、(E) 零坐标 s=(1,1,1) 合法；此前 24 行审计 max_f_err=5.26e−15、max_m_err=5.53e−8、max_gap_err=9.75e−8，dominant 间隙全 0（12/12）、non-dominant 间隙全正（12/12）。意义：秩一 PSD 情形等价于数划分（NP-难），Shor 松弛仅在 a 有主导坐标时精确；无主导坐标时 m(a)=0、认证间隙=f*/(1+r²)>0，松弛不提供信息，解释了此前 F1 族实测 L(f*)=−f* 的现象。范围限制：仅覆盖 A=B=aaᵀ、α=0、β=1 的秩一 PSD 情形；依赖 Theorem A（final 已通过）；数值审计是支撑证据而非证明替代。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:47:49Z UTC / rec-cde71927b0ed00b2 / research_note

Title: 最终文档写入与未完成项

最终结果文件写入：workspace/theorem_P_final.md 写入成功（8609 字节），包含命题 P 的最终陈述、Claim A 与 (1)-(5) 的完整证明、依赖 Theorem A 的说明、数值审计摘要（verify_prop_p_fix.py 与 24 行审计）、三次 final 验证历史（两次失败一次通过）与意义说明。研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入。未完成项：n>12 的秩条件测试未做；2-flip 局部搜索在 n=12 上的代价评估未做。

Source refs:
- `sessions/session-30f7b2b392/turns/round-681ede3ce711.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:52:37Z UTC / rec-a146a814d8017825 / research_note

Title: 续跑任务2：未完成项清单与执行约束

本轮读取 references/notes/next_prompt2.md，确定续跑任务 2 的逐项清单与约束。任务按优先级为：(1) n>12 的秩条件测试 + 2-flip 耗时评估：在 n=12（条件允许到 n=14）上跑 rank-1 PSD、rank-1 NSD、仅对角符号 F4、rank-2 等族，记录观察；若 2^n 穷举不可承受则用 SDP 下界或小规模对照；测量 2-flip 局部搜索与 20 次重启+1-flip 在 n=12 的耗时并与 1-flip 对比。(2) 更贵内层下的加速/相对误差规则：把内层换成更贵求解器（例如纯 SDP 内层或调大内层误差），在 n=10–12 上比较相对容差规则与精确内层/固定容差的迭代次数、总耗时、最终误差及内层误差界是否满足；若仍无收益如实记录。(3) 认证间隙改进尝试（time-box）：尝试在 SDP 中加入三角形不等式或其他有效不等式、或换下界构造，在少数实例上数值比较认证间隙是否变小；不得声称已证明。(4) README 说法来源：项目内查不到“rank(A)≤r_a、rank(B)≤r_b 且对角元符号条件 ⇒ 多项式时间可解”的出处，本环境不能联网搜索（Tavily 未配置）；再查本机项目/文档，找不到就明确记为“未查证、来源缺失”，并写出若找到出处应如何验证的步骤。(5) 整理：把新增结果写入研究日志与报告；若有新的已验证结论按 verify_overall 流程提交；最后用简短中文总结实际工作、数据结果、失败/未达预期与剩余未做项。约束：只做小规模、可复现实验，实际运行并记录；不改动已通过验证的 Theorem A、命题 P、符号条件引理；做不到的要写清卡在哪、为什么，不能写成已完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4723aa3de1a6.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:52:37Z UTC / rec-76c407beda2c0e40 / research_note

Title: 代码核查：fqp_core.py 仍含退化 maxcut 编码且局部搜索仅 1-flip

本轮读取 workspace/fqp_core.py，核查当前核心实现。make_instance(n, seed, kind="maxcut") 仍取 W 为对称零对角、A=-W、B=I+0.1S（S 对称）、alpha~U(-1,1)、beta=max(1,-min_x x^T B x+1)；这是已知退化编码：min x^T(-W)x 对应最小割，x=1 平凡最优并 1 步终止，不能用于测试最大割。local_search(x, M, max_steps=200) 仅实现贪心 1-flip：deltas=-4*x*(Mx)+4*diag(M)，若最小 delta<-1e-12 则翻转该坐标，否则停止；没有 2-flip 或随机重启实现。inner_sdp 使用 CVXPY 变量 X≽0、diag(X)=1，最小化 tr(MX)，先 CLARABEL，失败回退 SCS，再失败回退谱方法；默认 n_samples=200，记录 sdp_status/sdp_bound/t_solve。inner_cont 在 [-1,1]^n 盒约束上做投影梯度，步长 1/(2||M||_2)，默认 n_restarts=5、n_iter=500，再取符号取整。dinkelbach 每轮仍用 all_vertices(n) 穷举计算 F_exact 并记录 gap=g_val-F_exact、inner_ok=(gap≤1e-6)。因此任务 1 的 2-flip/重启耗时评估与任务 2 的“更贵内层”比较都需要新增代码；maxcut 实例必须改用 A=+W。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4723aa3de1a6.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:52:37Z UTC / rec-71f764287a4973f4 / research_note

Title: run_rank_cond.py 现状：F1–F5 族、n 范围与 integrality_gap 定义错误

本轮读取 workspace/run_rank_cond.py，核查秩条件探针现状。脚本包含 5 个族：F1 rank1_psd_same（A=B=aa^T, α=0, β=1，n=6,8,10,12，seeds 1,2；f(x)=(a^T x)^2/((a^T x)^2+1)，最小化等价于数划分 min|a^T x|，记录 partition_residual、predicted_opt_f、prediction_matches）；F2 rank1_nsd_same（A=-aa^T, B=aa^T, α=0, β=1，n=6,8,10，seeds 1,2；检验 x=sign(a) 是否最优）；F3 rank2_mixed（A=a1a1^T-a2a2^T, B=I, α=0, β=n+1，n=6,8,10，seeds 1,2）；F4 diag_sign_only（A_ii≤0、B_ii≥0，非对角随机，满秩，n=6,8，seeds 1,2,3；检验仅对角元符号条件是否足够）；F5 rank2_both（rank(A)=rank(B)=2，n=6,8,10，seeds 1,2）。每个实例记录 rank_A、rank_B、对角元符号、true_opt_f、f_of_ones、ones_optimal、sdp_bound_at_fstar、sdp_status 与 integrality_gap。注意脚本中 integrality_gap 定义为 opt_f - L(f*)，这是错误的：在 λ=f* 处 Dinkelbach 内层最小值 F(f*)=0（在最优顶点取到），Shor 整性间隙应为 F(f*)-L(f*)=-L(f*)≥0；既有输出中的负值是定义错误造成的伪影。任务 1 若扩展到 n>12，需要修改该脚本的 n 范围并修正 integrality_gap 定义。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4723aa3de1a6.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:52:37Z UTC / rec-011d13998cab0061 / research_note

Title: run_certified_v2.py 现状：认证 Dinkelbach 与网格括号二分法实现

本轮读取 workspace/run_certified_v2.py，核查认证界实现。脚本使用 d_min=min_x den(x)>0、D_max=max_x den(x)>0、G_λ(x)=num(x)-λ den(x)、F(λ)=min_x G_λ(x)、L(λ)=min{tr((A-λB)X)+α-λβ: X≽0, diag(X)=1}≤F(λ)。文档列出有效事实：(L1) 对任意 x 有 f(x)≥λ+F(λ)/den(x)；(L2) F(λ)≥0 时 f*≥λ+F(λ)/D_max；(L3) F(λ)<0 时 f*≥λ+F(λ)/d_min；(L4) 仅知 L≤F 时，L(λ)≥0 ⇒ f*≥λ+L(λ)/D_max，L(λ)<0 ⇒ f*≥λ+L(λ)/d_min；(L5) F(λ)≥0 ⇔ λ≤f*；(L6) L 关于 λ 凹，故 {λ:L(λ)≥0} 是区间且 t*:=sup{λ:L(λ)≥0}≤f*。certified_dinkelbach 使用 L_safe=L-safety(1+|L|)（safety=1e-7），L_safe≥0 时 lo_cand=λ+L_safe/D_max，否则 lo_cand=λ+L_safe/d_min；上界只用 hi=min(hi, f(x_hat))，初始 hi=f(1)；停止条件为 hi-lo≤tol 或 |f(x_hat)-λ|≤1e-14。certified_bisection 在 [f_min-5, f_max+5] 上取 41 点网格扫描 L 的符号，取最大正点与下一格点作括号，做 40 次二分，best_hi 取可行点目标值。该实现是任务 3“认证间隙改进尝试”的基线；本轮未运行新实验。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4723aa3de1a6.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:52:37Z UTC / rec-ea0e226e6057befd / research_note

Title: 本轮执行状态与下一步技术目标

本轮执行状态：已读取 references/notes/next_prompt2.md、memory/research_log.md、workspace/fqp_core.py、workspace/run_rank_cond.py、workspace/run_certified_v2.py，并列出 workspace 目录；已发起 *README* 搜索（当前上下文未显示返回结果，既有日志记录项目内无可查证 README）。本轮未运行新的数值实验，未产生新的迭代次数、耗时、2-flip 数据、n>12 秩条件数据或认证间隙改进数据，也未调用 verify_overall。已通过验证的结果保持不变：符号条件引理（intermediate scope）、Theorem A 认证括号定理（final scope）、命题 P 秩一 PSD Shor 精确性二分（final scope）。下一步技术目标：(1) 修改 run_rank_cond.py 扩展到 n=12/14 并修正 integrality_gap 定义，运行秩条件族；新增 2-flip 与 20 次重启+1-flip 的 n=12 耗时测量并与 1-flip 对比；(2) 实现更贵内层（纯 SDP 或调大内层误差）并在 n=10–12 比较相对容差规则与精确/固定容差；(3) 做 time-box 的认证间隙改进小实验（如加入三角形不等式或替代下界构造）并数值比较；(4) 再次确认 README 来源缺失并记录验证步骤；(5) 将实测数据与失败记录写入研究日志和报告。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4723aa3de1a6.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:54:39Z UTC / rec-6803989481e41dee / research_note

Title: n=12/14 秩条件族结果：F1 预测匹配、F2 sign(a) 最优、F4/F5 间隙大

读取 workspace/results_n12_rank.json（由 workspace/run_n12_rank.py 产生），对 n=12,14 的 F1–F5 共20个实例记录数值观察，所有 sdp_status 均为 optimal。F1 rank1_psd_same：n=12 两实例 true_opt_f=1.1733387588e-5、1.8437710463e-8，partition_residual=0.0034254、0.00013579，predicted_opt_f 与 true_opt_f 匹配（prediction_matches=True），ones_optimal=False，d_min≈1.0000117、1.000000018，D_max=484.556、314.528，sdp_bound_at_fstar=-1.16815e-5、-1.70765e-8，certified_gap≈1.16814e-5、1.70765e-8；n=14 两实例 true_opt_f=1.0576001515e-5、2.1739131944e-6，partition_residual=0.0032521、0.0014744，prediction_matches=True，ones_optimal=False，d_min≈1.0000106、1.00000217，D_max=665.882、461.597，sdp_bound_at_fstar=-1.05428e-5、-2.10295e-6，certified_gap≈1.05426e-5、2.10294e-6。F2 rank1_nsd_same：n=12/14 共4/4实例 ones_optimal=True、sign_a_optimal=True；true_opt_f 分别为 -0.9979362553、-0.9968206286（n=12）与 -0.9984982328、-0.9978336094（n=14）；sdp_bound_at_fstar 约 1.9e-8、4.97e-8、1.63e-8、1.17e-8，certified_gap 同量级。F3 rank2_mixed：4/4 ones_optimal=False；true_opt_f=-2.2911073、-8.7838168（n=12）与 -6.7290045、-9.3106969（n=14）；d_min=D_max=25（n=12）、29（n=14）；sdp_bound_at_fstar=-2.5915284、4.86559e-7（n=12）与 8.22346e-7、-0.0278723（n=14）；certified_gap=0.103661、1.946e-8、2.8357e-8、0.0009611。F4 diag_sign_only：4/4 ones_optimal=False；true_opt_f=-6.2622154、-5.1140934（n=12）与 -5.8130481、-3.9669406（n=14）；f_ones=-0.377997、-1.006314（n=12）与 -0.896629、-1.204624（n=14）；d_min=5.82287、4.25739（n=12）与 4.42268、7.09717（n=14）；D_max=25.2247、26.6966（n=12）与 29.0188、34.2576（n=14）；sdp_bound_at_fstar=-1.09032、-10.14336（n=12）与 -6.54646、-6.03701（n=14）；certified_gap=0.187248、2.38253（n=12）与 1.48020、0.850622（n=14）。F5 rank2_both：4/4 ones_optimal=False；true_opt_f=-23.15475、-39.40235（n=12）与 -62.48716、-49.18362（n=14）；d_min=1.00847、1.00137（n=12）与 1.00297、1.00171（n=14）；D_max=98.1558、121.1669（n=12）与 149.666、216.899（n=14）；sdp_bound_at_fstar=-26.57534、-34.65618（n=12）与 -12.33287、-38.65555（n=14）；certified_gap=26.3522、34.6087（n=12）与 12.2963、38.5895（n=14）。观察：F1 的 f*=r²/(1+r²) 预测在 n=12/14 仍匹配；F2 的 sign(a) 最优仍成立；F4/F5 的 Shor 整性间隙与认证间隙仍大。以上为数值观察，未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a5d03e10efad.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:54:39Z UTC / rec-f3163d310f095b5b / failed_path

Title: 失败路径：2-flip 局部搜索在 n=12 两个实例未恢复内层误差界；20 次重启+1-flip 成功但耗时约 20–35 倍

目标：在 n=12/14 上评估 2-flip 局部搜索与 20 次随机重启+1-flip 能否恢复 Dinkelbach 内层误差界。数据来自 workspace/results_n12_rank.json 的 timing 字段。n=12 seed11：F_exact=2.842e-14；ls1_time=1.930e-5，ls1_gap=5.331459；ls2_time=3.050e-5，ls2_gap=5.331459；ls1r_time=6.739e-4，ls1r_gap=-1.421e-14。n=12 seed22：F_exact=2.132e-14；ls1_time=2.560e-5，ls1_gap=10.441607；ls2_time=4.760e-5，ls2_gap=10.441607；ls1r_time=6.695e-4，ls1r_gap=-2.132e-14。n=14 seed11：F_exact=1.421e-14；ls1_time=3.860e-5，ls1_gap=1.421e-14；ls2_time=5.480e-5，ls2_gap=1.421e-14；ls1r_time=7.143e-4，ls1r_gap=1.421e-14。n=14 seed22：F_exact=-2.842e-14；ls1_time=3.080e-5，ls1_gap=2.842e-14；ls2_time=4.280e-5，ls2_gap=2.842e-14；ls1r_time=7.125e-4，ls1r_gap=2.842e-14。结论：在 n=12 的 seed11、seed22 上，2-flip（ls2）相对 1-flip（ls1）没有改善，仍留下 5.33 与 10.44 的内层间隙；20 次随机重启+1-flip（ls1r）恢复间隙到约 1e-14，但耗时约 6.7e-4–7.1e-4s，比 ls1 的 1.9e-5–4.8e-5s 慢约 20–35 倍。n=14 两个实例上三种方法均成功。教训：2-flip 不是恢复内层误差界的可靠修复；多重启有效但代价高。该结果反驳“2-flip 总能修复”的泛化，但仅为 n=12 两个实例的数值观察。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a5d03e10efad.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:54:39Z UTC / rec-c168e437713d748e / failed_path

Title: 失败路径：更贵内层（SDP）下相对容差规则在 n=10 无加速收益

目标：在更贵内层（SDP）下比较相对容差/升级规则与精确内层。读取 workspace/results_accel_expensive.json（当前上下文截断，仅可见 n=10 seeds 11,22 的 V1–V5 部分结果）。seed11：V1 精确内层 it=4，total_time=0.001655s，final_f=-6.511336010527402，final_gap_to_opt=-1.1546e-14，all_inner_ok=True，max_inner_gap=0，escalations=0，sdp_calls=0，exact_calls=4；V2 SDP it=4，time=0.931054s，max_inner_gap=3.5527e-15，escalations=0，sdp_calls=4，exact_calls=0；V3 it=4，time=0.034088s，max_inner_gap=3.5527e-15，escalations=1，sdp_calls=4，exact_calls=1；V4 it=4，time=0.032931s，max_inner_gap=3.5527e-15，escalations=1，sdp_calls=4，exact_calls=1；V5 it=4，time=0.035015s，max_inner_gap=3.5527e-15，escalations=0，sdp_calls=4，exact_calls=0。seed11 的 L 值 k0..k3 为 -23.07154、-9.01703、-4.91006、-0.113708。seed22：V1 it=4，time=0.001866s，final_f=-5.47362967791153，final_gap_to_opt=-2.6645e-15，max_inner_gap=0，escalations=0，exact_calls=4；V2 it=4，time=0.033609s，max_inner_gap=1.4211e-14，escalations=0，sdp_calls=4，exact_calls=0；V3 it=4，time=0.034950s，max_inner_gap=1.4211e-14，escalations=2，sdp_calls=4，exact_calls=2；V4 it=4，time=0.035175s，max_inner_gap=1.4211e-14，escalations=2，sdp_calls=4，exact_calls=2（rows 截断）。seed22 的 L 值 k0..k3 为 -47.12165、-14.66157、-8.87989、-6.24056。所有可见变体 final_f 与 true_opt_f 一致，all_inner_ok=True，stop_reason 均为 g_val >= -tol。观察：n=10 上精确内层本身最快（0.0017–0.0019s）；SDP 内层 V2 在 seed11 耗时 0.931s；V3–V5 约 0.033–0.035s，仍慢于精确内层，且 V3/V4 需 1–2 次升级。结论：在 n=10 上更贵内层下相对容差/升级规则没有加速收益；V5 seed22 及后续变体因文件截断未记录。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a5d03e10efad.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-94d6b086dd3d4a50 / research_note

Title: 三角形加强 SDP 后续实验：F4 异常为求解器伪影，F1 奇 n 间隙仍为 1/4，耗时 43–124 倍

三角形加强 SDP 后续实验（workspace/run_tri_followup.py，returncode 0，输出 workspace/results_tri_followup.json）。Part A 复核上一轮 F4 n=8 s=3 异常（gen_f4(8,3)：f*=-10.376848875286374，d_min=1.0，F(f*)=-8.526512829121202e-14）：CLARABEL 默认与收紧容差（tol_gap_abs=tol_gap_rel=tol_feas=1e-10）均返回 status=optimal_inaccurate 且 L_tri=1.0212584129476454e-06（tri_valid=False）；SCS eps=1e-9、max_iters=200000 返回 status=optimal，L_tri=-8.861320566211361e-10 ≤ F，tri_valid=True。结论：此前 L_tri>F 是 CLARABEL 精度伪影，三角形不等式本身有效。Part B 在 F1 族（A=B=aaᵀ，α=0，β=1）比较 m_shor 与 m_tri：a=ones 且 n=5,7,9 时 m_shor≈1e-9、m_tri≈1e-9（均为 0），gap_tri=0.24999999992；n=4,6,8,10 时 r=0、gap_tri≈0。随机非主导 a：n=4 gap_shor=0.2052579736943265 → gap_tri=-5.6e-10（tri_closes=True）；n=6 0.05689748050509544 → 0.052899148603924195；n=8 0.0056151682485037786 → 0.005615173872062889；n=10 0.0010310635677436319 → 0.0010310665010598706。主导 a=(10,1,...,1)（n=4,6,8）Shor 已精确（m_shor≈r²），三角形无额外作用。Part C 三角形 SDP 耗时：n=10（120 triples）t_shor=0.00482s、t_tri=0.2309s、ratio 47.9；n=12（220）0.00593 vs 0.4400、ratio 74.3；n=14（364）0.00638 vs 0.7431、ratio 116.5（第二次运行比值 43/85/124，量级一致）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-7a38a9282f112260 / research_note

Title: 见证矩阵 X* 数值检查：n=5,7,9,11 可行且 aᵀX*a=0，认证间隙 0.25

见证矩阵数值检查（workspace/run_tri_witness.py，returncode 0，输出 workspace/results_tri_witness.json）。对 a=ones、n=5,7,9,11 检查 X*=(n/(n-1))I-(1/(n-1))J：min_eig 分别为 -1.665e-16、-1.110e-16、3.469e-17、2.498e-16；diag_err=0；aᵀX*a 分别为 0、3.608e-16、0、-4.163e-16；worst_tri 分别为 -0.75、-0.5、-0.375、-0.3（即 -3/(n-1)）；r=1；gap_if_m_zero=0.25；witness_feasible=True（PSD、diag、三角形不等式均满足）。偶 n=4,6,8 时 r=0。SUMMARY：all_witness_feasible=True、all_aXa_zero=True、all_r_eq_1=True、all_gap_quarter=True。该数值检查支持命题 Q 的 (b)(d)。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-8578fbdac8475bba / verification

Title: 最终验证通过：命题 Q 三维全部 correct

对命题 Q（三角形不等式不能闭合秩一 PSD 实例的认证间隙）提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，reviewed_at=2026-12-28T19:57:37Z，repair_targets=[]。assumption 维度通过（assumption-usage-reviewer，confidence 1.0）：n≥4、a=ones、A=B=aaᵀ、α=0、β=1、den>0、d_min>0、T 的 PSD/diag/三角形约束、λ≤1、L_tri(f*)<0 等均被使用。computation 维度通过（calculation-consistency-reviewer，confidence 1.0）：PSD/特征值检查、三角形不等式求值、m_tri(a)=0、L_tri(λ)=-λ（λ≤1）与认证间隙 1/4 的计算均正确。logic 维度通过（logical-chain-reviewer，confidence 0.95）：(a)-(d) 蕴含有效；评审指出 T 包含所有秩一矩阵 xxᵀ（x∈{-1,1}ⁿ），故 L_tri≤F，Theorem A 的下界论证可逐字适用。无错误、无修复目标。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-75eec1cd8a73b276 / project_result

Title: 项目最终结果：命题 Q 三角形不等式不能闭合秩一 PSD 实例的认证间隙（最终验证通过）

项目最终结果命题 Q（三角形不等式不能闭合秩一 PSD 实例的认证间隙）已通过 verify_overall(scope="final")（2026-12-28T19:57:37Z，passed=true，overall_verdict=correct，assumption/computation/logic 三维全部 correct，repair_targets=[]）。设定：n≥4，a=(1,...,1)∈ℝⁿ，A=B=aaᵀ，α=0，β=1；num(x)=(aᵀx)²，den(x)=(aᵀx)²+1>0，f(x)=num/den，f*=min_x f(x)，r=min_x|aᵀx|，d_min=min_x den(x)。令 T 为满足 X⪰0、diag(X)=1 且对一切互异 i,j,k 满足四条三角形不等式 X_ij+X_jk+X_ik≥-1、X_ij-X_jk-X_ik≥-1、-X_ij+X_jk-X_ik≥-1、-X_ij-X_jk+X_ik≥-1 的对称矩阵集合；m_tri(a)=min{aᵀXa:X∈T}，L_tri(λ)=min{tr((A-λB)X)+α-λβ:X∈T}。结论：(a) n 偶 ⇒ r=0；n 奇 ⇒ r=1；f*=r²/(1+r²)；d_min=1+r²。(b) X*:=(n/(n-1))I-(1/(n-1))J∈T 且 aᵀX*a=0，故 m_tri(a)=0。(c) 对一切 λ≤1，L_tri(λ)=-λ；特别 L_tri(f*)=-f*。(d) n 奇（故 n≥5）时 f*=1/2、d_min=2，认证下界 f*+L_tri(f*)/d_min=1/2-1/4=1/4，认证间隙 |L_tri(f*)|/d_min=1/4>0；即三角形加强的 SDP 不能闭合该实例的认证间隙。证明要点：(a) aᵀx=Σx_i 与 n 同奇偶且 ∈[-n,n]，偶 n 取 n/2 个 +1 得 0，奇 n 取 (n+1)/2 个 +1 得 1；t↦t²/(t²+1) 在 [0,∞) 严格增。(b) X*=(n/(n-1))(I-J/n)，I-J/n 是到 1⊥ 的正交投影故 PSD；对角元 1；aᵀX*a=n²/(n-1)-n²/(n-1)=0；三非对角元均为 -1/(n-1)，故和 -3/(n-1)≥-1（等价 n≥4），差 1/(n-1)≥-1；由 X⪰0 ⇒ aᵀXa≥0 得 m_tri(a)=0。(c) tr((A-λB)X)+α-λβ=(1-λ)aᵀXa-λ；λ≤1 时 1-λ≥0，故 L_tri(λ)=(1-λ)m_tri(a)-λ=-λ；f*≤1/2<1 可取 λ=f*。(d) 每个 xxᵀ（x∈{-1,1}ⁿ）都在 T 中，故 L_tri≤F，Theorem A 的论证适用：L_tri(λ)<0 ⇒ f*≥λ+L_tri(λ)/d_min；取 λ=f* 得 f*≥1/2-1/4=1/4，间隙 1/4。数值证据：run_tri_witness.py 对 n=5,7,9,11 验证 X* 可行且 aᵀX*a=0、gap=0.25；run_tri_followup.py Part B 对 a=ones n=5,7,9 得 m_shor≈m_tri≈0、gap_tri=0.24999999992，偶 n=4,6,8,10 得 r=0、gap_tri≈0。意义：三角形不等式在一般实例上可闭合认证间隙（results_cert_gap_improve.json 中 7/8 行，gap 1e-8..1e-7），但在秩一 PSD（数划分）实例上间隙恰为 1/4，与命题 P（Shor 精确 ⇔ 主导坐标）一致，说明障碍是结构性的。范围限制：仅覆盖 a=ones 的秩一 PSD 族；n 偶时 r=0、间隙为 0；数值证据为支撑而非证明替代。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-a243877c8ededd4f / failed_path

Title: 失败路径：三角形不等式加强 SDP 不能闭合秩一 PSD 认证间隙

失败路径：用三角形不等式加强 SDP 以闭合认证间隙在秩一 PSD 实例上失败。目标：在 Theorem A 的 Shor 下界 L(λ) 上加入对 X=xxᵀ 有效的三角形（度量）不等式，缩小认证间隙 |L(f*)|/d_min。方法：workspace/run_cert_gap_improve.py 与 run_tri_followup.py 比较 L_shor(f*) 与 L_tri(f*)。证据：一般实例上有效（results_cert_gap_improve.json 中 7/8 行间隙闭合到 1e-8..1e-7），但在 F1 秩一 PSD 族 a=ones、n 奇（5,7,9）时 m_tri(a)=0、L_tri(f*)=-f*、认证间隙恰为 1/4（n=5,7,9 实测 gap_tri=0.24999999992）；随机非主导 a 在 n=8/10 几乎无改善（0.005615→0.005615；0.001031→0.001031）；主导 a 上 Shor 已精确，三角形无额外作用。代价：三角形 SDP 耗时 n=10/12/14 为 0.23/0.43/0.73s，对比 Shor 0.005/0.005/0.006s，比值 43–124×。教训：该障碍是结构性的（数划分/无主导坐标），不是再加几条有效不等式能解决；与命题 P 一致。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T19:58:31Z UTC / rec-3bb9670f6ed831ef / research_note

Title: 本轮文件写入与未完成项

本轮文件写入与未完成项。已写入 workspace/run_tri_followup.py（8525 字节）、workspace/run_tri_witness.py（2656 字节）、workspace/theorem_Q_final.md（4639 字节，含命题 Q 的最终陈述、证明、数值证据与验证历史）；运行产生 workspace/results_tri_followup.json 与 workspace/results_tri_witness.json。研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入。未完成项：三角形不等式在 n=12/14 上对一般实例的间隙闭合效果未测（仅测耗时）；README 中“rank(A)≤r_a、rank(B)≤r_b 且对角元符号条件 ⇒ 多项式时间可解”的来源仍缺失（项目内无 README 文件）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-7216c099eb80.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:08:43Z UTC / rec-8457fb99d0744218 / research_note

Title: 续跑任务3：补齐最后缺口的任务清单与约束

本轮读取 references/notes/next_prompt3.md，确定续跑任务 3 的缺口清单与约束。任务按优先级为：(1) 三角形加强 SDP 在 n=12、14 一般实例上的间隙闭合效果：上一轮只测了三角形 SDP 的耗时（n=12、14 比 Shor 慢 40–120 倍），未测其对一般实例认证间隙的闭合效果；需在 n=12、14 的若干一般实例（random / F4 / F5 等）上比较 L_shor(f*) 与 L_tri(f*) 给出的认证间隙，记录是否闭合或缩小、耗时。(2) 重启次数与成功率/耗时的定量关系：此前发现 n=12 上 2-flip 不够、20 次随机重启 + 1-flip 能恢复内层误差界，但只试了 20 次；需在几个 n=10–12 的难例上试不同重启次数（例如 0/1/5/10/20/40）与 1-flip/2-flip 组合，记录成功率、平均耗时和最终间隙，给出观察到的规律（仍只是数值观察）。(3) README 出处与条件核对：出处为 arXiv:2411.09190（Meijia Yang, Yong Xia, 2024），"A polynomially solvable case of unconstrained (-1,1)-quadratic fractional optimization"；当 rank(A)≤r_a、rank(B)≤r_b 且 A 对角元全非正、B 对角元全非负时，用加速 Newton–Dinkelbach 方法可在 O(n^{r_a+r_b+1} log² n) 求解。需把出处写进项目 references/notes（若无法写 memory/ 则写到 workspace 的 notes 文件并在回复中给出）；核对它与 F1（A=B=aaᵀ，对角元全正，等价数划分）和 F4（仅对角符号、满秩）的关系，说明为什么不矛盾；如时间允许，time-box 复现/模拟一小段加速 Newton–Dinkelbach 的思路做对照，做不到就写未做。(4) 整理：把新增结果写入研究日志与报告，并用简短中文总结实际工作、数据结果、失败或未达预期之处及剩余未做项。约束：只做小规模、可复现实验，实际运行并记录；未运行或未证明的内容不得写成已完成；不改动已通过验证的结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f3661bd8b747.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:08:43Z UTC / rec-7d1a7bfe2959f6e8 / research_note

Title: 文献出处 arXiv:2411.09190 与 F1/F4 关系核对

本轮从 next_prompt3.md 获得 README 说法的文献出处：arXiv:2411.09190（Meijia Yang, Yong Xia, 2024），"A polynomially solvable case of unconstrained (-1,1)-quadratic fractional optimization"。该文声称：当 rank(A)≤r_a、rank(B)≤r_b 且 A 对角元全非正、B 对角元全非负时，可用加速 Newton–Dinkelbach 方法在 O(n^{r_a+r_b+1} log² n) 求解。与既有实例族的关系核对：F1（A=B=aaᵀ，α=0，β=1）的对角元为 a_i²≥0，不满足 A 对角元全非正，且 F1 等价于数划分 min|aᵀx|（NP-难），因此不与该多项式可解条件矛盾；F4（仅对角元符号条件 A_ii≤0、B_ii≥0，非对角随机，满秩）不满足 rank(A)≤r_a、rank(B)≤r_b 的小秩条件，因此也不与该说法矛盾。本轮尚未把该出处写入 references/notes 或 workspace notes，也未做加速 Newton–Dinkelbach 的复现/模拟；该文献说法仍应作为外部背景，不得在未核对原文前当作本项目已验证结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f3661bd8b747.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:08:43Z UTC / rec-eff07a22bb45d57f / research_note

Title: 代码核查：run_tri_followup.py 与 run_n12_rank.py 的实现细节

本轮读取 workspace/run_tri_followup.py 与 workspace/run_n12_rank.py，核查现有实现。run_tri_followup.py：tri_constraints(X,n) 对每个三元组 i<j<k 加入四条三角形不等式 X_ij+X_jk+X_ik≥−1、X_ij−X_jk−X_ik≥−1、−X_ij+X_jk−X_ik≥−1、−X_ij−X_jk+X_ik≥−1；sdp_min(M,c,triangle) 求解 min tr(MX)+c s.t. X≽0、diag(X)=1（可选三角形约束）；sdp_min_aXa(a,triangle) 求解 min aᵀXa；gen_f4(n,seed) 生成 A_ii≤0、B_ii≥0 的满秩 F4 实例，β=max(1,−min_x xᵀBx+1)。Part A 对 F4 n=8 s=3 用 CLARABEL 默认、CLARABEL 收紧容差（tol_gap_abs=tol_gap_rel=tol_feas=1e−10）、SCS（eps=1e−9, max_iters=200000）重算 L_shor 与 L_tri，记录 status、tri_minus_F、tri_valid。Part B 在 F1 族比较 m_shor 与 m_tri：a=ones 且 n=4..10；随机非主导 a~U(0.5,3) 且 n=4,6,8,10；主导 a=(10,1,...,1) 且 n=4,6,8；并检查见证矩阵 X=(n/(n−1))I−(1/(n−1))J 在 n=5,7 的可行性；计算 gap_shor=(r²−m_shor)/(1+r²)²、gap_tri=(r²−m_tri)/(1+r²)²、tri_helps、tri_closes。Part C 测 n=10,12,14 的三角形 SDP 耗时。run_n12_rank.py：Part A 对 n=12,14 的 F1–F5 族记录 rank_A、rank_B、diag_A_min、diag_B_min、true_opt_f、f_of_ones、ones_optimal、d_min、D_max、sdp_bound_at_fstar、sdp_status、true_integrality_gap=−L(f*)、certified_gap=|L(f*)|/d_min；F1 另记 partition_residual、predicted_opt_f、prediction_matches；F2 另记 f_at_sign_a、sign_a_optimal。Part B 的 timing_block 在 λ=f* 处比较 ls1（local_search 1-flip）、ls2（local_search2：1-flip 与 2-flip 取最优，2-flip 增量矩阵 D2=d1[:,None]+d1[None,:]+8·outer(x,x)·M，对角置 inf）、ls1r（restarts_ls1：20 次随机重启+1-flip），记录耗时与 gap=g(x)−F_exact。注意：这两个脚本及 results_n12_rank.json 已存在；本轮仅读取代码，未重新运行，未产生新的数值结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f3661bd8b747.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:08:43Z UTC / rec-51a271b851cdfe38 / research_note

Title: 本轮执行状态与下一步技术目标

本轮执行状态：已读取 references/notes/next_prompt3.md、memory/research_log.md，列出 workspace 目录，并读取 workspace/run_tri_followup.py 与 workspace/run_n12_rank.py。本轮未运行新的数值实验，未产生新的迭代次数、耗时、重启成功率、n=12/14 三角形 SDP 间隙闭合数据或加速 Newton–Dinkelbach 对照数据，也未调用 verify_overall。已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）、Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）、命题 P 秩一 PSD Shor 精确性二分（final scope 已通过）、命题 Q 三角形不等式不能闭合秩一 PSD 实例认证间隙（final scope 已通过）。下一步技术目标：(1) 在 n=12、14 的 random/F4/F5 等一般实例上比较 L_shor(f*) 与 L_tri(f*) 的认证间隙，记录闭合/缩小幅度与耗时；(2) 在 n=10–12 难例上做重启次数 0/1/5/10/20/40 与 1-flip/2-flip 组合扫描，记录成功率、平均耗时、最终间隙；(3) 将 arXiv:2411.09190 出处写入 references/notes 或 workspace notes，并完成与 F1/F4 的条件核对；time-box 尝试加速 Newton–Dinkelbach 的小段对照，做不到则明确记为未做；(4) 将新增实测数据与失败记录写入研究日志和报告（研究模式下 memory/ 与 canonical 文件由 Moonshine 侧写入）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f3661bd8b747.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:10:47Z UTC / rec-0efeb23aacfa9b21 / research_note

Title: 嵌套重启实验：成功率单调化，ls2 比 ls1 更省重启但单次更贵

嵌套重启实验（workspace/run_restarts_nested.py，returncode 0，输出 workspace/results_restarts_nested.json）修正了上一轮“成功率随重启次数非单调”的抽样缺陷。方法：每个 trial 一次性抽取 40 个随机起点，再取前缀 R∈{0,1,5,10,20,40}，共 20 trials；在 λ=f* 处 F(λ)=0，故 gap=g(x)，成功判据 gap≤1e-6；比较 ls1（1-flip 贪心）与 ls2（1-flip 与 2-flip 取最优）。实例：H1_n10_s22（n=10，f*=-2.179074）、H2_n12_s11（n=12，f*=-12.628207）、H3_n12_s22（n=12，f*=-6.422050）。成功率（R=0,1,5,10,20,40）：H1 ls1 = 0.00,0.30,0.80,0.95,0.95,1.00，mean_gap = 2.361e-1,1.638e-1,4.579e-2,1.133e-2,1.133e-2,7.105e-15，mean_t = 0.039,0.083,0.214,0.369,0.699,1.383 ms；H1 ls2 = 1.00 全部 R，mean_gap=7.105e-15，mean_t=0.036,0.092,0.252,0.440,0.845,1.667 ms。H2 ls1 = 0.00,0.20,0.65,0.80,1.00,1.00，mean_gap=5.331,3.582,0.5002,0.1557,-1.421e-14,-1.421e-14，mean_t=0.020,0.068,0.230,0.433,0.839,1.623 ms；H2 ls2 = 0.00,0.80,1.00,1.00,1.00,1.00，mean_gap=5.331,1.066,-1.421e-14,...，mean_t=0.049,0.196,0.667,1.193,2.322,4.550 ms。H3 ls1 = 0.00,0.40,0.90,1.00,1.00,1.00，mean_gap=10.44,2.928,0.09083,-2.132e-14,...，mean_t=0.019,0.056,0.186,0.344,0.664,1.329 ms；H3 ls2 = 0.00,0.45,0.90,1.00,1.00,1.00，mean_gap=10.44,2.406,0.09083,-2.132e-14,...，mean_t=0.052,0.132,0.406,0.772,1.450,2.834 ms。结论（数值观察）：成功率按构造单调，上一轮 H1 ls1 的 R=10→1.00、R=20→0.90 反常确认为抽样伪影；ls2 比 ls1 更省重启（H2 上 ls2 在 R=5 达 1.00，ls1 需 R=20；H1 上 ls2 在 R=0 即成功），代价是单次调用约 1.5–3 倍；耗时近似线性于 R（ls1 约 0.025 ms/次，ls2 约 0.055 ms/次）；失败时停在局部极小值（gap 0.236/5.331/10.44），成功时 gap≈1e-14。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a320041ff209.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:10:47Z UTC / rec-275d0825fe273409 / failed_path

Title: 失败路径：朴素 zonotope 顶点枚举重构加速 Newton–Dinkelbach 失败

目标：对 arXiv:2411.09190 的加速 Newton–Dinkelbach 低秩内层求解思路做 time-box 重构/模拟（明确声明：这是对论文思路的重构，不是验证性复现；本环境不能联网，未读原文）。重构思路：若 rank(A)≤r_a、rank(B)≤r_b，写 A=Σ_{i≤r_a}λ_i u_i u_i^T、B=Σ_{j≤r_b}μ_j v_j v_j^T，则 x^T A x 与 x^T B x 只通过 y=Mx∈ℝ^d（d=r_a+r_b）依赖 x；Y={Mx:x∈{-1,1}^n} 含于 zonotope Z={Σ t_k m_k:t∈[-1,1]^n}，Z 的顶点为 {Mx:x=sign(M^T c)}，共 O(n^{d-1}) 个，可由 n 个超平面 {m_k^T y=0} 在 ℝ^d 中的排列枚举。测试问题：Z 的顶点集是否包含 Dinkelbach 内层问题 G_λ(x)=x^T(A−λB)x+α−λβ 的全局极小点？实现与运行：workspace/run_lowrank_sim.py（returncode 0，输出 workspace/results_lowrank_sim.json），36 个实例（n=8,10,12 × 3 trials × 4 族，rng seed 2024）：T1 rank(A)=rank(B)=1、A_ii≤0、B_ii≥0；T2 rank(A)=1、rank(B)=2；T3 rank(A)=2、rank(B)=1；T4 对照 A_ii>0（违反论文对角条件）。结果：T1 内层匹配 4/9、Dinkelbach 精确 4/9、max_gap=3.047e+01；T2 3/9、3/9、max_gap=5.678e+01；T3 9/9、9/9、max_gap=9.948e-14；T4 0/9、1/9、max_gap=9.128e-01。候选数：d=2 为 2n（16/20/24），d=3 理论 n²−n+2（58/92/134），部分实例少 2 个（56/58、90/92、130/134、132/134）。结论：朴素的“zonotope 顶点枚举”重构失败——即使在满足论文全部假设的 T1 上也只有 4/9 成功，T2 为 3/9，T4 为 0/9；只有 T3 9/9 精确。因此不能声称复现了论文的加速方法；论文必然使用了比“枚举 Z 的顶点”更强的机制（例如在 y 空间做非凸二次规划的分支/动态规划，或利用对角符号条件把内层问题化为凸问题）。该负面结果不构成对论文的反例，因为重构并非论文算法本身。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a320041ff209.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:10:47Z UTC / rec-e72ae8de530912a1 / research_note

Title: 诊断脚本 diag_lowrank.py 首次运行维度错误，修正版未运行

为诊断朴素 zonotope 顶点枚举为何在 T1/T2 失败，写入 workspace/diag_lowrank.py：对每个实例在 λ=f* 处检查精确内层极小点 x*（argmin_{x∈{-1,1}^n} G_λ(x)）是否落在候选集 {Mx:x=sign(M^T c)} 中；并用最小二乘从随机 x 恢复 G_λ(x)=Σ_k d_k (m_k^T x)^2+const 的约化 Hessian 特征值 d_k，标记是否不定（min d_k<−1e-9 且 max d_k>1e-9）。首次运行 returncode=1，报 ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0 ... (size 8 is different from 2)，位置在 Amat = np.array([[float((M[:, k] @ x) ** 2) for k in range(d)] for x in Xs])；原因是 M 形状为 (d,n)，行索引应为 M[k] 而非 M[:,k]。已修正并重写文件（3665 字节），但修正版尚未运行，因此没有 workspace/results_lowrank_diag.json，也没有“内层二次型不定导致顶点枚举失效”的数值证据；该解释目前只是假设，不是已验证结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a320041ff209.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:10:47Z UTC / rec-9ff42ae69d8f2cb8 / research_note

Title: 文献出处 arXiv:2411.09190 与 F1/F2/F4/F5 条件核对（未独立核实）

文献出处核对（来自 references/notes/next_prompt3.md，本环境不能联网，未独立核实原文）：arXiv:2411.09190（Meijia Yang, Yong Xia, 2024），"A polynomially solvable case of unconstrained (-1,1)-quadratic fractional optimization" 声称：当 rank(A)≤r_a、rank(B)≤r_b 且 A 对角元全非正、B 对角元全非负时，可用加速 Newton–Dinkelbach 方法在 O(n^{r_a+r_b+1} log² n) 求解。本轮未把该出处写入 references/notes 或 workspace notes 文件。与既有实例族的关系核对：F1（A=B=aa^T，α=0，β=1）秩条件满足（r_a=r_b=1），但 A_ii=a_i²>0，违反“A 对角元全非正”，在论文假设之外，且 F1 等价于数划分 min|a^T x|（NP-难），不矛盾；F4（仅对角元符号 A_ii≤0、B_ii≥0，非对角随机，满秩）对角符号满足但 rank(A)=rank(B)=n，不满足固定小秩条件，不矛盾；F5（rank(A)=rank(B)=2）中 A=U diag(1,−1)U^T 的对角元 u_{i1}²−u_{i2}² 有正有负，违反 A 对角元全非正；F2（A=−aa^T，B=aa^T）同时满足论文全部假设（r_a=r_b=1，A_ii=−a_i²≤0，B_ii=a_i²≥0），而实测正是易解：n=6,8,10 共 6/6 与 n=12,14 共 4/4 均 sign_a_optimal=True、ones_optimal=True、L(f*)≈0（Shor 松弛精确），与论文结论一致。本项目已通过 intermediate 验证的符号条件引理（A_ij≤0、B_ij≥0 非对角，1^T A 1+α≥0 ⇒ x=1 最优）是关于非对角符号的充分条件，与论文的对角符号条件不同，二者不冲突。本轮 T1 族 4/9 的负面结果不构成对论文的反例，因为重构只是“枚举 zonotope 顶点”，并非论文算法本身。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a320041ff209.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:10:47Z UTC / rec-9593c890a2d2594b / research_note

Title: 本轮验证状态、文件写入与剩余未做项

本轮执行状态与剩余未做项。本轮没有新定理或新证明，未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）、Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）、命题 P 秩一 PSD Shor 精确性二分（final scope 已通过）、命题 Q 三角形不等式不能闭合秩一 PSD 实例认证间隙（final scope 已通过）。本轮新增落盘：workspace/results_restarts_nested.json、workspace/results_lowrank_sim.json；新脚本 workspace/run_lowrank_sim.py、workspace/diag_lowrank.py（后者修正版未运行）。研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入；未改动任何已通过验证的结论。剩余未做项：(1) 运行修正后的 workspace/diag_lowrank.py，取得“内层二次型不定 ⇒ 顶点枚举失效”的数值证据（当前仅为假设）；(2) 写 references/notes 或 workspace notes 文件，记录 arXiv:2411.09190 出处与 F1/F2/F4/F5 条件核对；(3) 三角形 SDP 在 F5 上不闭合的理论解释（目前仅记录现象），以及该行 optimal_inaccurate 的高精度复核；(4) 研究日志与报告的最终写入需 Moonshine 侧完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a320041ff209.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-e03717558794aa08 / counterexample

Title: 反例：内层二次型不定并不导致 zonotope 顶点枚举失效

反例/证伪：上一轮提出的假设「在 λ=f*<0 处 Dinkelbach 内层二次型 G_λ(x)=x^T(A−λB)x+α−λβ 在 y=Mx 空间不定，故其在 zonotope Z 上的最小值不在顶点，导致候选集漏掉真正内层极小点」被 workspace/diag_lowrank.py 的实际运行（returncode 0，输出 workspace/results_lowrank_diag.json）证伪。该脚本对 run_lowrank_sim.py 的 36 个实例（n=8,10,12 × 3 trials × T1–T4）在 λ=f* 处检查精确内层极小点 x* 是否落在候选集 {Mx: x=sign(M^T c)} 中，并用最小二乘拟合 G_λ(x)=Σ_k d_k (m_k^T x)^2+const 的约化 Hessian 系数 d_k。结果：T1（rank(A)=rank(B)=1, A_ii≤0, B_ii≥0）x*_in_cand=4/9、indefinite=9/9、max_inner_gap=9.987e+01；T2（rank(A)=1, rank(B)=2）3/9、9/9、2.501e+02；T3（rank(A)=2, rank(B)=1）9/9、9/9、8.527e−14；T4（对照 A_ii>0）1/9、indefinite=4/9、max_inner_gap=2.958e+01。关键反例：T3 全部 9/9 为不定（如 dvec=[−1,−1,15.78]）却 9/9 成功；T4 有 5/9 为定（如 dvec=[1,0.94]）却失败。因此「不定」既不充分也不必要，原假设作废。此前 diag_lowrank.py 的矩阵索引错误（M[:,k] 应为 M[k]）已修正并成功运行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-7df7d4fe0a78780a / research_note

Title: zonotope 几何诊断：顶点集失效的修正机制

zonotope 几何诊断与修正机制（workspace/diag_zonotope.py，returncode 0，输出 workspace/results_zonotope_diag.json）。对 36 个实例（n=8,10,12 × 3 trials × T1–T4）计算 Y={Mx:x∈{−1,1}^n} 的凸包 Z=conv(Y)，记录 |Y|=2^n、顶点数 |V|、边数 |E|、面数，并精确求 q(y)=Σ_k d_k y_k^2 在顶点、边内部、三角形面内部的最小值。几何规模：d=2 时 |V|=16/20/24（n=8/10/12），|E|=16/20/24；d=3 时 |V|=58/92/134，|E|=168/270/396。汇总：T1 y* 是顶点 4/9，连续极小点位于边内部 9/9，max_vertex_gap=99.87，max_cont_gap=−1.165；T2 y* 是顶点 3/9，连续极小点位于面内部 7/9、边内部 2/9，max_vertex_gap=250.1，max_cont_gap=−2.283；T3 y* 是顶点 9/9，连续极小点位于边内部 8/9、顶点 1/9，max_vertex_gap=0.000，max_cont_gap=0.000；T4 y* 是顶点 1/9，连续极小点位于边内部 9/9，max_vertex_gap=29.58，max_cont_gap=+23.38（注意 q_cont 仅取顶点/边/面内部，d=2 未检查多边形内部）。修正后的机制（观察，非定理）：离散局部极小点 x 满足一阶条件 x_i·Σ_{j≠i} Q_ij x_j ≤ 0（Q=A−λB 的非对角部分符号条件），而 zonotope 顶点对应 x=sign(M^T c)（对 M 行的线性泛函符号模式）；两者不同，故局部（从而全局）极小点不必是 Z 的顶点。T3 之所以 9/9 成功，是因为其 Q 在 y 空间为 −y_1^2−y_2^2−λ y_3^2，λ<0 时前两项主导，极小点被推到顶点。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-b1f39284a2a21c98 / failed_path

Title: 失败路径：手工 n=4 反例构造无效

失败路径：手工构造的 n=4 反例无效。目标是为「zonotope 顶点集漏掉 Dinkelbach 内层极小点」构造精确反例。在 workspace/verify_zonotope_theorem.py Part A 中取 n=4、u=(1,1,1,1)、v=(1,2,3,4)、A=−uu^T、B=vv^T、α=0、β=1，精确计算得 f*=−4/5，在 x=(−1,−1,−1,1) 与 (1,1,1,−1) 处取到；|vertices of Z|=8；min G_{f*} over {−1,1}^4 = −4/5，over vertices = −4/5，vertex_gap=0；用顶点候选集运行 Dinkelbach 得 final f=−0.800000（gap 0），2 步收敛；rank(A)=rank(B)=1，A_ii=−1，B_ii=1,4,9,16，den_min=1。因此该实例不是反例，手工构造无效。教训：需要在小整数数据上系统搜索真正的 vertex_gap>0 实例。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-d66dd59f8d2c8ca8 / failed_path

Title: 失败路径：Lemma S 测试设计错误（α=10 不足以保证 f*>0）

失败路径：Lemma S 的测试设计错误。目标是用 A=−uu^T、B=vv^T、α=10、β=1 构造 Q=A−λB 负半定的凹情形以检验「凹 ⇒ 顶点集含极小点」。实测 f* 仍为负（如 n=8 t=0 得 f*=−28.2354），于是 Q=−uu^T−f* vv^T=−uu^T+28.24 vv^T 为不定（dvec=[−1,+28.24]），12 个实例只有 1 个 concave，in_cand=8/12，max_inner_gap=9.733e+01。正确条件：要使 Q⪯0 需 f*>0，而 f*>0 需 α>max_x (u^T x)^2=(Σ|u_i|)^2。该失败是测试设计错误，不构成对 Lemma S 的反驳。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-8784525a1132fb82 / research_note

Title: 凸情形与 T1–T4 统计：凸情形顶点集全部失败

凸情形与 T1–T4 统计（workspace/verify_zonotope_theorem.py Part C–D，输出 workspace/results_zonotope_theorem.json）。Part C 凸情形：取 A=+uu^T、B=vv^T、α=−10、β=1，12/12 实例为 convex，in_cand=0/12，max_inner_gap=1.195e+02，即凸情形下顶点候选集全部失败，符合预期。Part D 对 T1–T4 各 20 个实例（n=8,10，各 10 trials，rng seed 4242）统计：T1 in_cand=15/20、T2=10/20、T3=18/20、T4=3/20；concave=0/20，convex=7/20（仅 T4）；max_gap 分别为 T1 4.746e+01、T2 2.176e+01、T3 3.090e+00、T4 3.179e+01。观察：凸情形顶点集失效；T3 最常成功，T4 很少成功。以上为数值观察，未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-ce5a491fa0d107f0 / research_note

Title: 候选命题 R：凹情形下 zonotope 顶点集充分性（未验证）

候选命题 R（凹情形顶点集充分性，尚未经 verify_overall，仅陈述与证明草图）。设 A、B 对称，α,β∈ℝ，den(x)=x^T B x+β>0 对一切 x∈{−1,1}^n，f*=min_x f(x)，Q=A−f*B。若 Q 在 M 的行空间上负半定（即 q(y)=y^T D y 凹），则 min_{x∈{−1,1}^n} G_{f*}(x) = min_{v∈vert(Z)} G_{f*}(v)，其中 Z=conv{Mx:x∈{−1,1}^n}。证明思路：Z 是多胞体，vert(Z)⊆{Mx}（因 Z=conv{Mx} 且 Mx 有限）；q 凹 ⇒ 对任意 y=Σλ_i v_i（v_i∈vert(Z)，λ_i≥0，Σλ_i=1）有 q(y)≥Σλ_i q(v_i)≥min_i q(v_i)，故 q 在 Z 上的最小值在顶点取到；又 {Mx}⊆Z 给出反向不等式。注：该命题只说明「凹 ⇒ 顶点集够用」，不说明「不定 ⇒ 顶点集失效」（T3 已证伪后者）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-9a7cba046db68f2e / research_note

Title: verify_zonotope_fix.py 已写未运行与下一步技术目标

修正脚本 workspace/verify_zonotope_fix.py 已写入（6367 字节）但本轮未运行，因此没有真正的反例实例，也没有 Lemma S 的数值确认。Part 1 计划在 n=4,6 上随机搜索小整数 (u,v)（u,v∈[−3,3]，4000 trials，rng seed 20240607），取 A=−uu^T、B=vv^T、α=0、β=1，寻找满足 vertex_gap>1e−9 的「顶点集漏掉离散极小点」反例，输出 u、v、f*、x*、vertex_gap、|V|、den_min。Part 2 计划正确构造凹情形：取 α=(Σ|u_i|)^2+5 强制 f*>0，使 Q=−uu^T−f* vv^T⪯0，在 n=8,10 各 8 trials（rng seed 31337）检验 Lemma S（nsd、in_vertex_set、vertex_gap），并计算 Q 在 span{u,v} 上的限制特征值。下一步技术目标：(1) 运行 python workspace/verify_zonotope_fix.py，检查 Part 1 是否找到 vertex_gap>0 的真反例；若 4000 次搜索仍找不到，需换族或提高 n，并排查 candidates_d2/d3 枚举代码（candidates_d3 使用 eps=1e−3 扰动，可能漏掉顶点）；(2) 检查 Part 2 的 nsd 是否 16/16、vertex_gap 是否约 1e−14，以确认 Lemma S；(3) 若 Part 1 找到反例，将命题 R 与反例一起提交 verify_overall(scope="final")；(4) 将 results_lowrank_diag.json、results_zonotope_diag.json、results_zonotope_theorem.json 与失败记录写入研究日志（研究模式下 memory/ 由 Moonshine 侧写入）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:13:51Z UTC / rec-77b9574c44172bcd / research_note

Title: 本轮验证状态：无新验证，既有结论不变

本轮验证状态：本轮没有新定理或新证明，未调用 verify_overall。已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）、Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）、命题 P 秩一 PSD Shor 精确性二分（final scope 已通过）、命题 Q 三角形不等式不能闭合秩一 PSD 实例认证间隙（final scope 已通过）。候选命题 R 尚未验证，不得作为已验证结论引用。

Source refs:
- `sessions/session-30f7b2b392/turns/round-a331fcdf11fa.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:16:11Z UTC / rec-201551c8c45854b2 / counterexample

Title: 数值反例：zonotope 顶点集漏掉 Dinkelbach 内层极小点（n=4 三个实例）

反例（数值，n=4）反驳命题：对 rank-1 实例 A=-uu^T, B=vv^T, α=0, β=1，令 M=[u;v]，Z=conv{Mx:x∈{-1,1}^n}，则 Z 的顶点集包含 Dinkelbach 内层问题 G_{f*}(x)=x^T(A-f*B)x+α-f*β 的全局极小点。独立复核 check_zonotope_ce.py 用 sign-pattern 枚举 {Mx:x=sign(M^T c)}（200001 个方向，d=2，不用 ConvexHull）得到 3 个真反例：(1) u=[-2,0,3,-1], v=[2,-2,-1,3], f*=-4, x*=[1,-1,1,-1], y*=Mx*=[2,0] 不是顶点，g_exact=0, g_vertex=4, gap=4, |V|=8, Q 在 span{u,v} 上特征值 [-29.728,87.728]（不定）；(2) u=[-1,1,2,1], v=[2,-1,-1,-2], f*=-1.8, x*=[-1,-1,-1,-1], y*=[-3,2] 不是顶点，g_exact=0, g_vertex=8, gap=8, |V|=6, 特征值 [-12.249,23.249]；(3) u=[3,3,-2,2], v=[0,-1,-2,1], f*=-36, x*=[1,1,-1,-1], y*=[6,0] 不是顶点，g_exact=0, g_vertex=80, gap=80, |V|=8, 特征值 [-67.188,257.188]。三例均 rank(A)=rank(B)=1、A_ii=-u_i^2≤0、B_ii=v_i^2≥0、den_min>0；gap>0 表示 min_{x:Mx∈vert(Z)} G_{f*}(x) > min_x G_{f*}(x)=0。范围：数值反例，n=4；精确有理数复核脚本 check_zonotope_ce_exact.py 已写未运行。另 3 个由 verify_zonotope_fix.py 报出的候选在独立复核中 gap=0，为 ConvexHull 重复像导致的假阳性。

Source refs:
- `sessions/session-30f7b2b392/turns/round-2f8c4a44610d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:16:11Z UTC / rec-d2837ec49c823d38 / verification

Title: 独立复核 check_zonotope_ce.py：6 个候选中仅 3 个为真反例，ConvexHull 重复像导致 3 个假阳性

独立复核 check_zonotope_ce.py（returncode 0，输出 workspace/results_zonotope_ce_check.json）检查 verify_zonotope_fix.py 报出的 6 个 n=4 候选反例。方法：不用 ConvexHull，按 {Mx:x=sign(M^T c)} 在 200001 个方向 c 上枚举 Z 的顶点像，再对所有满足 Mx∈vert(Z) 的 x 取 min G_{f*}。结果：6/6 的 Q 在 span{u,v} 上不定；y*_is_vertex 仅 1/6 为 True（u=[-3,0,-1,0],v=[-1,2,2,-2]）；gap>0 仅 3/6（4,8,80），其余 3 个 gap=0；summary: all_y_star_not_vertex=False, all_gap_positive=False, all_indefinite=True, min_gap=0, max_gap=80。结论：verify_zonotope_fix.py 的 6 个候选中只有 3 个是真反例；另外 3 个是假阳性，原因是 scipy ConvexHull 在多个 x 映射到同一 y=Mx 时只保留一个代表，导致 vertex_x_set 漏掉 x_best 或漏掉同像的其他 x，从而高估 g_vertex。该复核是数值检查，不是 verify_overall 形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-2f8c4a44610d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:16:11Z UTC / rec-acbd18bf0cc931a5 / verification

Title: 数值审计 Lemma S：凹情形 16/16 nsd、16/16 顶点集包含极小点、max_vertex_gap=5.684e-14

数值审计 Lemma S（verify_zonotope_fix.py Part 2，returncode 0，输出 workspace/results_zonotope_fix.json）：取 A=-uu^T, B=vv^T, α=(Σ|u_i|)^2+5, β=1，u,v~N(0,1)，n=8,10 各 8 trials。结果：f*>0 全部（0.2373–2.4349）；Q=A-f*B 在 span{u,v} 上负半定 16/16（限制特征值全负，如 n=8 t=0 [-6.791,-1.953]，n=10 t=1 [-17.243,-6.577]）；离散极小点 x* 落在 Z 的顶点像集 16/16；max_vertex_gap=5.684e-14。结论：数值上支持 Lemma S（Q 在 M 行空间负半定 ⇒ min_{x∈{-1,1}^n} G_{f*}(x)=min_{v∈vert(Z)} G_{f*}(v)），即候选命题 R 的凹情形充分性；这是数值审计，不是形式验证，未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-2f8c4a44610d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:16:11Z UTC / rec-a01c495492562f01 / failed_path

Title: 失败路径：ConvexHull 顶点提取因重复像产生 3/6 假反例

失败路径：verify_zonotope_fix.py 的 vertex_x_set 用 scipy.spatial.ConvexHull(Y).vertices 提取顶点对应的 x 索引，当多个 x∈{-1,1}^n 映射到同一 y=Mx 时 ConvexHull 只保留一个代表，导致 x_best 可能不在 vx 中，且 g_vert 只对 vx 中的 x 取最小、漏掉同像的其他 x。结果在 6 个候选中产生 3 个假反例：u=[3,0,2,0],v=[0,2,2,-3]；u=[0,1,2,0],v=[2,-1,2,-2]；u=[-3,0,-1,0],v=[-1,2,2,-2]（独立复核 gap=0，第三个 y* 本身是顶点）。教训：顶点集应按 y 点集合处理，并对所有满足 Mx∈vert(Z) 的 x 取最小，不能只对 hull 顶点索引取最小。

Source refs:
- `sessions/session-30f7b2b392/turns/round-2f8c4a44610d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:16:11Z UTC / rec-273009afa19231b6 / research_note

Title: 精确有理数复核脚本 check_zonotope_ce_exact.py 已写未运行

精确有理数复核脚本 workspace/check_zonotope_ce_exact.py 已写入但本轮未运行。目的：用 fractions.Fraction 精确计算 6 个 n=4 候选的 f*、Z 的精确顶点集（d=2 时用支撑函数 h_Z(c)=Σ|m_k^T c| 与 sign patterns 枚举并验证唯一极大化）、精确 G_{f*} 与 gap、以及 Q 在 span{u,v} 上的限制特征值，以最终判定哪些是真正反例。当前已落盘 workspace/results_zonotope_fix.json 与 workspace/results_zonotope_ce_check.json；尚无 results_zonotope_ce_exact.json。本轮未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate）、Theorem A（final）、命题 P（final）、命题 Q（final）。下一步：运行 check_zonotope_ce_exact.py 确认 3 个真反例；若确认，记录反例并考虑将候选命题 R（凹情形顶点集充分性）与反例一起提交 verify_overall(scope='final')。

Source refs:
- `sessions/session-30f7b2b392/turns/round-2f8c4a44610d.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:20:03Z UTC / rec-b2a952c98c3801bd / counterexample

Title: 精确有理数反例确认：n=4 实例上 zonotope 顶点集漏掉 Dinkelbach 内层极小点（gap=100，受限 Dinkelbach 差 10）

精确有理数反例确认（workspace/verify_zonotope_prop.py，returncode 0，输出 workspace/results_zonotope_prop.json，全部用 fractions.Fraction 精确算术）：取 n=4，u=(3,0,2,0)ᵀ，v=(0,2,2,−3)ᵀ，A=−uuᵀ，B=vvᵀ，α=0，β=1，M 为以 uᵀ、vᵀ 为两行的 2×4 矩阵，Z=conv{Mx:x∈{−1,1}⁴}⊂ℝ²。该实例反驳「枚举 zonotope 顶点可解 Dinkelbach 内层问题」的朴素低秩重构，且满足文献 arXiv:2411.09190 的结构假设。精确结果：(a) rank(A)=rank(B)=1；A_ii=−u_i²∈{−9,0,−4,0}≤0；B_ii=v_i²∈{0,4,4,9}≥0；den(x)=(vᵀx)²+1≥1>0。(b) f*=−25/2，极小点恰为 x=(1,1,1,1) 与 (−1,−1,−1,−1)（uᵀx∈{±5,±1}，|uᵀx|=5 时 min(vᵀx)²=1）。(c) V(Z)={(5,7),(5,−3),(1,−7),(−5,−7),(−5,3),(−1,7)}，恰 6 个顶点（m₁=(3,0), m₂=(0,2), m₃=(2,2), m₄=(0,−3)；直线 m_k·c=0 为 c₁=0、c₂=0、c₁+c₂=0 三条，分 ℝ² 为 6 个锥，y(c)=Σ sign(m_k·c)m_k）。(d) y*=Mx*=(−5,−1)∉V(Z)（M(1,1,1,1)=(5,1) 亦不在 V(Z)）。(e) min_x G_{f*}(x)=0，而 min{G_{f*}(x):Mx∈V(Z)}=100；6 个顶点像原像的 G_{f*} 值为 600,600,624,624,100,100（对应 x=(1,1,1,−1),(−1,−1,−1,1),(1,−1,−1,1),(−1,1,1,−1),(1,−1,1,1),(−1,1,−1,−1)）。(f) min{f(x):Mx∈V(Z)}=−5/2=f*+10（restricted_gap=10）；以顶点像原像为候选集的 Dinkelbach 从 λ₀=f(1,1,1,1)=−25/2 出发得轨迹 (−25/2, −5/2, −5/2, …)，停在错误值 −5/2。(g) Q=D_A−f*D_B=−uuᵀ+(25/2)vvᵀ 不定：vᵀQv=−16+(25/2)·289=3596.5>0，取 w=u−(4/17)v 得 vᵀw=0、uᵀw=205/17，故 wᵀQw=−(205/17)²<0，说明凹性假设 Q⪯0 在此实例确实不成立。脚本输出 a_ok=b_ok=c_ok=d_ok=e_ok=f_ok=ALL_OK=True。另：workspace 目录列表显示 results_zonotope_ce_exact.json 已存在；提交给 verify_overall 的命题文本称 check_zonotope_ce_exact.py 在 n=4 上找到 6 个同类精确反例（n_genuine_counterexamples=6，all_indefinite=True），本实例为其中第一个。范围：数值/精确有理数反例，n=4；不构成对 arXiv:2411.09190 的反例，只反驳「枚举 Z 的顶点」这一朴素内层重构。

Source refs:
- `sessions/session-30f7b2b392/turns/round-480067b1a9fc.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:20:03Z UTC / rec-f511cf9d141ec6a2 / research_note

Title: 脚本调试：顶点采样方向落在超平面上导致断言失败；f_restricted 预期值 −1/2 错误（实为 −5/2）

verify_zonotope_prop.py 调试记录（两次失败后通过）：(1) 首次运行 returncode=1，AssertionError 位于 vertices_of_Z 的 assert all(t != 0 for t in s)，触发方向 (a,b)=(1,−1) 给出 s=[3,−2,0,3]——因 m₃=(2,2) 与 (1,−1) 正交，该方向落在直线 c₁+c₂=0 上，不是锥内部方向。修正：把采样方向改为 8 个 (1,2),(2,1),(1,−2),(2,−1),(−1,2),(−2,1),(−1,−2),(−2,−1)，保证四个内积均非零。(2) 第二次运行 returncode=0，a_ok..e_ok 均 True，但 f_ok=False：脚本预期 f_restricted=−1/2，实测 f_restricted=−5/2（顶点像原像中 f 的最小值在 x=(1,−1,1,1) 与 (−1,1,−1,−1) 处取到，f=−25/10=−5/2；−1/2 只是 x=(1,1,1,−1) 等点的值）。修正：把 f_ok 改为 f_restricted==−5/2 且 f_restricted−f_star==10，并新增 restricted_gap 字段。(3) 第三次运行 returncode=0，ALL_OK=True，输出 f*=−25/2、V(Z) 6 点、y*=(−5,−1)、g_exact=0、g_vertex=100、f_restricted=−5/2、restricted_gap=10、traj=['−25/2','−5/2','−5/2']，写入 workspace/results_zonotope_prop.json。教训：zonotope 顶点枚举的采样方向必须避开超平面 m_k·c=0；受限候选集的最优 f 是 −5/2 而非 −1/2。

Source refs:
- `sessions/session-30f7b2b392/turns/round-480067b1a9fc.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:20:03Z UTC / rec-9e589807ff35f866 / research_note

Title: 提交 verify_overall(scope="final") 审查命题 R（凹情形充分性 + 精确反例）；当前上下文工具返回被截断，未记录判定

本轮对候选命题 R（低秩分式二次规划内层问题的 zonotope 顶点枚举：凹情形充分性与反例）提交 verify_overall(scope="final")。提交内容分两部分。Part I（Lemma S，凹情形充分性）：设 n,d≥1，M∈ℝ^{d×n}，D_A,D_B∈ℝ^{d×d} 对称，A=MᵀD_A M，B=MᵀD_B M，α,β∈ℝ，den(x)=xᵀBx+β>0 于 {−1,1}ⁿ，f*=min_x f(x)，Q=D_A−f*D_B，Z=conv{Mx}⊂ℝ^d，V(Z) 为顶点集；若 Q⪯0 则 min_{x∈{−1,1}ⁿ} G_{f*}(x)=min_{v∈V(Z)}[vᵀQv+α−f*β]。证明思路：G_{f*}(x)=q(Mx)+c，q(y)=yᵀQy 凹，c=α−f*β；V(Z)⊆Y={Mx}（凸包的顶点必属于生成集）；Z=conv(V(Z)) 且 q 凹 ⇒ min_{y∈Z}q(y)=min_{v∈V(Z)}q(v)；再由 Y⊆Z 与 V(Z)⊆Y 得 min_{y∈Y}q(y)=min_{v∈V(Z)}q(v)。Part II（假设 Q⪯0 不可去）：n=4，u=(3,0,2,0)ᵀ，v=(0,2,2,−3)ᵀ，A=−uuᵀ，B=vvᵀ，α=0，β=1 的精确反例，断言 (a)–(g) 见本 turn 的 counterexample 记录（rank 1、对角符号满足、f*=−25/2、V(Z) 6 点、y*∉V(Z)、g_exact=0 vs g_vertex=100、f_restricted=−5/2 差 10、Q 不定）。提交时附带的精确有理数证据为 workspace/verify_zonotope_prop.py 的 ALL_OK=True 输出与 workspace/results_zonotope_prop.json。注意：当前上下文中 verify_overall 的工具返回被截断，未显示 passed/overall_verdict，因此本轮不记录最终验证结论，也不创建 project_result；命题 R 仍为待验证状态，不得作为已验证结论引用。已通过验证的结果保持不变：符号条件引理（intermediate）、Theorem A（final）、命题 P（final）、命题 Q（final）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-480067b1a9fc.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:23:00Z UTC / rec-9ace3c4d464794a8 / verification

Title: 最终验证通过：命题 R 三维全部 correct（修复 Part II (g) 的 Q 与 A−f*B 混同后）

对命题 R（Part I Lemma S 凹情形顶点充分性 + Part II n=4 精确反例）重新提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，reviewed_at=2026-12-28T20:22:20Z，repair_targets=[]。

【上一轮失败的唯一缺陷与修复】上一轮 final 提交失败于 Part II (g)：把按定义得到的 2×2 矩阵 Q = D_A − f*D_B 与 4×4 矩阵 A − f*B = MᵀQM 混同（用 4 维向量 v、w 计算 Q 的二次型，且同时把 D_A 写成 −uuᵀ（4×4）与 diag(−1,0)（2×2））。本轮修复：直接按定义算 Q = diag(−1,0) − (−25/2)·diag(0,1) = diag(−1, 25/2)，用 e₁ᵀQe₁ = −1 < 0、e₂ᵀQe₂ = 25/2 > 0 判不定；4 维计算明确标注对象为 A − f*B = MᵀQM = −uuᵀ + (25/2)vvᵀ，其中 uᵀu=13、uᵀv=4、vᵀv=17，vᵀ(A−f*B)v = −16 + (25/2)(289) = 3596.5 > 0，w = u − (4/17)v 满足 uᵀw = 205/17、vᵀw = 0，故 wᵀ(A−f*B)w = −(205/17)² < 0；并说明由「Q ⪯ 0 ⇒ MᵀQM ⪯ 0」的逆否命题同样得到 Q 不定。上一轮评审未质疑 Part I 与 Part II (a)–(f)。

【三维评审结果】assumption 维度通过（assumption-usage-reviewer，confidence 0.95，verdict=correct，error_count=0）：Part I 使用了分解、对称性、分母正性与 D'_A − f'*D'_B ⪯ 0 以得到凹性与顶点归约；Part II 验证了结构假设、分母正性、极小点、顶点集、受限最小值、Dinkelbach 行为以及该实例上负半定假设的失效。computation 维度通过（calculation-consistency-reviewer，confidence 0.99，verdict=correct，error_count=0）：Part I 与 Part II 的全部算术、代数变换、代入、求值、符号检查与定量断言均独立复核一致，顶点集、函数值、Dinkelbach 迭代与不定性见证均自洽。logic 维度通过（logical-chain-reviewer，confidence 1.00，verdict=correct，error_count=0）：Part I 用凹性与顶点表示正确证明等式；Part II (a)–(g) 正确建立反例，包括修复后的 Q 与 A−f*B 处理。

【支撑证据】workspace/verify_zonotope_prop.py（fractions.Fraction 精确有理数）返回 ALL_OK=True，确认 (a)–(f)：f*=−25/2、V(Z) 6 点、y*=(−5,−1)、g_exact=0、g_vertex=100、f_restricted=−5/2、restricted_gap=10、轨迹 [−25/2, −5/2, −5/2]；输出 workspace/results_zonotope_prop.json。

Source refs:
- `sessions/session-30f7b2b392/turns/round-d8f27e758c73.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:23:00Z UTC / rec-3d28ce8793df6569 / project_result

Title: 项目最终结果：命题 R 低秩分式二次规划 zonotope 顶点枚举的凹情形充分性与反例（最终验证通过）

项目最终结果命题 R（低秩分式二次规划内层问题的 zonotope 顶点枚举：凹情形充分性与反例）已通过 verify_overall(scope="final")（2026-12-28T20:22:20Z，passed=true，overall_verdict=correct，assumption 0.95 / computation 0.99 / logic 1.00 三维全部 correct，repair_targets=[]）。

【设定】n=4，u=(3,0,2,0)ᵀ，v=(0,2,2,−3)ᵀ，A=−uuᵀ，B=vvᵀ，α=0，β=1；M=[uᵀ; vᵀ]∈ℝ^{2×4}，D_A=diag(−1,0)，D_B=diag(0,1)，故 A=MᵀD_A M、B=MᵀD_B M。对 x∈{−1,1}⁴：num(x)=xᵀAx+α，den(x)=xᵀBx+β，f(x)=num/den，f*=min_x f(x)，G_λ(x)=num(x)−λ·den(x)。Y={Mx:x∈{−1,1}⁴}，Z=conv(Y)⊆ℝ²，V(Z) 为 Z 的顶点集，R(λ)=min{G_λ(x):Mx∈V(Z)}。

【Part I（Lemma S，凹情形充分性）】设 m≥1，A′、B′ 为实对称 m×m，α′,β′∈ℝ，den′(x)=xᵀB′x+β′>0 对一切 x∈{−1,1}^m，f′(x)=(xᵀA′x+α′)/den′(x)，f′*=min f′，G′_λ(x)=xᵀA′x+α′−λ·den′(x)。若存在 d≥1、M′∈ℝ^{d×m} 与对称 D′_A,D′_B∈ℝ^{d×d} 使 A′=M′ᵀD′_A M′、B′=M′ᵀD′_B M′，且 D′_A−f′*D′_B ⪯ 0，则 min_{x∈{−1,1}^m} G′_{f′*}(x) = min{G′_{f′*}(x):M′x∈V(Z′)}，其中 Z′=conv{M′x}。

【Part II（反例）】(a) rank(A)=rank(B)=1；A_ii=−u_i²≤0，B_ii=v_i²≥0；den(x)=(vᵀx)²+1≥1>0。(b) f*=−25/2，极小点恰为 x=(1,1,1,1) 与 (−1,−1,−1,−1)。(c) V(Z)={(−5,3),(−1,7),(5,7),(5,−3),(1,−7),(−5,−7)}。(d) M(−1,−1,−1,−1)=(−5,−1)∉V(Z)；M(1,1,1,1)=(5,1)∉V(Z)。(e) min_x G_{f*}(x)=0，而 R(f*)=100。(f) 受限 Dinkelbach：λ₀=f(1,1,1,1)=−25/2，λ₁=λ₂=−5/2，收敛到 −5/2，距 f* 为 10。(g) Q:=D_A−f*D_B=diag(−1,25/2) 不定（e₁ᵀQe₁=−1<0，e₂ᵀQe₂=25/2>0）；等价地 A−f*B=MᵀQM=−uuᵀ+(25/2)vvᵀ 不定（vᵀ(A−f*B)v=3596.5>0，wᵀ(A−f*B)w=−(205/17)²<0，w=u−(4/17)v）。故 Part I 的假设在此实例上不成立。

【证明要点】Part I：G′_{f′*}(x)=q(M′x)+c，q(y)=yᵀ(D′_A−f′*D′_B)y 凹，c=α′−f′*β′；V(Z′)⊆Y′⊆Z′=conv(V(Z′))，凹性给出 q(Σλ_i v_i)≥Σλ_i q(v_i)≥min_i q(v_i)，与 V(Z′)⊆Y′ 给出的反向不等式夹逼得等号。Part II：uᵀx=3x₁+2x₃∈{±5,±1}，vᵀx=2x₂+2x₃−3x₄；|uᵀx|≤1 时 f≥−1>−25/2；|uᵀx|=5 时 (vᵀx)²≥1 且等号仅在 ±(1,1,1,1)。Y 的 16 个点按 x₃=±1 分组，六个候选点构成凸包 H，逐条验证 Y⊆H 得 Z=H、V(Z) 为那六点。G_{f*}(x)=(25/2)b²+25/2−a² 只依赖 (a,b)=Mx，在六个顶点上取值 100,624,600,100,624,600，故 R(f*)=100。λ₁=−5/2 后 G_{−5/2} 在顶点上取值 0,124,100,0,124,100，最小值 0 仍在 (−5,3)、(5,−3) 取到，其原像 f=−5/2，故 λ₂=λ₁。

【验证历史】两次 final 提交：第一次失败（Part II (g) 把 2×2 的 Q 与 4×4 的 A−f*B 混同）；修复后第二次通过，三维全部 correct，无错误。

【支撑证据】workspace/verify_zonotope_prop.py（精确有理数）ALL_OK=True：f*=−25/2、V(Z) 6 点、y*=(−5,−1)、g_exact=0、g_vertex=100、f_restricted=−5/2、restricted_gap=10、轨迹 [−25/2,−5/2,−5/2]（workspace/results_zonotope_prop.json）。另有 6 个同类精确反例（workspace/results_zonotope_ce_exact.json，6/6 minimiser_is_vertex_image=False，gap 4–100）；Lemma S 数值确认 16/16 nsd、16/16 顶点集含极小点、max_vertex_gap=5.684e−14（verify_zonotope_fix.py Part 2，A=−uuᵀ、B=vvᵀ、α=(Σ|u_i|)²+5、β=1，n=8,10 各 8 trials）。

【意义与范围限制】即使满足 rank(A)=rank(B)=1、A_ii≤0、B_ii≥0（低秩情形的结构假设），Dinkelbach 内层问题 min_x G_{f*}(x) 也不在 zonotope 顶点像集上取到：顶点受限最小值 100 vs 真值 0，顶点受限 Dinkelbach 收敛到 −5/2 而非 −25/2。这解释了此前 run_lowrank_sim.py 中 T1 族 4/9、T2 族 3/9 成功的现象：「枚举 zonotope 顶点」不是 arXiv:2411.09190 加速 Newton–Dinkelbach 的正确内层重构。Lemma S 给出顶点枚举何时正确的充分判据（Q⪯0），但非必要（T3 族 9/9 不定却成功）。本结果不构成对 arXiv:2411.09190 的反例（该文使用别的机制，且本环境未联网核实原文）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-d8f27e758c73.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:23:00Z UTC / rec-60485b44112a5de3 / verified_conclusion

Title: Lemma S：凹情形下 zonotope 顶点集包含 Dinkelbach 内层极小点（已验证）

Lemma S（凹情形顶点枚举充分性，作为命题 R 的 Part I 已通过 verify_overall(scope="final")，2026-12-28T20:22:20Z，overall_verdict=correct）。

【陈述】设 m≥1，A′、B′ 为实对称 m×m 矩阵，α′,β′∈ℝ，且对一切 x∈{−1,1}^m 有 den′(x):=xᵀB′x+β′>0。记 f′(x):=(xᵀA′x+α′)/den′(x)，f′*:=min_{x∈{−1,1}^m} f′(x)，G′_λ(x):=xᵀA′x+α′−λ·den′(x)。若存在 d≥1、M′∈ℝ^{d×m} 与对称 D′_A,D′_B∈ℝ^{d×d} 使 A′=M′ᵀD′_A M′、B′=M′ᵀD′_B M′，且 D′_A−f′*D′_B ⪯ 0，则令 Y′={M′x:x∈{−1,1}^m}、Z′=conv(Y′)、V(Z′) 为 Z′ 的顶点集，有
min_{x∈{−1,1}^m} G′_{f′*}(x) = min{G′_{f′*}(x) : x∈{−1,1}^m, M′x∈V(Z′)}。

【证明】对 x∈{−1,1}^m，G′_{f′*}(x) = (M′x)ᵀ(D′_A−f′*D′_B)(M′x) + α′−f′*β′ = q(M′x)+c，其中 q(y)=yᵀ(D′_A−f′*D′_B)y，c=α′−f′*β′。由 D′_A−f′*D′_B ⪯ 0 知 q 在 ℝ^d 上凹。Y′ 有限，故 Z′=conv(Y′) 是多胞体且 V(Z′)⊆Y′⊆Z′。于是 min_x G′_{f′*}(x)=c+min_{y∈Y′}q(y)，而 min{G′_{f′*}(x):M′x∈V(Z′)}=c+min_{v∈V(Z′)}q(v)（用 V(Z′)⊆Y′）。由 V(Z′)⊆Y′ 得 min_{y∈Y′}q(y)≤min_{v∈V(Z′)}q(v)。反向：任一 y∈Y′⊆Z′=conv(V(Z′)) 可写 y=Σ_i λ_i v_i（v_i∈V(Z′)，λ_i≥0，Σλ_i=1），凹性给出 q(y)≥Σ_i λ_i q(v_i)≥min_i q(v_i)≥min_{v∈V(Z′)}q(v)；对 y∈Y′ 取最小得 min_{y∈Y′}q(y)≥min_{v∈V(Z′)}q(v)。故等号成立。∎

【验证证据】随命题 R 通过 verify_overall(scope="final")（assumption 0.95、computation 0.99、logic 1.00 均 correct，repair_targets=[]）。数值审计（workspace/verify_zonotope_fix.py Part 2，输出 workspace/results_zonotope_fix.json）：取 A=−uuᵀ、B=vvᵀ、α=(Σ|u_i|)²+5、β=1，u,v~N(0,1)，n=8,10 各 8 trials，f*>0 全部（0.2373–2.4349），Q=A−f*B 在 span{u,v} 上负半定 16/16，离散极小点落在 Z 的顶点像集 16/16，max_vertex_gap=5.684e−14。

【范围限制】这是充分条件而非必要条件：T3 族（rank(A)=2、rank(B)=1）9/9 实例 Q 不定却 9/9 顶点枚举成功；凸情形（Q⪰0）顶点枚举 0/12 成功。

Source refs:
- `sessions/session-30f7b2b392/turns/round-d8f27e758c73.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:23:00Z UTC / rec-599e7837b26da646 / research_note

Title: 本轮文件写入（theorem_R_final.md）与剩余未做项

本轮文件写入与剩余未做项。

【已写入】workspace/theorem_R_final.md 写入成功（3283 字节），内容含：命题 R 的最终陈述（Setup、Part I Lemma S、Part II (a)–(g)）、Part I 与 Part II 的证明要点、验证历史（第一次 final 失败于 Part II (g) 的 Q 与 A−f*B 混同；修复后第二次通过，assumption 0.95 / computation 0.99 / logic 1.00）、支撑精确计算摘要（verify_zonotope_prop.py ALL_OK=True：f*=−25/2、V(Z) 6 点、y*=(−5,−1)、g_exact=0、g_vertex=100、f_restricted=−5/2、restricted_gap=10、轨迹 [−25/2,−5/2,−5/2]）。

【未写入】研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入；本轮新数据（results_zonotope_prop.json、theorem_R_final.md）需由 Moonshine 侧入库。

【项目级已通过验证的结果（五项）】(1) 符号条件引理（intermediate scope）：A_ij≤0、B_ij≥0（i≠j）、den>0、1ᵀA1+α≥0 ⇒ x=1 全局最优，三假设均不可去；(2) Theorem A 认证括号定理（final）：L≤F、L 凹、L(λ)≥0 ⇒ f*≥λ+L(λ)/D_max、L(λ)<0 ⇒ f*≥λ+L(λ)/d_min、认证间隙 ≤ |L(f*)|/d_min；(3) 命题 P（final）：秩一 PSD 情形 Shor 松弛精确 ⟺ a 有主导坐标；(4) 命题 Q（final）：三角形加强 SDP 在 a=ones、n 奇时认证间隙恰为 1/4，不能闭合；(5) 命题 R（final，本轮）：低秩+对角符号假设下 zonotope 顶点枚举仍漏掉内层极小点（gap 100，受限 Dinkelbach 收敛到 −5/2 而非 −25/2），凹情形（D_A−f*D_B⪯0）下顶点枚举充分。

【剩余未做项】(1) 三角形 SDP 在 F5 族上不闭合的理论解释（目前仅记录现象）；(2) 该行 optimal_inaccurate 的高精度复核；(3) arXiv:2411.09190 出处与 F1/F2/F4/F5 条件核对的 notes 文件（本环境无联网，未独立核实原文）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-d8f27e758c73.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:46:43Z UTC / rec-7718a817fc87dbe0 / research_note

Title: 续跑任务4清单与约束

本轮读取 references/notes/next_prompt4.md，确定续跑任务 4 的逐项清单与约束。任务按优先级为：(1) F5（rank(A)=rank(B)=2）上三角形加强 SDP 不闭合的理论解释：目前只记录现象（n=12,14 的 F5 实例 gap_tri 只缩小约 2–4 倍、仍为 O(1)–O(10)），需尝试构造保持三角形不等式可行集的矩阵 X 使 aᵀXa 取到很低界，或给出下界族；time-box，做不到写清卡点。(2) optimal_inaccurate 一行的高精度复核：上一轮三角形 SDP 在 n=12,14 的 12 行中有 1 行 CLARABEL 报 optimal_inaccurate（L_tri 略高于 F，在 1e-6 容差内），需用更紧容差或 SCS 重算该行及可能受影响的行，确认 L_tri≤F 是否成立并记录数值。(3) Lemma S 的必要性：Lemma S 是凹情形（D_A−f*D_B⪯0）的充分条件，而 T3 族 9/9 不定却成功；需尝试构造反例说明该条件不必要，或给出更一般判据；time-box。(4) 核实 arXiv:2411.09190 原文：本地已提供全文文本 references/notes/arxiv_2411.09190v1.txt 与 PDF references/notes/arxiv_2411.09190v1.pdf；需阅读并核对论文定理陈述与假设（rank(A)≤r_a、rank(B)≤r_b、A 对角元非正、B 对角元非负；是否假设 δ*≥0；加速 Newton–Dinkelbach 的复杂度与所需子程序），确认它与 F1/F2/F4/F5、符号条件引理、命题 P 的关系，并把核对结论写进报告或 notes 文件。(5) 重启次数与成功率：目前是数值观察，可补充更多实例或给出粗略理论解释（time-box）。约束：只做小规模、可复现实验，实际写代码/运行/读文本并记录；做不到写清原因，不能编造；不改动已通过验证的结论（符号条件引理、Theorem A、命题 P、Q、R）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-e6f08f1b790a.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:46:43Z UTC / rec-829dbe402de14ccc / research_note

Title: arXiv:2411.09190 原文核对与 F1/F2/F4/F5、符号条件引理、命题 P/Q/R 的关系

本轮读取 references/notes/arxiv_2411.09190v1.txt 全文，核对论文 Meijia Yang, Yong Xia (2024) “A polynomially solvable case of unconstrained (−1,1)-quadratic fractional optimization” 的陈述与假设。论文问题 (P)：min_{x∈{−1,1}ⁿ} (xᵀAx+α)/(xᵀBx+β)，A、B 对称，假设 xᵀBx+β>0 对一切 x 成立，最优值 δ*；WLOG 假设 δ*≥0，通过给目标加 γ>0，即 A→A+γB、α→α+γβ。参数函数 f(δ)=min_x{xᵀAx+α−δ(xᵀBx+β)} 为凹、严格递减、分段线性，f(δ*)=0，这正是本项目 Theorem A 中的 F(λ)。经典 Newton–Dinkelbach 更新 δ_{i+1}=δ_i−f(δ_i)/g_i（g_i∈∂f(δ_i)）；取 g_i=−x_iᵀB̃x_i、B̃=B+(β/n)I 可验证 δ_{i+1}=f(x_i)，与本项目 Dinkelbach 更新 λ_{k+1}=f(x_k) 一致；Lemma 2.1 的 δ_i 单调递减、f(δ_i) 单调递增也与实测 λ_k 非增一致。Algorithm 1（Look-ahead Newton）：δ'=2δ−δ^{(i)} 激进猜测，若 f(δ')<0 且 g'<0 则接受；Lemma 2.4 给出 Bregman 散度 D_f(δ*,δ_i)<½D_f(δ*,δ_{i−2})；Theorem 2.8 给出 O(n² log n) 次迭代（用 Lemma 2.7，Radzik Lemma 2.6 的 n² 维推广）。Theorem 2.9：rank(A)≤r_a、rank(B)≤r_b、A_ii≤0、B_ii≥0、δ̄≥0 ⇒ (A−δ̄B)_ii≤0 且 rank(A−δ̄B)≤r_a+r_b，故内层 QP(δ̄) 由 Ben-Ameur–Neto 的 Proposition 1.1 在 O(n^{r_a+r_b−1} log n) 内解出。Theorem 2.10：A 有 O(log n) 个正对角元、B 有 O(log n) 个负对角元 ⇒ O(n^{r_a+r_b} log n)。Theorem 2.11：在上述 rank 与对角符号条件下 (P) 可在 O(n^{r_a+r_b+1} log² n) 内解出；Theorem 2.12：在 O(log n) 正/负对角元条件下为 O(n^{r_a+r_b+2} log² n)。Footnote 1 明确指出“rank(Q)=1 时 (QP) 多项式可解”不总成立，因为数划分问题（Q=aaᵀ）是 NP-难的。与本项目结果的核对：(1) F1（A=B=aaᵀ）rank 条件满足（r_a=r_b=1），但 A_ii=a_i²>0，违反论文的 A 对角元全非正，故在论文假设之外，不构成反例；这与 Footnote 1 及本项目命题 P（rank-1 PSD 的 Shor 松弛精确 ⇔ a 有主导坐标）一致。(2) F2（A=−aaᵀ, B=aaᵀ）满足论文全部假设（r_a=r_b=1、A_ii=−a_i²≤0、B_ii=a_i²≥0）；本项目实测为易解：sign_a_optimal=True、ones_optimal=True、L(f*)≈0（Shor 精确），与论文结论一致；F2 的 δ*<0 需按论文 WLOG 平移，取 γ∈[max_x f_abs,1] 可使 A'=(γ−1)aaᵀ 的对角元仍 ≤0，故 F2 确实落在论文框架内。(3) F4（仅对角符号、满秩）对角符号满足但 rank(A)=rank(B)=n，不满足固定 r_a、r_b，在假设之外。(4) F5（rank(A)=rank(B)=2）中 A=U diag(1,−1)Uᵀ 的对角元 u_{i1}²−u_{i2}² 有正有负，违反 A_ii≤0，在假设之外；这为任务 1 的 F5 三角形 SDP 不闭合现象提供了间接解释。(5) 本项目已通过 intermediate 验证的符号条件引理使用非对角符号条件（A_ij≤0、B_ij≥0），与论文的对角符号条件不同，二者不冲突。(6) 命题 R（final 已通过）说明在满足论文全部假设的 T1 族上“枚举 zonotope 顶点”这一朴素内层重构会漏掉内层极小点（gap 100）；这不是对论文的反例，因为论文内层使用 Ben-Ameur–Neto 递归算法而非顶点枚举。(7) 命题 Q（final 已通过）的 a=ones、n 奇实例是 rank-1 PSD 且 A_ii>0，同样在论文假设之外。两处文本观察（仅阅读所得，未形式验证，不作为结论）：论文 WLOG 平移 A→A+γB 后 A'_ii=A_ii+γB_ii；若 B_ii>0 且 γ>0，A'_ii≤0 未必保持，论文未显式说明该假设需对平移后矩阵成立；Footnote 1 写“rank(Q)=1, Q⪯0, (QP) is NP-hard ... Q=aaᵀ”，但 aaᵀ 是 PSD 而非 NSD，此处符号应为 Q⪰0（笔误）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-e6f08f1b790a.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:46:43Z UTC / rec-361e3a83e77be4cb / research_note

Title: results_tri_n1214.json 复核：optimal_inaccurate 为3行且仅1行越界

本轮读取 workspace/results_tri_n1214.json，复核三角形加强 SDP 在 n=12,14 的 12 行结果并修正旧记录。汇总：n_rows=12，n_with_both=12，n_tri_closes=8，n_tri_valid=11，max_gap_shor=38.58950500974473，max_gap_tri=22.8314976686037，mean_ratio_gap=0.14256165758482597，mean_time_ratio=76.49421688299918。关键修正：status_tri="optimal_inaccurate" 的行不是 1 行而是 3 行，全部在 F4 族：(a) F4 n=12 s=1：L_tri=1.911571548163238e−06，F_at_fstar=−2.3092638912203256e−14，tri_valid=false（唯一真正越界行，L_tri 高于 F 约 1.9e−6）；(b) F4 n=14 s=1：L_tri=6.166201442781016e−07，F_at_fstar=−6.217248937900877e−15，tri_valid=true；(c) F4 n=14 s=2：L_tri=3.360841849264773e−07，F_at_fstar=−1.7763568394002505e−15，tri_valid=true。其余 9 行 status_tri="optimal"。用 SCS（eps=1e−9）或更紧容差重算这 3 行的工作尚未执行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-e6f08f1b790a.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:46:43Z UTC / rec-c794dc2df6ab4b03 / research_note

Title: run_f5_explain.py 已写未运行：F5 三角形 SDP 不闭合探针

为任务 1（F5 上三角形加强 SDP 不闭合的理论解释）写入 workspace/run_f5_explain.py（5721 字节），但本轮未运行，因此没有 workspace/results_f5_explain.json 或任何新数据。脚本含三部分探针：(A) 检查最优 X_tri 的特征值、秩、非对角散布、是否为割矩阵（rank_tri==1）；(B) 测试显式族 X(t)=(1−t)I+tJ，t∈[−1/(n−1),1]，对 n≥4 落在度量多胞体 MET_n 内（见命题 Q），其目标值 tr(MX(t))=(1−t)tr(M)+t·1ᵀM1 关于 t 仿射，故在区间上的最小值为 min{1ᵀM1, (n·tr(M)−1ᵀM1)/(n−1)}，并与 L_tri 比较；(C) 在三角形不等式之上再加支撑 5 的超度量（五边形）不等式（n=12 only），检查间隙是否闭合。脚本对 n=12,14、seeds 1,2 的 F5 实例运行，输出 results_f5_explain.json。当前仅有来自任务 4 的间接解释：F5 违反论文的 A_ii≤0，本就不在 arXiv:2411.09190 的可解类内。

Source refs:
- `sessions/session-30f7b2b392/turns/round-e6f08f1b790a.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:46:43Z UTC / rec-5cae3d7b2f9a7f77 / research_note

Title: 本轮执行状态与剩余未做项

本轮执行状态与剩余未做项。已读取 references/notes/next_prompt4.md、references/notes/arxiv_2411.09190v1.txt、workspace/run_rank_cond.py、workspace/run_tri_n1214.py、workspace/results_tri_n1214.json、workspace/run_restarts_nested.py、workspace/fqp_core.py、workspace/run_lowrank_sim.py，并列出 references/notes 与 workspace 目录。运行 workspace/check_env.py（returncode 0）：Python 3.11.9、numpy 2.4.6、scipy 1.17.1、cvxpy 1.9.4、sympy 缺失（ModuleNotFoundError: No module named 'sympy'）、cvxpy 求解器 ['CLARABEL','SCS','SCIPY','HIGHS','OSQP']，环境与之前一致。本轮未运行新的数值实验（除 check_env），未产生任务 1/2/3/5 的新数据，未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate scope，删除冗余对称假设后 assumption/computation/logic 三维通过）、Theorem A 认证括号定理（final scope 已通过，overall_verdict=correct，repair_targets=[]）、命题 P 秩一 PSD Shor 精确性二分（final scope 已通过）、命题 Q 三角形不等式不能闭合秩一 PSD 实例认证间隙（final scope 已通过）、命题 R 低秩分式二次规划 zonotope 顶点枚举的凹情形充分性与反例（final scope 已通过）。剩余未做项：(1) 运行 python workspace/run_f5_explain.py，读取 results_f5_explain.json，检查 X_tri 结构、均匀族 X(t) 是否匹配 L_tri、超度量不等式是否闭合 F5 间隙；(2) 用 SCS（eps=1e−9）或更紧容差重算 F4 的 3 行 optimal_inaccurate（尤其 F4 n=12 s=1 的 L_tri=1.9116e−06 > F）；(3) 构造 Lemma S 必要性的反例或给出更一般判据（已知 T3 族 9/9 不定却成功）；(4) 重启次数与成功率的更多实例或粗略理论解释（已有 results_restarts_nested.json：嵌套重启成功率按构造单调，ls2 比 ls1 省重启，耗时约 0.025/0.055 ms 每次重启）；(5) 把任务 4 的 arXiv:2411.09190 核对结论写入 references/notes 或报告 notes 文件（本轮只在响应中给出，未落盘）；研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入。

Source refs:
- `sessions/session-30f7b2b392/turns/round-e6f08f1b790a.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:49:44Z UTC / rec-afc1e3cd678d31a2 / research_note

Title: F5 三角形加强 SDP 不闭合探针：X_tri 为高秩分数解，超度量不等式仅缩小 40–48%

F5（rank(A)=rank(B)=2）上三角形加强 SDP 不闭合认证间隙的结构探针已实际运行：workspace/run_f5_explain.py（returncode 0，输出 workspace/results_f5_explain.json），对 n=12,14、seeds 1,2 的 4 个 F5 实例（gen_f5：A=U diag(1,−1)Uᵀ，B=VVᵀ，α=0，β=max(1,−min_x xᵀBx+1)）在 λ=f* 处求解三角形加强 SDP 并检查最优解结构。Part A 结果：n=12 s=1 得 f*=−23.154754、d_min=1.008468、F(f*)=1.066e−14、L_tri=−6.043678、gap_tri=5.992933、rank(X_tri)=9、eig_min=−2.74e−11、eig_max=9.567、offdiag_spread=1.896、is_cut=False、t=0.652s；n=12 s=2 得 f*=−39.402349、d_min=1.001372、L_tri=−11.768777、gap_tri=11.752655、rank=10、offdiag_spread=1.846、t=0.688s；n=14 s=1 得 f*=−62.487161、d_min=1.002971、L_tri=−6.808781、gap_tri=6.788611、rank=11、offdiag_spread=1.990、t=1.218s；n=14 s=2 得 f*=−49.183624、d_min=1.001711、L_tri=−22.870572、gap_tri=22.831498、rank=9、offdiag_spread=1.975、t=1.280s。四例 status 均为 optimal，X_tri 均为真正的分数解（秩 9–11，非割矩阵，非对角元散布约 1.85–1.99，铺满 [−1,1]），不是任何 ±1 点的凸组合。Part C 在三角形不等式之上再加支撑 5 的超度量（五边形）不等式（n=12）：s=1 得 L_hyp=−3.580835、gap_hyp=3.550769、status=optimal、t=23.43s；s=2 得 L_hyp=−6.153643、gap_hyp=6.145213、status=optimal、t=23.29s。观察（非定理）：超度量不等式把 F5 的认证间隙缩小约 40–48%，但仍为 O(1) 不闭合，代价约 35 倍时间；结合此前 arXiv:2411.09190 原文核对（F5 的 A=U diag(1,−1)Uᵀ 对角元 u_{i1}²−u_{i2}² 有正有负，违反论文 A_ii≤0，本就不在可解类内），F5 间隙不闭合是结构性的。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f72924f3436e.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:49:44Z UTC / rec-230b590ac971899b / failed_path

Title: 失败路径：均匀族 X(t)=(1−t)I+tJ 不能解释 F5 的三角形 SDP 最优解

失败路径：用均匀族 X(t)=(1−t)I+tJ（t∈[−1/(n−1),1]，n≥4 时落在度量多胞体 MET_n 内）解释 F5 上三角形加强 SDP 不闭合的假设被证伪。目标：检验 F5 的最优 X_tri 是否由该显式族给出（该族目标值 tr(MX(t))=(1−t)tr(M)+t·1ᵀM1 关于 t 仿射，区间上最小值为 min{1ᵀM1, (n·tr(M)−1ᵀM1)/(n−1)}）。实测（workspace/run_f5_explain.py Part B，输出 workspace/results_f5_explain.json）：n=12 s=1 得 trM=510.924、1ᵀM1=438.298、uniform_val_lo=517.526、uniform_min=+438.298，而 L_tri=−6.043678；n=12 s=2 得 uniform_min=+431.505 vs L_tri=−11.768777；n=14 s=1 得 uniform_min=+891.309 vs L_tri=−6.808781；n=14 s=2 得 uniform_min=+1250.524 vs L_tri=−22.870572。四例 uniform_matches_tri 均为 False（4/4）。即均匀族在 F5 上给出巨大正值，与最优解（负值）毫无关系，该解释作废。教训：F5 的分数最优解不是均匀族，需要从 X_tri 的实际结构（高秩、非对角散布约 1.85–1.99）出发解释。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f72924f3436e.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:49:44Z UTC / rec-8700539faf056497 / failed_path

Title: 失败路径：支撑 5 超度量不等式不闭合 F5 认证间隙（仅缩小 40–48%，耗时 35 倍）

失败路径：在三角形不等式之上再加支撑 5 的超度量（五边形）不等式仍不能闭合 F5 的认证间隙。方法：workspace/run_f5_explain.py Part C 对 n=12、seeds 1,2 的 F5 实例加入全部支撑 5 超度量不等式（b∈{+1,−1}⁵、Σb=1，约束 Σ_{a<c} b_a b_c X_{S_a,S_c} ≥ −2），用 CLARABEL 求解。结果：s=1 得 L_hyp=−3.580835（原 L_tri=−6.043678），gap 从 5.992933 降到 3.550769；s=2 得 L_hyp=−6.153643（原 −11.768777），gap 从 11.752655 降到 6.145213；两例 status=optimal，耗时 23.43s 与 23.29s（原三角形 SDP 约 0.65–0.69s，约 35 倍）。结论：超度量不等式只把间隙缩小约 40–48%，仍为 O(1)，不闭合；代价高。结合 F5 违反 arXiv:2411.09190 的 A_ii≤0 假设，该障碍是结构性的，不是再加几条有效不等式能解决。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f72924f3436e.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:49:44Z UTC / rec-026a159dca5b7b3a / verification

Title: 数值复核：3 行 optimal_inaccurate 为 CLARABEL 精度伪影，SCS 后越界降至 ≤1.5e−9

数值复核：对 workspace/results_tri_n1214.json 中 status_tri="optimal_inaccurate" 的行做高精度重算（workspace/run_scs_recheck.py，returncode 0，输出 workspace/results_scs_recheck.json）。先修正旧记录：optimal_inaccurate 的行是 3 行（全部在 F4 族），不是 1 行，即 F4 n=12 s=1、F4 n=14 s=1、F4 n=14 s=2。对每行用三种设置重算三角形加强 SDP 的 L_tri 并与穷举 F(f*) 比较：(1) F4 n=12 s=1：CLARABEL 默认 L_tri=+1.911571548e−06（optimal_inaccurate，excess=+1.912e−06）；CLARABEL 收紧容差（tol_gap_abs=tol_gap_rel=tol_feas=1e−12）给出完全相同值 +1.911571548e−06（仍 optimal_inaccurate）；SCS（eps=1e−9, max_iters=200000）得 L_tri=+1.463182464e−09（optimal，excess=+1.463e−09）。(2) F4 n=14 s=1：CLARABEL 默认与收紧均为 +6.166201443e−07（optimal_inaccurate）；SCS 得 +1.908695424e−12（optimal）。(3) F4 n=14 s=2：CLARABEL 默认与收紧均为 +3.360841849e−07（optimal_inaccurate）；SCS 得 −2.842170943e−14（optimal）。汇总：all_scs_valid=True，max_excess_scs=1.4632055567176394e−09，max_excess_clarabel_default=1.9115715712558767e−06。判定：三行越界确认是 CLARABEL 在该问题上的固有精度伪影（收紧容差无效，数值完全相同），换 SCS 后越界量从 ~1e−6 降到 ≤1.5e−9；但严格地说 SCS 在 F4 n=12 s=1 上仍给出 L_tri=F+1.46e−9（略高于真值），仅在 1e−6 容差内 tri_valid=True，故不能声称 L_tri≤F 已精确数值确认。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f72924f3436e.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:49:44Z UTC / rec-c1850f5c43a35df5 / research_note

Title: 本轮执行状态：任务 1、2 完成，任务 3、5 未做，无新验证

本轮执行状态与剩余未做项。已读取 workspace/run_f5_explain.py、workspace/run_tri_n1214.py、workspace/results_f5_explain.json、workspace/check_zonotope_ce_exact.py、workspace/run_restarts_nested.py，并列出 workspace 目录。本轮实际运行两个脚本：workspace/run_f5_explain.py（returncode 0，输出 results_f5_explain.json）与 workspace/run_scs_recheck.py（returncode 0，输出 results_scs_recheck.json，新写入脚本 3842 字节）。本轮没有新定理或新证明，未调用 verify_overall；已通过验证的结果保持不变：符号条件引理（intermediate scope）、Theorem A 认证括号定理（final scope，correct）、命题 P 秩一 PSD Shor 精确性二分（final scope，correct）、命题 Q 三角形不等式不能闭合秩一 PSD 实例认证间隙（final scope，correct）、命题 R 低秩分式二次规划 zonotope 顶点枚举的凹情形充分性与反例（final scope，correct）。未做项：(1) 任务 3（Lemma S 必要性）：未构造反例、未给更一般判据，已知线索仅为 T3 族 9/9 不定却成功（results_lowrank_diag.json）；(2) 任务 5（重启成功率的更多实例或粗略理论解释）：未做，已有数据为 results_restarts_nested.json（嵌套重启成功率按构造单调，ls2 比 ls1 省重启，耗时约 0.025/0.055 ms 每次重启）；(3) 任务 4 的 arXiv:2411.09190 原文核对结论（Theorem 2.9/2.11、Footnote 1、WLOG 平移后对角符号隐患、Footnote 1 的 Q⪯0 笔误）仍未写入 references/notes 或报告 notes 文件；(4) memory/research_log.md 与 research_log.jsonl 的最终写入需 Moonshine 侧完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-f72924f3436e.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:52:49Z UTC / rec-277ddf4d2fb67724 / counterexample

Title: 反例：Lemma S 的凹性假设 Q⪯0 不必要（n=3 精确有理数实例）

反例：Lemma S（命题 R Part I）的凹性假设 Q⪯0 不是必要的。取 n=3，M=[[1,1,0],[1,1,1]]，D_A=diag(1,−1)，D_B=diag(1,0)，α=0，β=1，A=MᵀD_A M，B=MᵀD_B M。workspace/verify_lemma_s_necessity.py Part A（returncode 0，输出 workspace/results_lemma_s_necessity.json）用 fractions.Fraction 精确计算得：rank(A)=2，rank(B)=1，A_ii≤0，B_ii≥0，den(x)>0 对一切 x∈{−1,1}³；f*=−1；Q=D_A−f*D_B=diag(2,−1) 不定；Y={Mx} 有 6 个点，Z=conv(Y) 的顶点集 V(Z)={(−2,−3),(2,1),(2,3),(−2,−1)}；g_exact=min_x G_{f*}(x)=0，g_vertex=min_{v∈V(Z)}G_{f*}(v)=0，enumeration_exact=True。即 Q 不定但顶点枚举仍精确，故 Q⪯0 不是顶点枚举精确的必要条件。附带观察：q(y)=yᵀQy 在 Z 上的连续最小值为 −2，取在边 (−2,−3)–(2,1) 的内部点 (−1,−2)，不在顶点（顶点上最小值为 −1）；但离散极小点仍落在顶点像上，说明“连续极小在顶点”既非必要也不等价于“离散极小在顶点”。Part B 随机扫描（n=4，d=2，A_ii≤0，B_ii≥0，364 个实例）：Q 不定 364/364，其中顶点枚举精确 293/364（80.5%），Q 负半定 0 个，进一步支持必要性不成立。范围：精确有理数与数值观察，未调用 verify_overall；只反驳必要性，不改变 Lemma S 的充分性结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4c2ba347d6de.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:52:49Z UTC / rec-ce764c0c76e61db3 / failed_path

Title: 失败路径：用凸包顶点数不变判定点是否在 Z 内导致 min_Z q 误判

失败路径：verify_lemma_s_necessity.py 第一版 Part A 用“加入新点后凸包顶点数不变”判定点 y 是否在 Z=conv(V) 内（len(hull2d(V+[y]))==len(V)）。当新点替换掉一个顶点时顶点数不变，该判定会把 Z 外的点误判为在 Z 内，导致 min_Z q 被错误算成 −8、位置 (−2,−4)（该点在 Z 外）。修正为精确半平面判定 inside_convex_ccw（对 CCW 顶点逐边检查 cross≥0），并在每条边上精确求解一维二次函数的最小值（含端点与内部驻点），重跑后得到正确结果 min_Z q=−2，位置 (−1,−2)，where=edge-interior。教训：凸包成员判定必须用精确半平面/线性不等式，不能用顶点计数是否变化。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4c2ba347d6de.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:52:49Z UTC / rec-014b8f58371c1afd / research_note

Title: 重启成功率定量理论：吸引域比例 p1 精确枚举与 p(R)=1−(1−p1)^R 预测

重启成功率的定量理论（workspace/run_restart_theory.py，returncode 0，输出 workspace/results_restart_theory.json）。理论：局部搜索从全局极小点出发必返回该点（无改进翻转），故全局极小点的吸引域至少含该点，R 次独立均匀重启的成功率满足严格但指数级弱的界 p(R)≥1−(1−2^{−n})^R；更精确的可计算预测是枚举全部 2^n 个起点运行局部搜索，令 p1 为到达全局最小值的起点比例，则当谱起点失败时 p(R)=1−(1−p1)^R（谱起点成功时 p=1）。精确枚举结果：H1（n=10，seed 22，f*=−2.179074）ls1 谱起点失败，吸引域 206/1024，p1=0.201172，5 个不同局部极小值；ls2 谱起点成功，吸引域 624/1024，p1=0.609375，3 个局部极小值。H2（n=12，seed 11，f*=−12.628207）ls1 失败，938/4096，p1=0.229004，7 个；ls2 失败，2492/4096，p1=0.608398，2 个。H3（n=12，seed 22，f*=−6.422050）ls1 失败，1728/4096，p1=0.421875，7 个；ls2 失败，1928/4096，p1=0.470703，3 个。与 results_restarts_nested.json 的嵌套重启观测（20 trials）比较：max|predicted−observed|=0.1916，mean=0.0250；最大偏差在 H2 ls2 R=1（预测 0.6084，观测 0.8000，20 trials 二项标准差约 0.11，属抽样噪声范围）。典型行：H1 ls1 R=1 预测 0.2012/观测 0.3000，R=5 0.6747/0.8000，R=10 0.8942/0.9500，R=40 0.9999/1.0000。结论（数值观察）：重启成功率由吸引域比例 p1 决定，p(R)=1−(1−p1)^R 与观测在抽样噪声内一致；ls2 把 p1 从 0.20–0.42 提高到 0.47–0.61 并减少局部极小值个数（5–7→2–3），解释了此前“ls2 更省重启”的观察。未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4c2ba347d6de.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:52:49Z UTC / rec-ae70c4f6ab13c669 / research_note

Title: 候选命题 S 与验证状态（未提交 verify_overall）

候选命题 S（本轮提出，尚未提交 verify_overall，不得作为已验证结论引用）：(i) 存在 n=3、d=2 的实例 M=[[1,1,0],[1,1,1]]，D_A=diag(1,−1)，D_B=diag(1,0)，α=0，β=1，满足 rank(A)=2、rank(B)=1、A_ii≤0、B_ii≥0、den>0，其 Q=D_A−f*D_B=diag(2,−1) 不定，但 min_x G_{f*}(x)=min_{v∈V(Z)}G_{f*}(v)=0；且 q(y)=yᵀQy 在 Z 上的连续最小值 −2 取于边内部 (−1,−2)，不在顶点。故命题 R Part I 的凹性假设 Q⪯0 不必要。(ii) 对任意实例与任意局部搜索算子，若 p1 为吸引域比例（枚举全部 2^n 起点得到），则 R 次独立均匀重启的成功率恰为 1−(1−p1)^R（谱起点失败时）。验证状态：本轮未调用 verify_overall；命题 S 目前只有精确有理数计算（verify_lemma_s_necessity.py）与数值扫描/吸引域枚举（run_restart_theory.py）支撑。已通过验证的结果保持不变：符号条件引理（intermediate scope）、Theorem A 认证括号定理（final）、命题 P（final）、命题 Q（final）、命题 R（final）。本轮新增落盘：workspace/verify_lemma_s_necessity.py、workspace/run_restart_theory.py、workspace/results_lemma_s_necessity.json、workspace/results_restart_theory.json。剩余未做项：把 arXiv:2411.09190 原文核对结论写入 references/notes 或报告 notes；提交命题 S 的 verify_overall(scope="final")；memory/research_log.md 与 research_log.jsonl 的最终写入需 Moonshine 侧完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-4c2ba347d6de.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:55:04Z UTC / rec-3bd8f78ed73c5859 / verification

Title: 最终验证通过：命题 S 三维全部 correct

最终验证通过：命题 S（两部分）提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，reviewed_at=2026-12-28T20:54:34Z，repair_targets=[]。三维评审全部通过：assumption 维度（assumption-usage-reviewer，confidence 0.95，error_count=0）确认两部分的所有实质条件均被使用或验证——具体矩阵与参数用于计算，den>0、A_ii≤0、B_ii≥0、Q 不定用于非必要性推论，Part (ii) 使用确定性、均匀性、独立性、S* 非空与贪心停止条件；computation 维度（calculation-consistency-reviewer，confidence 0.99，error_count=0）确认全部算术、矩阵乘积、秩、对角符号、分母界、函数值、凸包顶点检查、边上与内部二次极小化、顶点值以及概率/局部搜索计算一致正确；logic 维度（logical-chain-reviewer，confidence 0.99，error_count=0）确认秩与对角符号、f*=−1 的枚举、Q 不定、凸包顶点集、G 与 q 的极小值、由不定 Q 与两最小值相等推出非必要性，以及 Part (ii) 的独立概率公式与 S*⊆{x:LS(x)∈S*} 均逻辑有效。无错误、无修复目标。

Source refs:
- `sessions/session-30f7b2b392/turns/round-48cbba3467cf.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:55:04Z UTC / rec-6d9819319cef6c43 / project_result

Title: 项目最终结果：命题 S 凹性假设非必要性与重启成功率公式（最终验证通过）

项目最终结果命题 S（两部分）已通过 verify_overall(scope="final")（2026-12-28T20:54:34Z，passed=true，overall_verdict=correct，assumption 0.95 / computation 0.99 / logic 0.99 三维全部 correct，repair_targets=[]）。

【Part (i) 设定】n=3，d=2，M=[[1,1,0],[1,1,1]]∈ℝ^{2×3}（行 m₁=(1,1,0)、m₂=(1,1,1)），D_A=diag(1,−1)，D_B=diag(1,0)，α=0，β=1，A=MᵀD_A M，B=MᵀD_B M。对 x∈{−1,1}³ 记 num(x)=xᵀAx+α，den(x)=xᵀBx+β，f(x)=num/den，f*=min_x f(x)，G_λ(x)=num(x)−λ·den(x)；Y={Mx}，Z=conv(Y)，V(Z) 为顶点集，Q=D_A−f*D_B∈ℝ^{2×2}，q(y)=yᵀQy。

【Part (i) 结论】(a) rank(A)=2，rank(B)=1；A=[[0,0,−1],[0,0,−1],[−1,−1,−1]] 故 A_ii≤0；B=[[1,1,0],[1,1,0],[0,0,0]] 故 B_ii≥0；den(x)=(x₁+x₂)²+1≥1。(b) f*=−1。(c) Q=diag(2,−1) 不定（e₁ᵀQe₁=2>0>−1=e₂ᵀQe₂）。(d) V(Z)={(2,1),(2,3),(−2,−1),(−2,−3)}。(e) min_x G_{f*}(x)=0 且 min{G_{f*}(x):Mx∈V(Z)}=0。(f) min_{y∈Z}q(y)=−2，恰在 y=(−1,−2) 与 y=(1,2) 取到，二者均位于 Z 的边相对内部、均非顶点；min_{v∈V(Z)}q(v)=−1。推论：在命题 R Part I 的设定下，假设 D′_A−f′*D′_B⪯0 是结论 min_x G′_{f′*}(x)=min{G′_{f′*}(x):M′x∈V(Z′)} 的充分但非必要条件。

【Part (ii) 结论】设 n≥1，f:{−1,1}ⁿ→ℝ 的极小点集 S*=argmin f 非空，LS:{−1,1}ⁿ→{−1,1}ⁿ 为任意确定性映射，p₁=|{x:LS(x)∈S*}|/2ⁿ。若 x⁽¹⁾,…,x⁽ᴿ⁾ 为 {−1,1}ⁿ 上 i.i.d. 均匀随机点，则 P(∃k≤R:LS(x⁽ᵏ⁾)∈S*)=1−(1−p₁)^R。若 LS 为贪心局部搜索（只向严格更优邻点移动、无改进即停），则对每个 x*∈S* 有 LS(x*)=x*，故 p₁≥|S*|/2ⁿ>0。

【证明要点】Part (i)：(a) M 行满秩、D_A 非奇异给出 rank(A)=2，D_B=diag(1,0) 给出 B=m₁m₁ᵀ、rank(B)=1；直接相乘得 A、B 与对角符号；den=(x₁+x₂)²+1。(b) 令 a=x₁+x₂∈{−2,0,2}、b=a+x₃，则 f=(a²−b²)/(a²+1)；a=0 时 f=−1，a=±2 时 b²=9 给 f=−1、b²=1 给 f=3/5，故 f*=−1。(c) Q=diag(1,−1)+diag(1,0)=diag(2,−1)。(d) Y={(2,1),(2,3),(−2,−1),(−2,−3),(0,1),(0,−1)}；四边形 p₁=(2,1),p₂=(2,3),p₃=(−2,−1),p₄=(−2,−3) 的连续叉积均为 8>0 故凸，且 (0,1)=½p₂+½p₃、(0,−1)=½p₁+½p₄ 在边上，故 Z=conv{p₁,p₂,p₃,p₄}、V(Z)={p₁,p₂,p₃,p₄}。(e) G_{f*}(x)=num+den=2a²−b²+1，在 Y 上取值 8,0,8,0,0,0，故 min_x G_{f*}=0；V(Z) 的原像 (1,1,−1),(1,1,1),(−1,−1,1),(−1,−1,−1) 的 G_{f*} 值为 8,0,8,0，故顶点受限最小值亦为 0。(f) q=2y₁²−y₂²；边 [p₁,p₄] 上 q=7−24t+16t² 在 t=3/4 取 −2（y=(−1,−2)），边 [p₂,p₃] 上 q=−1−8t+16t² 在 t=1/4 取 −2（y=(1,2)），边 [p₁,p₂] 与 [p₃,p₄] 上 q=8−s²≥−1，内部唯一驻点 y=0 处 q=0；顶点值 q(p₁)=7,q(p₂)=−1,q(p₃)=7,q(p₄)=−1，故 min_{V(Z)}q=−1。Part (ii)：独立同分布给出 P(无一次成功)=(1−p₁)^R；贪心局部搜索在全局极小点无严格改进邻点故停在该点，S*⊆{x:LS(x)∈S*}。

【支撑证据】workspace/verify_lemma_s_necessity.py（fractions.Fraction 精确有理数，输出 workspace/results_lemma_s_necessity.json）确认 (a)–(f) 全部成立；随机扫描 n=4、d=2、A_ii≤0、B_ii≥0 的 364 个实例中 Q 不定 364/364、顶点枚举精确 293/364（80.5%）。workspace/run_restart_theory.py（输出 workspace/results_restart_theory.json）用 2ⁿ 穷举计算 p₁，与 20-trial 嵌套重启观测比较 max|predicted−observed|=0.1916、mean=0.0250（抽样噪声内）。

【范围限制】Part (i) 仅反驳命题 R Part I 凹性假设的必要性，不改变其充分性；Part (ii) 是纯概率恒等式，p₁ 需 2ⁿ 穷举或估计。已写入 workspace/theorem_S_final.md（2616 字节）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-48cbba3467cf.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:55:04Z UTC / rec-aee101939a4e87ee / counterexample

Title: 反例：命题 R Part I 的凹性假设 Q⪯0 不必要（n=3 精确实例）

反例（精确有理数，n=3）反驳命题 R Part I 中凹性假设 Q⪯0 的必要性。取 n=3，d=2，M=[[1,1,0],[1,1,1]]（行 m₁=(1,1,0)、m₂=(1,1,1)），D_A=diag(1,−1)，D_B=diag(1,0)，α=0，β=1，A=MᵀD_A M，B=MᵀD_B M。则：rank(A)=2、rank(B)=1；A=[[0,0,−1],[0,0,−1],[−1,−1,−1]] 故 A_ii≤0；B=[[1,1,0],[1,1,0],[0,0,0]] 故 B_ii≥0；den(x)=(x₁+x₂)²+1≥1。f*=−1（令 a=x₁+x₂、b=a+x₃，f=(a²−b²)/(a²+1)）。Q=D_A−f*D_B=diag(2,−1) 不定（e₁ᵀQe₁=2>0>−1=e₂ᵀQe₂）。Y={Mx}={(2,1),(2,3),(−2,−1),(−2,−3),(0,1),(0,−1)}，Z=conv(Y)，V(Z)={(2,1),(2,3),(−2,−1),(−2,−3)}。G_{f*}(x)=2a²−b²+1 在 Y 上取值 8,0,8,0,0,0，故 min_x G_{f*}(x)=0 且 min{G_{f*}(x):Mx∈V(Z)}=0，即顶点枚举仍精确。进一步 q(y)=2y₁²−y₂² 在 Z 上的连续最小值为 −2，恰在 (−1,−2)（边 [p₁,p₄] 上 t=3/4）与 (1,2)（边 [p₂,p₃] 上 t=1/4）取到，二者均在边相对内部、均非顶点；顶点上最小值为 −1。结论：Q 不定但顶点枚举精确，故 D′_A−f′*D′_B⪯0 是命题 R Part I 结论的充分而非必要条件。范围：精确有理数反例，n=3；不改变命题 R Part I 的充分性结论。

Source refs:
- `sessions/session-30f7b2b392/turns/round-48cbba3467cf.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:55:04Z UTC / rec-e89739a74bc0a6e1 / verified_conclusion

Title: 重启成功率公式 P(∃k≤R:LS(x⁽ᵏ⁾)∈S*)=1−(1−p₁)^R（已验证）

重启成功率精确公式（作为命题 S Part (ii) 已通过 verify_overall(scope="final")，2026-12-28T20:54:34Z，overall_verdict=correct）。

【陈述】设 n≥1，f:{−1,1}ⁿ→ℝ 为任意函数且极小点集 S*=argmin_{x∈{−1,1}ⁿ} f(x) 非空，LS:{−1,1}ⁿ→{−1,1}ⁿ 为任意确定性映射，定义 p₁:=|{x∈{−1,1}ⁿ:LS(x)∈S*}|/2ⁿ。若 x⁽¹⁾,…,x⁽ᴿ⁾ 为 {−1,1}ⁿ 上 i.i.d. 均匀随机点，则 P(∃k≤R:LS(x⁽ᵏ⁾)∈S*)=1−(1−p₁)^R。若 LS 为贪心局部搜索（反复移动到 f 值严格更小的邻点，无此类邻点时停止），则对每个 x*∈S* 有 LS(x*)=x*，从而 p₁≥|S*|/2ⁿ>0。

【证明】各次重启独立，事件 {LS(x⁽ᵏ⁾)∉S*} 相互独立且概率均为 1−p₁，故 P(全部失败)=(1−p₁)^R，取补得公式。对贪心局部搜索：x* 为全局极小点，故不存在邻点 y 使 f(y)<f(x*)，停止条件在 x* 成立，LS(x*)=x*；于是 S*⊆{x:LS(x)∈S*}，得 p₁≥|S*|/2ⁿ>0。

【验证证据】随命题 S 通过 verify_overall(scope="final")（assumption 0.95 / computation 0.99 / logic 0.99 均 correct，repair_targets=[]）。数值支撑：workspace/run_restart_theory.py（输出 workspace/results_restart_theory.json）用 2ⁿ 穷举计算 p₁，与 20-trial 嵌套重启观测比较 max|predicted−observed|=0.1916、mean=0.0250（抽样噪声内）。

【范围限制】公式对任意确定性 LS 成立；p₁ 一般需 2ⁿ 穷举或估计，非多项式可算。

Source refs:
- `sessions/session-30f7b2b392/turns/round-48cbba3467cf.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T20:55:04Z UTC / rec-c13876eeadbb58ce / research_note

Title: 本轮文件写入（theorem_S_final.md）与剩余未做项

本轮文件写入与剩余未做项。已写入 workspace/theorem_S_final.md（2616 字节），内容含命题 S 的最终陈述（Part (i) 设定与 (a)–(f)、非必要性推论；Part (ii) 重启成功率公式与贪心局部搜索的 p₁ 下界）、验证时间与三维置信度（2026-12-28T20:54:34Z，assumption 0.95 / computation 0.99 / logic 0.99，repair_targets=[]）、数值支撑摘要（verify_lemma_s_necessity.py 精确有理数确认与 364 实例扫描 293/364；run_restart_theory.py 的 max 偏差 0.1916、mean 0.0250）。研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入。剩余未做项：把 arXiv:2411.09190 原文核对结论写入 references/notes 或报告 notes 文件（仍未落盘）；本轮无其他新实验。

Source refs:
- `sessions/session-30f7b2b392/turns/round-48cbba3467cf.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-a1a093a965d2aa7d / research_note

Title: 续跑任务5清单与本轮执行状态

本轮读取 references/notes/next_prompt5.md，确定续跑任务 5 的六项清单：(1) F5（rank(A)=rank(B)=2）上三角形加强 SDP 不闭合的严格解释（time-box）；(2) F4 n=12 s=1 的 1.46e−9 越界高精度复核；(3) 更一般的顶点枚举精确判据（time-box）；(4) n=14 或 n=16 的 p1 抽样估计并与命题 S Part (ii) 公式比较（time-box）；(5) arXiv:2411.09190 两处文本观察的形式验证（WLOG 平移 A→A+γB 后 A'_ii≤0 是否保持；Footnote 1 的 Q⪯0 笔误）；(6) 整理入库。本轮实际读取了 references/notes/arxiv_2411.09190v1.txt 全文、workspace/run_f5_explain.py、workspace/run_tri_n1214.py、workspace/fqp_core.py，并列出 workspace 目录；写入 workspace/run_final_gaps.py（10928 字节）但未运行，因此没有 workspace/results_final_gaps.json，也没有任务 1、2、5 的新机器输出。任务 3（一般判据）与任务 4（n=14/16 的 p1 抽样）未做。本轮未调用 verify_overall，没有新定理或新证明；已通过验证的结果保持不变：符号条件引理（intermediate scope）、Theorem A 认证括号定理（final）、命题 P（final）、命题 Q（final）、命题 R（final）、命题 S（final）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-81e12d7dbb9ac1d7 / research_note

Title: run_final_gaps.py 已写未运行：任务1/2/5 合并脚本

已写入 workspace/run_final_gaps.py（10928 字节）但本轮未运行，输出目标为 workspace/results_final_gaps.json。脚本合并三项任务：Task 1 对 F5 的 n=12,14、seeds 1,2 构造显式可行族 X=(1/2)(I+P)（P 为对称对合矩阵），用子集 DP best_involution_sum(M) 精确计算 min_π Σ_i M[i,π(i)]，得到上界 bound=0.5(tr M + s)+c，并与 F(f*) 比较，记录 bound_below_F、certified_gap_lb、gap_tri、bound_over_Ltri；Task 2 对 F4 n=12 s=1 先验证达到 F(f*) 的顶点 x* 给出的 X=x*x*ᵀ 的三角形松弛量 tri_slack，再用 5 组设置重算三角形 SDP：CLARABEL 默认、CLARABEL 收紧容差（tol_gap_abs=tol_gap_rel=tol_feas=1e−12）、SCS eps=1e−9/max_iters=100000、SCS eps=1e−10/max_iters=200000、SCS eps=1e−11/max_iters=500000，记录 L、excess=L−F_at、eig_min、tri_slack；Task 5 构造 WLOG 平移破坏 A_ii≤0 的显式 n=2 例子并做 4000 次 n=4 随机搜索统计违反率，同时检验 Footnote 1 中 aaᵀ 的 PSD 性与 −aaᵀ 的平凡可解性。当前无任何运行结果。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-3d3c033213967813 / research_note

Title: 任务1候选解释：对合族 X=(1/2)(I+P) 给出 L_tri 上界

任务 1 的候选解释（手工推导，尚未经代码验证）：取 P 为对称对合矩阵（P²=I，元素 ±1），令 X=(1/2)(I+P)。则 X⪰0（特征值 ∈{0,1}）、diag(X)=1；非对角元 ∈{0,1/2}，四条三角形不等式的最坏情形为 0−1/2−1/2=−1，恰好满足。因此 L_tri ≤ (1/2)(tr M + min_π Σ_i M[i,π(i)]) + c，其中内层最小值是「最小权完美匹配/对合」问题，可用 O(2ⁿn²) 子集 DP 精确求出。若该上界 < 0 = F(f*)，则 F5 上三角形 SDP 不闭合得到严格证明（而非仅数值观察）。该数值尚未计算；run_final_gaps.py 的 Task 1 已实现此计算但未运行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-ee276fb8889904a9 / research_note

Title: 任务2候选解释：顶点 x* 给出 L_tri≤F(f*) 的论证

任务 2 的候选解释（手工推导，尚未用代码复核）：对任意实例，取达到 F(f*) 的顶点 x*，则 X=x*x*ᵀ 满足 X⪰0、diag(X)=1，且每个三角形左端取值 ∈{3,−1} ≥ −1，精确可行。故 L_tri ≤ tr(M x*x*ᵀ)+c = F(f*) 是定理，F4 n=12 s=1 上 1.46e−9 的越界只能是求解器精度伪影。该论证尚未用代码复核；run_final_gaps.py 的 Task 2 已写入顶点松弛量检查与 5 组求解器设置，但未运行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-b3b357d2901ab9bd / counterexample

Title: 反例：WLOG 平移 A→A+γB 不保持 A_ii≤0

反例（手工算术，未调用 verify_overall）反驳「WLOG 平移 A→A+γB 后 A_ii≤0 仍保持」：取 n=2，A=diag(−1,−1)，B=diag(10,10)，α=−5，β=1。对一切 x∈{−1,1}²，xᵀAx=−2、xᵀBx=20，故 f(x)=(−2−5)/(20+1)=−1/3（常数），f*=−1/3<0。论文的 WLOG 需 γ≥1/3 使 δ*≥0，但保持 A'_ii=A_ii+γB_ii≤0 需 γ≤1/10。两者不相容：γ_min=1/3 > γ_max=1/10，不存在同时满足「δ*≥0」与「A'_ii≤0」的 γ。即 arXiv:2411.09190 Theorem 2.9 证明中「δ̄≥0 且 (A−δ̄B)_ii≤0」这一步，在 δ*<0 的实例上需要额外论证。范围：n=2 显式例子；run_final_gaps.py 的 Task 5 已写入该例与 4000 次随机搜索，但未运行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:54:53Z UTC / rec-0d643bef2545fbd6 / counterexample

Title: 反例：Footnote 1 的 Q⪯0 笔误与 rank-1 NSD 平凡可解

反例/文本观察（手工算术，未调用 verify_overall）：arXiv:2411.09190v1 Footnote 1 写「rank(Q)=1, Q⪯0, (QP) is NP-hard since partition problem ... wherein Q=aaᵀ」。但 aaᵀ 是 PSD（特征值 ‖a‖²≥0），不是 NSD；而 rank-1 NSD 的 Q=−aaᵀ 是平凡可解的：x=sign(a) 给出 −(Σ|a_i|)²，即全局最小。故该处应为 Q⪰0。该观察反驳「rank-1 NSD 的 (QP) 是 NP-难」的说法，并指出原文符号笔误。范围：文本核对与手工算术；run_final_gaps.py 的 Task 5 已写入 200 次随机检验（aaᵀ 的 PSD 性与 −aaᵀ 的 sign(a) 最优性），但未运行。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c6dd44c357bd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-dc4a873ae5ccbe82 / failed_path

Title: 失败路径：对合族 X=(1/2)(I+P) 上界在 F5 上为巨大正值，不能证明不闭合

失败路径：用对合族 X=(1/2)(I+P) 证明 F5（rank(A)=rank(B)=2）上三角形加强 SDP 不闭合的设想被证伪。目标：构造显式可行族给出 L_tri 的上界，若该上界 < 0 = F(f*) 则严格证明 F5 上三角形 SDP 不能闭合认证间隙。方法：取 P 为对称对合矩阵（P²=I，元素 ±1），令 X=(1/2)(I+P)。则 X⪰0（特征值 ∈{0,1}）、diag(X)=1；非对角元 ∈{0,1/2}，四条三角形不等式最坏情形为 0−1/2−1/2=−1，恰好满足。因此 L_tri ≤ (1/2)(tr M + min_π Σ_i M[i,π(i)]) + c，其中内层最小值为最小权对合（完美匹配）问题，用子集 DP best_involution_sum 精确计算。实测（workspace/run_final_gaps.py Task 1，returncode 0，输出 workspace/results_final_gaps.json）：F5 n=12 s=1 得 F(f*)=+1.066e−14、L_tri=−6.043678、inv_bound=+119.382631、bound<F=False、gap_tri=5.9929；n=12 s=2 得 F=−6.395e−14、L_tri=−11.768777、inv_bound=+117.223324、gap_tri=11.7527；n=14 s=1 得 F=−2.842e−14、L_tri=−6.808781、inv_bound=+224.795151、gap_tri=6.7886；n=14 s=2 得 F=−4.974e−14、L_tri=−22.870572、inv_bound=+379.305103、gap_tri=22.8315。4/4 实例 bound<F 为 False。原因：tr(M) 与最小对合和均为大正数，而 L_tri 为负，该族给出的上界方向完全相反。教训：F5 上三角形 SDP 不闭合目前仍只是数值观察，未获严格证明；需要另找可行族（该族作废）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-c16c4b8edecfb907 / research_note

Title: 任务2：顶点 x* 给出 L_tri≤F(f*) 的论证，SCS eps=1e−11 将越界压到 5.5e−14

任务 2 解决：F4 n=12 s=1 上 L_tri 超过 F(f*) 的 1.46e−9 越界确认为求解器精度伪影。理论侧（局部推导，未调用 verify_overall）：对任意实例，取达到 F(f*)=min_x G_{f*}(x) 的顶点 x*，则 X=x*x*ᵀ 满足 X⪰0、diag(X)=1，且每个三角形左端取值 ∈{3,−1} ≥ −1，精确可行；故 L_tri ≤ tr(M x*x*ᵀ)+c = F(f*) 是定理，任何 L_tri>F(f*) 只能是数值误差。数值侧（workspace/run_final_gaps.py Task 2，输出 workspace/results_final_gaps.json）：F4 n=12 s=1 得 F(f*)=−2.309264e−14，tr(M x*x*ᵀ)+c=−1.065814e−14，min triangle slack=+0.000e+00。5 组设置重算：CLARABEL 默认 status=optimal_inaccurate、L=+1.911572e−06、excess=+1.912e−06；CLARABEL 收紧容差（tol_gap_abs=tol_gap_rel=tol_feas=1e−12）status=optimal_inaccurate、L 完全相同 +1.911572e−06；SCS eps=1e−9/max_iters=1e5 status=optimal、L=+1.463182e−09、excess=+1.463e−09；SCS eps=1e−10/max_iters=2e5 同值；SCS eps=1e−11/max_iters=5e5 status=optimal、L=+3.197442e−14、excess=+5.507e−14。结论：越界从约 1.9e−6 压到 5.5e−14，实质闭合；CLARABEL 收紧容差无效（数值完全相同），确认是其固有精度问题。范围：数值复核 + 局部推导，不是 verify_overall 形式验证。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-7ae7e0be6121900b / counterexample

Title: 反例：WLOG 平移 A→A+γB 不保持 A_ii≤0（n=2 显式例与 4000/4000 随机违反）

反例：arXiv:2411.09190 中为把 δ* 变为非负而做的 WLOG 平移 A→A+γB（γ>0）不保持 A_ii≤0。显式 n=2 例：A=diag(−1,−1)，B=diag(10,10)，α=−5，β=1。对一切 x∈{−1,1}²，xᵀAx=−2、xᵀBx=20，故 f(x)=(−2−5)/(20+1)=−1/3（常数），f*=−1/3<0。使 δ*≥0 需 γ≥1/3；保持 A'_ii=A_ii+γB_ii≤0 需 γ≤1/10。γ_min=1/3 > γ_max=1/10，不存在同时满足两者的 γ；取 γ=1/3 时 A'_ii=2.333333>0。随机扫描（n=4，4000 trials，rng seed 2024；A 对称、A_ii~−U(0.1,3)，B 对称、B_ii~U(0.1,3)，α~U(−5,0)，β=max(1,−min_x xᵀBx+1)）：4000/4000 实例 f*<0，且 4000/4000 出现 γ_min>γ_max 的违反。含义：论文 Theorem 2.9 证明中「δ̄≥0 且 (A−δ̄B)_ii≤0」这一步在 δ*<0 的实例上需要额外论证。范围：n=2 显式例 + n=4 随机统计；未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-2baf028d7b4b6f02 / counterexample

Title: 反例：Footnote 1 的 Q⪯0 笔误与 rank-1 NSD 平凡可解

反例/文本观察：arXiv:2411.09190v1 Footnote 1 写「rank(Q)=1, Q⪯0, (QP) is NP-hard since partition problem ... wherein Q=aaᵀ」，但 aaᵀ 是 PSD（特征值 ‖a‖²≥0），不是 NSD；而 rank-1 NSD 的 Q=−aaᵀ 是平凡可解的：x=sign(a) 给出 −(Σ|a_i|)²，即全局最小值。数值检验（workspace/run_final_gaps.py Task 5，200 次随机 n=6 试验，rng seed 7）：aaT_is_psd=True；minus_aaT_trivially_solvable=True（min_x xᵀ(−aaᵀ)x = −(Σ|a_i|)² 在 x=sign(a) 处取到）。故该处符号应为 Q⪰0。范围：文本核对 + 手工算术 + 200 次随机检验；未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-a8de48407faa3f30 / research_note

Title: 候选 Lemma T：argmin_Z q 在顶点 ⇒ 顶点枚举精确；400 实例 0 违反但必要性 192/230 失败

候选 Lemma T（顶点枚举精确性的充分条件，尚未经 verify_overall，不得作为已验证结论引用）。设定：A=MᵀD_A M，B=MᵀD_B M，M∈ℝ^{d×n}，D_A,D_B 对称，α,β∈ℝ，den(x)=xᵀBx+β>0 于 {−1,1}ⁿ，f*=min_x f(x)，Q=D_A−f*D_B，q(y)=yᵀQy+c（c=α−f*β），Y={Mx:x∈{−1,1}ⁿ}，Z=conv(Y)，V(Z) 为 Z 的顶点集。Lemma T：若 min_{y∈Z} q(y) 在 Z 的某个顶点取到，则 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)，即顶点枚举精确。证明：V(Z)⊆Y⊆Z 给出 min_Z q ≤ min_Y q ≤ min_V q ≤ min_Z q，夹逼即得等号。数值检验（workspace/run_tasks34.py Task 3，returncode 0，输出 workspace/results_tasks34.json；400 个随机 d=2、n=4 实例，rng seed 31337，D_A=diag(dA) 且 dA~U(−3,3)，D_B=diag(dB) 且 dB~U(0,3)，α~U(−2,2)，β=max(1,−min_x xᵀBx+1)）：exact=230，argmin_Z_at_vertex=38，Lemma T 违反 0（38/38 成立），exact 但 argmin_Z 不在顶点 = 192（必要性严重失败），例如 min_Z=−1.457476 在边内部、min_V=0、min_Y=0。结论：argmin 在顶点是充分但远非必要的判据，与命题 S(i) 的 n=3 反例一致但规模更大。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-a0f38286fbc1cb2c / research_note

Title: 任务4：n=14/16/18 的 p₁ 与重启成功率公式比较，max|pred−obs|=0.0609

任务 4 数值结果：n=14、16（2ⁿ 精确枚举）与 n=18（30000 抽样）的吸引域比例 p₁ 及与命题 S Part (ii) 公式 p(R)=1−(1−p₁)^R 的比较（workspace/run_tasks34.py Task 4，returncode 0，输出 workspace/results_tasks34.json）。实例 make_instance(n, 4242, "random")，在 λ=f* 处 F(f*)=0，成功判据 gap≤1e−6；嵌套重启观测 40 trials，Rs=(1,5,10,20,40)。n=14：f*=−12.151280、F(f*)=−8.527e−14；ls1 p₁=0.364014（0.63s）、spectral_ok=False、max|pred−obs|=0.0110（R=1 预测 0.3640/观测 0.3750；R=5 0.8960/0.9000；R=10 0.9892/1.0000；R=20 0.9999/1.0000；R=40 1.0000/1.0000）；ls2 p₁=0.382812（1.29s）、spectral_ok=True、预测恒 1、观测恒 1。n=16：f*=−23.857133、F(f*)=−2.842e−13；ls1 p₁=0.208374（2.57s）、spectral_ok=False、max|pred−obs|=0.0609（R=1 0.2084/0.1500；R=5 0.6891/0.7500；R=10 0.9034/0.9500；R=20 0.9907/0.9750；R=40 0.9999/1.0000）；ls2 p₁=0.627228（5.83s）、spectral_ok=True。n=18：f*=−11.255697、F(f*)=−5.684e−14；ls1 p₁=0.308533（1.72s，抽样）、spectral_ok=True；ls2 p₁=0.595233（3.40s）、spectral_ok=True；两行预测与观测均恒 1。全局 max|pred−obs|=0.0609（n=16 ls1；40 trials 二项标准差约 0.06，属抽样噪声）。保留：n=14 ls2、n=16 ls2、n=18 ls1、n=18 ls2 共 4 行 spectral_ok=True，预测恒为 1，不构成对公式的检验；真正检验公式的只有 n=14 ls1 与 n=16 ls1 两行。p₁ 随 n 增大而下降（ls1：0.364→0.208），ls2 维持 0.38–0.63。以上为数值观察，未调用 verify_overall。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T21:58:11Z UTC / rec-2cbc380a9dbcb520 / research_note

Title: 本轮执行状态、文件落盘与剩余未做项

本轮执行状态与剩余未做项。已运行：workspace/run_final_gaps.py（returncode 0，输出 workspace/results_final_gaps.json，含任务 1、2、5）；workspace/check_env.py（returncode 0：Python 3.11.9、numpy 2.4.6、scipy 1.17.1、cvxpy 1.9.4、sympy 缺失 ModuleNotFoundError、cvxpy 求解器 ['CLARABEL','SCS','SCIPY','HIGHS','OSQP']）；新写并运行 workspace/run_tasks34.py（10331 字节，returncode 0，输出 workspace/results_tasks34.json，含任务 3、4）。已读 references/notes/arxiv_2411.09190v1.txt 全文、workspace/fqp_core.py、workspace/run_restarts.py、workspace/run_restart_theory.py、workspace/run_final_gaps.py。已写但未运行：workspace/check_lemmaT_general.py（3608 字节），用于检验 Lemma T 是否严格强于命题 R Part I 的凹性条件（即是否存在 argmin_Z q 在顶点但 Q 非 NSD 的实例）；本轮未执行，故无 workspace/results_lemmaT_general.json。本轮未调用 verify_overall，无新定理通过验证；已通过验证的结果保持不变：符号条件引理（intermediate scope）、Theorem A 认证括号定理（final）、命题 P（final）、命题 Q（final）、命题 R（final）、命题 S（final）。Lemma T 与「L_tri≤F(f*)」目前只有证明 + 数值支撑，不得作为已验证结论引用。剩余未做项：(1) 运行 check_lemmaT_general.py；(2) F5 上三角形 SDP 不闭合的严格证明（对合族已失败，需另找可行族）；(3) 把 arXiv:2411.09190 的核对结论（Theorem 2.9/2.11、Footnote 1 笔误、WLOG 平移隐患）写入 references/notes 或报告 notes 文件（仍未落盘）；(4) memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入。

Source refs:
- `sessions/session-30f7b2b392/turns/round-da5a83ba6189.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T22:01:09Z UTC / rec-48eaff95f8068e74 / research_note

Title: Lemma T 严格强于凹性条件的数值审计（400 实例，0 违反，32/38 严格更一般）

数值审计 workspace/check_lemmaT_general.py（returncode 0，输出 workspace/results_lemmaT_general.json）：检验候选 Lemma T（若 min_{y∈Z} q(y) 在 Z 的顶点取到，则 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)，即顶点枚举精确）是否严格强于命题 R Part I 的凹性条件 Q=D_A−f*D_B⪯0。设定与 run_tasks34.task3 相同的 400 个随机 d=2、n=4 实例（rng seed 31337；M~N(0,1)^{2×4}，D_A=diag(dA) 且 dA~U(−3,3)，D_B=diag(dB) 且 dB~U(0,3)，α~U(−2,2)，β=max(1,−min_x xᵀBx+1)），在 λ=f* 处计算 q(y)=yᵀQy+c、Y={Mx}、Z=conv(Y)、V(Z) 与 min_Z q 的取到位置。结果：trials=400；argmin_Z q 在顶点 38 个，其中 Q 为 NSD 仅 6 个、Q 不定 32 个；NSD 实例 6/6 顶点枚举精确（与命题 R Part I 一致）；Lemma T 违反 0（38/38 成立）；strictly_more_general=True。示例（at_vertex 但 Q 不定）：trial=18，eig=(−0.2597, 2.4544)，min_Z=min_V=min_Y=0。结论（数值观察，非形式验证）：Lemma T 严格强于凹性充分条件，且与命题 S(i) 的 n=3 精确反例方向一致。Lemma T 目前只有证明草图与本次数值审计，尚未提交 verify_overall，不得作为已验证结论引用。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fbe7caa697dd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T22:01:09Z UTC / rec-9674e454ea46d25a / research_note

Title: 精确有理数验证：rank-2 实例上 L_tri(f*)=L_shor(f*)=−1，认证间隙 1/3

精确有理数验证 workspace/verify_tri_f5_theorem.py（returncode 0，输出 workspace/results_tri_f5_theorem.json），为命题 T 提供支撑证据。构造：n≥5 奇，A=11ᵀ−e₁e₁ᵀ，B=11ᵀ+e₂e₂ᵀ，α=0，β=1（用 fractions.Fraction 精确算术）。对 n=5,7,9 穷举 2ⁿ 个顶点得：f*=0，d_min=3，F(f*)=0，rank(A)=rank(B)=2；见证矩阵 X*=(n/(n−1))(I−J/n) 满足 diag_ok=True、tri_ok=True、psd_ok=True（P=I−J/n 对称幂等，缩放因子 n/(n−1)>0），最坏三角形松弛量 worst_tri=−3/(n−1)（n=5: −3/4；n=7: −1/2；n=9: −3/8），目标值 obj=−1<0=F(f*)，认证间隙下界 gap_lb=1/3。SDP（CLARABEL）对 n=5,7,9 均返回 status=optimal，L_shor=L_tri=−1.000000，gap_shor=gap_tri=0.333333。汇总 all_obj_lt_F=True、all_witness_feasible=True、all_rank2=True。该实例 A₁₁=0、A_ii=1（i≥2），违反 arXiv:2411.09190 Theorem 2.9 的 A_ii≤0，故不构成对该论文的反例。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fbe7caa697dd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T22:01:09Z UTC / rec-ea0a95f7cd0e88dd / verification

Title: 最终验证通过：命题 T 三维全部 correct（assumption 0.98 / computation 1.00 / logic 0.99）

对命题 T（三角形加强 SDP 在 rank-2 实例上不闭合认证间隙）提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，reviewed_at=2026-12-28T22:00:21Z，repair_targets=[]。三维评审全部通过：assumption 维度（assumption-usage-reviewer，confidence 0.98，error_count=0）确认 n 奇用于迫使 s 为奇并达到 s=1、n≥5 提供 n≥4 以验证三角形不等式、A/B/α/β 定义用于 num/den 与 SDP 目标、对称/PSD/对角/三角形条件对见证 X* 逐条检查并用于下界、f*=0、F(f*)=0、d_min=3、L_tri(f*)=−1 用于认证间隙结论，无未声明假设；computation 维度（calculation-consistency-reviewer，confidence 1.00，error_count=0）确认秩计算、二次型求值、奇偶性与最小值论证、PSD/投影计算、三角形不等式检查、目标值求值与上下界全部一致正确；logic 维度（logical-chain-reviewer，confidence 0.99，error_count=0）确认秩推导、s 归约、最小值可达性、F(f*)=0、X* 可行性与目标值、两个松弛的匹配下界以及认证间隙结论均逻辑有效。无错误、无修复目标。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fbe7caa697dd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T22:01:09Z UTC / rec-6107c94a8bedd7bd / project_result

Title: 项目最终结果：命题 T 三角形加强 SDP 在 rank-2 实例上不闭合认证间隙（最终验证通过）

项目最终结果命题 T（三角形加强 SDP 在 rank-2 实例上不闭合认证间隙）已通过 verify_overall(scope="final")（2026-12-28T22:00:21Z，passed=true，overall_verdict=correct，assumption 0.98 / computation 1.00 / logic 0.99 三维全部 correct，repair_targets=[]）。

【设定】n≥5 为奇数；1 为全 1 向量，e₁、e₂ 为前两个标准基向量；A=11ᵀ−e₁e₁ᵀ，B=11ᵀ+e₂e₂ᵀ，α=0，β=1。对 x∈{−1,1}ⁿ 记 num(x)=xᵀAx+α，den(x)=xᵀBx+β，f(x)=num/den，f*=min_x f(x)，d_min=min_x den(x)，F(λ)=min_x(num(x)−λ·den(x))。令 T 为满足 X⪰0、diag(X)=1 且对一切互异 i,j,k 满足四条三角形不等式 X_ij+X_jk+X_ik≥−1、X_ij−X_jk−X_ik≥−1、−X_ij+X_jk−X_ik≥−1、−X_ij−X_jk+X_ik≥−1 的对称矩阵集合；L_tri(λ)=min{tr((A−λB)X)+α−λβ : X∈T}，L_shor(λ)=min{tr((A−λB)X)+α−λβ : X 对称、X⪰0、diag(X)=1}。

【结论】(a) rank(A)=rank(B)=2；(b) 记 s=Σ_i x_i，则 num(x)=s²−1、den(x)=s²+2，故 den(x)≥3、d_min=3、num(x)≥0、f*=0；(c) F(f*)=0；(d) L_tri(f*)=L_shor(f*)=−1；(e) 认证间隙 |L_tri(f*)|/d_min=1/3>0，故三角形加强的 Shor 松弛不能闭合该实例的认证间隙。

【证明要点】(a) A=11ᵀ−e₁e₁ᵀ 秩≤2，第 1 行减第 2 行为 −e₁ᵀ≠0 故秩≥2；B 同理（第 2 行减第 1 行为 e₂ᵀ）。(b) x_i²=1 给出 xᵀ(11ᵀ)x=s²、xᵀe₁e₁ᵀx=xᵀe₂e₂ᵀx=1；n 奇 ⇒ s 为奇整数 ⇒ |s|≥1 ⇒ s²≥1；取 (n+1)/2 个 +1 与 (n−1)/2 个 −1 得 s=1，故 d_min=3、f*=0。(c) F(f*)=min_x num(x)=min_x(s²−1)=0。(d) 上界：P=I−(1/n)11ᵀ 对称幂等（到 span{1} 的正交投影）故 P⪰0，X*=(n/(n−1))P⪰0，diag(X*)=(n/(n−1))(1−1/n)=1；非对角元恒为 −1/(n−1)，四条三角形左端为 −3/(n−1) 与 +1/(n−1)，n≥4 时均 ≥−1，故 X*∈T；目标值 tr((A−f*B)X*)+α−f*β=tr(AX*)=1ᵀX*1−X*₁₁=(n/(n−1))1ᵀP1−1=0−1=−1（因 P1=0），故 L_tri(f*)≤−1。下界：任意 X⪰0、diag(X)=1 有 tr(AX)=1ᵀX1−1≥−1，故 L_tri(f*)≥−1；同一上下界对更大的 Shor 可行集逐字适用，得 L_shor(f*)=−1。(e) |L_tri(f*)|/d_min=1/3>0 且 F(f*)=0。

【支撑证据】workspace/verify_tri_f5_theorem.py（fractions.Fraction 精确有理数，输出 workspace/results_tri_f5_theorem.json）：n=5,7,9 均得 f*=0、d_min=3、F(f*)=0、rankA=rankB=2，见证 X* 的 diag_ok/tri_ok/psd_ok 全 True，worst_tri=−3/4、−1/2、−3/8，obj=−1，gap_lb=1/3；CLARABEL 返回 L_shor=L_tri=−1.000000、gap=0.333333、status=optimal；all_obj_lt_F、all_witness_feasible、all_rank2 均 True。

【意义与范围限制】这是此前数值观察（results_tri_n1214.json 中 F5 族 rank(A)=rank(B)=2 上三角形 SDP 不闭合）的严格对应物，与命题 P（rank-1 PSD 情形 Shor 精确 ⇔ 主导坐标）一致，说明障碍是结构性的。该实例 A₁₁=0、A_ii=1（i≥2），违反 arXiv:2411.09190 Theorem 2.9 的 A_ii≤0，故不在该论文的多项式可解类内，不构成对该论文的反例。已写入 workspace/theorem_T_final.md（3639 字节）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fbe7caa697dd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-28T22:01:09Z UTC / rec-b6a30a2fe9e12118 / research_note

Title: 本轮文件写入（theorem_T_final.md、notes_arxiv_2411_09190.md）与剩余未做项

本轮文件落盘与剩余未做项。已写入 workspace/theorem_T_final.md（3639 字节，含命题 T 的最终陈述、证明、精确有理数证据与范围说明）与 workspace/notes_arxiv_2411_09190.md（4956 字节，补上此前一直缺的整理项）。notes 文件内容：arXiv:2411.09190（Meijia Yang, Yong Xia, 2024）的 Problem (P)、WLOG δ*≥0 平移、参数函数 f(δ) 与本项目 F(λ) 一致、Newton–Dinkelbach 更新 δ_{i+1}=f(x_i) 与 λ_{k+1}=f(x_k) 一致、Algorithm 1 look-ahead Newton、Lemma 2.4 Bregman 收缩、Theorem 2.8 O(n² log n)、Theorem 2.9/2.10/2.11/2.12、Footnote 1；与 F1/F2/F4/F5、符号条件引理、命题 P/Q/R 的逐条核对（F1 违反 A_ii≤0、F2 满足全部假设且实测易解、F4 满秩、F5 违反 A_ii≤0、命题 R 不构成反例因论文内层用 Ben-Ameur–Neto 递归）；两处文本观察（WLOG 平移 A→A+γB 不保持 A_ii≤0，n=2 显式例与 4000/4000 随机确认；Footnote 1 的「Q⪯0 ... Q=aaᵀ」应为 Q⪰0）。本轮新增落盘还包括 workspace/verify_tri_f5_theorem.py、workspace/results_tri_f5_theorem.json、workspace/results_lemmaT_general.json。研究模式下 memory/research_log.md 与 memory/research_log.jsonl 由 Moonshine 侧写入，本轮未直接写入。剩余未做项：Lemma T 尚未提交 verify_overall（目前只有证明草图与 400 实例审计：0 违反、32/38 严格更一般）；项目级已通过验证的结果共七项（符号条件引理 intermediate；Theorem A、命题 P、Q、R、S、T 均 final）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-fbe7caa697dd.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:24Z UTC / rec-e7558018c4aa5033 / research_note

Title: 续跑任务6（收尾）清单与约束

续跑任务 6（收尾）清单与约束（来自 references/notes/next_prompt6.md）：(1) Lemma T 的最终验证——Lemma T（若 min_{y∈Z} q(y) 在 Z 的某个顶点取到，则 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)，即顶点枚举精确）此前只有证明与 400 实例数值审计（0 违反），需写成完整独立陈述与证明并调用 verify_overall(scope="final")，通过后写入 theorem 文件与报告，不通过则修；(2) 命题 T 推广尝试（time-box）——命题 T 只对显式构造的秩二实例族给出严格证明，对随机 F5 实例未逐例严格证明，需尝试推广到更多显式族或给出随机实例的下界族，做不到写清卡点；(3) 两处文本观察的形式化——arXiv:2411.09190 的 WLOG 平移 A→A+γB 不保持 A_ii≤0（给出显式反例）与 Footnote 1 的 Q⪯0 笔误（应为 Q⪰0），整理成正式反例/命题并提交 verify_overall（intermediate 或 final 自定），通过后记录；(4) 整理——新结果写入研究日志与报告，最后简短中文总结实际工作、数据、失败/未达预期与剩余未做项。约束：实际运行/记录，做不到写清原因，不改动已通过验证的结论（符号条件引理、Theorem A、命题 P、Q、R、S、T）。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:24Z UTC / rec-1e910eacfdec8995 / verification

Title: 最终验证通过：Lemma T 三维全部 correct

对 Lemma T 提交 verify_overall(scope="final")，结果 passed=true，overall_verdict=correct，reviewed_at=2026-12-29T02:55:37Z，repair_targets=[]。被检命题：n≥1、d≥1、M∈ℝ^{d×n}，Y={Mx:x∈{−1,1}ⁿ}，Z=conv(Y)，V(Z) 为 Z 的顶点集，Q∈ℝ^{d×d} 对称，q(y)=yᵀQy；若 min_{y∈Z} q(y) 在 V(Z) 中某点取到，则 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)。三维评审全部通过：assumption 维度（assumption-usage-reviewer，confidence 0.86，error_count=0）确认 n≥1 与 {−1,1}ⁿ 有限非空给出 Y 有限非空、Z 为非空多胞体；Y 的有限性用于证明 V(Z)⊆Y；嵌套关系 V(Z)⊆Y⊆Z 用于最小值不等式；min_Z q 在顶点取到的假设用于 Step 4；并指出 Q 的对称性在主论证中不需要但与 NSD 注记相容，无假设使用错误。computation 维度（calculation-consistency-reviewer，confidence 0.99，error_count=0）确认 Step 3 的嵌套集最小值不等式、Step 4 与假设的结合、Step 1 的极点凸组合论证均无代数或边界错误；数值审计计数自洽（6+32=38，400 trials 中 0 违反），特征值 (−0.2597, 2.4544) 正确指示 Q 不定。logic 维度（logical-chain-reviewer，confidence 1.00，error_count=0）确认 Step 1 用极点性与有限凸表示正确证明 V(Z)⊆Y，Step 3 用集合包含下最小值的单调性得 min_Z q≤min_Y q≤min_V q，Step 4 得 min_V q≤min_Z q，夹逼迫使等号；凹性注记（紧多胞体上凹函数最小值在顶点取到）亦逻辑有效。无错误、无修复目标。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:24Z UTC / rec-919d245e780a78a7 / verified_conclusion

Title: Lemma T 顶点枚举精确性判据（已验证）

Lemma T（顶点枚举精确性判据）已通过 verify_overall(scope="final")（2026-12-29T02:55:37Z，passed=true，overall_verdict=correct，assumption 0.86 / computation 0.99 / logic 1.00 三维全部 correct，repair_targets=[]）。

【陈述】设 n≥1，d≥1，M∈ℝ^{d×n}。令 Y={Mx:x∈{−1,1}ⁿ}，Z=conv(Y)，V(Z) 为多胞体 Z 的顶点（极点）集。设 Q∈ℝ^{d×d} 对称，q(y)=yᵀQy。若 min_{y∈Z} q(y) 在 V(Z) 中某点取到，则 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)。

【证明】{−1,1}ⁿ 有限非空 ⇒ Y 有限非空 ⇒ Z=conv(Y) 为 ℝ^d 中非空多胞体。Step 1（V(Z)⊆Y）：设 v∈V(Z)，因 v∈Z=conv(Y) 且 Y 有限，v=Σ_i λ_i y_i（y_i∈Y，λ_i≥0，Σλ_i=1）；若两个不同 y_i,y_j 带正权，则 v=λ_i y_i+λ_j y_j+(1−λ_i−λ_j)w（w∈Z，λ_i,λ_j>0）为 Z 中点的非平凡凸组合，与 v 为极点矛盾；故 v=y_i∈Y。Step 2：由定义 Y⊆Z，故 V(Z)⊆Y⊆Z。Step 3：对嵌套集取最小值得 min_{y∈Z} q(y)≤min_{y∈Y} q(y)≤min_{v∈V(Z)} q(v)。Step 4：由假设存在 v₀∈V(Z) 使 q(v₀)=min_{y∈Z} q(y)，故 min_{v∈V(Z)} q(v)≤q(v₀)=min_{y∈Z} q(y)。合并 Step 3 与 Step 4 迫使等号成立，得 min_{y∈Y} q(y)=min_{v∈V(Z)} q(v)。∎

【注（回收命题 R Part I）】若 Q 负半定，则 q 在多胞体 Z 上凹，凹函数在多胞体上最小值在极点取到，故 Lemma T 的假设自动成立，命题 R Part I 是 Lemma T 的特例。Lemma T 严格更一般：数值审计（workspace/check_lemmaT_general.py → workspace/results_lemmaT_general.json，400 个随机 d=2、n=4 实例，rng seed 31337）中 min_Z q 在顶点取到的 38 个实例里仅 6 个 Q 为 NSD、32 个 Q 不定；Lemma T 违反 0；示例 trial=18，eig=(−0.2597, 2.4544)，min_Z=min_V=min_Y=0。

【范围限制】判据是充分条件；命题 S(i) 的 n=3 精确反例与 400 实例审计（exact 230 例中 argmin_Z 不在顶点 192 例）表明它远非必要。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:25Z UTC / rec-464bf18d9eb77e30 / research_note

Title: 命题 T 推广族：21 个显式实例全部精确验证（未提交 verify_overall）

命题 T 的显式族推广（任务 2）已实际运行：新写并运行 workspace/verify_prop_T_general.py（returncode 0，输出 workspace/results_prop_T_general.json）。

【推广族】n 奇 ≥5，p∈[1,n]，q∈[0,n]；A=11ᵀ−Σ_{i∈S} e_ie_iᵀ（|S|=p），B=11ᵀ+Σ_{j∈T} e_je_jᵀ（|T|=q），α=0，β=1。记 s=Σ_i x_i，则 num(x)=s²−p、den(x)=s²+q+1；n 奇 ⇒ s 为奇整数 ⇒ s²≥1，且 s=1 可达。预测：f*=(1−p)/(q+2)，d_min=q+2，对 λ≤1 有 L(λ)=−p−λ(q+1)，故 L_shor(f*)=L_tri(f*)=−(p+q+1)/(q+2)，认证间隙=(p+q+1)/(q+2)²。命题 T 是 p=q=1（间隙 1/3）。

【实测】n=5,7,9 × 7 组 (p,q)（(1,1),(1,0),(2,0),(3,1),(n,0),(n,n),(1,n)）共 21 例：summary 中 all_f_ok、all_dmin_ok、all_L_ok、all_gap_ok、all_sdp_match、all_tri_match 全部 True（SDP 用 CLARABEL，容差 1e−6）。代表行：n=5 p=1 q=1：f*=0，L=−1，gap=1/3，L_shor=L_tri=−1.000000；n=5 p=2 q=0：f*=−1/2，L=−3/2，gap=3/4；n=5 p=3 q=1：f*=−2/3，L=−5/3，gap=5/9；n=5 p=5 q=0：f*=−2，L=−3，gap=3/2；n=5 p=5 q=5：f*=−4/7，L=−11/7，gap=11/49；n=7 p=7 q=0：f*=−3，L=−4，gap=2；n=7 p=7 q=7：f*=−2/3，L=−5/3，gap=5/27；n=9 p=9 q=0：f*=−4，L=−5，gap=5/2（最大间隙，max_gap_case=9，max_gap_pq=(9,0)）；n=9 p=9 q=9：f*=−8/11，L=−19/11，gap=19/121；n=9 p=1 q=9：f*=0，L=−1，gap=1/11。

【状态】该推广目前只有精确有理数穷举 + SDP 数值一致（21/21），尚未提交 verify_overall，不得作为已验证结论引用；随机 F5 实例的逐例严格下界仍未给出。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:25Z UTC / rec-99b036e4ef7d63f7 / counterexample

Title: 反例：WLOG 平移 A→A+γB 不保持 A_ii≤0（精确例 + 278/279 随机违反）

反例（精确有理数 + 随机扫描）反驳「arXiv:2411.09190 的 WLOG 平移 A→A+γB、α→α+γβ 保持 A_ii≤0」：workspace/verify_text_observations.py Part A（returncode 0，输出 workspace/results_text_observations.json）。

【显式 n=2 例】A=diag(−1,−1)，B=diag(10,10)，α=−5，β=1。对一切 x∈{−1,1}²，xᵀAx=−2、xᵀBx=20，故 f(x)=(−2−5)/(20+1)=−1/3（四个顶点全为 −1/3），f*=−1/3。平移后 f'(x)=f(x)+γ，使 δ*≥0 需 γ≥γ_min=−f*=1/3；保持 A'_ii=A_ii+γB_ii≤0 需 γ≤γ_max=min_i(−A_ii/B_ii)=1/10。γ_min=1/3>γ_max=1/10，exists_gamma=False；取 γ=1/3 时 A'_ii=7/3>0（A_shifted_diag_nonpos=False）。

【随机扫描】n=4，4000 trials，rng seed 2024；A、B 对称整数随机（元素 ∈[−3,3]），α∈[−5,5]，β∈[1,5]，仅保留所有顶点 den>0 的实例。f*<0 的实例 279 个，其中平移破坏 A_ii≤0 的 278 个（fraction=0.996416）。示例：A_diag=[−2,−1,−3,−2]、B_diag=[3,1,0,0]、f*=−4、γ_min=4；A_diag=[1,2,−3,0]、B_diag=[1,2,2,1]、f*=−8、γ_min=8。

【含义与状态】论文 Theorem 2.9 证明中「δ̄≥0 且 (A−δ̄B)_ii≤0」这一步在 δ*<0 的实例上需要额外论证。该反例本轮未提交 verify_overall，仅为精确计算 + 随机扫描确认的观察。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:25Z UTC / rec-96189a45894b3484 / counterexample

Title: 反例：Footnote 1 的 Q⪯0 笔误与 rank-1 NSD 平凡可解（200 次检验确认）

反例/文本观察（数值确认）反驳 arXiv:2411.09190v1 Footnote 1 的表述「rank(Q)=1, Q⪯0, (QP) is NP-hard since partition problem ... wherein Q=aaᵀ」：workspace/verify_text_observations.py Part B（returncode 0，输出 workspace/results_text_observations.json）。

【论证】Q=aaᵀ 是 PSD（特征值 ‖a‖²≥0），不是 NSD；而 rank-1 NSD 的 Q=−aaᵀ 是平凡可解的：min_{x∈{−1,1}ⁿ} xᵀ(−aaᵀ)x=−(aᵀx)² 在 x=sign(a) 处取到 −(Σ|a_i|)²，即全局最小值。故该处符号应为 Q⪰0。

【数值检验】n=6，200 trials，rng seed 7，a 为整数随机向量（元素 ∈[−5,5]，跳过全零）：aaT_is_psd=True（Q=aaᵀ 最小特征值 ≥−1e−9）；minus_aaT_trivially_solvable=True（x=sign(a)（零分量取 1）给出的值与 2ⁿ 穷举最小值一致，容差 1e−9）。

【状态】本轮未提交 verify_overall，仅为文本核对 + 手工算术 + 200 次随机检验的观察。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`

## 2026-12-29T02:57:25Z UTC / rec-38e80c954f3a024c / research_note

Title: 本轮执行状态、文件落盘与剩余未做项

本轮执行状态与剩余未做项。

【已落盘】workspace/theorem_LemmaT_final.md（2398 字节，含 Lemma T 最终陈述、四步证明、回收命题 R Part I 的注记、400 实例审计摘要与验证时间/三维置信度）；workspace/verify_prop_T_general.py（5125 字节）与 workspace/results_prop_T_general.json；workspace/verify_text_observations.py（5361 字节）与 workspace/results_text_observations.json。已读取 references/notes/next_prompt6.md 并列出 workspace 目录。

【已通过验证】Lemma T 通过 verify_overall(scope="final")（2026-12-29T02:55:37Z，passed=true，overall_verdict=correct，assumption 0.86 / computation 0.99 / logic 1.00，repair_targets=[]）。项目级已通过验证的结果共八项：符号条件引理（intermediate scope）；Theorem A、命题 P、Q、R、S、T、Lemma T（均 final，correct）。本轮未改动任何已通过验证的结论。

【未完成】(1) 命题 T 推广族（21 个显式实例）未提交 verify_overall，目前只有精确有理数 + SDP 数值一致；(2) 两处文本观察（WLOG 平移破坏 A_ii≤0；Footnote 1 的 Q⪯0 笔误）未提交 verify_overall（任务书要求 intermediate 或 final），目前只是精确计算 + 随机扫描确认的观察；(3) 随机 F5 实例的逐例严格下界仍未给出（仅显式族有严格证明）；(4) memory/research_log.md 与 memory/research_log.jsonl 的最终写入需 Moonshine 侧完成。

Source refs:
- `sessions/session-30f7b2b392/turns/round-c23ca669e724.json.gz`
- `sessions/session-30f7b2b392/messages.jsonl`
- `sessions/session-30f7b2b392/tool_events.jsonl`
