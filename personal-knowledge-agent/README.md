# Personal Knowledge Agent

Personal Knowledge Agent 是一个“个人知识持续生长”的 Agent + RAG 架构原型。它把个人收集的文章、笔记、项目记录、会议纪要和想法沉淀为可检索、可关联、可随时间更新的知识网络。

核心目标：

- 让个人知识不只是被搜索，而是能被关联。
- 让 Agent 根据时间推进发现旧知识的新关系。
- 让知识库形成“主题、实体、时间线、来源”四个维度的记忆。

## 当前能力

- 从 Markdown 笔记导入本地 SQLite。
- 自动抽取标签、双链 `[[topic]]`、日期和简单实体。
- 基于关键词重叠做轻量检索。
- 给出答案草稿、引用来源、相关笔记和时间线。
- 保留可替换接口，便于接入向量数据库、外部模型 API 和更复杂的 Agent planner。

## 快速开始

```bash
python3 personal-knowledge-agent/src/pka/cli.py init personal-knowledge-agent/pka.db
python3 personal-knowledge-agent/src/pka/cli.py ingest personal-knowledge-agent/pka.db personal-knowledge-agent/data/sample_notes
python3 personal-knowledge-agent/src/pka/cli.py search personal-knowledge-agent/pka.db "RAG 如何随着时间变好"
python3 personal-knowledge-agent/src/pka/cli.py ask personal-knowledge-agent/pka.db "我的个人知识库下一步应该优化什么？"
```

## 架构演进

当前版本先保留本地、透明、可解释的最小闭环：

```text
Markdown/网页摘录/会议纪要
        |
        v
Ingestion -> SQLite notes/chunks/entities/links/events
        |
        v
Retriever -> graph expansion -> timeline rerank
        |
        v
Agent answer with citations and next actions
```

模型增强层主要承担：

- 更稳定的实体抽取和关系抽取。
- Query planning：先判断需要查主题、查时间线还是查来源。
- 生成带引用的综合回答。
- 定期执行“知识生长”：发现重复、冲突、过期和新关联。

## 运行观察

样例库已经能跑通导入、召回、时间线整理和引用式回答。当前最明显的改进点是中文语义召回、实体消歧、隐私分级和定期维护任务，这些模块会随着个人知识积累持续迭代。
