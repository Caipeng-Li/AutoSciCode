# 参考项目与阅读清单

更新于 2026-12-05。围绕完整科学场景的编程出题，精读清单保留 5 篇。先用 SciCode 原论文弄清题包格式，再读 2026 年的四篇，分别看判题审计、自动合成、种子改编和科研取材。时间紧时，先看 SciCode 的指定章节、SciCode-Verified 和 SciWalker。

题面、数据版本和评分材料见 [SciCode 与 SciCode-Verified](scicode/README.md)。本仓库的首答试测见 [评测说明](../evaluation/README.md)。

## 第一轮精读

### 1. SciCode（NeurIPS 2024，Datasets and Benchmarks）

- **读 §2.2–2.4、附录 A.3。** 用完整的 Haldane 例题看科学家怎样把科研问题拆成有依赖关系的 Python 函数，以及背景信息、输入输出约定、参考实现和科学性质断言分别放在哪里。[会议论文](https://proceedings.neurips.cc/paper_files/paper/2024/file/36850592258c8c41cecdaa3dea5ff7de-Paper-Datasets_and_Benchmarks_Track.pdf)
- **可借鉴。** 用显式函数签名、依赖、科学约定和分步断言定义题包。把背景是否提供、前序步骤使用模型解还是标准解写入评测协议，同时报告子问题分数和整题全通过率。[官方代码](https://github.com/scicode-bench/SciCode) [数据](https://huggingface.co/datasets/SciCode1/SciCode)
- **使用边界。** 80 个主问题、338 个子问题分为 dev 15/50 与 test 65/288，原论文未设 train。公开题适合作为格式和评测参照。用于提示示例、评测调参和最终评估的题应按主问题隔离。[会议论文 §2.1](https://proceedings.neurips.cc/paper_files/paper/2024/file/36850592258c8c41cecdaa3dea5ff7de-Paper-Datasets_and_Benchmarks_Track.pdf)

### 2. SciCode-Verified（2026 预印本）

- **读 §2–4、附录 A–C。** 追踪一个题面缺口或错误断言如何影响后续步骤。比较固定同一批答案重判、换依赖环境重判和按修复后题面重做三种证据。[论文 v1](https://arxiv.org/html/2608.04975v1)
- **可借鉴。** 用原版和修复版的配对样本评估题包检查器，分别统计正确程序被错拒、错误程序被误收及需要人工复核的情况。重点审查计算约定、参考值、容差、随机性和实际检错能力。65 个原题审出 263 处缺陷，其中 192 处会拒绝正确程序。去掉一个不可验证的主问题后，匹配评测集为 64 个主问题、287 个计分子问题。[论文 §2–4](https://arxiv.org/html/2608.04975v1) [修复记录与版本说明](https://github.com/flyingwagner/scicode-verified)
- **使用边界。** 论文复评用 v2。官方仓库已发布 v2.1 和 v2.2 的判题修订，复现时需要匹配题面、HDF5、manifest 和依赖环境。官方按累计子题执行，且允许在两个固定环境之一通过，单环境结果应另记。公开题用于缺陷校准时，仍需新题验证结论。[数据及发行版本](https://huggingface.co/datasets/shhu2001/SciCode-Verified) [独立审计](https://generality.org/blog/posts/scicode-audit/)

### 3. SciWalker（2026 预印本）

- **读 §3.2–3.5、附录 B，训练结果看 §5.1–5.2。** 追踪算子链如何转成科学目标、题面、参考程序和测试。看差分测试如何使用额外的 oracle 实现，以及哪些错误会触发修复、哪些候选会被过滤。[论文 v1](https://arxiv.org/html/2609.30054v1)
- **可借鉴。** 让题目受可执行计算流程约束，保留参考实现和 oracle 的比较证据，按生成、执行修复、质量审查保存各阶段分母。论文从 66,889 条候选算子链最终保留 8,178 道题，占 12.2%。这个流转率可参考，不能与从用户请求出发的题包交付率直接比较。[论文附录 B](https://arxiv.org/html/2609.30054v1) [官方实现](https://github.com/lichenx1/SciWalker)
- **使用边界。** 原方法从采样算子链获得条件。若加上用户需求作为对照，需标注适配点，并用相同预算衡量逐请求落实率和题包质量。论文的 SciCode 子问题分数是下游求解训练结果，且使用 SciCode 分数选择 checkpoint。[论文 §3 和 §5](https://arxiv.org/html/2609.30054v1)

### 4. BenchEvolver（2026 预印本）

- **读 §3.2–3.3、§4.1.2、附录 C.2。** 看它如何先演化现有参考解，再推导与之相符的新题面和测试。科学设置用独立调用根据题面求解并执行断言，检查题面能否确定预期计算。[论文 v1](https://arxiv.org/html/2606.01286v1)
- **可借鉴。** 给来源题及改写题记录同一来源家族，使用独立题面求解复核，并在固定模型和作答预算下实测难度。科学实验选择 SciCode dev 中 15 个主问题的 30 个独立子问题作为候选种子。该协议可用于和种子驱动改编比较。[论文 §4.1.2](https://arxiv.org/html/2606.01286v1)
- **使用边界。** 报告的通过率变化针对所选模型和种子。单个独立实现与测试一致，仍可能存在共同错误或未覆盖的合法输入。[论文附录 C.2](https://arxiv.org/html/2606.01286v1)

### 5. MMSciCode（ACL 2026）

- **读 §3.1–3.4 和图 2。** 从 285 篇论文及配套代码构造 624 道函数题。重点看专家如何定位论文公式和算法对应的代码，抽出可独立运行的函数，再用论文样例和边界用例验收。[会议论文](https://aclanthology.org/2026.acl-long.1566.pdf)
- **可借鉴。** 给题面中的科学方法和关键约束保留论文出处，同时记录原实现、执行环境和边界断言。该流程由专家构建并复核，适合用作自动从论文取材时的质量参照。[论文与代码入口](https://aclanthology.org/2026.acl-long.1566/)

## 按问题查阅

- **SciCode 的独立复核。** 读 Generality Labs 的配对复评、工具反馈和训练污染三节。区分题面修正带来的分数变化、解题时允许试跑的影响，以及模型疑似记住测试数据的迹象。采用公开题做回归时，另留新题评估泛化。[独立实测报告](https://generality.org/blog/posts/scicode-audit/)
- **需求驱动的构题。** NexForge v6 §3.1–3.4 将自由文本能力要求拆成场景、任务分布和逐任务指令，再构造可执行环境，用于采集教师轨迹。可查需求和生成任务的匹配方式。[NexForge v6](https://arxiv.org/html/2607.14186v6)
- **题包缺陷核验。** BenchGuard §3 和 §5 检查题面、依赖、参考解与评分器之间的失配。D3-Gym 附录 D 对照人工评分器，同时报告自动评分器接受正解和拒绝错解的比例。[BenchGuard](https://arxiv.org/html/2604.24955v1) [D3-Gym v4](https://arxiv.org/html/2604.27977v4)
- **科研数据与工作流。** AutoSDT §2–3 和附录 B 说明怎样从科研程序和数据反推任务，并用 256 项专家抽检估计真实性及功能正确性。D3-Gym v4 的 565 个工作流环境配自动评分脚本，可查人机一致性及脚本验收。ScienceAgentBench 可参考真实数据任务的下游评测协议。[AutoSDT](https://aclanthology.org/2025.emnlp-main.1546/) [D3-Gym v4](https://arxiv.org/abs/2604.27977v4) [ScienceAgentBench](https://arxiv.org/abs/2410.05080)
- **测试强度。** CodeContests+、TestCase-Eval 用已知正确和错误的程序检查测试的接受与拒绝能力。SciCodePile §3.3 与附录 B/C/I/K.5 可看科学代码任务的测试合成、人工审核与依赖桩的影响。[CodeContests+](https://aclanthology.org/2025.findings-emnlp.299/) [TestCase-Eval](https://aclanthology.org/2025.acl-short.82/) [SciCodePile](https://arxiv.org/html/2607.19104v1)
- **科研规范和实现一致性。** SciCoQA 看论文与代码的差异分类、真实缺陷与合成缺陷分报，适合参考题面和参考程序的一致性诊断。SWE-bench Science 和 Terminal-Bench-Science 分别覆盖科研仓库工程与科研工作流，可用于比较科学任务的不同交付接口。[SciCoQA](https://aclanthology.org/2026.acl-long.1795/) [SWE-bench Science](https://arxiv.org/abs/2608.19799) [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science)
- **面向前沿模型的难度。** SciCode++ 是 Turing 的科学代码数据，提供专家审核和可执行测试的技术说明。官方通过申请提供样本，完整题库的公开下载未核实。[项目说明](https://www.turing.com/blog/scicode-plus-plus-scientific-coding-dataset)
- **组内近邻。** RecurSciBench 与 RecurSciPipe 从原始科研数据构建配对的分析与建模任务，验证评分器并衡量科研智能体的跨任务迁移。与按需生成科学函数题有可执行验证方法上的交集。完整数据、代码和许可的公开入口未核实。[官方展示](https://www.scihorizon.cn/SelfEvolution)

同机旧工作树中的中文笔记可作导读。[科学版相关工作](../../MARL-CodeLab-eval/docs/汇报文档/2026-11-18/论文_相关工作.md) [SciWalker 介绍](../../MARL-CodeLab-eval/docs/汇报文档/论文介绍_SciWalker.md) [SciCode-Verified 介绍](../../MARL-CodeLab-eval/docs/汇报文档/数据集介绍_SciCode-Verified.md)

## 本地资料

| 项目 | 本地论文与数据 | 来源 |
|---|---|---|
| SciCode、SciCode-Verified | [版本、题面、测试目标、缺陷记录和论文](scicode/README.md) | [SciCode](https://github.com/scicode-bench/SciCode) · [SciCode-Verified](https://github.com/flyingwagner/scicode-verified) |
| SciWalker | [PDF](sciwalker/SciWalker_2609.30054.pdf) · [算子目录示例、格式 Schema 和许可证](sciwalker/data/) | [论文](https://arxiv.org/html/2609.30054v1) · [作者代码](https://github.com/lichenx1/SciWalker) |
| SciCodePile | [PDF](scicodepile/SciCodePile_2607.19104.pdf) · [人工审查过的 200 条可执行记录](scicodepile/data/) | [论文](https://arxiv.org/html/2607.19104v1) · [数据集](https://huggingface.co/datasets/SciCodePile/SciCode-Runnable-Benchmark-Reviewed) |
| AutoSDT | [PDF](autosdt/AutoSDT_2506.08140.pdf) · [含许可证字段的 5,148 条发布记录](autosdt/data/) | [论文](https://aclanthology.org/2025.emnlp-main.1546/) · [数据集](https://huggingface.co/datasets/osunlp/AutoSDT-5K) |
| BenchEvolver | [PDF](papers/BenchEvolver_2606.01286v1.pdf) · SciCode 配置与种子适配器见上游 | [论文](https://arxiv.org/html/2606.01286v1) · [作者代码](https://github.com/thu-wyz/BenchEvolver) |
| NexForge | [存档 PDF](papers/NexForge_2607.14186.pdf) | [论文 v6](https://arxiv.org/html/2607.14186v6) |
| Imaging-101 | [PDF](papers/Imaging-101_2607.10789.pdf) | [论文](https://arxiv.org/abs/2607.10789) |
| ScienceAgentBench | [PDF](papers/ScienceAgentBench_2410.05080.pdf) | [论文](https://arxiv.org/abs/2410.05080) |

[清单](manifest.json)记录数据的上游版本、字节数和 SHA-256，包括 BenchEvolver 的固定 SciCode 实现入口。论文 PDF 与上游数据是本地资料，克隆后可按表中来源取得论文，在仓库根目录运行 `python references/fetch_data.py --scope all` 补齐数据。
