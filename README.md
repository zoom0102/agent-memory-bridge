# agent-memory-bridge

**Shared memory for AI agents — zero servers, zero cloud, one SQLite file.**

Connect your AI agents (Hermes, OpenClaw, Claude Code, Codex) through a single shared memory. No cloud dependency, no API keys, no server setup.

## How it works

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Hermes    │────▶│  SQLite + FTS5   │◀────│  OpenClaw   │
│  (adapter)  │     │   (shared DB)    │     │  (adapter)  │
└─────────────┘     └──────────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    ▼             ▼
              Claude Code     Codex
              (MCP server)   (MCP server)
```

All agents read/write the same SQLite database. FTS5 provides instant full-text search. Trust scoring keeps old facts from polluting results.

## Quick start (2 minutes)

```bash
git clone https://github.com/yourorg/agent-memory-bridge.git
cd agent-memory-bridge

# Store a fact
python3 hmem.py store "My name is Otto" --category personal

# Search
python3 hmem.py search "name"

# Facts about entity
python3 hmem.py probe "Otto"

# List all
python3 hmem.py list

# Status
python3 hmem.py status
```

## Install as OpenClaw Skill

```bash
cp -r agent-memory-bridge ~/.openclaw/workspace/skills/agent-memory
```

## Install for Hermes

Hermes 0.7+ ships with the holographic memory plugin built-in. agent-memory-bridge uses the same SQLite database by default (`~/.hermes/memory_store.db`), so it works out of the box.

## Configuration

| Env Variable | Default | Description |
|---|---|---|
| `AGENT_MEMORY_DB` | `~/.hermes/memory_store.db` | SQLite database path |

## CLI Reference

```bash
hmem store <content> [--category <cat>] [--tags <t1,t2>]
hmem search <query> [--limit <n>] [--min-trust <0.3>]
hmem probe <entity> [--limit <n>]
hmem related <entity> [--limit <n>]
hmem reason <entity1> <entity2> [--limit <n>]
hmem list [--limit <n>] [--category <cat>]
hmem update <fact-id> [--content <text>] [--trust-delta <+-0.1>]
hmem remove <fact-id>
hmem status
```

## Adapters

| Adapter | Status | Description |
|---|---|---|
| `adapters/openclaw_adapter.py` | ✅ ready | Import as Python module |
| `adapters/hermes_adapter.py` | ✅ ready | Reference / standalone use |
| MCP Server | 🔜 planned | For Claude Code / Codex |
| CLI wrapper | ✅ ready | `hmem` command |

## Architecture

### Core Engine
- **store.py** — SQLite store with FTS5 full-text search
- **retrieval.py** — Multi-strategy retrieval (FTS + Jaccard + HRR compositional)
- **holographic.py** — HRR algebra (phase vectors for compositional reasoning)

### Adapters
Thin wrappers that translate between agent-specific interfaces and the core engine.

### Why SQLite?
- Zero dependencies (built into Python)
- Single file = single source of truth
- FTS5 = instant search, no server needed
- Works across processes (agents) safely

## Why not a cloud service?

| | Cloud (Mem0, ByteRover) | agent-memory-bridge |
|---|---|---|
| Privacy | ❌ data leaves your machine | ✅ everything local |
| Cost | 💰 API fees | free |
| Setup | account + API key | `git clone` |
| Offline | ❌ | ✅ |
| Latency | network roundtrip | disk I/O (ms) |

## License

Apache 2.0 — same as Hermes Agent.
