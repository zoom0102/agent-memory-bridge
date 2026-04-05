#!/usr/bin/env python3
"""agent-memory-bridge MCP Server (stdio, JSON-RPC 2.0)."""
import argparse, json, os, sys
CORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "core")
sys.path.insert(0, CORE)
from store import MemoryStore
from retrieval import FactRetriever

TOOLS = [
    {"name": "memory_store", "description": "Store a fact in shared memory.", "inputSchema": {"type": "object", "properties": {"content": {"type": "string"}, "category": {"type": "string", "default": "general"}, "tags": {"type": "string"}}, "required": ["content"]}},
    {"name": "memory_search", "description": "Full-text search.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "default": 10}, "min_trust": {"type": "number", "default": 0.3}}, "required": ["query"]}},
    {"name": "memory_probe", "description": "All facts about entity.", "inputSchema": {"type": "object", "properties": {"entity": {"type": "string"}, "limit": {"type": "integer", "default": 20}}, "required": ["entity"]}},
    {"name": "memory_related", "description": "Related entities.", "inputSchema": {"type": "object", "properties": {"entity": {"type": "string"}, "limit": {"type": "integer", "default": 10}}, "required": ["entity"]}},
    {"name": "memory_reason", "description": "Compositional query (A+B).", "inputSchema": {"type": "object", "properties": {"entity_a": {"type": "string"}, "entity_b": {"type": "string"}, "limit": {"type": "integer", "default": 10}}, "required": ["entity_a", "entity_b"]}},
    {"name": "memory_list", "description": "List recent facts.", "inputSchema": {"type": "object", "properties": {"limit": {"type": "integer", "default": 20}, "category": {"type": "string"}}}},
    {"name": "memory_update", "description": "Adjust trust score.", "inputSchema": {"type": "object", "properties": {"fact_id": {"type": "string"}, "trust_delta": {"type": "number"}}, "required": ["fact_id", "trust_delta"]}},
    {"name": "memory_remove", "description": "Delete fact.", "inputSchema": {"type": "object", "properties": {"fact_id": {"type": "string"}}, "required": ["fact_id"]}},
    {"name": "memory_status", "description": "DB stats.", "inputSchema": {"type": "object", "properties": {}}},
]

class Server:
    def __init__(self, db):
        self.store = MemoryStore(db)
        self.retr = FactRetriever(self.store)
    def handle(self, m):
        mid, method, p = m.get("id"), m.get("method", ""), m.get("params", {})
        if method == "initialize": return {"jsonrpc":"2.0","id":mid,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{"listChanged":False}},"serverInfo":{"name":"agent-memory-bridge","version":"1.0.0"}}}
        if method == "tools/list": return {"jsonrpc":"2.0","id":mid,"result":{"tools":TOOLS}}
        if method == "tools/call":
            n, a = p.get("name",""), p.get("arguments",{})
            try:
                if n=="memory_store": r=f"Stored: {self.store.add_fact(a['content'],a.get('category','general'),a.get('tags',''))}"
                elif n=="memory_search": r=json.dumps(self.retr.search(a["query"],a.get("limit",10),a.get("min_trust",0.3)),ensure_ascii=False)
                elif n=="memory_probe": r=json.dumps(self.retr.probe(a["entity"],a.get("limit",20)),ensure_ascii=False)
                elif n=="memory_related": r=json.dumps(self.retr.related(a["entity"],a.get("limit",10)),ensure_ascii=False)
                elif n=="memory_reason": r=json.dumps(self.retr.reason(a["entity_a"],a["entity_b"],a.get("limit",10)),ensure_ascii=False)
                elif n=="memory_list": r=json.dumps(self.store.list_facts(a.get("limit",20),a.get("category")),ensure_ascii=False)
                elif n=="memory_update": r="updated" if self.store.update_fact(int(a["fact_id"]),trust_delta=a["trust_delta"]) else "not found"
                elif n=="memory_remove": r="deleted" if self.store.remove_fact(a["fact_id"]) else "not found"
                elif n=="memory_status": c=self.store._conn.execute("SELECT COUNT(*) FROM facts").fetchone()[0]; r=json.dumps({"total_facts":c},ensure_ascii=False)
                else: r=f"Unknown: {n}"
                return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":r}]}}
            except Exception as e: return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":f"Error: {e}"}],"isError":True}}
        if method == "notifications/initialized": return None
        if mid: return {"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":f"Unknown: {method}"}}
        return None
    def run(self):
        for line in sys.stdin:
            line=line.strip()
            if not line: continue
            try: msg=json.loads(line)
            except: continue
            resp=self.handle(msg)
            if resp: sys.stdout.write(json.dumps(resp)+"\n"); sys.stdout.flush()

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--db",default=os.environ.get("AGENT_MEMORY_DB",os.path.expanduser("~/.hermes/memory_store.db")))
    Server(ap.parse_args().db).run()
