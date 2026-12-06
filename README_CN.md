<p align="center">
  <img src="docs/assets/logo.svg" alt="Oneiros" width="460">
</p>

<p align="center">
  <strong>ONEIROS：面向无人值守科研发现、跨模型家族零历史对抗审稿与五层取证保障的闭环自动科研系统</strong><br>
  Python 闭环科研运行时 &middot; 实时流式交互工作台 &middot; 14 个可移植 Agent Skills &middot; MCP 标准协议服务 (v1.0.0)
</p>

<p align="center">
  <a href="README.md">English</a> &middot;
  <a href="README_CN.md">简体中文</a> &middot;
  <a href="docs/ARCHITECTURE.md">系统架构</a> &middot;
  <a href="docs/RESULT_CONTRACT.md">证据契约</a> &middot;
  <a href="docs/SKILLS_CATALOG.md">14 项技能目录</a> &middot;
  <a href="examples/live_selective_calibration/SHOWCASE.html">真实多模型 W1-W7 轨迹</a> &middot;
  <a href="papers/icml2027_oneiros/main.pdf">ICML 论文</a> &middot;
  <a href="papers/neurips2027_argus/main.pdf">NeurIPS D&amp;B 论文</a> &middot;
  <a href="papers/iclr2027_themis/main.pdf">ICLR 论文</a>
</p>

---

**Oneiros**（`oneiros` v1.0.0）是一套开源的全生命周期自动科研工程框架与学术证据取证保障平台。给定开放式研究方向后，Oneiros 自动检索 OpenAlex、arXiv、Semantic Scholar 与 Crossref 真实文献，构建经原文精确子串核验的 **逐字认知冲突图（VECG）** 并通过持久化 **Research Wiki** 拦截跨会话重复死胡同；利用 **信噪比微试运行棘轮（SMPR）** 在无泄漏验证集上筛选可执行候选机制；通过 **冷上下文跨家族审计自愈引擎（CASH）** 在多随机种子运行前修复 AST 与语义评测缺陷；在 **无状态双家族双线程对抗审稿与经验棘轮（THEMIS / SOAR）** 驱动下迭代提升算法质量；最终通过 **五层证据-结论取证级联（ARGUS / ECAC-5）** 编译与 SHA-256 原始运行账本严格锁定的 LaTeX 论文、矢量图表、OpenReview Rebuttal、跨会议双盲迁移稿与学术报告幻灯片。

与纯提示词工作流封装或单一模型家族自评循环不同，Oneiros 默认强制执行 **结构化认知正交（Reviewer Independence）**：生成角色（`executor`、`writer`）与治理角色（`critic`、`reviewer`、`auditor`）必须路由至不同预训练模型家族，且每一轮审稿与取证审计均在全新零历史加密随机数会话（`cold_thread=True`）中独立执行，杜绝多轮对话锚定与同源盲区共振。

<p align="center">
  <img src="docs/assets/framework.png" alt="Oneiros 闭环自动科研架构图" width="100%">
</p>

---

## 配套顶会研究论文三部曲

本仓库完整开源了运行时源码、冻结的多模型真实 API 实验账本（[`results/benchmarks/`](results/benchmarks/)）以及三篇分别聚焦 **闭环发现系统**、**密封基准与五层取证保障**、**无状态双家族多轮审稿校准** 的姊妹篇论文（含完整 LaTeX 源码与编译后 PDF）：

| 论文代号 | 核心科学问题与贡献 | 编译版 PDF 与源码 |
| :--- | :--- | :--- |
| **ONEIROS** | 端到端闭环科研架构（`VECG` + `SMPR` + `CASH` + `SOAR` + `ECAC-5`）、`HiddenDiscovery-12` 上的 420 次密封种子评测、五模块消融以及 5 会话 Research Wiki 螺旋演进实验 | [PDF (`papers/icml2027_oneiros/main.pdf`)](papers/icml2027_oneiros/main.pdf) &middot; [LaTeX (`main.tex`)](papers/icml2027_oneiros/main.tex) |
| **ARGUS** | 密封真值发现基准（`HiddenDiscovery-12`）+ 60 套完整 5 种子执行研究包取证基准（`IntegrityTrap-60`，覆盖 `F1-F6` 六类隐蔽学术缺陷）+ 五层确定性-语义联合审计级联（`ECAC-5`） | [PDF (`papers/neurips2027_argus/main.pdf`)](papers/neurips2027_argus/main.pdf) &middot; [LaTeX (`main.tex`)](papers/neurips2027_argus/main.tex) |
| **THEMIS** | 零历史双模型家族双线程对抗审稿协议与验证集单调棘轮、`ReviewDrift-36` 上 648 次三轮轨迹校准评测、3x2 跨基座正交矩阵以及测试时审稿轮数单调扩展定律 | [PDF (`papers/iclr2027_themis/main.pdf`)](papers/iclr2027_themis/main.pdf) &middot; [LaTeX (`main.tex`)](papers/iclr2027_themis/main.tex) |

---

## 核心动机：解决无人值守科研智能体的三大系统性退化

对现有自动科研框架的系统性审计表明，长时间无人值守运行普遍受困于三类相互放大的结构性缺陷：

1. **死胡同健忘与无锚点构思（Dead-End Amnesia）**：单轮提示词摘要常捏造原文并不存在的文献空白，缺乏跨会话失败记忆与方差感知的微试运行筛选，导致不同会话反复落入相同的退化基线。
2. **静默评测腐败与有状态审稿漂移（Silent Eval Leakage & Review Drift）**：自动合成的评测脚本常包含可通过语法检查但破坏科学有效性的隐蔽缺陷（如校准阶段窥探测试集标签、分数自归一化、未固定随机种子或指标分箱错位）；同家族自评共享预训练盲区（`Spearman rho = 0.03-0.28`），而保留 `threadId` 的多轮会话审稿（如 `codex-reply`）则产生严重的对话锚定与分数漂移（`RCE = 1.989`）。
3. **计算后证据-叙事脱钩（Artifact-Claim Decoupling）**：基于自由文本摘要生成的论文常发生最优单种子挑樱桃、将无统计显著性波动（`p >= 0.05`）夸大为普适性超越结论，或引用与论点无关的文献。

### 与主流自动科研系统的架构对比

| 系统名称 | 文献空白锚定 | 跨会话死胡同记忆 | 全量计算前候选筛选 | 运行前代码审计 | 多轮迭代审稿机制 | 证据-结论溯源契约 | 双形态运行时与技能生态 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Karpathy `autoresearch`** | 手写 `program.md` | Git 提交日志 | 单指标贪心循环 | 无 | 无 | 原始终端日志 | 仅单机循环脚本 |
| **Agent Laboratory** | 提示词自由摘要 | 无 | 仅语法报错重试 | 无 | 同家族有状态角色对话 | 自由文本无绑定 | 仅 Python 运行时 |
| **EvoScientist** | 种群提示词生成 | 仅单次运行内列表 | 纯 LLM 主观打分 | 无 | 同家族主观评分 | 自由文本无绑定 | 仅 Python 运行时 |
| **AI-Scientist-v2** | 摘要级提示词 | 树节点局部记录 | 最优单种子节点挑选 | 仅运行崩溃栈回传 | 同家族单模型裁判 | VLM/LLM 整体印象评分 | 仅 Python 运行时 |
| **ARIS (`Auto-claude-code-research-in-sleep`)** | 文献检索技能 | 叙事性笔记 | 可选探测 | 提示词建议级检查 | 跨模型持久化 `threadId` | 提示词清单自查 | Markdown Skills + MCP |
| **Oneiros (本项目)** | **精确子串核验 `VECG`** | **持久化 TF-IDF `Research Wiki`** | **方差归一化 `SMPR` 微试运行** | **Python AST + 跨家族冷审计 (`CASH`)** | **无状态双线程正交棘轮 (`THEMIS`)** | **五层 SHA-256 `ECAC-5` (`ARGUS`)** | **CLI + SSE 工作台 + 14 `SKILL.md` + MCP** |

---

## 交互式工作台（Oneiros Studio）与真实多模型全链路示例

Oneiros 内置基于 React + TypeScript + FastAPI SSE 的实时交互工作台 **Oneiros Studio**，完整展示 `W1-W7` 状态流转、冷上下文审稿随机数、代码自愈差异、Welch/Holm 统计重算溯源以及追加式 SHA-256 哈希链日志。

<p align="center">
  <img src="docs/assets/demo_preview.gif" alt="Oneiros Studio 实时全流程工作台演示" width="100%">
</p>

### 真实多模型端到端运行全量产物（`examples/live_selective_calibration/`）

[`examples/live_selective_calibration/`](examples/live_selective_calibration/) 完整保存了一次由异构多模型（`claude-sonnet-4-6` 担任执行与写作，`gpt-6-sol` / `gpt-6.1-sol` 担任冷上下文批评家、审稿人与取证审计员）无人值守执行的 `W1-W7` 真实轨迹：

- **阶段 1 冲突图构建与微试运行（`W1`）**：[`gap_graph.json`](examples/live_selective_calibration/stage1/gap_graph.json) 与 [`hypotheses.json`](examples/live_selective_calibration/stage1/hypotheses.json) 提取协变量偏移下重要性加权校准的原文精确冲突，经异构模型冷上下文批判（`nonce=d135126936211abf`）后完成微试运行验证。
- **阶段 2 运行前跨家族语义自愈（`W2`）**：[`repairs.json`](examples/live_selective_calibration/stage2/repairs.json) 记录了冷上下文审计员在正式多种子计算前捕获并自动修复的 **3 处高隐蔽性语义评测缺陷**：
  1. 二分类 ECE 计算误用正类概率而非预测类别 `argmax` 置信度进行分箱；
  2. 共形边际基线未实际启用阈值，导致静默退化为重复的 `max_softmax` 基线；
  3. 不同对比分支之间混淆了可变覆盖率阈值与固定 80% 选择性覆盖率协议。
- **阶段 2 对抗审稿与 8 种子扩充验证（`W3`）**：[`run_8seeds.json`](examples/live_selective_calibration/stage2/results/run_8seeds.json) 与 [`ledger.json`](examples/live_selective_calibration/stage2/ledger.json) 自动从 5 种子扩充至 8 种子（`sha256:bdf7b0c5...`）。当 8 种子 Welch 检验显示诚实的阴性/无显著增益结果（`0.7206 vs. 0.7229`）时，系统严格保留真实阴性发现并拒绝任何夸大声称。
- **阶段 3 五层取证保障与投稿后全周期（`W4-W7`）**：自动生成 [`paper.tex`](examples/live_selective_calibration/stage3/manuscript/paper.tex)、[`claim_lineage.json`](examples/live_selective_calibration/stage3/claim_lineage.json)、[`assurance.json`](examples/live_selective_calibration/stage3/assurance.json)、受字符预算约束的 [`OPENREVIEW_PASTE.txt`](examples/live_selective_calibration/stage3/lifecycle/OPENREVIEW_PASTE.txt)（`2,328 / 5,000` 字符）、NeurIPS 双盲迁移报告 [`resubmit_report.json`](examples/live_selective_calibration/stage3/lifecycle/resubmit_report.json)、[`slides.html`](examples/live_selective_calibration/stage3/lifecycle/slides.html) 与独立可浏览的 [`SHOWCASE.html`](examples/live_selective_calibration/SHOWCASE.html)（完整 30 条哈希链 `sha256:0f06c4c7...` 校验通过）。

---

## 五大闭环核心机制

1. **逐字认知冲突图与持久化死胡同过滤（`VECG`）**：从真实检索摘要中抽取结构化论点元组并执行大小写归一化精确子串核验，剔除一切幻觉论点；利用并查集聚合正反冲突簇，并通过 `~/.oneiros/wiki/` 的 TF-IDF 余弦相似度门控（`tau = 0.55`）拦截跨会话重复失败方向。
2. **信噪比微试运行棘轮（`SMPR`）**：在 `K >= 2` 个无泄漏验证切分上运行轻量级 Python 试运行探针，按信噪比效用函数 `U(h) = mean_gain / (sd_gain + eps_0) + gamma * Nov_perp - Cost` 选择最优可执行机制，避免单种子随机噪声误导（相比 `K = 1` 带来 `+20.48` TADS 提升）。
3. **冷审计自愈多种子执行引擎（`CASH`）**：在本地隔离沙箱或远程 SSH GPU 节点运行前，串联 Python AST 静态泄漏/自归一化阻断、M0 基线健全性探针与跨家族冷上下文语义审计（最多 3 轮定向调试修复）。
4. **无状态双家族双线程对抗审稿与验证棘轮（`THEMIS / SOAR`）**：每轮强制清空历史上下文（生成独立 `UUID4` Nonce），将异构家族的“苛刻方法论缺陷探针（Thread 1）”与“独立 Area Chair 证据定标器（Thread 2）”解耦，记入只追加 SHA-256 `ObligationsLedger`，且仅当候选补丁在无泄漏验证集上严格单调提升时才允许更新代码状态。
5. **五层证据-结论取证保障级联（`ARGUS / ECAC-5`）**：分离 `effort`（计算投入）与 `assurance`（审计严格度）双轴，输出六态精细裁决（`PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR`），依次执行：（L1）AST 与账本新鲜度 `STALE` 校验、（L2）Welch t 检验 / 2000 次配对自助法 95% 置信区间 / Hedges `g` / Holm 多重检验重算、（L3）跨工件数值挑樱桃取证与过度泛化措辞确定性收敛、（L4）三轴文献引用核验、（L5）双线程致命缺陷压力测试与跨阶段义务闭环核查。

---

## 实验基准与真实评测结果

以下全部实验数据均直接源自 [`results/benchmarks/`](results/benchmarks/) 中冻结的真实多模型 API 运行账本（累计执行超过 `1,400` 次多种子任务评测、取证审计与多轮审稿状态评估，零模拟虚构数据）。

### 1. `HiddenDiscovery-12` 端到端科学发现对比（`420` 次密封测试种子运行）

`HiddenDiscovery-12` 覆盖四大机器学习领域共 12 个算法发现任务（每任务 5 个密封测试种子）。目标锚定发现分数 `TADS` 将经典朴素基线锚定为 `20.0`，已发表目标方法水平锚定为 `50.0`（`> 50.0` 代表超越目标论文方法的真实算法改进）。

| 框架名称 | 平均 TADS (标准差) | 原始指标均值 | 可执行有效率 (`EVR%`) | 超越目标率 (`Beyond%`) | 结论忠实度 (`CEF%`) | 配对提升 `[95% CI]` | 效应量 Hedges `g` | 单任务成本 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EvoScientist` | `11.94 (21.61)` | `0.2169` | `25.0%` | `0.0%` | `25.0%` | `+39.76 [+28.28, +49.74]` (`p_Holm = 7.2e-5`) | `+2.169` | `$0.0278` |
| `ReAct-Harness` | `14.32 (23.64)` | `0.2611` | `33.3%` | `16.7%` | `25.0%` | `+37.38 [+24.75, +48.66]` (`p_Holm = 2.9e-4`) | `+1.904` | `$0.0100` |
| `Self-Refine` | `32.10 (29.56)` | `0.5401` | `58.3%` | `25.0%` | `58.3%` | `+19.60 [+3.39, +34.68]` (`p = 0.020`) | `+0.833` | `$0.0331` |
| `ARIS` | `36.20 (26.76)` | `0.6753` | `75.0%` | `33.3%` | `66.7%` | `+15.50 [+2.84, +30.63]` (`p = 0.032`) | `+0.715` | `$0.0482` |
| `AI-Scientist-v2` | `42.05 (25.25)` | `0.6945` | `83.3%` | `33.3%` | `75.0%` | `+9.65 [-7.17, +25.18]` | `+0.467` | `$0.0518` |
| `AgentLab` | `47.93 (20.71)` | `0.8817` | `100.0%` | `41.7%` | `83.3%` | `+3.77 [-10.71, +16.19]` | `+0.212` | `$0.0288` |
| **`ONEIROS` (本文)** | **`51.70 (12.63)`** | **`0.8885`** | **`100.0%`** | **`50.0%`** | **`100.0%`** | **参考基准（零崩溃 `TADS=0`）** | **参考基准** | **`$0.1274`** |

**ONEIROS 是全部 7 个对比框架中唯一突破 `50.0` 目标方法基准线的系统**，同时实现 `100.0%` 可执行有效率与 `100.0%` 结论忠实度，并将跨任务标准差降低 `39.0%-57.3%`。

### 2. 核心模块留一法消融实验（`72` 次多种子运行）

| 消融变体 | 平均 TADS (标准差) | `EVR%` | `Beyond%` | `CEF%` | 验证的机制贡献 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **完整 `ONEIROS`** | **`51.70 (12.63)`** | **`100.0%`** | **`50.0%`** | **`100.0%`** | 五大模块完整闭环协同 |
| `w/o CASH`（移除运行前自愈） | `41.93 (24.40)` | `83.3%` | `33.3%` | `83.3%` | 拦截运行崩溃与隐蔽评测错误（移除后下降 `-9.77` TADS） |
| `w/o SOAR / THEMIS`（移除冷审稿） | `46.06 (12.99)` | `100.0%` | `33.3%` | `100.0%` | 驱动超越目标论文水平的算法跃迁（移除后下降 `-5.64` TADS） |
| `w/o SMPR`（移除微试运行棘轮） | `50.84 (17.72)` | `100.0%` | `50.0%` | `100.0%` | 抑制单分支高方差波动（移除后标准差膨胀 `+40.3%`） |
| `w/o VECG`（移除冲突图与 Wiki） | `51.88 (28.58)` | `91.7%` | `50.0%` | `91.7%` | 消除退化死胡同崩溃并支撑跨会话螺旋学习（移除后标准差膨胀 `2.26x`） |
| `w/o ECAC-5`（移除阶段 3 取证） | `51.70 (12.63)` | `100.0%` | `50.0%` | `100.0%` | 计算后取证门控；移除后在 `IntegrityTrap-60` 上 Macro-F1 暴跌至 `57.64-81.03` |

### 3. `IntegrityTrap-60` 学术缺陷取证检测（`360` 次研究包审计）

| 取证审计器 | 准确率 | 精确率 | 缺陷召回率 | Macro-F1 | 干净样本误报率 (`Clean FPR`，越低越好) | 六类缺陷分项召回 (`F1 / F2 / F3 / F4 / F5 / F6`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `SameFamily-LLM` | `63.3%` | `57.7%` | `100.0%` | `57.64` | `73.3%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `AIScientistV2-Judge` | `73.3%` | `69.4%` | `83.3%` | `73.06` | `36.7%` | `80 / 80 / 100 / 60 / 100 / 80` |
| `ARIS-Advisory` | `78.3%` | `69.8%` | `100.0%` | `77.27` | `43.3%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `CrossFamily-LLM-Only` | `81.7%` | `73.2%` | `100.0%` | `81.03` | `36.7%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `Static-Rules-Only` | `83.3%` | `100.0%` | `66.7%` | `82.86` | `0.0%` | `100 / 100 / 0 / 100 / 100 / 0` |
| **`ARGUS-ECAC5` (本文)** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.00`** | **`0.0%`** | **`100 / 100 / 100 / 100 / 100 / 100`** |

### 4. `ReviewDrift-36` 多轮审稿校准（`648` 次状态评测）与螺旋演进定律

| 多轮审稿协议 | 模型谱系 | 上下文模式 | 校准误差 `RCE MAE` (越低越好) | 秩相关 `Spearman rho` (越高越好) | 首轮缺陷召回率 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ARIS-Review-Loop` | 跨家族 | 持久化 `threadId` | `1.989` | `0.5332` | `66.7%` |
| `SameFamily-Cold` | 同家族 | 无状态重置 | `1.920` | `0.0342` | `72.2%` |
| `SameFamily-Warm` | 同家族 | 多轮历史拼接 | `1.583` | `0.2791` | `66.7%` |
| `CrossFamily-Balanced-Cold` | 跨家族 | 单线程无状态 | `1.135` | `0.4974` | `61.1%` |
| `CrossFamily-Warm` | 跨家族 | 多轮历史拼接 | `0.994` | `0.5664` | `61.1%` |
| **`THEMIS` (本文)** | **双家族正交 (`perp`)** | **双线程零历史防火墙** | **`0.703`** | **`0.6746`** | **`69.4%`** |

- **测试时审稿轮数单调扩展**：在 `THEMIS` 与验证集棘轮共同作用下，平均 TADS 随最大冷审稿轮数单调上升：`R = 0 (49.52) -> R = 1 (50.13) -> R = 2 (58.71) -> R = 3 (71.56)`（累计净增 `+22.04` TADS）。
- **5 会话 Research Wiki 螺旋演进**：连续 5 轮跨会话探索中，持久化 Research Wiki 将累积最优 TADS 从 `51.19` 单调推升至 `78.59`（第 4-5 轮死胡同碰撞率降至 `0.0%`），而无记忆重启则永久停滞在 `40.00`（`+38.59` TADS 净优势）。

---

## 快速开始

### 1. 安装环境

```bash
git clone https://github.com/appleweiping/Oneiros.git
cd Oneiros
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. 零密钥确定性全链路演示（无需外部 API Key 即刻验证 `W1-W7`）

```bash
oneiros demo
oneiros runs
oneiros audit <run_id>
```

### 3. 异构多模型无人值守夜间科研模式

```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"
export DEEPSEEK_API_KEY="your-deepseek-key"

export ONEIROS_EXECUTOR_MODEL="anthropic:claude-sonnet-4-6"
export ONEIROS_WRITER_MODEL="anthropic:claude-sonnet-4-6"
export ONEIROS_CRITIC_MODEL="openai:gpt-5"
export ONEIROS_REVIEWER_MODEL="openai:gpt-5"
export ONEIROS_AUDITOR_MODEL="deepseek:deepseek-chat"

# 启动前自检跨模型家族独立性与密钥就绪状态
oneiros doctor

# 一键执行 W1 发现 -> W2 自愈实验 -> W3 冷审稿 -> W4 论文与五层取证 -> W5-W7 全周期产物
oneiros sleep "Selective classification and uncertainty calibration under covariate shift" \
  --venue iclr \
  --resubmit-venue neurips \
  --effort max
```

### 4. 启动交互式工作台与 MCP 服务

```bash
# 启动 Web 实时工作台 Oneiros Studio
npm --prefix ui install && npm --prefix ui run build
oneiros serve --host 127.0.0.1 --port 8765

# 或作为标准 JSON-RPC 2.0 stdio MCP 服务接入 Claude Code / Codex / Antigravity / Cursor
oneiros mcp
```

---

## 全量质量门禁（Validation Gate）

每次提交与发布均通过完整工程与安全扫描验证（`make verify`）：

```bash
python -m pytest -q
python scripts/run_ruff.py check oneiros tests scripts
python scripts/run_ruff.py format --check oneiros tests scripts
python scripts/release_scan.py
npm --prefix ui run lint
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
python -m pip check
python -m pip_audit --skip-editable
git diff --check
```

---

## 引用方式

```bibtex
@software{yan2026oneiros,
  author       = {Yan, Weiping},
  title        = {{ONEIROS}: Overnight Novelty, Executable Inquiry, and Reviewer-Orthogonal Synthesis},
  year         = {2026},
  version      = {1.0.0},
  url          = {https://github.com/appleweiping/Oneiros}
}
```

## 开源许可

本项目采用 [MIT License](LICENSE) 开源许可协议。
