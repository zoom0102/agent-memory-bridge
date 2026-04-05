#!/usr/bin/env python3
"""OpenClaw Adapter for agent-memory-bridge.

Drop this into your OpenClaw skills/ directory:
  ~/.openclaw/workspace/skills/agent-memory/

Usage via SKILL.md instructions.
"""

import os
import sys
import json

# Add core to path
CORE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core")
sys.path.insert(0, CORE_DIR)

from store import MemoryStore
from retrieval import FactRetriever

DEFAULT_DB = os.environ.get(
    "AGENT_MEMORY_DB",
    os.path.join(os.path.expanduser("~"), ".hermes", "memory_store.db"),
)

def store(content, category="general", tags="", db_path=None):
    s = MemoryStore(db_path or DEFAULT_DB)
    fid = s.add_fact(content=content, category=category, tags=tags)
    return {"ok": bool(fid), "fact_id": fid} if fid else {"ok": False}

def search(query, limit=10, min_trust=0.3, db_path=None):
    s = MemoryStore(db_path or DEFAULT_DB)
    r = FactRetriever(s)
    return r.search(query, limit=limit, min_trust=min_trust)

def probe(entity, limit=20, db_path=None):
    s = MemoryStore(db_path or DEFAULT_DB)
    r = FactRetriever(s)
    return r.probe(entity, limit=limit)

def related(entity, limit=10, db_path=None):
    s = MemoryStore(db_path or DEFAULT_DB)
    r = FactRetriever(s)
    return r.related(entity, limit=limit)
