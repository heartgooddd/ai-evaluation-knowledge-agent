from __future__ import annotations

import re
import sqlite3
from pathlib import Path


FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
TAG_RE = re.compile(r"tags:\s*\[(.*?)\]")
DATE_RE = re.compile(r"date:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})")
TITLE_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def parse_note(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    front = FRONT_MATTER_RE.search(text)
    front_text = front.group(1) if front else ""
    body = FRONT_MATTER_RE.sub("", text).strip()
    title_match = TITLE_RE.search(body)
    date_match = DATE_RE.search(front_text)
    tag_match = TAG_RE.search(front_text)

    tags = []
    if tag_match:
        tags = [tag.strip() for tag in tag_match.group(1).split(",") if tag.strip()]

    return {
        "title": title_match.group(1).strip() if title_match else path.stem,
        "path": str(path),
        "body": body,
        "date": date_match.group(1) if date_match else None,
        "tags": tags,
        "wikilinks": sorted(set(WIKILINK_RE.findall(body))),
    }


def chunk_text(text: str, max_chars: int = 900) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 2 > max_chars and current:
            chunks.append(current)
            current = paragraph
        else:
            current = f"{current}\n\n{paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks


def ingest_path(conn: sqlite3.Connection, input_path: str | Path) -> int:
    root = Path(input_path)
    files = [root] if root.is_file() else sorted(root.glob("*.md"))
    imported = 0

    for file_path in files:
        note = parse_note(file_path)
        conn.execute("DELETE FROM notes WHERE path = ?", (note["path"],))
        cursor = conn.execute(
            "INSERT INTO notes(title, path, body, note_date, tags) VALUES (?, ?, ?, ?, ?)",
            (note["title"], note["path"], note["body"], note["date"], ",".join(note["tags"])),
        )
        note_id = cursor.lastrowid

        for chunk in chunk_text(note["body"]):
            conn.execute("INSERT INTO chunks(note_id, body) VALUES (?, ?)", (note_id, chunk))

        for tag in note["tags"]:
            conn.execute("INSERT OR IGNORE INTO entities(name, kind) VALUES (?, 'tag')", (tag,))
            conn.execute(
                "INSERT INTO links(source_note_id, target, relation) VALUES (?, ?, 'tagged_as')",
                (note_id, tag),
            )

        for link in note["wikilinks"]:
            conn.execute("INSERT OR IGNORE INTO entities(name, kind) VALUES (?, 'concept')", (link,))
            conn.execute(
                "INSERT INTO links(source_note_id, target, relation) VALUES (?, ?, 'mentions')",
                (note_id, link),
            )

        if note["date"]:
            conn.execute(
                "INSERT INTO events(note_id, event_date, description) VALUES (?, ?, ?)",
                (note_id, note["date"], note["title"]),
            )
        imported += 1

    conn.commit()
    return imported
