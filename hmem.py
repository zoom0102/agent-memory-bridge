#!/usr/bin/env python3
"""Holographic Memory CLI for OpenClaw.

Shared SQLite DB with Hermes by default (~/.hermes/memory_store.db).

Usage:
  python3 hmem.py store <content> [--category <cat>] [--tags <t1,t2>]
  python3 hmem.py search <query> [--limit <n>] [--min-trust <0.3>]
  python3 hmem.py probe <entity> [--limit <n>]
  python3 hmem.py related <entity> [--limit <n>]
  python3 hmem.py reason <entity1> <entity2> [--limit <n>]
  python3 hmem.py list [--limit <n>] [--category <cat>]
  python3 hmem.py update <fact-id> [--content <text>] [--trust-delta <+-0.1>] [--tags <t1>] [--category <cat>]
  python3 hmem.py remove <fact-id>
  python3 hmem.py status
"""

import json
import os
import sqlite3
import sys

MOD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "references")
sys.path.insert(0, MOD_DIR)

from store import MemoryStore
from retrieval import FactRetriever

DEFAULT_DB = os.environ.get(
    "HOLOGRAPHIC_DB",
    os.path.join(os.path.expanduser("~"), ".hermes", "memory_store.db"),
)


def get_store(db_path=None):
    path = db_path or DEFAULT_DB
    os.makedirs(os.path.dirname(path), exist_ok=True)
    store = MemoryStore(path)
    retriever = FactRetriever(store)
    return store, retriever


def db_status(db_path):
    path = db_path or DEFAULT_DB
    if not os.path.exists(path):
        return {"status": "not_found", "path": path}
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    try:
        cur.execute("SELECT count(*) FROM facts")
        facts = cur.fetchone()[0]
    except Exception:
        facts = -1
    try:
        cur.execute("SELECT count(*) FROM entities")
        entities = cur.fetchone()[0]
    except Exception:
        entities = -1
    conn.close()
    size = os.path.getsize(path)
    return {
        "status": "ok",
        "path": path,
        "facts": facts,
        "entities": entities,
        "size_bytes": size,
        "size_kb": round(size / 1024, 1),
    }


def cmd_store(args):
    store, _ = get_store(args.db)
    fid = store.add_fact(
        content=args.content,
        category=args.category or "general",
        tags=args.tags or "",
    )
    if fid:
        print(json.dumps({"ok": True, "fact_id": fid, "content": args.content}))
    else:
        print(json.dumps({"ok": False, "error": "duplicate or insert failed"}))


def cmd_search(args):
    _, retriever = get_store(args.db)
    results = retriever.search(args.query, limit=args.limit, min_trust=args.min_trust)
    for r in results:
        print(json.dumps(r, default=str))


def cmd_probe(args):
    _, retriever = get_store(args.db)
    results = retriever.probe(args.entity, limit=args.limit)
    for r in results:
        print(json.dumps(r, default=str))


def cmd_related(args):
    _, retriever = get_store(args.db)
    results = retriever.related(args.entity, limit=args.limit)
    for r in results:
        print(json.dumps(r, default=str))


def cmd_reason(args):
    _, retriever = get_store(args.db)
    results = retriever.reason(args.entity1, args.entity2, limit=args.limit)
    for r in results:
        print(json.dumps(r, default=str))


def cmd_list(args):
    store, _ = get_store(args.db)
    results = store.list_facts(limit=args.limit, category=args.category)
    for r in results:
        print(json.dumps(r, default=str))


def cmd_update(args):
    store, _ = get_store(args.db)
    ok = store.update_fact(
        fact_id=int(args.fact_id),
        content=args.content,
        trust_delta=args.trust_delta,
        tags=args.tags,
        category=args.category,
    )
    print(json.dumps({"ok": ok, "fact_id": args.fact_id}))


def cmd_remove(args):
    store, _ = get_store(args.db)
    ok = store.remove_fact(int(args.fact_id))
    print(json.dumps({"ok": ok, "fact_id": args.fact_id}))


def cmd_status(args):
    info = db_status(args.db)
    print(json.dumps(info, indent=2, default=str))


def main():
    import argparse
    p = argparse.ArgumentParser(prog="hmem")
    p.add_argument("--db", default=None)

    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("store"); s.add_argument("content"); s.add_argument("--category", default="general"); s.add_argument("--tags", default="")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--limit", type=int, default=10); s.add_argument("--min-trust", type=float, default=0.3)
    s = sub.add_parser("probe"); s.add_argument("entity"); s.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("related"); s.add_argument("entity"); s.add_argument("--limit", type=int, default=10)
    s = sub.add_parser("reason"); s.add_argument("entity1"); s.add_argument("entity2"); s.add_argument("--limit", type=int, default=10)
    s = sub.add_parser("list"); s.add_argument("--limit", type=int, default=20); s.add_argument("--category", default=None)
    s = sub.add_parser("update"); s.add_argument("fact_id"); s.add_argument("--content", default=None); s.add_argument("--trust-delta", type=float, default=None); s.add_argument("--tags", default=None); s.add_argument("--category", default=None)
    s = sub.add_parser("remove"); s.add_argument("fact_id")
    sub.add_parser("status")

    args = p.parse_args()
    dispatch = {"store": cmd_store, "search": cmd_search, "probe": cmd_probe, "related": cmd_related, "reason": cmd_reason, "list": cmd_list, "update": cmd_update, "remove": cmd_remove, "status": cmd_status}
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
