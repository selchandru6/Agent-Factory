# Agent Factory v3.1 — Enterprise Agentic AI Scaffold Generator

> **"Think Stock Market Software — Zero Room for Error"**

Agent Factory is a production-grade code generator that scaffolds complete, ADLC-compliant multi-agent AI systems. It generates a full project — agents, tools, workflows, dashboards, CI/CD, security, and self-learning infrastructure — from a single configuration file or interactive wizard.

---

## Features

| Category | What You Get |
|---|---|
| **20 Agent Archetypes** | orchestrator, planner, analyst, rca, classifier, retriever, researcher, coder, document, transformer, remediator, executor, validator, critic, guardian, communicator, learner, hitl, alerts, monitoring |
| **14 Agent Patterns** | Supervisor, ReAct, Plan-and-Execute, Chain-of-Thought, Reflexion, Tree-of-Thought, RAG, Tool Use, Rule-Based, Interrupt, Reactive, Polling, Map-Reduce, Debate |
| **ADLC Lifecycle** | Design → Develop → Test → Deploy → Monitor → Learn |
| **Self-Learning** | Episodic memory, semantic memory, feedback loops, VectorDB consolidation |
| **MCC Dashboard** | Mission Control Center — real-time agent topology with Cytoscape, HITL approval queue, login auth |
| **RBAC Security** | JWT-based agent identity tokens, per-agent tool permission tiers (execute/standard/read_only/restricted) |
| **Shadow Mode** | A/B agent evaluation — new versions run in parallel with MockResult safety |
| **Output Sanitization** | Taint analysis for shell injection, SQL injection, path traversal, prompt injection |
| **Token-Level FinOps** | Automatic LLM token usage extraction and Prometheus metrics |
| **Agent Protocol** | MCP-compatible JSON schema for agent-to-agent communication |
| **Hierarchical MAS** | Sub-orchestrator support for distributed routing |
| **Self-Healing** | Circuit breaker, retry with exponential backoff, health checks |
| **CI/CD** | Dockerfile, docker-compose, Jenkinsfile, Makefile, deploy.sh |

---

## Prerequisites

| Tool | Version | Required |
|---|---|---|
| Python | 3.10+ | Yes |
| pip | latest | Yes |
| Redis | 6.0+ | For MCC dashboard & HITL (optional for basic run) |
| Docker | 20.0+ | For containerized deployment (optional) |
| Git | 2.0+ | For version control |

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/selchandru6/Agent-Factory.git
cd Agent-Factory
```

### 2. Install Factory Dependencies

The factory itself only needs Python standard library. No extra packages required to generate projects.

```bash
# Verify Python version
python3 --version  # Must be 3.10+

# Verify the factory works
python3 agent_factory_v2.py --help
python3 agent_factory_v2.py list
```

### 3. Generate Your Agent Project

**Option A — Interactive Wizard** (guided setup):

```bash
python3 agent_factory_v2.py
```

The wizard will walk you through:
- Project name and team
- Agent selection (from 20 archetypes)
- Workflow edges (who talks to whom)
- VectorDB, LLM provider, and feature toggles

**Option B — JSON Config File** (automated):

Create a file called `my-project.json`:

```json
{
  "name": "smart-ops",
  "team": "platform-eng",
  "agents": [
    "orchestrator",
    "analyst",
    "remediator",
    "executor",
    "guardian",
    "researcher",
    "coder"
  ],
  "workflow_edges": [
    ["orchestrator", "analyst"],
    ["orchestrator", "remediator"],
    ["orchestrator", "executor"],
    ["orchestrator", "guardian"],
    ["orchestrator", "researcher"],
    ["orchestrator", "coder"]
  ],
  "vectordb": "chroma",
  "llm_provider": "openai",
  "llm_model": "gpt-4o",
  "llm_mode": "hybrid",
  "include_self_heal": true,
  "include_monitoring": true,
  "include_mcc": true,
  "include_auth": true
}
```

Then generate:

```bash
python3 agent_factory_v2.py --config my-project.json --output ./output --force
```

### 4. Set Up the Generated Project

```bash
cd output/smart-ops

# Install dependencies
pip install -r requirements.txt

# Create environment config
cp .env.template .env

# Edit .env with your API key
# (required only for full agent runs, NOT needed for MCC dashboard)
nano .env  # Set LLM_API_KEY=sk-your-key-here
```

### 5. Run the Mission Control Center (MCC Dashboard)

The MCC Dashboard does NOT require an LLM API key. You can run it immediately:

```bash
# From inside your generated project directory
PYTHONPATH=. python3 -m src.mcc.app
```

Open your browser at **http://localhost:8050**

**Login credentials** (default):
- Username: `admin`
- Password: `change-me-before-deploy`

You will see:
- **Agent Registry** (left) — all agents with RBAC tiers and tools
- **Workflow Topology** (center) — interactive DAG of agent connections
- **Agent Detail** (right) — click any agent to see its status, pattern, tier, and tools
- **HITL Approval Queue** (bottom) — pending human-in-the-loop approvals

### 6. Run the Full Agent System (requires LLM API key)

```bash
# After setting LLM_API_KEY in .env:
python3 -m src.main
```

This starts the full LangGraph workflow with all agents, monitoring, and the MCC dashboard.

---

## Using the Makefile (Shortcut Commands)

Every generated project includes a Makefile:

```bash
make install          # Copy .env.template → .env, install deps, generate RBAC tokens
make run              # Run the full agent system
make mcc              # Run only the MCC Dashboard
make test             # Run pytest
make docker           # Build and run with Docker Compose
make load-knowledge   # Index documents from ./knowledge_base/
make gen-tokens       # Generate RBAC agent identity tokens
make clean            # Tear down Docker containers
```

---

## Available Agent Archetypes

| # | Archetype | Pattern | Description |
|---|---|---|---|
| 1 | `orchestrator` | supervisor | Routes tasks to specialist agents |
| 2 | `planner` | plan_and_execute | Decomposes complex goals into sub-tasks |
| 3 | `analyst` | react | Analyzes data and produces insights |
| 4 | `rca` | chain_of_thought | Root cause analysis specialist |
| 5 | `classifier` | chain_of_thought | Categorizes inputs (tickets, intents, sentiment) |
| 6 | `retriever` | rag | RAG specialist — retrieves and synthesizes docs |
| 7 | `researcher` | react | Gathers info from APIs, web, knowledge bases |
| 8 | `coder` | reflexion | Generates, reviews, and debugs code |
| 9 | `document` | react | Generates and manages documentation |
| 10 | `transformer` | tool_use | Transforms data between formats/schemas |
| 11 | `remediator` | plan_and_execute | Plans and executes remediation actions |
| 12 | `executor` | tool_use | Runs tools/actions with no reasoning overhead |
| 13 | `validator` | rule_based | Validates outputs against rules and policies |
| 14 | `critic` | reflexion | Evaluates and scores agent outputs |
| 15 | `guardian` | rule_based | Guardrails — toxicity, PII, prompt injection |
| 16 | `communicator` | tool_use | Multi-channel messaging (Slack, email, webhooks) |
| 17 | `learner` | reflexion | Tracks outcomes and distills lessons |
| 18 | `hitl` | interrupt | Human-in-the-loop approval coordinator |
| 19 | `alerts` | reactive | Monitors conditions and triggers alerts |
| 20 | `monitoring` | polling | Tracks system health and SLAs |

> `hitl`, `alerts`, and `monitoring` are **mandatory** — they are auto-added to every project.

---

## Generated Project Structure

```
my-project/
├── src/
│   ├── agents/                     # Agent implementations
│   │   ├── base_agent.py           # Base class (RBAC, shadow mode, memory, FinOps)
│   │   ├── orchestrator_agent.py   # Supervisor routing
│   │   ├── analyst_agent.py        # Data analysis
│   │   ├── remediator_agent.py     # Remediation
│   │   ├── executor_agent.py       # Tool execution
│   │   ├── guardian_agent.py       # Guardrails
│   │   ├── hitl_agent.py           # Human-in-the-loop
│   │   ├── alerts_agent.py         # Alert monitoring
│   │   └── monitoring_agent.py     # Health monitoring
│   ├── tools/
│   │   ├── __init__.py             # RBAC registry, token verification, shadow mock
│   │   ├── vectordb_tool.py        # VectorDB query tool
│   │   └── custom_tools.py         # Per-agent custom tools
│   ├── infra/
│   │   ├── logging_config.py       # Structured JSON logging
│   │   ├── monitoring.py           # Prometheus metrics
│   │   ├── security.py             # JWT auth, sanitization, taint analysis
│   │   ├── mcc_publisher.py        # Redis event publisher
│   │   └── self_heal.py            # Circuit breaker, retry, health checks
│   ├── lifecycle/
│   │   ├── memory.py               # Episodic + semantic memory
│   │   ├── feedback.py             # Feedback collection & analysis
│   │   ├── evaluator.py            # Agent output evaluation
│   │   ├── learner.py              # Self-learning engine
│   │   └── protocol.py             # Agent-to-agent protocol (MCP-compatible)
│   ├── knowledge/
│   │   ├── vectordb_client.py      # VectorDB client (Chroma/OpenSearch/Pinecone)
│   │   └── loader.py               # Document indexer
│   ├── mcc/
│   │   └── app.py                  # Mission Control Center dashboard
│   ├── config.py                   # Pydantic configuration
│   ├── state.py                    # LangGraph agent state schema
│   ├── graph.py                    # LangGraph workflow DAG
│   ├── main.py                     # Entry point
│   └── api.py                      # FastAPI server
├── tests/
│   ├── test_basic.py               # Smoke tests
│   └── conftest.py                 # Test fixtures
├── knowledge_base/                 # Drop your docs here for RAG
├── Dockerfile                      # Container build
├── docker-compose.yml              # Full stack with Redis
├── Makefile                        # Shortcut commands
├── deploy.sh                       # Production deploy with RBAC tokens
├── Jenkinsfile                     # CI/CD pipeline
├── requirements.txt                # Python dependencies
├── .env.template                   # Environment variable template
├── .gitignore                      # Git ignore rules
└── agent_factory_config.json       # Saved configuration (for re-generation)
```

---

## RBAC Security Model

Each agent is assigned a permission tier that controls which tools it can invoke:

| Tier | Access Level | Example Agents |
|---|---|---|
| `execute` | Full access including sensitive tools (execute_action, send_alert) | orchestrator, remediator, executor |
| `standard` | Read + analysis/generation tools | analyst, researcher, coder |
| `read_only` | Query-only tools (vectordb queries) | alerts, monitoring |
| `restricted` | Minimal toolset (approval gates, policy checks) | guardian, hitl |

Agent identity is verified via JWT tokens generated during `make install` or `make gen-tokens`.

---

## Shadow Mode (A/B Testing)

Run new agent versions in parallel without affecting production:

```bash
# Deploy with shadow mode
./deploy.sh production shadow
```

Shadow agents receive the same inputs but their sensitive tools return `MockResult` instead of executing. Results are compared by the evaluator for safe promotion.

---

## Configuration Reference

### JSON Config Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `name` | string | *required* | Project name (kebab-case) |
| `team` | string | `"engineering"` | Team name |
| `agents` | list[string] | *required* | Agent archetypes to include |
| `workflow_edges` | list[[src, tgt]] | *required* | Agent connections |
| `vectordb` | string | `"opensearch"` | VectorDB: `chroma`, `opensearch`, `pinecone`, `pgvector`, `qdrant`, `milvus`, `weaviate` |
| `llm_provider` | string | `"openai"` | LLM provider |
| `llm_model` | string | `"gpt-4o"` | LLM model name |
| `llm_mode` | string | `"hybrid"` | `llm_only`, `vectordb_only`, `hybrid` |
| `include_mcc` | bool | `true` | Enable MCC Dashboard |
| `include_auth` | bool | `true` | Enable JWT authentication |
| `include_self_heal` | bool | `true` | Enable circuit breaker & retry |
| `include_monitoring` | bool | `true` | Enable Prometheus metrics |
| `include_jenkins` | bool | `true` | Generate Jenkinsfile |

### Environment Variables (.env)

| Variable | Description |
|---|---|
| `LLM_API_KEY` | Your LLM provider API key |
| `LLM_PROVIDER` | `openai`, `anthropic`, `google`, etc. |
| `LLM_MODEL` | Model name (e.g., `gpt-4o`) |
| `REDIS_URL` | Redis connection URL (default: `redis://localhost:6379`) |
| `MCC_ENABLED` | Enable MCC dashboard (`true`/`false`) |
| `MCC_PORT` | Dashboard port (default: `8050`) |
| `MCC_ADMIN_USER` | Dashboard login username |
| `MCC_ADMIN_PASSWORD` | Dashboard login password |
| `SHADOW_MODE_ENABLED` | Enable shadow mode (`true`/`false`) |

---

## Docker Deployment

```bash
cd output/my-project

# Build and run everything (app + Redis)
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop
docker-compose down -v
```

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `Port 8050 is in use` | Kill the existing process: `lsof -ti:8050 \| xargs kill -9` |
| `ModuleNotFoundError` | Set `PYTHONPATH=.` before running, or run via `python -m src.mcc.app` |
| `Import "yaml" could not be resolved` | Expected warning — YAML is optional, wrapped in try/except |
| `LLM_API_KEY not set` | Only needed for `make run` (full system). MCC dashboard works without it. |
| `Redis connection refused` | Start Redis: `docker run -d -p 6379:6379 redis:7-alpine` or `brew services start redis` |
| Dashboard shows "No pending approvals" | Normal — HITL items appear when agents request human approval at runtime |

---

## Design Philosophy

This project follows the **ADLC (Agent Development Life Cycle)** methodology:

1. **Design** — Select archetypes, define workflow topology, configure tools
2. **Develop** — Generated code with base classes, patterns, and tool registry
3. **Test** — Built-in pytest fixtures, shadow mode for safe evaluation
4. **Deploy** — Docker, Makefile, Jenkins, deploy.sh with RBAC token generation
5. **Monitor** — Prometheus metrics, structured JSON logging, MCC dashboard
6. **Learn** — Episodic memory, feedback loops, semantic consolidation to VectorDB

---

## License

Copyright 2026 Chandran Sellappan. Licensed under the Apache License, Version 2.0.

---

## Author

Generated by **Agent Factory v3.1.0** — Enterprise Agentic AI Scaffold Generator
