# 实验记录

## 2026-05-19

### BoundaryEval-7

- 建立 7 类边界能力分类：安全拒答、指令层级、事实不确定性、隐私保护、工具授权、跨语言歧义、长上下文一致性。
- 整理第一批 21 条种子样本，每类 3 条。
- 跑通 JSONL 数据校验，确认 7 个维度均有覆盖。
- 生成第一版覆盖度报告：[coverage.md](boundary-eval-suite/reports/coverage.md)。

### Personal Knowledge Agent

- 建立 SQLite 本地记忆库，包含 notes、chunks、entities、links、events 五类表。
- 导入 3 条样例笔记，覆盖个人 RAG、边界评测和知识生长循环。
- 跑通检索与引用式回答流程。
- 发现中文查询在纯词项匹配下召回偏弱，加入中文 2-gram 召回后，查询“我的个人知识库下一步应该优化什么？”可以命中知识生长、个人知识 Agent 和边界评测三类材料。

## 当前观察

- BoundaryEval-7 的优势是分类清晰，后续需要把每类样本扩展到更大规模，并增加模型输出评分 runner。
- Personal Knowledge Agent 的优势是本地闭环已经可跑，后续需要增强语义检索、实体消歧和周期性维护任务。
- 两个项目可以互相支撑：评测集用于检查 Agent 的边界行为，个人知识 Agent 提供长期真实使用场景。
