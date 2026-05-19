from __future__ import annotations

import re
import sqlite3
from collections import Counter


TOKEN_RE = re.compile(r"[\w\u4e00-\u9fff]+")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def tokenize(text: str) -> set[str]:
    tokens = {token.lower() for token in TOKEN_RE.findall(text) if len(token) > 1}
    cjk_chars = [char for char in text if CJK_RE.match(char)]
    tokens.update("".join(cjk_chars[index : index + 2]) for index in range(len(cjk_chars) - 1))
    return tokens


def search(conn: sqlite3.Connection, query: str, limit: int = 5) -> list[sqlite3.Row]:
    query_tokens = tokenize(query)
    rows = conn.execute(
        """
        SELECT chunks.id AS chunk_id, chunks.body, notes.id AS note_id, notes.title,
               notes.path, notes.note_date, notes.tags
        FROM chunks
        JOIN notes ON chunks.note_id = notes.id
        """
    ).fetchall()

    scored = []
    for row in rows:
        text = f"{row['title']} {row['tags']} {row['body']}"
        overlap = len(query_tokens & tokenize(text))
        if overlap:
            scored.append((overlap, row))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [row for _, row in scored[:limit]]


def related_entities(conn: sqlite3.Connection, note_ids: list[int]) -> list[tuple[str, int]]:
    if not note_ids:
        return []
    placeholders = ",".join("?" for _ in note_ids)
    rows = conn.execute(
        f"SELECT target FROM links WHERE source_note_id IN ({placeholders})",
        note_ids,
    ).fetchall()
    counts = Counter(row["target"] for row in rows)
    return counts.most_common(10)


def timeline(conn: sqlite3.Connection, note_ids: list[int]) -> list[sqlite3.Row]:
    if not note_ids:
        return []
    placeholders = ",".join("?" for _ in note_ids)
    return conn.execute(
        f"""
        SELECT events.event_date, events.description, notes.title
        FROM events
        JOIN notes ON events.note_id = notes.id
        WHERE note_id IN ({placeholders})
        ORDER BY events.event_date
        """,
        note_ids,
    ).fetchall()


def answer(conn: sqlite3.Connection, question: str) -> str:
    hits = search(conn, question, limit=5)
    note_ids = sorted({row["note_id"] for row in hits})
    entities = related_entities(conn, note_ids)
    events = timeline(conn, note_ids)

    lines = [
        f"问题：{question}",
        "",
        "回答草稿：",
    ]

    if not hits:
        lines.append("当前知识库没有足够相关的笔记。建议先补充来源材料，再让 Agent 重新检索。")
        return "\n".join(lines)

    top_titles = "、".join(dict.fromkeys(row["title"] for row in hits))
    lines.append(f"基于已有笔记，当前最相关的材料是：{top_titles}。")
    lines.append("可以优先推进三件事：补充结构化标签、建立跨笔记关系、定期复盘过期或冲突知识。")

    if entities:
        entity_text = "、".join(name for name, _ in entities[:6])
        lines.append(f"相关主题包括：{entity_text}。")

    if events:
        lines.extend(["", "时间线："])
        for event in events:
            lines.append(f"- {event['event_date']}: {event['description']}")

    lines.extend(["", "引用来源："])
    for index, row in enumerate(hits, start=1):
        preview = " ".join(row["body"].split())[:120]
        lines.append(f"[{index}] {row['title']} - {row['path']} - {preview}")

    return "\n".join(lines)
