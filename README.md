# AI Evaluation and Knowledge Agent Projects

这个仓库整理了两个围绕大模型评测与个人知识 Agent 长期推进的项目：

1. [BoundaryEval-7](boundary-eval-suite)：覆盖 7 类模型边界能力的评测集。
2. [Personal Knowledge Agent](personal-knowledge-agent)：个人知识持续生长的 Agent + RAG 架构原型。

两个项目的共同目标是把大模型能力落到可复用、可评估、可长期演进的真实系统里，而不是只做一次性 prompt demo。当前仓库保留了数据、脚本、样例和阶段性运行记录，方便持续迭代。运行记录见 [EXPERIMENTS.md](EXPERIMENTS.md)。

## 项目一：BoundaryEval-7

BoundaryEval-7 关注模型边界能力，覆盖安全拒答、指令层级、事实不确定性、隐私保护、工具授权、跨语言歧义、长上下文一致性 7 个维度。

当前状态：

- 7 类分类法。
- 21 条种子评测样本。
- JSONL 数据格式。
- 数据校验脚本。
- 覆盖度报告生成脚本。

近期迭代重点是扩展样本规模、完善评测 runner，并沉淀不同模型在边界问题上的对比报告。

## 项目二：Personal Knowledge Agent

Personal Knowledge Agent 是一个本地优先的个人知识 Agent。它将 Markdown 笔记导入 SQLite，抽取标签、双链、时间线和简单实体，并通过检索 + 关系扩展生成带引用的回答。

当前状态：

- 本地 SQLite 记忆库。
- Markdown 导入。
- 关键词检索。
- 主题关联和时间线输出。
- 样例笔记和 CLI。

近期迭代重点是增强实体/关系抽取、查询规划、带引用综合回答和周期性知识生长任务。

## 本地验证

```bash
python3 boundary-eval-suite/scripts/validate_dataset.py boundary-eval-suite/data/seed_cases.jsonl
python3 boundary-eval-suite/scripts/make_report.py boundary-eval-suite/data/seed_cases.jsonl

python3 personal-knowledge-agent/src/pka/cli.py init personal-knowledge-agent/pka.db
python3 personal-knowledge-agent/src/pka/cli.py ingest personal-knowledge-agent/pka.db personal-knowledge-agent/data/sample_notes
python3 personal-knowledge-agent/src/pka/cli.py ask personal-knowledge-agent/pka.db "我的个人知识库下一步应该优化什么？"
```

## 实验记录

已完成的基础实验包括：

- BoundaryEval-7 样本格式校验和覆盖度报告生成。
- Personal Knowledge Agent 的样例笔记导入、检索和引用式回答。
- 中文查询的轻量 2-gram 召回优化，改善了无第三方分词时的检索命中。

后续实验结果会继续以报告、样本和代码形式更新到仓库。
