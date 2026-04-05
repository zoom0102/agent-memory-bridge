#!/usr/bin/env python3
"""Hermes Adapter for agent-memory-bridge.

This is essentially what the Hermes holographic plugin does.
Included here for reference and self-contained use.
"""

import os
import sys

CORE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core")
sys.path.insert(0, CORE_DIR)

from store import MemoryStore
from retrieval import FactRetriever

DEFAULT_DB = os.environ.get(
    "AGENT_MEMORY_DB",
    os.path.join(os.path.expanduser("~"), ".hermes", "memory_store.db"),
)

def get_store(db_path=None):
    return MemoryStore(db_path or DEFAULT_DB)

def get_retriever(db_path=None):
    s = get_store(db_path)
    return FactRetriever(s)
