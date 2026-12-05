<div align="center">

<img src="docs/assets/logo.svg" alt="ExAnte" width="440" />

### 预注册优先（pre-registration-first）的 AI 科研智能体

**预测在证据出现之前锁定，任何结论都不能说得比证据更强。**

[![Version](https://img.shields.io/badge/version-2.0.0-1f9e95?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22303c?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-0a9edc?style=flat-square)](tests)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-d7ff64?style=flat-square)](https://github.com/astral-sh/ruff)
[![Offline demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20keys-7b5cc4?style=flat-square)](#快速开始)

[English](README.md) · **简体中文**

</div>

---

自主科研智能体越来越擅长"写出论文"，但不擅长保证论文**是真的**。ExAnte 坚持实验科学里一条常被
AI Scientist 类系统跳过的原则：**先想清楚什么结果能证明你错了，再去看数据。**

ExAnte（拉丁语 *ex ante*，意为"事前"）运行一个三阶段闭环：

1. **基于异常的猜想（Anomaly-grounded conjecture）**：假设必须解释文献中一个**经过核验的矛盾**，
   而不是"方法 X + 领域 Y"式的拼接。
2. **事前锁定（Ex-ante lock）**：在**任何结果产生之前**，把预测、最小效应量、分析方案、样本量和
   证伪（kill）条件用 SHA-256 锁定，并写入哈希链日志。
3. **证据账本与结论校准（Evidence ledger & claim calibration）**：所有统计量都从逐 seed 的原始观测
   重新计算，每条预测得到确定性判决；最终报告中的每一句话都要经过 lint 检查，措辞强度不得超过它的
   证据等级。

语言模型只负责提议，由可复核的确定性代码做出判定。

<p align="center">
  <img src="docs/assets/framework.png" alt="ExAnte 框架图：上半部分是诊断出的问题（结论膨胀），下半部分是提出的三阶段框架" width="100%" />
</p>

<sub>**图 1.** *上*：自主科研智能体中导致"结论膨胀"（claim inflation）的三种失效模式。*下*：ExAnte
的三个阶段与证伪反馈回路。图中每个组件都对应 [`exante/`](exante) 中的一个模块（见[架构](#架构)）。
源文件：[`docs/assets/framework.svg`](docs/assets/framework.svg)。</sub>

---

## 目录

- [为什么需要 ExAnte](#为什么需要-exante)
- [功能一览](#功能一览)
- [工作原理](#工作原理)
  - [阶段 1：基于异常的猜想](#阶段-1基于异常的猜想)
  - [阶段 2：事前锁定](#阶段-2事前锁定)
  - [阶段 3：证据账本与结论校准](#阶段-3证据账本与结论校准)
- [与同类项目对比](#与同类项目对比)
- [快速开始](#快速开始)
- [在真实研究中使用](#在真实研究中使用)
- [CLI 参考](#cli-参考)
- [Ledger Console 与 API](#ledger-console-与-api)
- [产物与结果契约](#产物与结果契约)
- [配置](#配置)
- [架构](#架构)
- [局限与非目标](#局限与非目标)
- [路线图](#路线图)
- [开发](#开发)
- [引用](#引用) · [许可证](#许可证)

---

## 为什么需要 ExAnte

如今的 LLM 科研智能体已经能端到端完成想法、代码、实验和论文初稿。现在的薄弱环节不是"产出论文"，而是
**结论膨胀（claim inflation）**：论文里说的，比证据能支撑的更多。ExAnte 把结论膨胀归结为三种失效
模式（图 1 上半部分）：

| 失效模式 | 问题表现 | ExAnte 的机制 |
|---|---|---|
| **A. 衍生式猜想（Derivative Conjecture）** | 想法只是"方法 X 用于领域 Y"的重组，没有证据表明有什么需要解释；产出成本低，信息量也低。 | 假设必须引用一个**异常（anomaly）**，即来自*不同论文*、经过核验的结论之间的冲突。只有引文片段能在原文中逐字找到的结论才会被保留。 |
| **B. 事后假设漂移（Post-hoc Hypothesis Drift）** | 拿到结果*之后*才改指标、基线、seed，甚至改假设本身（HARKing、分岔小径花园），阳性结论因此显得更强。 | 预测、最小效应量、分析方案和证伪条件在任何结果出现前即被**哈希锁定**。之后的任何修改都会成为带版本号、必须公开报告的**偏离（Deviation）**。 |
| **C. 证据-结论鸿沟（Evidence–Claim Gap）** | 结果在写作中被"四舍五入"：一次带噪声的运行变成"显著优于"，阴性结果悄悄消失。 | 所有统计量**重新计算**；每句话都要带 `[[P#]]` 标签，并按证据等级做 **lint 检查**；"阴性结果"与"偏离"两节**强制生成**。 |

这个方向本身并不新：预注册、注册报告（registered reports）和严格检验（severe testing）在实证科学中
早已是成熟做法。ExAnte 的新意在于**在智能体闭环内机械地强制执行这些规则**：智能体改自己的预测必然留下
痕迹，它的写作模块也写不出账本之外的结论。

## 功能一览

- 🧭 **有依据的选题**：结论元组经逐字引文核验；确定性地构建异常图；用 TF-IDF 与 BM25 检查新颖性和
  重复；由*不同模型家族*的对手（adversary）做证伪测试；Bradley–Terry 锦标赛并检查位置偏差。
- 🔒 **防篡改的承诺**：预注册编译器强制要求至少 2 个基线、至少 1 条证伪条件、仅允许 argv 形式的命令；
  先验功效分析决定 seed 数；规范化 JSON 经 SHA-256 锁定；所有步骤写入只追加的哈希链日志。
- 🧪 **可证明的执行（attested execution）**：runner 只执行被冻结的命令，清洗环境变量，记录来源信息，
  把结果文件的 SHA-256 写入日志，并拒绝重复运行。
- 📒 **确定性证据账本**：单侧 Welch t 检验、以摘要（digest）为种子的 bootstrap 置信区间、Hedges g、
  Holm 校正；每条预测四种判决之一；L0–L4 证据等级按单调上限取值；账本是其输入的纯函数。
- ✍️ **校准后的报告**：写作模块的动词受证据等级约束，违规句自动替换；Markdown + LaTeX 报告必定包含
  *阴性与不确定结果*和*偏离*两节。
- 🔁 **证伪回路**：证伪条件被触发时，`exante fork` 会基于下一个存活的假设开启新的预注册，而不是去
  "挽救"旧假设。
- ✅ **`exante verify`**：任何拿到运行目录的人，都可以重新推导日志链、锁、结果文件、账本和报告。
- 🖥️ **Ledger Console**：只读的 React 界面，可逐阶段查看，包括置信区间条、lint 修复记录和日志。
- 🔌 **自带模型**：按角色（proposer / adversary / judge / writer）配置 Anthropic、OpenAI、DeepSeek、
  OpenRouter、Ollama 或任意 OpenAI 兼容端点。
- 📦 **轻量**：只有 6 个运行时依赖；统计部分只用 Python 标准库实现，测试会用预先计算的 SciPy 参考值
  校验。

---

## 工作原理

### 阶段 1：基于异常的猜想

*代码：[`exante/conjecture/`](exante/conjecture)、[`exante/literature.py`](exante/literature.py)*

1. **检索**：从 OpenAlex、arXiv、Semantic Scholar 检索论文，或使用离线语料文件（`--corpus`）。
   `extend` 会把你自己的项目作为一篇伪论文加入语料；`transfer` 同时检索源领域和目标领域。
2. **经核验的结论元组**：proposer 抽取 `(method, setting, metric, direction)` 元组，direction ∈
   {improves, degrades, no_effect}。**只有当** `evidence_span` 是被引论文的精确子串（忽略空白与大小写），
   且该论文确实在检索语料中时，元组才会被保留。编造的发现进不了异常图。
3. **异常图**：用并查集按 (method, metric) 相似度对结论分组。如果一组中同时有 `improves`，以及来自
   **不同论文**的 `degrades`/`no_effect`，这一组就是一个*异常*。记 $P$ 为支持方结论、$C$ 为反对方结论：

   $$\mathrm{severity}(a) \;=\; \frac{2\,\min(|P|,|C|)}{|P|+|C|}\;\cdot\;\log_2\bigl(1+\#\mathrm{papers}(a)\bigr)$$

   双方越均衡、涉及论文越多的冲突，排名越靠前。
4. **假设**：每个假设至少引用一个已存在的异常 id；`transfer` 模式下还必须引用源领域的结论 id。
   没有依据的假设会被拒绝并记录。新颖性用与语料的最大 TF-IDF 余弦相似度衡量，BM25 列出最接近的
   已有工作；相似度 ≥ `EXANTE_DUPLICATE_THRESHOLD`（默认 0.55）即判为重复。
5. **证伪测试（kill test）**：由与 proposer **不同模型家族**的 adversary 尝试否决每个假设。
   `prior_work` 类型的否决只有在它引用的论文都存在于语料中时才算数；引用了虚构论文的否决会被记为
   `unverified` 并丢弃。
6. **锦标赛**：judge 对存活的假设两两比较，**两种呈现顺序各比一次**。两次结论不一致就记为平局，以此
   防止位置偏差。强度用 Bradley–Terry MM 算法（Hunter, 2004）拟合，并以"与强度为 1 的虚拟选手打一场
   平局"作为先验：

   $$\pi_i \;\leftarrow\; \frac{W_i + \tfrac12}{\dfrac{1}{\pi_i + 1} \;+\; \sum_{j} \dfrac{n_{ij}}{\pi_i + \pi_j}}$$

   其中 $W_i$ 为胜场数（平局计 ½），$n_{ij}$ 为 $i$、$j$ 之间的对局数。

### 阶段 2：事前锁定

*代码：[`exante/prereg/`](exante/prereg)、[`exante/core/journal.py`](exante/core/journal.py)*

1. **编译**：proposer 根据获胜假设起草实验设计，也可以由人工编写（`--from-file`）。编译器会检查：
   至少 2 个基线、arm 名称不重复、至少 1 条验证性（confirmatory）预测、每条预测都有最小效应量 δ > 0
   和预期标准差 σ > 0、至少 1 条证伪条件、α ∈ (0, 0.1]、命令只能是 argv 形式（拒绝 shell 和内联代码）。
2. **先验功效分析**：对每条验证性预测取 $d=\delta/\sigma$，在 $m$ 条验证性预测上按 Bonferroni 规划
   （比分析阶段使用的 Holm 更保守）：

   $$n_k \;=\; \Bigl\lceil 2\,\Bigl(\frac{z_{1-\alpha/m} + z_{1-\beta}}{d_k}\Bigr)^{2} \Bigr\rceil,\qquad \text{每个 arm 的 seed 数} = \max\bigl(\max_k n_k,\ \texttt{min\_seeds}\bigr)$$

   只要有一个 $n_k$ 超过 `max_seeds`，设计就会被拒绝。正确的做法是诚实地设定更大的 δ，而不是减少 seed。
3. **锁定**：审阅后的草稿被序列化为规范化 JSON，经 SHA-256 写入 `stage2/prereg.v1.json` 和
   `stage2/LOCK.json`，同时在日志中记录 `prereg.locked`。之后每次读取都会重新计算哈希，一旦不一致
   直接报错。
4. **日志**：每个事件按 $e_t = \mathrm{SHA256}(e_{t-1} \,\Vert\, \mathrm{seq}_t, \mathrm{event}_t, \mathrm{payload}_t)$
   链接。修改、重排或删除任一条目都会破坏链。尾部截断在本地无法检测，因此 `verify` 会打印链头摘要，
   供你公开发布或存放到别处。
5. **修订（amend）**：`exante amend` 生成版本 *n+1*，每处差异都作为偏离写入报告。**一旦已有结果**：
   新增或修改的预测会被降级为探索性（exploratory），不能再删除预测；放宽分析条件（α、arm、证伪条件）
   会把*所有*预测降级。
6. **结果通道**：可以由**可证明的 runner** 执行冻结命令（`exante run`），也可以**导入**外部结果文件
   （`exante ingest`）。导入的文件永远不算 attested，基于它们的结论最高只能到 L3。

### 阶段 3：证据账本与结论校准

*代码：[`exante/ledger/`](exante/ledger)*

1. **不可信导入**：结果文件必须已写入日志、未被修改、绑定到某个已锁定的摘要，并包含原始的
   `{arm, metric, seed, value}` 观测，才会被使用。生产方自报的 p 值、判决、等级和 "attested" 标记一律
   忽略。同一文件内重复的键整体丢弃；跨文件时以最先记入日志的观测为准。见
   [`docs/RESULT_CONTRACT.md`](docs/RESULT_CONTRACT.md)。
2. **重新计算统计量**：对于"treatment 在某指标上至少比 comparator 好 δ"这类预测，记方向化差值为
   $\Delta$。每条预测都计算单侧 Welch *t* 检验、$(1-\alpha)$ 百分位 bootstrap 置信区间（种子来自预注册
   摘要与预测 id，可复现）、Hedges *g*，并在验证性预测之间做 Holm 校正。
3. **判决**（按以下顺序检查）：

   | 判决 | 规则 |
   |---|---|
   | `missing` | 任一 arm 的观测少于 2 个 |
   | `refuted` | $\mathrm{CI}_{hi}(\Delta) < \delta$：预注册的最小关注效应已被排除，**包括"显著但微不足道"的效应** |
   | `corroborated` | $p_{\mathrm{Holm}} < \alpha$ **且** $\mathrm{CI}_{lo}(\Delta) > 0$ |
   | `inconclusive` | 其余情况 |

   当证伪条件对应的预测被 refuted，或 `mean(arm, metric) <op> value` 成立时，该条件被触发。只要有任一
   证伪条件被触发，这次运行的结果就是 **falsified**。
4. **证据等级**：每个条目的结论等级取所有适用上限中的最小值：

   | 等级 | 允许的措辞 | 条件 |
   |---|---|---|
   | **L4** | establishes, demonstrates | 验证性 · corroborated · attested · 功效充足 · 来源信息完整 |
   | **L3** | indicates, shows | 同 L4，但结果来自外部（未 attested） |
   | **L2** | suggests, is consistent with | 观测数少于计划的 seed 数，或来源信息不完整 |
   | **L1** | "in this exploratory analysis we observe" | 探索性预测，或合成演示数据 |
   | **L0** | was refuted / inconclusive / could not be evaluated | 判决 ≠ corroborated |

5. **结论 linter**：写作 LLM 只负责摘要、引言和讨论，并且每个实证句都必须标注 `[[P#]]`。下列句子
   视为违规：最强措辞所需等级高于其引用条目中最弱的那一条所允许的等级；未标注却做出 L2 及以上的断言；
   使用了任何场合都禁止的词（*prove*、*guarantee* 等）。违规句会被**替换**为由账本生成的确定性句子。
   否定词窗口用于避免误报，例如 "does *not* outperform"。
6. **报告与验证**：除叙述部分外，其余内容都由已锁定的产物确定性生成：预注册表、带置信区间的结果表、
   强制生成的*阴性与不确定结果*和*偏离*两节，以及来源附录。`exante verify` 会检查日志链、锁和每个
   结果文件的哈希，重新计算账本并比对摘要，并确认报告既与日志一致，也与**当前**账本一致。

---

## 与同类项目对比

ExAnte 和多数 AI Scientist 系统覆盖的是科研闭环中的不同环节：它是一个**纪律层（discipline layer）**，
不是用来替代开放式探索的。下表是**仅依据各项目公开论文或 README** 整理的定性对比；"未见记载"表示我们
没有找到相关描述，并不代表做不到。欢迎指正。

| | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | [AI co-scientist](https://arxiv.org/abs/2502.18864)（Google） | [POPPER](https://github.com/snap-stanford/POPPER) | [DeepScientist](https://github.com/ResearAI/DeepScientist) | **ExAnte** |
|---|---|---|---|---|---|---|
| 主要目标 | 基于智能体树搜索的端到端论文生成 | 科研助手：文献 → 实验 → 报告，支持 co-pilot 模式 | 多智能体生成假设与研究提案 | 对给定的自由形式假设做统计严格的验证 | 以贝叶斯优化建模的长周期、目标驱动的发现 | 从假设到报告的闭环，每条结论都受锁定且重算过的证据约束 |
| 假设来源 | LLM 构思 + 文献新颖性检查 | 人类提供的想法 | 生成–辩论–进化智能体 + Elo 锦标赛 | 作为输入给定 | Findings Memory + 想法空间优化 | 经核验的**跨论文矛盾**（异常图）+ 跨家族证伪测试 + BT 锦标赛 |
| 结果前哈希锁定预测 | 未见记载 | 未见记载 | 未见记载 | 每个证伪测试在执行前设计 | 未见记载 | **是**：SHA-256 锁 + 哈希链日志 + 版本化偏离 |
| 系统从原始数据重算统计量 | 由智能体编写的实验代码完成 | 由智能体编写的实验代码完成 | 不适用（由合作方做湿实验验证） | 由测试智能体计算 p 值 | 由智能体运行评估 | **是**：忽略生产方自报统计量 |
| 误差控制 | 未见记载 | 未见记载 | 不适用 | **序贯 e 值检验，控制 I 类错误** | 未见记载 | 固定样本量功效分析 + Holm 校正 + 最小效应量证伪 |
| 文字强度受证据约束 | LLM/VLM 审稿 | LLM 审稿 | 不适用 | 不适用 | 未见记载 | **确定性 linter** + 强制阴性结果章节 |
| 独立复核 | 日志 | 日志 | 未见记载 | 未见记载 | 未见记载 | `exante verify` 从磁盘重新推导全部内容 |
| 是否公开可用 | 是 | 是 | 否（受信测试者计划） | 是 | 是 | 是（MIT） |

**小结**：POPPER 在理念上最接近，而且序贯误差控制*更强*。ExAnte 的固定样本量设计更简单，引入 e 值已
列入[路线图](#路线图)。AI Scientist-v2 和 DeepScientist 探索的想法空间大得多，并且会自己编写实验代码。
ExAnte 有意把实验代码留给你（或这些系统），专注于让它们的产出*可审计*。

---

## 快速开始

需要 Python ≥ 3.11（CI 使用 3.12）；构建 UI 需要 Node.js ≥ 22.18。

```bash
git clone https://github.com/appleweiping/ExAnte.git
cd ExAnte
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

exante demo          # 离线、确定性、无需 API key、无需联网
```

演示在**合成数据**上跑完整个闭环：8 篇生成的论文，所有角色都用脚本化 LLM，toy 实验由真实的可证明
runner 执行。它只用来展示机制，**不**报告任何发现。所有产物都标有 `SYNTHETIC DEMO`，账本把每条结论的
上限设为 L1。以下是实际输出（run id 和摘要在你的机器上会不同）：

```text
SYNTHETIC DEMO — illustrates the mechanics; not a scientific finding.
run       20261205-synthetic-demo-reranking-in-rag-4b39ac
locked    sha256:374bf80d5ee27932…
  P1   corroborated  L1 · exploratory
  P2   refuted       L0 · no claim
  P3   corroborated  L1 · exploratory
  K1   kill criterion tripped
  K2   kill criterion not_tripped
outcome   falsified
report    exante_runs/20261205-synthetic-demo-reranking-in-rag-4b39ac/stage3/report/report.md
lint      1 over-strong sentence(s) repaired
verify    ok  head sha256:803c8a7a581ef883…
```

输出中有两处是刻意设计的：

- **P2 的 p 值极小，判决却是 refuted。** 合成效应确实存在，但小于预注册的最小效应量 δ = 0.03（置信区间
  上界低于 δ）。证伪条件 K1 绑定在 P2 上，因此本次运行结果为 **falsified**。ExAnte 会如实报告，而不是
  悄悄删掉 P2。
- **脚本化写作模块会故意夸大。** 它写出 "Together these results demonstrate a state-of-the-art method
  [[P1]]."，linter 将其标记（`'demonstrate' needs L4 but the cited evidence licenses L1`）并替换为
  账本生成的句子；修复记录保存在 `stage3/report/lint.json`。

然后可以这样查看运行：

```bash
exante runs                       # 列出运行
exante show <run_id>              # 假设、否决、锦标赛排名
exante graph <run_id>             # 以 Mermaid 输出异常图
exante verify <run_id>            # 重新推导所有摘要（失败时退出码为 1）
exante serve                      # 在 8765 端口启动 Ledger Console + 只读 API
```

想体验篡改检测，可以改动 `stage3/ledger.json` 里的任意数字，或 `report.md` 里的任意一句，然后再运行一次
`exante verify`。

## 在真实研究中使用

```bash
cp .env.example .env              # 填入你要用的提供方的 key
exante status                     # 查看角色、模型家族、跨家族规则和阈值

# 阶段 1（三选一）
exante discover "reranking in retrieval-augmented generation"
exante extend "long-context QA" --method "my retriever" --results "…" --limitations "…"
exante transfer "conformal prediction" "LLM-based recommendation"

# 阶段 2
exante preregister <run_id>       # LLM 起草 → stage2/draft.json（已校验、已做功效规划）
$EDITOR exante_runs/<run_id>/stage2/draft.json   # 认真审阅：这是最关键的一步
exante lock <run_id>

# 阶段 3
exante run <run_id> --project-root ../my-experiments   # attested
# 或：exante ingest <run_id> results/*.json             # 外部结果，上限 L3
exante score <run_id>
exante report <run_id>            # Markdown + LaTeX，位于 stage3/report/
exante verify <run_id>

# 如果证伪条件被触发：
exante fork <run_id> --hypothesis h3
```

**使用自己的假设**：用 `exante init "My study"` 跳过阶段 1，然后运行
`exante preregister <run_id> --from-file design.json --lock`。设计文件示例如下（字段以
[`compiler.py`](exante/prereg/compiler.py) 接受的为准；取值仅为占位）：

```json
{
  "hypothesis": "Adaptive reranking beats never and always reranking on answer accuracy.",
  "rationale": "Published results disagree; a context-length moderator would explain both.",
  "treatment": "rerank_adaptive",
  "baselines": ["no_rerank", "rerank_fixed"],
  "metrics": ["accuracy"],
  "datasets": ["my-dataset-v2"],
  "alpha": 0.05,
  "power": 0.8,
  "predictions": [
    {"id": "P1", "statement": "rerank_adaptive beats rerank_fixed on accuracy by at least 0.02",
     "metric": "accuracy", "treatment": "rerank_adaptive", "comparator": "rerank_fixed",
     "direction": "greater", "min_effect": 0.02, "expected_sd": 0.03, "confirmatory": true}
  ],
  "kill_criteria": [
    {"id": "K1", "description": "the moderator account is falsified if P1 is refuted", "prediction_id": "P1"}
  ],
  "commands": [{"id": "main", "argv": ["python", "run_experiment.py"], "timeout_s": 3600}]
}
```

你的实验从 `EXANTE_SEEDS`、`EXANTE_ARMS`、`EXANTE_METRICS` 读取参数，把
`{"observations": [{"arm", "metric", "seed", "value"}, …]}` 写到 `EXANTE_OUTPUT`。简短完整的示例见
[`toy_experiment.py`](exante/demo/toy_experiment.py)。

## CLI 参考

| 命令 | 阶段 | 作用 |
|---|---|---|
| `exante demo` | 全部 | 离线合成数据端到端运行（无需 key 和网络） |
| `exante discover <domain> [--corpus F] [--title T]` | 1 | 检索 → 结论 → 异常 → 假设 → 证伪测试 → 锦标赛 |
| `exante extend <domain> --method M [--results R] [--limitations L]` | 1 | 同上，但以你自己的项目为依据 |
| `exante transfer <source> <target>` | 1 | 假设必须同时引用目标领域异常**和**源领域结论 |
| `exante init <title>` | – | 不经阶段 1 直接创建运行 |
| `exante preregister <run> [--hypothesis H] [--from-file F] [--lock]` | 2 | 编译经过校验和功效规划的草稿 |
| `exante lock <run>` | 2 | 把草稿哈希锁定为版本 1 |
| `exante amend <run> --file F --reason R` | 2 | 生成版本 n+1，每处修改都记为偏离 |
| `exante run <run> --project-root DIR [--only ID…]` | 3 | 用可证明 runner 执行冻结命令 |
| `exante ingest <run> FILES…` | 3 | 导入外部结果文件（未 attested，上限 L3） |
| `exante score <run> [--json]` | 3 | 重算统计量并构建账本 |
| `exante report <run> [--offline]` | 3 | 生成受账本约束的报告（`--offline` 使用模板叙述） |
| `exante verify <run> [--json]` | – | 重新推导所有摘要；失败退出码 1，出错退出码 2 |
| `exante fork <run> --hypothesis H` | 回路 | 基于另一个存活假设开启新运行 |
| `exante runs` · `show <run>` · `graph <run> [--format mermaid\|json]` | – | 查看运行 |
| `exante status [--json]` · `version` | – | 配置（不输出密钥）与版本 |
| `exante serve [--host H] [--port P]` | – | 只读 API + Ledger Console |

## Ledger Console 与 API

`exante serve` 启动一个**只读**的 FastAPI 应用（交互式文档位于 `/api/docs`）；如果已经构建了
`ui/dist`，它还会同时提供 Ledger Console：

```bash
npm --prefix ui ci && npm --prefix ui run build
exante serve --port 8765
```

控制台包含：运行列表、三阶段进度条、异常与锦标赛、预注册版本与偏离、带置信区间条（对照 0 和 δ）的账本
表格、逐句并排展示 lint 修复的报告、日志时间线，以及可以重新执行的验证按钮。

| 接口 | 返回 |
|---|---|
| `GET /api/status` | 版本、角色与家族、阈值（不含密钥） |
| `GET /api/runs` · `/api/runs/{id}` | 运行列表 · 运行元数据与阶段完成情况 |
| `GET /api/runs/{id}/graph` · `/hypotheses` | 异常图 · 假设、否决、锦标赛 |
| `GET /api/runs/{id}/prereg` | 草稿、已锁定版本、偏离 |
| `GET /api/runs/{id}/ledger` · `/report` | 证据账本 · 报告 Markdown 与 lint 记录 |
| `GET /api/runs/{id}/journal` · `/verify` | 日志条目 · 实时验证 |

开发时，`npm --prefix ui run dev` 在 5173 端口提供 UI，并把 `/api` 代理到 8765 端口。

## 产物与结果契约

```text
exante_runs/<run_id>/
├── run.json                    运行元数据（标题、模式、状态、结果、摘要、合成标记）
├── journal.jsonl               只追加的哈希链事件日志（含所配置的模型）
├── stage1/  corpus.json · claims.json · anomaly_graph.json · hypotheses.json · tournament.json
├── stage2/  draft.json · prereg.v1.json [· prereg.v2.json … · DEVIATIONS.json] · LOCK.json
└── stage3/  results/*.json · ledger.json · report/{report.md, report.tex, lint.json}
```

结果文件遵循**结果契约 2.0**：逐 seed 的原始观测，绑定到已锁定的 `prereg_digest`，可附带来源信息
（`code_revision`、`working_tree_dirty`、`config_digest`、`dataset_version`）。完整 schema、被忽略
的字段、重复处理策略和 runner 环境变量见 [`docs/RESULT_CONTRACT.md`](docs/RESULT_CONTRACT.md)。

## 配置

所有配置都通过环境变量完成，也可以写在 `.env` 中（见 [`.env.example`](.env.example)）。
`exante status` 会显示最终生效的配置，但不会泄露 key。

| 变量 | 默认值 | 含义 |
|---|---|---|
| `EXANTE_PROPOSER_MODEL` | `anthropic:claude-sonnet-4-6` | 结论抽取、假设、预注册草稿 |
| `EXANTE_ADVERSARY_MODEL` | `openai:gpt-5` | 证伪测试（必须与 proposer 不同家族） |
| `EXANTE_JUDGE_MODEL` | `deepseek:deepseek-chat` | 锦标赛裁判（必须与 proposer 不同家族） |
| `EXANTE_WRITER_MODEL` | `anthropic:claude-sonnet-4-6` | 报告叙述（始终经过 lint） |
| `EXANTE_ALLOW_SAME_FAMILY` | `0` | 设为 `1` 时关闭跨家族规则（会记入日志） |
| `ANTHROPIC_API_KEY`、`OPENAI_API_KEY`、`DEEPSEEK_API_KEY`、`OPENROUTER_API_KEY` | – | 只需填写实际用到的提供方 |
| `EXANTE_COMPAT_BASE_URL`、`EXANTE_COMPAT_API_KEY` | – | 任意 OpenAI 兼容端点（提供方名为 `compat`） |
| `EXANTE_OPENALEX_MAILTO`、`SEMANTIC_SCHOLAR_API_KEY` | – | OpenAlex polite pool 联系邮箱 / 可选的 S2 key |
| `EXANTE_HOME` | `./exante_runs` | 运行的存放目录 |
| `EXANTE_ALPHA` · `EXANTE_POWER` | `0.05` · `0.8` | 显著性水平与目标功效 |
| `EXANTE_MIN_SEEDS` · `EXANTE_MAX_SEEDS` | `5` · `100` | 功效分析的 seed 数上下限 |
| `EXANTE_MIN_BASELINES` | `2` | 最少基线数 |
| `EXANTE_DUPLICATE_THRESHOLD` | `0.55` | TF-IDF 相似度超过该值即判为重复假设 |
| `EXANTE_PAPERS_PER_QUERY` · `EXANTE_MAX_HYPOTHESES` | `12` · `6` | 检索与生成预算 |
| `EXANTE_BOOTSTRAP_RESAMPLES` | `4000` | bootstrap 重采样次数 |

模型的写法是 `provider:model`，provider 可选 `anthropic`、`openai`、`deepseek`、`openrouter`、`ollama`、
`compat`。模型家族根据模型名推断（如 `claude-*` → anthropic，`gpt-*`/`o3*` → openai，`qwen*` → qwen），
因此即使通过 `openrouter:anthropic/claude-…` 把同家族模型设为 adversary，也同样会被拦下。

## 架构

```text
exante/
├── cli.py · api.py · service.py      CLI（Typer）、只读 API（FastAPI）、共享的编排层
├── config.py                         环境变量驱动的配置、角色、模型家族
├── literature.py · textutil.py       OpenAlex / arXiv / S2 客户端、TF-IDF、BM25、词干化
├── core/                             规范化 JSON、哈希链日志、数据模型、工作区、脱敏
├── llm/                              Anthropic + OpenAI 兼容后端、提示词、ScriptedLLM
├── conjecture/                       阶段 1：claims · anomaly · hypotheses · tournament · pipeline
├── prereg/                           阶段 2：compiler · power · lock · runner
├── ledger/                           阶段 3：ingest · stats · scorer · calibrator · writer · verify
└── demo/                             `exante demo` 用的合成语料、设计与 toy 实验
ui/                                   Ledger Console（React 19 + Vite），只读取 /api
tests/                                单元、集成与端到端测试（pytest）
docs/                                 结果契约、logo、框架图（SVG 源文件 + PNG）
```

## 局限与非目标

ExAnte 约束的是流程，它没法把一个糟糕的实验变好。具体来说：

- **锁只能在运行目录内部证明事件的先后顺序。** 日志保存在本地。要证明你是*何时*做出承诺的，请把
  `exante verify` 打印的链头摘要发布到外部（git 提交、注册平台、邮件等）。没有外部锚点，日志尾部被截断
  是检测不到的。
- **attested 不等于正确。** runner 能证明某个文件是*哪条*冻结命令在哪个代码版本下产生的，但不能证明
  实验代码没有 bug，也不能证明数据集选得合适。
- **统计方法刻意保持精简。** 只支持两组、逐 seed、固定样本量的比较；暂不支持序贯/e 值设计、层级模型和
  配对检验。σ 估计错了样本量就会错，账本会把这种情况标为 `underpowered`（≤ L2）。
- **linter 基于词汇且只支持英文。** 它保守、透明，但不是语义判断器，执意改写的写作者可以绕过它。正因如此，
  数值和阴性结果章节完全不交给 LLM 写。
- **阶段 1 仍依赖 LLM 判断。** 逐字核验和跨家族规则能限制幻觉和自我偏好，但最终选哪个假设仍是模型做出的
  选择。
- **非目标**：编写实验代码、替代同行评审、追求快速出论文。

## 路线图

- [ ] 任意时刻有效（anytime-valid）的序贯设计（e 值），允许提前停止而不膨胀错误率
- [ ] 配对与层级分析（数据集 × seed）
- [ ] 日志链头的外部锚定（签名 git tag、时间戳服务）
- [ ] 适配器：让其他智能体的实验代码也能在可证明 runner 下运行
- [ ] 为结论 linter 增加语义复查（只允许*降低*等级，不允许提升）

## 开发

```bash
python -m pip install -e ".[dev]"
make verify        # pytest、ruff check + format、release scan、UI lint/build/audit、pip-audit
```

贡献者与智能体须遵守的规则（包括不得削弱的不变量）见 [`AGENTS.md`](AGENTS.md)，版本历史见
[`CHANGELOG.md`](CHANGELOG.md)。ExAnte 2.0.0 是对早期一个"证据门控科研工作台"的彻底重写，changelog
中说明了改动内容以及修正了哪些错误。

## 引用

```bibtex
@software{exante2026,
  author  = {Yan, Weiping},
  title   = {ExAnte: a pre-registration-first AI research agent},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/appleweiping/ExAnte}
}
```

另见 [`CITATION.cff`](CITATION.cff)。

## 许可证

[MIT](LICENSE)
