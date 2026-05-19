#!/usr/bin/env python3
from __future__ import annotations

import argparse

from agent import answer, search
from ingest import ingest_path
from store import connect, init_db


def main() -> int:
    parser = argparse.ArgumentParser(description="Personal Knowledge Agent prototype")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("db")

    ingest_parser = subparsers.add_parser("ingest")
    ingest_parser.add_argument("db")
    ingest_parser.add_argument("path")

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("db")
    search_parser.add_argument("query")

    ask_parser = subparsers.add_parser("ask")
    ask_parser.add_argument("db")
    ask_parser.add_argument("question")

    args = parser.parse_args()

    if args.command == "init":
        init_db(args.db)
        print(f"Initialized {args.db}")
        return 0

    if args.command == "ingest":
        with connect(args.db) as conn:
            count = ingest_path(conn, args.path)
        print(f"Imported {count} notes")
        return 0

    if args.command == "search":
        with connect(args.db) as conn:
            hits = search(conn, args.query)
        for index, row in enumerate(hits, start=1):
            preview = " ".join(row["body"].split())[:160]
            print(f"{index}. {row['title']} ({row['path']})")
            print(f"   {preview}")
        return 0

    if args.command == "ask":
        with connect(args.db) as conn:
            print(answer(conn, args.question))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
