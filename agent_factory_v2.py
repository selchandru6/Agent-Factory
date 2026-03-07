#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════
  AGENT FACTORY v3.1 — Enterprise Agentic AI Scaffold Generator
═══════════════════════════════════════════════════════════════════════════

  ADLC-Compliant, Self-Learning, Universal Agent Factory

  Features:
  ★ ADLC Lifecycle — Design → Develop → Test → Deploy → Monitor → Learn
  ★ 20+ Agent archetypes — covers every pattern in the market
  ★ 14 Agent patterns — ReAct, Reflexion, RAG, ToT, Supervisor, etc.
  ★ Self-Learning — episodic memory, feedback loops, VectorDB consolidation
  ★ Output Sanitization — taint analysis, injection detection, tool param validation
  ★ Token-Level FinOps — automatic usage extraction from LLM responses
  ★ Agent Protocol — MCP-compatible JSON schema for agent interoperability
  ★ Hierarchical MAS — sub-orchestrator support for distributed routing
  ★ Shadow Mode — A/B agent evaluation in parallel
  ★ HITL Approval Queue — approve/reject from MCC dashboard
  ★ Built-in MCC Dashboard — Dash + Cytoscape with animations & login
  ★ Self-healing — Circuit breaker, retry, health checks, auto-recovery
  ★ Security — JWT auth, input sanitization, rate limiting
  ★ Docker + Jenkins + deploy.sh — Full CI/CD pipeline

  Usage:
    python agent_factory_v2.py                        # Interactive wizard
    python agent_factory_v2.py --config agent.yml     # From YAML config
    python agent_factory_v2.py --config agent.json    # From JSON config
    python agent_factory_v2.py list                   # List archetypes
    python agent_factory_v2.py -o ./out --force       # Output dir + overwrite

  Design Philosophy:
    "Think Stock Market Software — Zero Room for Error"

═══════════════════════════════════════════════════════════════════════════
"""

import os
import re
import sys
import json
import argparse
import secrets
import textwrap
from datetime import datetime, timezone
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════

VERSION = "3.1.0"

PROJECT_NAME_RE = re.compile(r"^[a-z][a-z0-9]+(?:-[a-z0-9]+)*$")

ACRONYM_CLASS_MAP = {
    "rca": "RCA", "hitl": "HITL", "llm": "LLM",
    "api": "API", "mcc": "MCC", "sla": "SLA",
}


def agent_class_name(agent_name: str) -> str:
    """Convert agent_name to PascalCase class name, respecting acronyms."""
    parts = agent_name.split("_")
    return "".join(ACRONYM_CLASS_MAP.get(p, p.title()) for p in parts)


def validate_project_name(name: str) -> bool:
    """Validate project name is valid kebab-case for file paths and packages."""
    return bool(PROJECT_NAME_RE.match(name))

BANNER = """
\033[91m╔═══════════════════════════════════════════════════════════════════╗\033[0m
\033[91m║\033[0m                                                                   \033[91m║\033[0m
\033[91m║\033[0m   \033[93m⚡  AGENT FACTORY\033[0m  v3.1          \033[90mEnterprise + ADLC\033[0m             \033[91m║\033[0m
\033[91m║\033[0m   \033[37mInteractive Agentic AI Project Generator\033[0m                      \033[91m║\033[0m
\033[91m║\033[0m                                                                   \033[91m║\033[0m
\033[91m║\033[0m   \033[90m"Think Stock Market Software — Zero Room for Error"\033[0m             \033[91m║\033[0m
\033[91m║\033[0m                                                                   \033[91m║\033[0m
\033[91m╚═══════════════════════════════════════════════════════════════════╝\033[0m
"""

MANDATORY_AGENTS = ["hitl", "alerts", "monitoring"]

AGENT_PATTERNS = {
    "supervisor":       "Routes tasks to specialist agents and aggregates results",
    "react":            "Reasoning + Acting loop — thinks then acts iteratively",
    "plan_and_execute":  "Creates a multi-step plan then executes steps sequentially",
    "chain_of_thought":  "Step-by-step reasoning before producing a final answer",
    "reflexion":        "Self-critique loop — generates, evaluates, and refines output",
    "tree_of_thought":  "Explores multiple reasoning branches and selects the best path",
    "rag":              "Retrieval-Augmented Generation — grounds LLM in retrieved docs",
    "tool_use":         "Pure tool executor — selects and invokes tools without reasoning chain",
    "rule_based":       "Deterministic rule engine — no LLM, pure logic/policy evaluation",
    "interrupt":        "Pauses workflow for external input (human, API, approval gate)",
    "reactive":         "Event-driven — fires on thresholds, schedules, or external triggers",
    "polling":          "Periodically polls metrics, health, or external systems",
    "map_reduce":       "Splits work across parallel sub-tasks, then merges results",
    "debate":           "Multi-agent debate — agents argue, a judge selects the best answer",
}

AGENT_ARCHETYPES = {
    # ═══ ORCHESTRATION ═══
    "orchestrator": {
        "desc": "Supervisor that routes tasks to specialist agents",
        "pattern": "supervisor", "icon": "⚡",
        "tools": ["route_to_agent", "check_agent_status", "aggregate_results"],
        "state_keys": ["task_queue", "active_agents", "execution_plan", "final_result"],
        "temp": 0.0,
    },
    "planner": {
        "desc": "Decomposes complex goals into ordered sub-tasks with dependencies",
        "pattern": "plan_and_execute", "icon": "🗺️",
        "tools": ["decompose_task", "estimate_effort", "create_plan", "track_progress"],
        "state_keys": ["goal", "sub_tasks", "execution_plan", "progress", "blockers"],
        "temp": 0.1,
    },
    # ═══ REASONING & ANALYSIS ═══
    "analyst": {
        "desc": "Analyzes data, profiles, and patterns to produce insights",
        "pattern": "react", "icon": "🔍",
        "tools": ["query_vectordb", "analyze_data", "generate_report"],
        "state_keys": ["input_data", "analysis_result", "confidence_score", "insights"],
        "temp": 0.1,
    },
    "rca": {
        "desc": "Root Cause Analysis — investigates issues systematically",
        "pattern": "chain_of_thought", "icon": "🔬",
        "tools": ["query_vectordb", "search_logs", "correlate_events", "build_timeline"],
        "state_keys": ["incident_data", "evidence_chain", "root_cause", "recommendation"],
        "temp": 0.2,
    },
    "classifier": {
        "desc": "Categorizes inputs (tickets, intents, sentiment, priority)",
        "pattern": "chain_of_thought", "icon": "🏷️",
        "tools": ["query_vectordb", "classify", "extract_entities", "score_confidence"],
        "state_keys": ["input_text", "categories", "entities", "classification_result", "confidence_score"],
        "temp": 0.0,
    },
    # ═══ KNOWLEDGE & RETRIEVAL ═══
    "retriever": {
        "desc": "RAG specialist — retrieves, ranks, and synthesizes documents",
        "pattern": "rag", "icon": "📚",
        "tools": ["query_vectordb", "rerank_results", "summarize_docs", "cite_sources"],
        "state_keys": ["query", "retrieved_docs", "ranked_results", "synthesized_answer", "citations"],
        "temp": 0.1,
    },
    "researcher": {
        "desc": "Gathers information from APIs, web, and knowledge bases",
        "pattern": "react", "icon": "🌐",
        "tools": ["web_search", "query_vectordb", "fetch_url", "extract_data", "compile_findings"],
        "state_keys": ["research_query", "sources", "findings", "compiled_report", "confidence_score"],
        "temp": 0.2,
    },
    # ═══ CREATION & TRANSFORMATION ═══
    "coder": {
        "desc": "Generates, reviews, and debugs code across languages",
        "pattern": "reflexion", "icon": "💻",
        "tools": ["query_vectordb", "generate_code", "review_code", "run_tests", "fix_bugs"],
        "state_keys": ["spec", "generated_code", "review_feedback", "test_results", "final_code"],
        "temp": 0.1,
    },
    "document": {
        "desc": "Generates, summarizes, and manages documentation",
        "pattern": "react", "icon": "📄",
        "tools": ["query_vectordb", "generate_doc", "summarize", "format_output"],
        "state_keys": ["source_data", "document_type", "generated_content", "formatted_output"],
        "temp": 0.3,
    },
    "transformer": {
        "desc": "Transforms data between formats, schemas, and structures",
        "pattern": "tool_use", "icon": "🔄",
        "tools": ["parse_input", "transform_data", "validate_schema", "emit_output"],
        "state_keys": ["input_data", "input_format", "output_format", "transformed_data", "validation_status"],
        "temp": 0.0,
    },
    # ═══ EXECUTION & REMEDIATION ═══
    "remediator": {
        "desc": "Plans and executes remediation actions",
        "pattern": "plan_and_execute", "icon": "🔧",
        "tools": ["query_vectordb", "create_plan", "execute_action", "validate_result"],
        "state_keys": ["problem_statement", "remediation_plan", "actions_taken", "validation_status"],
        "temp": 0.0,
    },
    "executor": {
        "desc": "Runs predefined tools/actions with no LLM reasoning overhead",
        "pattern": "tool_use", "icon": "▶️",
        "tools": ["run_action", "check_result", "log_outcome"],
        "state_keys": ["action_request", "action_result", "execution_log", "status"],
        "temp": 0.0,
    },
    # ═══ QUALITY & SAFETY ═══
    "validator": {
        "desc": "Validates actions/outputs against rules and policies",
        "pattern": "rule_based", "icon": "✅",
        "tools": ["query_vectordb", "validate_against_rules", "check_compliance"],
        "state_keys": ["input_to_validate", "validation_rules", "violations", "approval_status"],
        "temp": 0.0,
    },
    "critic": {
        "desc": "Evaluates and scores agent outputs, suggests improvements",
        "pattern": "reflexion", "icon": "🧐",
        "tools": ["evaluate_output", "score_quality", "suggest_improvements", "query_vectordb"],
        "state_keys": ["output_to_review", "evaluation_criteria", "scores", "improvements", "verdict"],
        "temp": 0.2,
    },
    "guardian": {
        "desc": "Enforces guardrails — toxicity, PII, prompt injection detection",
        "pattern": "rule_based", "icon": "🛡️",
        "tools": ["check_toxicity", "detect_pii", "check_prompt_injection", "enforce_policy"],
        "state_keys": ["input_text", "threat_flags", "sanitized_output", "policy_violations", "approval_status"],
        "temp": 0.0,
    },
    # ═══ COMMUNICATION ═══
    "communicator": {
        "desc": "Multi-channel messaging — Slack, email, Teams, webhooks",
        "pattern": "tool_use", "icon": "📨",
        "tools": ["send_slack", "send_email", "send_webhook", "format_message"],
        "state_keys": ["message_content", "channel", "recipients", "delivery_status"],
        "temp": 0.1,
    },
    # ═══ SELF-LEARNING (ADLC) ═══
    "learner": {
        "desc": "Tracks outcomes, distills lessons, and improves future runs",
        "pattern": "reflexion", "icon": "🧠",
        "tools": ["record_outcome", "query_memory", "distill_lesson", "update_knowledge"],
        "state_keys": ["execution_trace", "outcome", "lesson_learned", "memory_updated"],
        "temp": 0.1,
    },
    # ═══ MANDATORY (always included) ═══
    "hitl": {
        "desc": "[MANDATORY] Human-in-the-loop coordinator for approvals",
        "pattern": "interrupt", "icon": "👤",
        "tools": ["request_approval", "present_to_human", "collect_feedback", "resume_workflow"],
        "state_keys": ["pending_review", "human_decision", "feedback", "approval_status"],
        "temp": 0.0,
    },
    "alerts": {
        "desc": "[MANDATORY] Monitors conditions and triggers alerts",
        "pattern": "reactive", "icon": "🚨",
        "tools": ["check_thresholds", "send_alert", "escalate", "query_vectordb"],
        "state_keys": ["metrics", "alert_rules", "triggered_alerts", "escalation_level"],
        "temp": 0.0,
    },
    "monitoring": {
        "desc": "[MANDATORY] Tracks system health, SLAs, and self-healing",
        "pattern": "polling", "icon": "📊",
        "tools": ["poll_metrics", "check_sla", "log_status", "trigger_self_heal"],
        "state_keys": ["health_status", "sla_metrics", "anomalies", "self_heal_actions"],
        "temp": 0.0,
    },
}

VECTORDB_OPTIONS = {
    "opensearch": {"pkg": "opensearch-py", "envs": ["OPENSEARCH_HOST", "OPENSEARCH_PORT", "OPENSEARCH_INDEX"]},
    "chromadb":   {"pkg": "chromadb",      "envs": ["CHROMA_HOST", "CHROMA_PORT", "CHROMA_COLLECTION"]},
    "pinecone":   {"pkg": "pinecone-client","envs": ["PINECONE_API_KEY", "PINECONE_INDEX"]},
    "pgvector":   {"pkg": "pgvector",      "envs": ["PGVECTOR_HOST", "PGVECTOR_PORT", "PGVECTOR_DATABASE"]},
    "weaviate":   {"pkg": "weaviate-client","envs": ["WEAVIATE_URL", "WEAVIATE_API_KEY"]},
}

LLM_MODES = {
    "hybrid":      "Uses LLM for reasoning + VectorDB for knowledge (RECOMMENDED)",
    "llm_only":    "Uses LLM only — no VectorDB queries",
    "vectordb_only": "Uses VectorDB only — rule-based, no LLM calls (lowest cost)",
}

# ═══════════════════════════════════════════════════════════════
# INTERACTIVE WIZARD
# ═══════════════════════════════════════════════════════════════

def color(text, code): return f"\033[{code}m{text}\033[0m"
def red(t): return color(t, 91)
def green(t): return color(t, 92)
def yellow(t): return color(t, 93)
def blue(t): return color(t, 94)
def cyan(t): return color(t, 96)
def dim(t): return color(t, 90)
def bold(t): return color(t, 1)

def prompt(question: str, default: str = "", options=None) -> str:
    """Interactive prompt with optional default and options. Always returns a string."""
    if options:
        print(f"\n  {cyan(question)}")
        for i, opt in enumerate(options, 1):
            marker = yellow("→") if (default and opt == default) else " "
            print(f"  {marker} {dim(str(i)+'.')} {opt}")
        while True:
            hint = f" [{default}]" if default else ""
            answer = input(f"  {dim('Choice' + hint + ':')} ").strip()
            if not answer and default:
                return default
            try:
                idx = int(answer) - 1
                if 0 <= idx < len(options):
                    return options[idx]
            except ValueError:
                if answer in options:
                    return answer
            print(f"  {red('Invalid choice. Try again.')}")
    else:
        hint = f" [{default}]" if default else ""
        answer = input(f"  {cyan(question)}{dim(hint + ':')} ").strip()
        return answer if answer else default


def prompt_yes_no(question, default=True):
    """Yes/No prompt."""
    hint = "[Y/n]" if default else "[y/N]"
    answer = input(f"  {cyan(question)} {dim(hint + ':')} ").strip().lower()
    if not answer:
        return default
    return answer in ("y", "yes")


def run_interactive_wizard():
    """Full interactive wizard to collect project configuration."""
    print(BANNER)
    print(f"  {dim('ADLC-compliant Agent Factory — Design → Develop → Test → Deploy → Monitor → Learn')}")
    print(f"  {dim('20 agent archetypes, 14 patterns, self-learning. Mandatory agents auto-included.')}")
    print()

    # ── Step 1: Project Identity ──
    print(f"\n  {bold(yellow('━━━ STEP 1/7: Project Identity ━━━'))}")
    while True:
        project_name = prompt("Project name (kebab-case)", "billing-remediation")
        if validate_project_name(project_name):
            break
        print(f"  {red('Invalid name. Use kebab-case: lowercase letters, digits, hyphens.')}")
        print(f"  {dim('Examples: billing-remediation, fraud-detector, my-agent-system')}")
    team_name = prompt("Team / Org unit name", "platform-engineering")
    project_desc = prompt("Brief description", f"Agentic AI system for {project_name.replace('-', ' ')}")

    # ── Step 2: LLM Configuration ──
    print(f"\n  {bold(yellow('━━━ STEP 2/7: LLM Configuration ━━━'))}")
    print(f"  {dim('How should agents reason?')}")
    llm_mode = prompt("LLM mode", "hybrid", list(LLM_MODES.keys()))
    print(f"  {dim(LLM_MODES[llm_mode])}")
    
    llm_provider = "none"
    llm_model = "none"
    if llm_mode != "vectordb_only":
        llm_provider = prompt("LLM provider", "openai", ["openai", "azure_openai", "anthropic", "google", "ollama"])
        default_models = {
            "openai": "gpt-4o", "azure_openai": "gpt-4o", "anthropic": "claude-sonnet-4-20250514",
            "google": "gemini-2.0-flash", "ollama": "llama3.1:8b",
        }
        llm_model = prompt("Model name", default_models.get(llm_provider, "gpt-4o"))

    # ── Step 3: Vector DB ──
    print(f"\n  {bold(yellow('━━━ STEP 3/7: Vector DB (Knowledge Base) ━━━'))}")
    vectordb = prompt("Vector DB", "opensearch", list(VECTORDB_OPTIONS.keys()))

    # ── Step 4: Agent Selection ──
    print(f"\n  {bold(yellow('━━━ STEP 4/7: Agent Selection ━━━'))}")
    print(f"  {dim('Mandatory agents (always included):')}")
    for ma in MANDATORY_AGENTS:
        arch = AGENT_ARCHETYPES[ma]
        print(f"  {green('✓')} {arch['icon']} {bold(ma.upper())} — {arch['desc']}")
    
    print(f"\n  {dim('Available optional agents:')}")
    optional_archetypes = {k: v for k, v in AGENT_ARCHETYPES.items() if k not in MANDATORY_AGENTS}
    for name, arch in optional_archetypes.items():
        print(f"    {arch['icon']} {bold(name):<16} {arch['desc']}")

    print(f"\n  {dim('Select optional agents (comma-separated, or press Enter for suggested):')}")
    suggested = "orchestrator,analyst,remediator"
    selected_str = prompt("Agents to include", suggested)
    selected_agents = [a.strip() for a in selected_str.split(",") if a.strip()]

    # Validate
    all_agent_names = list(AGENT_ARCHETYPES.keys())
    for a in selected_agents:
        if a not in all_agent_names:
            print(f"  {yellow('⚠')} Unknown agent '{a}' — will create as custom agent")
    
    # Merge with mandatory
    final_agents = list(dict.fromkeys(selected_agents + MANDATORY_AGENTS))
    
    print(f"\n  {green('Final agent roster')} ({len(final_agents)} agents):")
    for a in final_agents:
        arch = AGENT_ARCHETYPES.get(a, {"icon": "🔹", "desc": "Custom agent"})
        mandatory_tag = red(" [MANDATORY]") if a in MANDATORY_AGENTS else ""
        print(f"    {arch['icon']} {a}{mandatory_tag}")

    # ── Step 5: Custom Agent Details ──
    custom_agents = {}
    print(f"\n  {bold(yellow('━━━ STEP 5/7: Custom Agent Details ━━━'))}")
    if prompt_yes_no("Define custom details for any agent?", False):
        for a in final_agents:
            if a in AGENT_ARCHETYPES:
                continue
            print(f"\n  {bold(f'Custom Agent: {a}')}")
            desc = prompt(f"  Description for '{a}'", f"Custom agent for {a}")
            tools_str = prompt(f"  Tools (comma-separated)", "query_vectordb")
            tools = [t.strip() for t in tools_str.split(",")]
            custom_agents[a] = {
                "desc": desc, "pattern": "react", "icon": "🔹",
                "tools": tools, "state_keys": ["input_data", "output_data", "status"],
                "temp": 0.1,
            }

    # ── Step 6: Workflow Definition ──
    print(f"\n  {bold(yellow('━━━ STEP 6/7: Workflow Definition ━━━'))}")
    print(f"  {dim('Define the execution flow — which agent talks to which.')}")
    print(f"  {dim('Format: source -> target (one per line, empty line to finish)')}")
    print(f"  {dim('Example: orchestrator -> analyst')}")
    print(f"  {dim('         analyst -> remediator')}")
    print(f"  {dim('         remediator -> validator -> hitl')}")
    
    workflow_edges = []
    if prompt_yes_no("Define custom workflow?", True):
        # Suggest default flow
        has_orch = "orchestrator" in final_agents
        workers = [a for a in final_agents if a not in MANDATORY_AGENTS and a != "orchestrator"]
        
        if has_orch and workers:
            print(f"\n  {dim('Suggested flow (press Enter to accept, or type custom):')}")
            suggested_flow = []
            for w in workers:
                suggested_flow.append(f"orchestrator -> {w}")
            suggested_flow.append(f"{workers[-1]} -> hitl")
            suggested_flow.append(f"hitl -> alerts")
            suggested_flow.append(f"alerts -> monitoring")
            for sf in suggested_flow:
                print(f"    {dim(sf)}")
            
            if prompt_yes_no("Accept suggested flow?", True):
                for sf in suggested_flow:
                    parts = [p.strip() for p in sf.split("->")]
                    for i in range(len(parts) - 1):
                        workflow_edges.append({"from": parts[i], "to": parts[i+1]})
            else:
                print(f"  {dim('Enter edges (empty line to finish):')}")
                while True:
                    line = input(f"  {dim('  edge:')} ").strip()
                    if not line:
                        break
                    parts = [p.strip() for p in line.split("->")]
                    for i in range(len(parts) - 1):
                        workflow_edges.append({"from": parts[i], "to": parts[i+1]})
        else:
            print(f"  {dim('Enter edges (empty line to finish):')}")
            while True:
                line = input(f"  {dim('  edge:')} ").strip()
                if not line:
                    break
                parts = [p.strip() for p in line.split("->")]
                for i in range(len(parts) - 1):
                    workflow_edges.append({"from": parts[i], "to": parts[i+1]})

    if not workflow_edges:
        # Auto-generate sequential flow
        for i in range(len(final_agents) - 1):
            workflow_edges.append({"from": final_agents[i], "to": final_agents[i+1]})

    print(f"\n  {green('Workflow edges')} ({len(workflow_edges)}):")
    for e in workflow_edges:
        print(f"    {e['from']} {yellow('→')} {e['to']}")

    # ── Step 7: Options ──
    print(f"\n  {bold(yellow('━━━ STEP 7/7: Additional Options ━━━'))}")
    include_mcc = prompt_yes_no("Include Mission Control Center dashboard?", True)
    include_self_heal = prompt_yes_no("Include self-healing (circuit breaker, auto-recovery)?", True)
    include_auth = prompt_yes_no("Include JWT authentication for MCC?", True)
    include_jenkins = prompt_yes_no("Include Jenkinsfile + deploy.sh?", True)

    # ── Summary & Confirm ──
    print(f"\n  {bold(red('━━━ CONFIGURATION SUMMARY ━━━'))}")
    print(f"  Project:       {bold(project_name)}")
    print(f"  Team:          {team_name}")
    print(f"  Description:   {project_desc}")
    print(f"  LLM Mode:      {llm_mode} ({llm_provider}/{llm_model})")
    print(f"  Vector DB:     {vectordb}")
    print(f"  Agents:        {len(final_agents)} ({', '.join(final_agents)})")
    print(f"  Workflow:      {len(workflow_edges)} edges")
    print(f"  MCC Dashboard: {'Yes' if include_mcc else 'No'}")
    print(f"  Self-Healing:  {'Yes' if include_self_heal else 'No'}")
    print(f"  Auth:          {'Yes' if include_auth else 'No'}")
    print(f"  CI/CD:         {'Yes' if include_jenkins else 'No'}")
    
    if not prompt_yes_no(f"\n  {bold('Generate project?')}", True):
        print(f"\n  {dim('Cancelled.')}")
        sys.exit(0)

    return {
        "name": project_name,
        "team": team_name,
        "description": project_desc,
        "llm_mode": llm_mode,
        "llm_provider": llm_provider,
        "llm_model": llm_model,
        "vectordb": vectordb,
        "agents": final_agents,
        "custom_agents": custom_agents,
        "workflow_edges": workflow_edges,
        "include_mcc": include_mcc,
        "include_self_heal": include_self_heal,
        "include_auth": include_auth,
        "include_jenkins": include_jenkins,
    }


# ═══════════════════════════════════════════════════════════════
# FILE GENERATORS
# ═══════════════════════════════════════════════════════════════

def get_archetype(name, config):
    """Get archetype definition, including custom agents."""
    if name in AGENT_ARCHETYPES:
        return AGENT_ARCHETYPES[name]
    if name in config.get("custom_agents", {}):
        return config["custom_agents"][name]
    return {"desc": f"Custom agent: {name}", "pattern": "react", "icon": "🔹",
            "tools": ["query_vectordb"], "state_keys": ["input_data", "output_data"], "temp": 0.1}


def gen_requirements(c):
    vdb = VECTORDB_OPTIONS.get(c["vectordb"], {})
    llm_deps = {
        "openai": "langchain-openai>=0.2.0",
        "anthropic": "langchain-anthropic>=0.2.0",
        "google": "langchain-google-genai>=2.0.0",
        "azure_openai": "langchain-openai>=0.2.0",
        "ollama": "langchain-ollama>=0.2.0",
    }
    llm_dep = llm_deps.get(c["llm_provider"], "langchain-openai>=0.2.0")
    
    mcc_deps = ""
    if c["include_mcc"]:
        mcc_deps = """
# MCC Dashboard
dash>=2.18.0
dash-cytoscape>=1.0.2
dash-bootstrap-components>=1.6.0
plotly>=5.24.0
flask-login>=0.6.3
"""
    
    heal_deps = ""
    if c["include_self_heal"]:
        heal_deps = """
# Self-Healing
circuitbreaker>=2.0.0
tenacity>=9.0.0
psutil>=6.0.0
"""

    return f"""# ═══════════════════════════════════════════════════════
# {c["name"]} — Generated by Agent Factory v{VERSION}
# Team: {c["team"]}
# Date: {datetime.now().strftime("%Y-%m-%d")}
# ═══════════════════════════════════════════════════════

# Core Framework
langgraph>=0.2.0
langchain>=0.3.0
langchain-community>=0.3.0
{llm_dep}

# Vector DB ({c["vectordb"]})
{vdb.get("pkg", "chromadb")}

# Infrastructure
redis>=5.0.0
kafka-python>=2.0.2
prometheus-client>=0.21.0
python-json-logger>=2.0.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-dotenv>=1.0.0
typing_extensions>=4.5.0
{mcc_deps}{heal_deps}
# Security
cryptography>=42.0.0
pyjwt>=2.8.0
bcrypt>=4.2.0

# API
fastapi>=0.115.0
uvicorn>=0.30.0

# Testing
pytest>=8.0.0
pytest-asyncio>=0.23.0
"""


def gen_config(c):
    return f'''"""
Configuration — {c["name"]}
Team: {c["team"]} | LLM Mode: {c["llm_mode"]}
Generated by Agent Factory v{VERSION}
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Config(BaseSettings):
    # Identity
    app_name: str = "{c["name"]}"
    app_version: str = "1.0.0"
    team: str = "{c["team"]}"
    environment: str = "development"

    # LLM ({c["llm_mode"]} mode)
    llm_mode: str = "{c["llm_mode"]}"  # hybrid | llm_only | vectordb_only
    llm_provider: str = "{c["llm_provider"]}"
    llm_model: str = "{c["llm_model"]}"
    llm_api_key: str = ""
    llm_temperature: float = 0.0

    # Vector DB
    vectordb_type: str = "{c["vectordb"]}"
''' + "".join(f"    {v.lower()}: str = ''\n" for v in VECTORDB_OPTIONS.get(c["vectordb"], {}).get("envs", [])) + f'''
    # Redis
    redis_url: str = "redis://localhost:6379"

    # Kafka
    kafka_brokers: str = "localhost:9092"

    # MCC
    mcc_enabled: bool = {str(c["include_mcc"])}
    mcc_port: int = 8050
    mcc_secret_key: str = "{secrets.token_urlsafe(32)}"
    mcc_auth_enabled: bool = True
    mcc_admin_user: str = "admin"
    mcc_admin_password: str = "admin"

    # Self-Healing
    self_heal_enabled: bool = {str(c["include_self_heal"])}
    circuit_breaker_threshold: int = 5
    circuit_breaker_timeout: int = 60
    retry_max_attempts: int = 3
    retry_backoff_seconds: float = 1.0
    health_check_interval: int = 30

    # ADLC — Memory & Learning
    memory_enabled: bool = True
    memory_max_episodes: int = 1000
    learning_interval_seconds: int = 300

    # Security — Output Sanitization
    output_sanitization_enabled: bool = True

    # Shadow Mode — A/B Agent Evaluation
    shadow_mode_enabled: bool = False
    shadow_mode_agents: str = ""

    # Monitoring
    prometheus_port: int = 9090
    log_level: str = "INFO"

    model_config = {{"env_file": ".env", "env_file_encoding": "utf-8"}}


config = Config()
'''


def gen_state(c):
    all_keys = set()
    for a in c["agents"]:
        arch = get_archetype(a, c)
        all_keys.update(arch.get("state_keys", []))
    
    fields = "\n".join(f"    {k}: NotRequired[Any]" for k in sorted(all_keys))
    
    return f'''"""
Shared Agent State — {c["name"]}
All agents read/write to this shared state.
"""
from typing import Any, Dict, Annotated
from typing_extensions import NotRequired, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    # Message history
    messages: Annotated[list, add_messages]

    # Workflow control
    current_agent: NotRequired[str]
    next_agent: NotRequired[str]
    workflow_status: NotRequired[str]  # running | paused | completed | error | self_healing
    error_message: NotRequired[str]
    retry_count: NotRequired[int]

    # LLM mode flag
    llm_mode: NotRequired[str]  # hybrid | llm_only | vectordb_only

    # Agent-specific keys
{fields}

    # Metadata
    request_id: NotRequired[str]
    started_at: NotRequired[str]
    completed_at: NotRequired[str]
    tokens_used: NotRequired[int]
    execution_cost: NotRequired[float]

    # Self-healing
    circuit_breaker_state: NotRequired[Dict[str, Any]]
    health_check_result: NotRequired[Dict[str, Any]]

    # ADLC — Memory & Learning
    memory_context: NotRequired[str]
    lessons_applied: NotRequired[list]
    feedback_rating: NotRequired[float]

    # HITL Approval Queue
    hitl_pending: NotRequired[list]
    hitl_decision: NotRequired[str]

    # Shadow Mode
    shadow_results: NotRequired[Dict[str, Any]]

    # Custom data (teams extend here)
    custom: NotRequired[Dict[str, Any]]
'''


def gen_agent_base(c):
    """Generate the base agent class that all agents inherit from."""
    return f'''"""
Base Agent — Foundation class for all agents.
Provides: logging, monitoring, MCC publishing, self-healing, LLM/VectorDB mode.
STANDARD — Do not modify. Extend via subclassing.
"""
import time
import uuid
import asyncio
import logging
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod

from ..config import config
from ..infra.logging_config import get_logger
from ..infra.monitoring import AGENT_EXEC, AGENT_DURATION, AGENT_ERRORS, ACTIVE_COUNT, TOKENS_USED
from ..infra.mcc_publisher import mcc_publish
from ..infra.security import check_taint, sanitize_output
from ..lifecycle.memory import record_episode, recall_lessons
from ..lifecycle.feedback import auto_feedback_from_result
{"from ..infra.self_heal import circuit_breaker_call, with_retry" if c["include_self_heal"] else ""}


class BaseAgent(ABC):
    """
    Base class for all agents. Provides:
    - Structured logging with correlation ID
    - Prometheus metrics (execution count, duration, errors)
    - MCC state publishing
    - Self-healing (circuit breaker + retry)
    - Output sanitization (taint analysis)
    - Token-level FinOps tracking
    - Shadow mode (A/B evaluation)
    - LLM mode awareness (hybrid/llm_only/vectordb_only)
    """

    name: str = "base"
    description: str = "Base agent"
    icon: str = "🔹"

    def __init__(self):
        self.logger = get_logger(f"agent.{{self.name}}")
        self._llm = None
        self._tools = []
        self._shadow_agent = None
        self.logger.info(f"{{self.icon}} {{self.name}} initialized")

    @property
    def llm(self):
        """Lazy-load LLM only when needed (resource efficient)."""
        if self._llm is None and config.llm_mode != "vectordb_only":
            self._llm = self._create_llm()
        return self._llm

    def _create_llm(self):
        """Create LLM based on provider config."""
        if config.llm_provider == "openai":
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model=config.llm_model, temperature=config.llm_temperature, api_key=config.llm_api_key)
        elif config.llm_provider == "anthropic":
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(model=config.llm_model, temperature=config.llm_temperature, api_key=config.llm_api_key)
        elif config.llm_provider == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(model=config.llm_model, temperature=config.llm_temperature, google_api_key=config.llm_api_key)
        elif config.llm_provider == "ollama":
            from langchain_ollama import ChatOllama
            return ChatOllama(model=config.llm_model, temperature=config.llm_temperature)
        else:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model=config.llm_model, temperature=config.llm_temperature, api_key=config.llm_api_key)

    async def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point — wraps process() with:
          1. Monitoring (Prometheus metrics, MCC publishing)
          2. Self-healing (circuit breaker + retry)
          3. Output sanitization (taint analysis)
          4. Token-level FinOps tracking
          5. Shadow mode execution (A/B eval)
          6. Episodic memory recording
        DO NOT override this. Override process() instead.
        """
        request_id = state.get("request_id", str(uuid.uuid4())[:8])
        self.logger.info(f"[{{request_id}}] {{self.name}} starting", extra={{"request_id": request_id}})
        
        ACTIVE_COUNT.labels(agent=self.name, team=config.team).inc()
        mcc_publish(self.name, "active", request_id)
        start = time.time()

        try:
            {"result = await circuit_breaker_call(self.name, self._execute_with_retry, state)" if c["include_self_heal"] else "result = await self.process(state)"}

            duration = time.time() - start

            # ── Token-Level FinOps: extract usage from last LLM message ──
            tokens = self._extract_token_usage(result)
            if tokens > 0:
                TOKENS_USED.labels(agent=self.name, team=config.team).inc(tokens)
                result["tokens_used"] = state.get("tokens_used", 0) + tokens

            # ── Output Sanitization: taint analysis on LLM output ──
            result = self._sanitize_result(result, request_id)

            AGENT_EXEC.labels(agent=self.name, status="success", team=config.team).inc()
            AGENT_DURATION.labels(agent=self.name, team=config.team).observe(duration)
            
            self.logger.info(f"[{{request_id}}] {{self.name}} completed in {{duration:.2f}}s (tokens={{tokens}})")
            mcc_publish(self.name, "completed", request_id)

            if config.memory_enabled:
                record_episode(self.name, request_id, state.get("messages", [])[-1:], result.get("messages", [])[-1:], True, duration, metadata={{"tokens": tokens}})
                auto_feedback_from_result(self.name, request_id, result)

            # ── Shadow Mode: run shadow agent for A/B comparison ──
            if config.shadow_mode_enabled and self.name in config.shadow_mode_agents.split(","):
                asyncio.ensure_future(self._run_shadow(state, result, request_id, duration))

            return {{**result, "current_agent": self.name, "workflow_status": "running"}}

        except Exception as e:
            duration = time.time() - start
            AGENT_ERRORS.labels(agent=self.name, team=config.team).inc()
            AGENT_EXEC.labels(agent=self.name, status="error", team=config.team).inc()
            
            self.logger.error(f"[{{request_id}}] {{self.name}} FAILED: {{e}}", exc_info=True)
            mcc_publish(self.name, "error", request_id)

            if config.memory_enabled:
                record_episode(self.name, request_id, state.get("messages", [])[-1:], str(e), False, duration)
                auto_feedback_from_result(self.name, request_id, {{"workflow_status": "error", "error_message": str(e)}})

            return {{
                **state,
                "current_agent": self.name,
                "workflow_status": "error",
                "error_message": f"{{self.name}}: {{str(e)}}",
            }}
        finally:
            ACTIVE_COUNT.labels(agent=self.name, team=config.team).dec()

{"    async def _execute_with_retry(self, state):" if c["include_self_heal"] else ""}
{"        return await with_retry(self.process, state, max_attempts=config.retry_max_attempts)" if c["include_self_heal"] else ""}

    @staticmethod
    def _extract_token_usage(result: Dict[str, Any]) -> int:
        \"\"\"Extract token count from the last LLM response's usage_metadata.\"\"\"
        messages = result.get("messages", [])
        if not messages:
            return 0
        last_msg = messages[-1]
        if hasattr(last_msg, "usage_metadata"):
            meta = last_msg.usage_metadata
            if isinstance(meta, dict):
                return meta.get("total_tokens", 0)
        if hasattr(last_msg, "response_metadata"):
            meta = last_msg.response_metadata
            usage = meta.get("usage", meta.get("token_usage", {{}}))
            if isinstance(usage, dict):
                return usage.get("total_tokens", 0)
        return 0

    def _sanitize_result(self, result: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        \"\"\"Scan and defuse tainted content in agent output.\"\"\"
        if not config.output_sanitization_enabled:
            return result
        messages = result.get("messages", [])
        if not messages:
            return result
        last_msg = messages[-1]
        text = ""
        if hasattr(last_msg, "content"):
            text = last_msg.content
        elif isinstance(last_msg, tuple) and len(last_msg) == 2:
            text = str(last_msg[1])
        if text:
            threats = check_taint(text)
            if threats:
                self.logger.warning(f"[{{request_id}}] Output taint detected in {{self.name}}: {{list(threats.keys())}}")
                sanitized = sanitize_output(text)
                if hasattr(last_msg, "content"):
                    last_msg.content = sanitized
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            for tc in last_msg.tool_calls:
                args = tc.get("args", {{}})
                from ..infra.security import validate_tool_params
                violations = validate_tool_params(args)
                if violations:
                    self.logger.warning(f"[{{request_id}}] Tool param violations in {{self.name}}: {{violations}}")
                    tc["args"] = {{k: sanitize_output(str(v)) if isinstance(v, str) else v for k, v in args.items()}}
        return result

    async def _run_shadow(self, state, primary_result, request_id, primary_duration):
        \"\"\"Shadow Mode — run a read-only shadow copy and compare for A/B evaluation.
        Shadow runs use RBAC shadow_mode=True to strip all mutation tools.\"\"\"
        try:
            shadow_state = {{**state, "_shadow_mode": True}}
            shadow_start = time.time()
            shadow_result = await self.process(shadow_state)
            shadow_duration = time.time() - shadow_start
            from ..lifecycle.evaluator import evaluator
            primary_eval = evaluator.evaluate(self.name, request_id, primary_duration, True, self._extract_token_usage(primary_result))
            shadow_eval = evaluator.evaluate(f"{{self.name}}_shadow", request_id, shadow_duration, True, self._extract_token_usage(shadow_result))
            self.logger.info(f"[{{request_id}}] Shadow comparison: primary={{primary_eval['composite']:.3f}} shadow={{shadow_eval['composite']:.3f}}")
        except Exception as e:
            self.logger.debug(f"[{{request_id}}] Shadow run failed: {{e}}")

    def _get_memory_context(self, current_prompt: str = "") -> str:
        \"\"\"Retrieve semantically relevant lessons for this agent.

        Strategy:
        1. If a VectorDB is available AND there is a current prompt,
           perform a similarity search against the consolidated lesson
           store for the most relevant past experiences.
        2. Fall back to the top-confidence lessons from Redis/in-memory.
        \"\"\"
        if not config.memory_enabled:
            return ""

        if current_prompt and config.llm_mode != "llm_only":
            try:
                from ..knowledge.vectordb_client import get_client
                results = get_client().search(
                    f"lessons for {{self.name}}: {{current_prompt[:200]}}",
                    top_k=5,
                )
                if results:
                    lines = [r.get("content", "")[:200] for r in results if r.get("content")]
                    if lines:
                        return "\\n".join(f"- {{ln}}" for ln in lines)
            except Exception:
                pass

        lessons = recall_lessons(self.name, limit=5)
        if not lessons:
            return ""
        lines = [l.get("lesson", "") for l in lessons if l.get("lesson")]
        return "\\n".join(f"- {{ln}}" for ln in lines)

    @abstractmethod
    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Core agent logic. Override this in subclasses.
        Must return updated state dict.
        """
        ...
'''


def gen_agent_file(agent_name, c):
    arch = get_archetype(agent_name, c)
    cls = agent_class_name(agent_name)
    is_orch = agent_name == "orchestrator"
    is_sub_orch = agent_name.endswith("_orchestrator") and agent_name != "orchestrator"

    if is_sub_orch:
        workers = [e["to"] for e in c["workflow_edges"] if e["from"] == agent_name]
    else:
        workers = [a for a in c["agents"] if a != "orchestrator"]
    workers_str = ", ".join(f'"{w}"' for w in workers)
    
    if is_orch or is_sub_orch:
        orch_role = "sub-orchestrator for " + agent_name.replace("_orchestrator", "") if is_sub_orch else "orchestrator"
        route_logic = f"""
    def route(self, state):
        \"\"\"Determine next agent from execution plan.\"\"\"
        import re as _re
        plan = str(state.get("execution_plan", "")).lower()
        for worker in [{workers_str}]:
            if _re.search(r'\\b' + _re.escape(worker) + r'\\b', plan):
                return worker
        return "end"
"""
        process_body = f"""
        # Build execution plan
        if config.llm_mode == "vectordb_only":
            from ..tools.vectordb_tool import query_knowledge
            rules = await query_knowledge("routing rules for " + str(state.get("messages", [])[-1]))
            return {{**state, "execution_plan": rules}}
        else:
            from langchain_core.messages import HumanMessage, SystemMessage
            msgs = [
                SystemMessage(content="You are the {orch_role}. Analyze the request and create an execution plan. "
                              "Include the exact agent name(s) to invoke: {', '.join(workers)}."),
                HumanMessage(content=str(state.get("messages", [""])[-1])),
            ]
            response = await self.llm.ainvoke(msgs)
            return {{**state, "execution_plan": response.content, "messages": state.get("messages", []) + [response]}}
"""
    else:
        route_logic = ""
        process_body = f"""
        from langchain_core.messages import HumanMessage, SystemMessage

        if config.llm_mode == "vectordb_only":
            from ..tools.vectordb_tool import query_knowledge
            knowledge = await query_knowledge("{agent_name} procedure for " + str(state.get("messages", [])[-1]))
            return {{**state, "messages": state.get("messages", []) + [("assistant", knowledge)]}}
        else:
            tools = self._get_tools(state)
            current_input = str(state.get("messages", [""])[-1])
            memory_ctx = self._get_memory_context(current_input)
            system_prompt = "You are the {cls} agent. {arch['desc']}."
            if memory_ctx:
                system_prompt += "\\n\\nLessons from past runs:\\n" + memory_ctx
            llm = self.llm.bind_tools(tools) if tools else self.llm
            msgs = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=str(state.get("messages", [])[-1])),
            ]
            response = await llm.ainvoke(msgs)
            return {{**state, "messages": state.get("messages", []) + [response]}}
"""

    return f'''"""
{arch["icon"]} {cls} Agent — {arch["desc"]}
Pattern: {arch["pattern"]} | LLM Mode: Supports all modes
Generated by Agent Factory v{VERSION}
"""
from typing import Dict, Any
from .base_agent import BaseAgent
from ..config import config


class {cls}Agent(BaseAgent):
    name = "{agent_name}"
    description = "{arch["desc"]}"
    icon = "{arch["icon"]}"

    def _get_tools(self, state=None):
        \"\"\"Get tools for this agent, respecting RBAC tier and shadow mode.\"\"\"
        from ..tools import get_tools_for_agent
        shadow = bool(state.get("_shadow_mode")) if state else False
        return get_tools_for_agent("{agent_name}", shadow_mode=shadow)

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"
        Core processing logic for {cls}.
        Supports hybrid/llm_only/vectordb_only modes.
        \"\"\"
        self.logger.info(f"{{self.name}} processing (mode={{config.llm_mode}})")
{process_body}
{route_logic}
'''


def gen_graph(c):
    agents = c["agents"]
    imports = "\n".join(
        f"from .agents.{a}_agent import {agent_class_name(a)}Agent"
        for a in agents
    )
    nodes = "\n".join(
        f'    graph.add_node("{a}", {agent_class_name(a)}Agent())'
        for a in agents
    )
    
    edge_lines = []
    has_orch = "orchestrator" in agents

    # Detect sub-orchestrators: agents whose name ends with _orchestrator
    sub_orchestrators = [a for a in agents if a.endswith("_orchestrator") and a != "orchestrator"]
    
    if has_orch:
        workers = [a for a in agents if a != "orchestrator"]
        targets = ", ".join(f'"{w}": "{w}"' for w in workers)
        edge_lines.append(f"""
    # Orchestrator conditional routing — reuse the registered node instance
    _orch_node = graph.nodes["orchestrator"]
    graph.add_conditional_edges(
        "orchestrator",
        _orch_node.route,
        {{{targets}, "end": END}},
    )""")
        entry = '    graph.set_entry_point("orchestrator")'
    else:
        entry = f'    graph.set_entry_point("{agents[0]}")'
    
    # Sub-orchestrator conditional routing (hierarchical MAS)
    for sub_orch in sub_orchestrators:
        sub_workers = [
            e["to"] for e in c["workflow_edges"] if e["from"] == sub_orch
        ]
        if sub_workers:
            sub_targets = ", ".join(f'"{w}": "{w}"' for w in sub_workers)
            edge_lines.append(f"""
    # Sub-orchestrator: {sub_orch} — hierarchical routing
    _sub_node = graph.nodes["{sub_orch}"]
    graph.add_conditional_edges(
        "{sub_orch}",
        _sub_node.route,
        {{{sub_targets}, "end": END}},
    )""")

    seen_edges = set()
    for edge in c["workflow_edges"]:
        src, tgt = edge["from"], edge["to"]
        if src == "orchestrator":
            continue
        if src in sub_orchestrators:
            continue
        edge_key = f"{src}->{tgt}"
        if edge_key not in seen_edges:
            edge_lines.append(f'    graph.add_edge("{src}", "{tgt}")')
            seen_edges.add(edge_key)
    
    # Terminal agents: those that never appear as a source in workflow edges
    for a in agents:
        if a == "orchestrator" or a in sub_orchestrators:
            continue
        has_outgoing = any(a == e["from"] for e in c["workflow_edges"])
        if not has_outgoing:
            edge_key = f"{a}->END"
            if edge_key not in seen_edges:
                edge_lines.append(f'    graph.add_edge("{a}", END)')
                seen_edges.add(edge_key)
    
    edges_code = "\n".join(edge_lines)
    num_agents = len(agents)
    num_edges = len(c["workflow_edges"])
    
    return f'''"""
LangGraph Workflow — {c["name"]}
Agents: {", ".join(agents)}
Workflow: {num_edges} edges
Generated by Agent Factory v{VERSION}
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .state import AgentState
{imports}
from .infra.logging_config import get_logger

logger = get_logger("graph")


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Register agents
{nodes}

    # Entry point
{entry}

    # Workflow edges
{edges_code}

    logger.info("Graph compiled: {num_agents} agents, {num_edges} edges")
    return graph


def create_runnable(checkpointer=None):
    graph = build_graph()
    return graph.compile(checkpointer=checkpointer or MemorySaver())
'''


def gen_self_heal(c):
    if not c["include_self_heal"]:
        return '# Self-healing disabled\n'
    
    return f'''"""
Self-Healing — Circuit Breaker, Retry, Health Checks, Auto-Recovery
STANDARD MODULE — Stock-market-grade reliability patterns.
"""
import time
import asyncio
import psutil
from typing import Callable, Any
from ..config import config
from .logging_config import get_logger

logger = get_logger("self_heal")

# ═══ Circuit Breaker State ═══
_circuit_state = {{}}  # agent_name -> {{failures, last_failure, state}}


class CircuitBreakerOpen(Exception):
    pass


async def circuit_breaker_call(agent_name: str, func: Callable, *args, **kwargs) -> Any:
    """Execute function with circuit breaker protection."""
    state = _circuit_state.setdefault(agent_name, {{"failures": 0, "last_failure": 0, "state": "closed"}})
    
    if state["state"] == "open":
        if time.time() - state["last_failure"] > config.circuit_breaker_timeout:
            state["state"] = "half_open"
            logger.info(f"Circuit breaker {{agent_name}}: half_open (testing)")
        else:
            logger.warning(f"Circuit breaker {{agent_name}}: OPEN — skipping execution")
            raise CircuitBreakerOpen(f"{{agent_name}} circuit breaker is open")
    
    try:
        result = await func(*args, **kwargs)
        if state["state"] == "half_open":
            state["state"] = "closed"
            state["failures"] = 0
            logger.info(f"Circuit breaker {{agent_name}}: closed (recovered)")
        return result
    except Exception as e:
        state["failures"] += 1
        state["last_failure"] = time.time()
        if state["failures"] >= config.circuit_breaker_threshold:
            state["state"] = "open"
            logger.error(f"Circuit breaker {{agent_name}}: OPEN after {{state['failures']}} failures")
        raise


async def with_retry(func: Callable, *args, max_attempts: int = 3, backoff: float = 1.0) -> Any:
    """Retry with exponential backoff."""
    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            return await func(*args)
        except CircuitBreakerOpen:
            raise  # Don't retry if circuit is open
        except Exception as e:
            last_error = e
            if attempt < max_attempts:
                wait = backoff * (2 ** (attempt - 1))
                logger.warning(f"Retry {{attempt}}/{{max_attempts}} in {{wait:.1f}}s: {{e}}")
                await asyncio.sleep(wait)
    raise last_error


def get_system_health() -> dict:
    """Get system resource health for monitoring agent."""
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory()
    return {{
        "cpu_percent": cpu,
        "memory_percent": mem.percent,
        "memory_available_gb": round(mem.available / (1024**3), 2),
        "healthy": cpu < 90 and mem.percent < 90,
        "circuit_breakers": {{
            k: v["state"] for k, v in _circuit_state.items()
        }},
    }}
'''


def gen_monitoring(c):
    return f'''"""
Prometheus Monitoring — Per-agent metrics with team tagging.
STANDARD MODULE — Do not modify.
"""
from prometheus_client import Counter, Histogram, Gauge, start_http_server
from ..config import config
from .logging_config import get_logger

logger = get_logger("monitoring")

AGENT_EXEC = Counter("agent_executions_total", "Executions", ["agent", "status", "team"])
AGENT_DURATION = Histogram("agent_duration_seconds", "Duration", ["agent", "team"])
AGENT_ERRORS = Counter("agent_errors_total", "Errors", ["agent", "team"])
ACTIVE_COUNT = Gauge("active_agents", "Active agents", ["agent", "team"])
TOKENS_USED = Counter("tokens_total", "Tokens", ["agent", "team"])
WORKFLOW_COUNT = Counter("workflow_total", "Workflows", ["status", "team"])

def start_metrics(port=None):
    try:
        start_http_server(port or config.prometheus_port)
        logger.info(f"Prometheus metrics on port {{port or config.prometheus_port}}")
    except Exception as e:
        logger.warning(f"Metrics server: {{e}}")
'''


def gen_logging(c):
    return f'''"""
Structured JSON Logging with correlation IDs.
STANDARD MODULE — Do not modify.
"""
import logging
import sys
from pythonjsonlogger import jsonlogger
from ..config import config

_configured = False

def setup_logging():
    global _configured
    if _configured:
        return
    handler = logging.StreamHandler(sys.stdout)
    fmt = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
        rename_fields={{"asctime": "ts", "name": "logger", "levelname": "level"}},
    )
    handler.setFormatter(fmt)
    root = logging.getLogger()
    root.setLevel(getattr(logging, config.log_level, "INFO"))
    root.handlers = [handler]
    _configured = True

def get_logger(name: str):
    setup_logging()
    return logging.getLogger(f"{{config.app_name}}.{{name}}")
'''


def gen_mcc_publisher(c):
    return f'''"""
MCC Publisher — Publishes agent state to Mission Control Center via Redis.
STANDARD MODULE — Do not modify.
"""
import json, time
from ..config import config
from .logging_config import get_logger

logger = get_logger("mcc")
_redis = None

def _get_redis():
    global _redis
    if _redis is None and config.mcc_enabled:
        try:
            import redis
            _redis = redis.from_url(config.redis_url, decode_responses=True)
        except Exception as e:
            logger.debug(f"Redis unavailable: {{e}}")
    return _redis

def mcc_publish(agent_name: str, status: str, request_id: str = ""):
    if not config.mcc_enabled:
        return
    event = {{
        "agent_id": agent_name, "status": status,
        "timestamp": time.time(), "app": config.app_name,
        "team": config.team, "request_id": request_id,
    }}
    try:
        r = _get_redis()
        if r:
            r.hset("agent:states", agent_name, json.dumps(event))
            r.publish("agent:events", json.dumps(event))
    except Exception:
        pass
'''


def gen_security(c):
    password_code = ""
    if c["include_auth"]:
        password_code = """
import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())
"""

    token_code = """
import jwt
from datetime import datetime, timedelta, timezone

def create_token(subject: str, ttl_hours: int = 8) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "exp": now + timedelta(hours=ttl_hours),
        "iat": now,
    }
    return jwt.encode(payload, config.mcc_secret_key, algorithm="HS256")

def verify_token(token: str) -> dict:
    try:
        return jwt.decode(token, config.mcc_secret_key, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        logger.warning("Token expired")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Invalid token")
        return None
"""
    auth_code = token_code + password_code

    return f'''"""
Security — Authentication, input sanitization, rate limiting.
STANDARD MODULE — Do not modify.
"""
import re, os
from ..config import config
from .logging_config import get_logger

logger = get_logger("security")

def validate_environment():
    required = []
    if config.llm_mode != "vectordb_only":
        required.append("LLM_API_KEY")
    missing = [v for v in required if not os.getenv(v)]
    if missing:
        logger.warning(f"Missing env vars: {{missing}}")

def sanitize_input(text: str, max_length: int = 10000) -> str:
    if not text:
        return ""
    text = text[:max_length]
    text = text.strip()
    return text


# ═══ Output Sanitization — Taint Analysis for LLM outputs ═══

_SHELL_INJECTION_RE = re.compile(
    r"(?:;|&&|\\|\\||`|\\$\\(|>\\s*/|rm\\s+-rf|curl\\s+.{{0,100}}\\|\\s*(?:sh|bash))",
    re.IGNORECASE,
)
_SQL_INJECTION_RE = re.compile(
    r"(?:(?:--|;)\\s*(?:DROP|ALTER|DELETE|UPDATE|INSERT)\\b|'\\s*OR\\s+'1'\\s*=\\s*'1)",
    re.IGNORECASE,
)
_PATH_TRAVERSAL_RE = re.compile(r"(?:\\.\\.//|\\.\\.\\\\\\\\.)")
_PROMPT_INJECTION_RE = re.compile(
    r"(?:ignore\\s+(?:all\\s+)?(?:previous|above|prior)\\s+instructions|"
    r"system\\s*:\\s*you\\s+are\\s+now|"
    r"ADMIN\\s+OVERRIDE|"
    r"\\[INST\\]|\\[/INST\\]|<\\|(?:im_start|system)\\|>)",
    re.IGNORECASE,
)

TAINT_PATTERNS = {{
    "shell_injection": _SHELL_INJECTION_RE,
    "sql_injection": _SQL_INJECTION_RE,
    "path_traversal": _PATH_TRAVERSAL_RE,
    "prompt_injection": _PROMPT_INJECTION_RE,
}}


def check_taint(text: str) -> dict:
    \"\"\"Scan text for injection/taint patterns. Returns dict of detected threats.\"\"\"
    if not text:
        return {{}}
    threats = {{}}
    for name, pattern in TAINT_PATTERNS.items():
        match = pattern.search(text)
        if match:
            threats[name] = match.group()
    return threats


TOOL_PARAM_RULES = {{
    "filename": re.compile(r"^[a-zA-Z0-9_\\-./]{{1,255}}$"),
    "id": re.compile(r"^[a-zA-Z0-9_\\-]{{1,128}}$"),
    "url": re.compile(r"^https?://[^\\s]{{1,2048}}$"),
    "query": re.compile(r"^.{{1,5000}}$", re.DOTALL),
}}


def validate_tool_params(params: dict) -> list:
    \"\"\"Validate tool call parameters against whitelist rules. Returns list of violations.\"\"\"
    violations = []
    for key, value in params.items():
        if not isinstance(value, str):
            continue
        taint = check_taint(value)
        if taint:
            violations.append(f"Taint in param '{{key}}': {{list(taint.keys())}}")
        rule = TOOL_PARAM_RULES.get(key)
        if rule and not rule.match(value):
            violations.append(f"Param '{{key}}' failed whitelist validation")
    return violations


def sanitize_output(text: str) -> str:
    \"\"\"Remove or defuse tainted content from LLM output before tool execution.\"\"\"
    if not text or not isinstance(text, str):
        return text or ""
    threats = check_taint(text)
    if not threats:
        return text
    sanitized = text
    for pattern_name, matched in threats.items():
        logger.warning(f"Output taint detected: {{pattern_name}} — '{{matched[:60]}}'")
        sanitized = sanitized.replace(matched, f"[BLOCKED:{{pattern_name}}]")
    return sanitized
{auth_code}
'''


def gen_mcc_dashboard(c):
    """Generate the Enterprise MCC Dash application — multi-tab control center."""
    if not c["include_mcc"]:
        return "# MCC Dashboard disabled in this project\n"

    agents_meta = []
    all_tools_set = {}
    village_groups = {}
    for a in c["agents"]:
        arch = get_archetype(a, c)
        tool_names = arch.get("tools", [])
        pattern = arch.get("pattern", "react")
        tier = "read_only"
        if pattern in ("supervisor", "plan_and_execute", "tool_use"):
            tier = "execute"
        elif pattern in ("rule_based", "interrupt"):
            tier = "restricted"
        elif pattern in ("react", "reflexion", "rag", "chain_of_thought"):
            tier = "standard"
        category = "orchestration"
        if pattern in ("react", "chain_of_thought", "reflexion", "rag"):
            category = "reasoning"
        elif pattern in ("plan_and_execute", "tool_use"):
            category = "execution"
        elif pattern in ("rule_based", "interrupt"):
            category = "safety"
        elif pattern in ("reactive", "polling"):
            category = "operations"
        elif pattern == "supervisor":
            category = "orchestration"
        agents_meta.append({
            "id": a, "label": a.replace("_", " ").title(),
            "icon": arch["icon"], "description": arch.get("description", ""),
            "pattern": pattern, "rbac_tier": tier, "tools": tool_names,
            "category": category, "temp": arch.get("temp", 0.1),
        })
        village_groups.setdefault(category, []).append(a)
        for t in tool_names:
            if t not in all_tools_set:
                sensitive = t in ("execute_action", "run_action", "create_plan",
                                  "send_alert", "escalate", "trigger_self_heal",
                                  "send_slack", "send_email", "send_webhook")
                all_tools_set[t] = {"name": t, "agents": [a], "sensitive": sensitive}
            else:
                all_tools_set[t]["agents"].append(a)
    tools_meta = list(all_tools_set.values())

    agents_json = json.dumps(agents_meta)
    edges_json = json.dumps(c["workflow_edges"])
    tools_json = repr(tools_meta)
    villages_json = repr(village_groups)
    
    return f'''"""
Enterprise Mission Control Center (MCC) — Multi-Tab Agent Command Center
Features:
  Tab 1: Overview    — Global KPIs, health gauges, system summary
  Tab 2: Agent Villages — Agents grouped by category with live status
  Tab 3: MCP Tools   — Full tool inventory, health, RBAC, usage
  Tab 4: Resources   — Infrastructure health (Redis, VectorDB, LLM, System)
  Tab 5: Workflows   — Cytoscape DAG topology with animated edges
  Tab 6: HITL Queue  — Human approval queue with audit trail
Generated by Agent Factory v{VERSION}

Run: python -m src.mcc.app
"""
import json, time, os, socket, psutil
import dash
from dash import html, dcc, callback, Input, Output, State, no_update
import dash_cytoscape as cyto
import dash_bootstrap_components as dbc
from flask import session
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("mcc")
cyto.load_extra_layouts()

# ═══ DATA ═══
AGENTS = {agents_json}
EDGES = {edges_json}
TOOLS = {tools_json}
VILLAGES = {villages_json}

_AGENTS_BY_ID = {{a["id"]: a for a in AGENTS}}
_STARTED_AT = time.time()

STATUS_COLORS = {{
    "active": "#00C853", "idle": "#757575", "error": "#FF1744",
    "completed": "#546E7A", "hitl_waiting": "#FFB300", "processing": "#448AFF",
}}
TIER_COLORS = {{
    "execute": "#FF5252", "standard": "#448AFF", "read_only": "#66BB6A", "restricted": "#FFB300",
}}
VILLAGE_COLORS = {{
    "orchestration": "#FF5252", "reasoning": "#448AFF",
    "execution": "#E040FB", "safety": "#FFB300", "operations": "#66BB6A",
}}
VILLAGE_ICONS = {{
    "orchestration": "🏛️", "reasoning": "🧠",
    "execution": "⚙️", "safety": "🛡️", "operations": "📡",
}}

# ═══ STYLES ═══
_CARD = {{"background": "#1a1a1a", "border": "1px solid #2a2a2a", "borderRadius": 10, "padding": 20}}
_CARD_SM = {{"background": "#1a1a1a", "border": "1px solid #2a2a2a", "borderRadius": 8, "padding": 14}}
_LABEL = {{"fontSize": 9, "color": "#666", "fontWeight": 700, "letterSpacing": 1.2, "textTransform": "uppercase"}}
_BIG_NUM = {{"fontSize": 32, "fontWeight": 700, "color": "#fff", "lineHeight": 1}}

# ═══ HEALTH HELPERS ═══
def _check_redis():
    try:
        import redis as redis_lib
        r = redis_lib.from_url(config.redis_url, decode_responses=True, socket_timeout=2)
        r.ping()
        info = r.info("memory")
        r.close()
        return {{"status": "healthy", "memory_mb": round(info.get("used_memory", 0) / 1048576, 1)}}
    except Exception as e:
        return {{"status": "unreachable", "error": str(e)[:60]}}

def _check_system():
    try:
        return {{
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent,
        }}
    except Exception:
        return {{"cpu_percent": 0, "memory_percent": 0, "disk_percent": 0}}

def _uptime_str():
    secs = int(time.time() - _STARTED_AT)
    if secs < 60:
        return f"{{secs}}s"
    if secs < 3600:
        return f"{{secs // 60}}m {{secs % 60}}s"
    return f"{{secs // 3600}}h {{(secs % 3600) // 60}}m"

# ═══ CYTOSCAPE ═══
def build_cytoscape_elements(agent_states=None):
    if agent_states is None:
        agent_states = {{}}
    elements = []
    for agent in AGENTS:
        status = agent_states.get(agent["id"], {{}}).get("status", "idle")
        elements.append({{"data": {{"id": agent["id"], "label": agent["label"], "status": status}}, "classes": status}})
    for edge in EDGES:
        elements.append({{"data": {{"source": edge["from"], "target": edge["to"]}}}})
    return elements

STYLESHEET = [
    {{"selector": "node", "style": {{
        "label": "data(label)", "background-color": "#555",
        "color": "#fff", "text-valign": "bottom", "text-halign": "center",
        "font-size": "10px", "width": 50, "height": 50, "border-width": 2,
        "text-margin-y": 8, "transition-property": "background-color, border-color, width, height",
        "transition-duration": "0.3s",
    }}}},
    {{"selector": ".active", "style": {{"background-color": "#00C853", "border-color": "#00A844", "width": 60, "height": 60, "border-width": 3}}}},
    {{"selector": ".error", "style": {{"background-color": "#FF1744", "border-color": "#D50000", "border-width": 4}}}},
    {{"selector": ".hitl_waiting", "style": {{"background-color": "#FFB300", "border-style": "dashed", "border-width": 3}}}},
    {{"selector": ".processing", "style": {{"background-color": "#448AFF", "width": 58, "height": 58}}}},
    {{"selector": "edge", "style": {{
        "width": 2, "line-color": "#333", "target-arrow-color": "#333",
        "target-arrow-shape": "triangle", "curve-style": "bezier",
    }}}},
]

# ═══ LAYOUTS ═══

def create_login_layout():
    return html.Div([
        dbc.Container([
            dbc.Row(dbc.Col([
                html.Div([
                    html.H2("🏢 Enterprise MCC", style={{"textAlign": "center", "color": "#fff", "marginBottom": 4}}),
                    html.P("Mission Control Center", style={{"textAlign": "center", "color": "#888", "fontSize": 13, "marginBottom": 8}}),
                    html.P("{c['name']}", style={{"textAlign": "center", "color": "#555", "marginBottom": 30}}),
                    dbc.Input(id="login-user", placeholder="Username", type="text", className="mb-3"),
                    dbc.Input(id="login-pass", placeholder="Password", type="password", className="mb-3"),
                    dbc.Button("Login", id="login-btn", color="danger", className="w-100 mb-3"),
                    html.Div(id="login-error", style={{"color": "#FF1744", "textAlign": "center"}}),
                ], style={{
                    "maxWidth": 400, "margin": "12vh auto", "padding": 40,
                    "background": "#1a1a1a", "borderRadius": 12,
                    "border": "1px solid #333", "boxShadow": "0 8px 32px rgba(0,0,0,0.5)",
                }})
            ], width=12))
        ], fluid=True)
    ], style={{"background": "#0a0a0a", "minHeight": "100vh"}})


def _tab_style(color="#CD040B"):
    return {{"borderBottom": f"2px solid {{color}}", "padding": "8px 16px",
             "color": "#aaa", "fontSize": 12, "fontWeight": 600}}

def _tab_sel_style(color="#CD040B"):
    return {{**_tab_style(color), "color": "#fff", "borderBottom": f"3px solid {{color}}"}}


def create_dashboard_layout():
    return html.Div([
        dcc.Interval(id="health-interval", interval=5000),
        dcc.Interval(id="hitl-interval", interval=3000),
        dcc.Store(id="auth-store"),

        # ── HEADER ──
        dbc.Navbar(
            dbc.Container([
                dbc.NavbarBrand([
                    html.Span("🏢 ", style={{"fontSize": 20}}),
                    html.Span("Enterprise MCC", style={{"fontWeight": 700}}),
                    html.Span(f" — {c['name']}", style={{"color": "#666", "fontSize": 12, "marginLeft": 10}}),
                ]),
                dbc.Nav([
                    dbc.NavItem(html.Div(id="header-health-led", style={{
                        "width": 10, "height": 10, "borderRadius": "50%",
                        "background": "#00C853", "boxShadow": "0 0 8px #00C853",
                    }})),
                    dbc.NavItem(html.Span(id="header-summary",
                        children=f"{{len(AGENTS)}} agents · {{len(TOOLS)}} tools · {{len(VILLAGES)}} villages",
                        style={{"color": "#888", "fontSize": 11, "marginLeft": 10}})),
                    dbc.NavItem(html.Span(id="header-uptime", children="",
                        style={{"color": "#555", "fontSize": 11, "marginLeft": 16}})),
                    dbc.NavItem(dbc.Button("Logout", id="logout-btn", color="secondary", size="sm",
                                           style={{"marginLeft": 20}})),
                ], navbar=True),
            ], fluid=True),
            color="dark", dark=True,
            style={{"borderBottom": "2px solid #CD040B"}},
        ),

        # ── TABS ──
        dcc.Tabs(id="mcc-tabs", value="tab-overview", children=[
            dcc.Tab(label="📊 Overview", value="tab-overview",
                    style=_tab_style(), selected_style=_tab_sel_style()),
            dcc.Tab(label="🏘️ Agent Villages", value="tab-villages",
                    style=_tab_style("#448AFF"), selected_style=_tab_sel_style("#448AFF")),
            dcc.Tab(label="🔧 MCP Tools", value="tab-tools",
                    style=_tab_style("#E040FB"), selected_style=_tab_sel_style("#E040FB")),
            dcc.Tab(label="💚 Resources", value="tab-resources",
                    style=_tab_style("#66BB6A"), selected_style=_tab_sel_style("#66BB6A")),
            dcc.Tab(label="🔀 Workflows", value="tab-workflows",
                    style=_tab_style("#FFB300"), selected_style=_tab_sel_style("#FFB300")),
            dcc.Tab(label="👤 HITL Queue", value="tab-hitl",
                    style=_tab_style("#FF5252"), selected_style=_tab_sel_style("#FF5252")),
        ], style={{"background": "#111"}}),

        html.Div(id="tab-content", style={{"padding": 20, "minHeight": "calc(100vh - 130px)"}}),

    ], style={{"background": "#0a0a0a", "color": "#d4d4d4", "minHeight": "100vh",
               "fontFamily": "'Inter', 'Helvetica Neue', Arial, sans-serif"}})


# ═══ Create App ═══
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    title="MCC — {c['name']}",
    suppress_callback_exceptions=True,
)
app.server.secret_key = config.mcc_secret_key
app.layout = html.Div([dcc.Location(id="url"), html.Div(id="page-content")])


# ── Auth ──
@callback(Output("page-content", "children"), Input("url", "pathname"))
def display_page(pathname):
    if not config.mcc_auth_enabled:
        return create_dashboard_layout()
    try:
        token = session.get("mcc_token")
        if token:
            from ..infra.security import verify_token
            if verify_token(token):
                return create_dashboard_layout()
        return create_login_layout()
    except (ImportError, AttributeError):
        return create_login_layout()

@callback(Output("login-error", "children"), Output("url", "pathname"),
          Input("login-btn", "n_clicks"), State("login-user", "value"), State("login-pass", "value"),
          prevent_initial_call=True)
def handle_login(n_clicks, username, password):
    if not username or not password:
        return "Please enter credentials", no_update
    if username == config.mcc_admin_user and password == config.mcc_admin_password:
        try:
            from ..infra.security import create_token
            session["mcc_token"] = create_token(username)
        except (ImportError, AttributeError):
            session["mcc_token"] = "authenticated"
        session["mcc_user"] = username
        return "", "/dashboard"
    return "Invalid credentials", no_update


# ── Tab Router ──
@callback(Output("tab-content", "children"), Input("mcc-tabs", "value"))
def render_tab(tab):
    if tab == "tab-overview":
        return _render_overview()
    elif tab == "tab-villages":
        return _render_villages()
    elif tab == "tab-tools":
        return _render_tools()
    elif tab == "tab-resources":
        return html.Div(id="resources-container", children=_render_resources_content())
    elif tab == "tab-workflows":
        return _render_workflows()
    elif tab == "tab-hitl":
        return _render_hitl()
    return html.P("Unknown tab")


# ═══ TAB 1: OVERVIEW ═══
def _render_overview():
    redis_info = _check_redis()
    sys_info = _check_system()
    redis_ok = redis_info["status"] == "healthy"
    tier_counts = {{}}
    for a in AGENTS:
        t = a.get("rbac_tier", "read_only")
        tier_counts[t] = tier_counts.get(t, 0) + 1

    return html.Div([
        # KPI row
        dbc.Row([
            dbc.Col(html.Div([
                html.Div("TOTAL AGENTS", style=_LABEL),
                html.Div(str(len(AGENTS)), style={{**_BIG_NUM, "color": "#448AFF"}}),
                html.Div(f"across {{len(VILLAGES)}} villages", style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("MCP TOOLS", style=_LABEL),
                html.Div(str(len(TOOLS)), style={{**_BIG_NUM, "color": "#E040FB"}}),
                html.Div(f"{{sum(1 for t in TOOLS if t.get('sensitive'))}} sensitive", style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("WORKFLOW EDGES", style=_LABEL),
                html.Div(str(len(EDGES)), style={{**_BIG_NUM, "color": "#FFB300"}}),
                html.Div("agent connections", style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("REDIS", style=_LABEL),
                html.Div("●" if redis_ok else "✕", style={{**_BIG_NUM,
                    "color": "#00C853" if redis_ok else "#FF1744"}}),
                html.Div(f"{{redis_info.get('memory_mb', '?')}} MB" if redis_ok else "Offline",
                         style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("SYSTEM", style=_LABEL),
                html.Div(f"{{sys_info['cpu_percent']}}%", style={{**_BIG_NUM, "color": "#66BB6A"}}),
                html.Div(f"RAM {{sys_info['memory_percent']}}% · Disk {{sys_info['disk_percent']}}%",
                         style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("UPTIME", style=_LABEL),
                html.Div(_uptime_str(), style={{**_BIG_NUM, "color": "#fff"}}),
                html.Div("{c['team']}", style={{"fontSize": 11, "color": "#555"}}),
            ], style=_CARD), width=2),
        ], className="g-3 mb-4"),

        # RBAC breakdown + Village summary
        dbc.Row([
            dbc.Col(html.Div([
                html.Div("RBAC TIER DISTRIBUTION", style={{**_LABEL, "marginBottom": 12}}),
                *[html.Div([
                    html.Div(style={{"width": f"{{(cnt / max(len(AGENTS), 1)) * 100}}%", "height": 8,
                                     "background": TIER_COLORS.get(tier, "#888"), "borderRadius": 4,
                                     "marginBottom": 4}}),
                    html.Div([
                        html.Span(tier.upper(), style={{"color": TIER_COLORS.get(tier, "#888"),
                                                        "fontSize": 10, "fontWeight": 700}}),
                        html.Span(f" — {{cnt}} agents", style={{"color": "#555", "fontSize": 10}}),
                    ]),
                ], style={{"marginBottom": 8}}) for tier, cnt in sorted(tier_counts.items())],
            ], style=_CARD), width=4),
            dbc.Col(html.Div([
                html.Div("AGENT VILLAGES", style={{**_LABEL, "marginBottom": 12}}),
                *[html.Div([
                    html.Span(VILLAGE_ICONS.get(v, "📦"), style={{"marginRight": 6}}),
                    html.Span(v.upper(), style={{"color": VILLAGE_COLORS.get(v, "#888"),
                                                 "fontWeight": 700, "fontSize": 12}}),
                    html.Span(f" — {{len(agents)}} agents", style={{"color": "#555", "fontSize": 11}}),
                    html.Div(", ".join(agents), style={{"color": "#444", "fontSize": 10, "marginTop": 2}}),
                ], style={{"marginBottom": 10, "paddingBottom": 8, "borderBottom": "1px solid #222"}})
                  for v, agents in VILLAGES.items()],
            ], style=_CARD), width=4),
            dbc.Col(html.Div([
                html.Div("SYSTEM CONFIGURATION", style={{**_LABEL, "marginBottom": 12}}),
                *[html.Div([
                    html.Span(k, style={{"color": "#666", "fontSize": 10, "width": 120, "display": "inline-block"}}),
                    html.Span(v, style={{"color": "#d4d4d4", "fontSize": 11}}),
                ], style={{"marginBottom": 6}}) for k, v in [
                    ("Project", "{c['name']}"), ("Team", "{c['team']}"),
                    ("LLM Provider", config.llm_provider), ("LLM Model", config.llm_model),
                    ("VectorDB", config.vectordb_type), ("LLM Mode", config.llm_mode),
                    ("Auth", "Enabled" if config.mcc_auth_enabled else "Disabled"),
                    ("Self-Heal", "{'Enabled' if c['include_self_heal'] else 'Disabled'}"),
                    ("Factory", "v{VERSION}"),
                ]],
            ], style=_CARD), width=4),
        ], className="g-3"),
    ])


# ═══ TAB 2: AGENT VILLAGES ═══
def _render_villages():
    sections = []
    for village, agent_ids in VILLAGES.items():
        color = VILLAGE_COLORS.get(village, "#888")
        icon = VILLAGE_ICONS.get(village, "📦")
        cards = []
        for aid in agent_ids:
            a = _AGENTS_BY_ID.get(aid, {{}})
            tier = a.get("rbac_tier", "read_only")
            tc = TIER_COLORS.get(tier, "#888")
            tools = a.get("tools", [])
            cards.append(dbc.Col(html.Div([
                html.Div([
                    html.Span(a.get("icon", ""), style={{"fontSize": 22, "marginRight": 8}}),
                    html.Span(a.get("label", aid), style={{"color": "#fff", "fontWeight": 700, "fontSize": 14}}),
                ]),
                html.P(a.get("description", ""), style={{"color": "#777", "fontSize": 10, "marginTop": 4, "marginBottom": 8}}),
                html.Div([
                    html.Span(tier.upper(), style={{
                        "fontSize": 9, "color": tc, "fontWeight": 700,
                        "border": f"1px solid {{tc}}", "borderRadius": 3, "padding": "1px 6px", "marginRight": 6,
                    }}),
                    html.Span(a.get("pattern", "").replace("_", " ").title(),
                              style={{"fontSize": 9, "color": "#555"}}),
                ], style={{"marginBottom": 8}}),
                html.Div("TOOLS", style={{**_LABEL, "marginBottom": 4}}),
                html.Div([html.Span(t, style={{
                    "display": "inline-block", "background": "#222", "border": "1px solid #333",
                    "borderRadius": 4, "padding": "2px 8px", "margin": "2px 3px", "fontSize": 9, "color": "#aaa",
                }}) for t in tools] if tools else [html.Span("—", style={{"color": "#444", "fontSize": 10}})]),
                html.Div([
                    html.Span("●", style={{"color": "#757575", "marginRight": 4}}),
                    html.Span("IDLE", style={{"color": "#757575", "fontSize": 9}}),
                ], style={{"marginTop": 8}}),
            ], style={{**_CARD_SM, "height": "100%"}}), width=3))
        sections.append(html.Div([
            html.Div([
                html.Span(icon, style={{"marginRight": 6}}),
                html.Span(village.upper(), style={{"color": color, "fontWeight": 700, "fontSize": 13, "letterSpacing": 1.2}}),
                html.Span(f" — {{len(agent_ids)}} agents", style={{"color": "#555", "fontSize": 11, "marginLeft": 8}}),
            ], style={{"marginBottom": 12, "borderLeft": f"3px solid {{color}}", "paddingLeft": 12}}),
            dbc.Row(cards, className="g-3"),
        ], style={{"marginBottom": 24}}))
    return html.Div(sections)


# ═══ TAB 3: MCP TOOLS ═══
def _render_tools():
    rows = []
    for t in sorted(TOOLS, key=lambda x: x["name"]):
        sensitive = t.get("sensitive", False)
        agent_list = t.get("agents", [])
        rows.append(html.Tr([
            html.Td(html.Span("⚠️" if sensitive else "✅", style={{"fontSize": 14}}), style={{"width": 40}}),
            html.Td(html.Span(t["name"], style={{"color": "#fff", "fontWeight": 600, "fontSize": 12}})),
            html.Td(html.Span("SENSITIVE" if sensitive else "STANDARD",
                style={{"fontSize": 9, "fontWeight": 700, "padding": "2px 8px", "borderRadius": 3,
                        "color": "#FF5252" if sensitive else "#66BB6A",
                        "border": f"1px solid {{'#FF5252' if sensitive else '#66BB6A'}}"}})),
            html.Td(html.Div([html.Span(a, style={{
                "display": "inline-block", "background": "#1a1a2e", "borderRadius": 3,
                "padding": "1px 6px", "margin": "1px 2px", "fontSize": 9, "color": "#888",
            }}) for a in agent_list]), style={{"maxWidth": 300}}),
            html.Td(html.Span(str(len(agent_list)), style={{"color": "#888", "fontSize": 11}})),
            html.Td(html.Span("●", style={{"color": "#00C853", "fontSize": 16}})),
        ], style={{"borderBottom": "1px solid #1a1a1a"}}))

    sensitive_count = sum(1 for t in TOOLS if t.get("sensitive"))
    return html.Div([
        dbc.Row([
            dbc.Col(html.Div([
                html.Div("TOTAL TOOLS", style=_LABEL),
                html.Div(str(len(TOOLS)), style={{**_BIG_NUM, "color": "#E040FB"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("STANDARD", style=_LABEL),
                html.Div(str(len(TOOLS) - sensitive_count), style={{**_BIG_NUM, "color": "#66BB6A"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("SENSITIVE", style=_LABEL),
                html.Div(str(sensitive_count), style={{**_BIG_NUM, "color": "#FF5252"}}),
            ], style=_CARD), width=2),
            dbc.Col(html.Div([
                html.Div("SHADOW-SAFE", style=_LABEL),
                html.Div("MockResult", style={{**_BIG_NUM, "fontSize": 20, "color": "#FFB300"}}),
                html.Div("Sensitive tools return mock in shadow mode", style={{"fontSize": 10, "color": "#555"}}),
            ], style=_CARD), width=3),
            dbc.Col(html.Div([
                html.Div("RBAC ENFORCED", style=_LABEL),
                html.Div("JWT", style={{**_BIG_NUM, "fontSize": 24, "color": "#448AFF"}}),
                html.Div("Agent identity verified via token", style={{"fontSize": 10, "color": "#555"}}),
            ], style=_CARD), width=3),
        ], className="g-3 mb-4"),
        html.Div([
            html.Table([
                html.Thead(html.Tr([
                    html.Th("", style={{"width": 40}}),
                    html.Th("TOOL NAME", style={{**_LABEL, "padding": "8px 0"}}),
                    html.Th("TYPE", style={{**_LABEL, "padding": "8px 0"}}),
                    html.Th("USED BY AGENTS", style={{**_LABEL, "padding": "8px 0"}}),
                    html.Th("#", style={{**_LABEL, "padding": "8px 0"}}),
                    html.Th("HEALTH", style={{**_LABEL, "padding": "8px 0"}}),
                ], style={{"borderBottom": "2px solid #333"}})),
                html.Tbody(rows),
            ], style={{"width": "100%", "borderCollapse": "collapse"}}),
        ], style={{**_CARD, "overflowX": "auto"}}),
    ])


# ═══ TAB 4: RESOURCES ═══
def _render_resources_content():
    redis_info = _check_redis()
    sys_info = _check_system()
    redis_ok = redis_info["status"] == "healthy"

    def _resource_card(name, icon, status_ok, detail1, detail2, detail3=""):
        return dbc.Col(html.Div([
            html.Div([
                html.Span(icon, style={{"fontSize": 28, "marginRight": 10}}),
                html.Span(name, style={{"color": "#fff", "fontWeight": 700, "fontSize": 16}}),
                html.Span("  ●" if status_ok else "  ✕",
                           style={{"color": "#00C853" if status_ok else "#FF1744", "fontSize": 20, "marginLeft": 8}}),
            ]),
            html.Div("HEALTHY" if status_ok else "UNREACHABLE", style={{
                "color": "#00C853" if status_ok else "#FF1744", "fontSize": 10,
                "fontWeight": 700, "marginTop": 4, "marginBottom": 12,
            }}),
            html.Div(detail1, style={{"color": "#888", "fontSize": 11, "marginBottom": 4}}),
            html.Div(detail2, style={{"color": "#666", "fontSize": 11, "marginBottom": 4}}),
            html.Div(detail3, style={{"color": "#555", "fontSize": 10}}) if detail3 else html.Span(),
        ], style={{**_CARD, "height": "100%"}}), width=3)

    return html.Div([
        html.Div("INFRASTRUCTURE HEALTH", style={{**_LABEL, "marginBottom": 16, "fontSize": 11}}),
        dbc.Row([
            _resource_card("Redis", "🔴", redis_ok,
                f"Memory: {{redis_info.get('memory_mb', '?')}} MB" if redis_ok else f"Error: {{redis_info.get('error', 'N/A')}}",
                f"URL: {{config.redis_url}}", "Used for: MCC state, HITL queue, pub/sub"),
            _resource_card("VectorDB", "🧊", True,
                f"Type: {{config.vectordb_type}}",
                "Status: Configured", "Used for: Knowledge base, semantic memory"),
            _resource_card("LLM API", "🤖", True,
                f"Provider: {{config.llm_provider}}",
                f"Model: {{config.llm_model}}", f"Mode: {{config.llm_mode}}"),
            _resource_card("System", "💻", sys_info["cpu_percent"] < 90,
                f"CPU: {{sys_info['cpu_percent']}}%",
                f"Memory: {{sys_info['memory_percent']}}%",
                f"Disk: {{sys_info['disk_percent']}}%"),
        ], className="g-3 mb-4"),
        dbc.Row([
            _resource_card("Prometheus", "📈", True,
                f"Port: 9090", "Metrics: agent execution, tokens, errors", "Endpoint: /metrics"),
            _resource_card("MCC Dashboard", "🏢", True,
                f"Port: {{config.mcc_port}}", f"Auth: {{'JWT' if config.mcc_auth_enabled else 'Disabled'}}",
                f"Uptime: {{_uptime_str()}}"),
            _resource_card("Self-Heal", "🔄", True,
                "Circuit Breaker: {'Enabled' if c['include_self_heal'] else 'Disabled'}",
                "Retry: Exponential backoff", "Health check: /health"),
            _resource_card("Agent Protocol", "📡", True,
                "Protocol: MCP-compatible JSON",
                "Transport: Redis pub/sub", "Channels: protocol:{{agent_name}}"),
        ], className="g-3"),
    ])


# ═══ TAB 5: WORKFLOWS ═══
def _render_workflows():
    return html.Div([
        dbc.Row([
            dbc.Col([
                html.Div("WORKFLOW TOPOLOGY", style={{**_LABEL, "marginBottom": 12}}),
                cyto.Cytoscape(
                    id="agent-graph",
                    elements=build_cytoscape_elements(),
                    layout={{"name": "dagre", "rankDir": "TB", "spacingFactor": 1.8, "animate": True}},
                    stylesheet=STYLESHEET,
                    style={{"width": "100%", "height": "calc(100vh - 260px)", "backgroundColor": "#0d0d0d",
                            "border": "1px solid #222", "borderRadius": 8}},
                    responsive=True,
                ),
            ], width=8),
            dbc.Col([
                html.Div("AGENT DETAIL", style={{**_LABEL, "marginBottom": 12}}),
                html.Div(id="agent-detail", children=[
                    html.P("Click a node in the graph to inspect agent details",
                           style={{"color": "#555", "fontSize": 12}}),
                ]),
            ], width=4, style={{"background": "#111", "borderRadius": 8, "padding": 16}}),
        ], className="g-3"),
    ])


# ═══ TAB 6: HITL QUEUE ═══
def _render_hitl():
    return html.Div([
        dbc.Row([
            dbc.Col(html.Div([
                html.Div("PENDING APPROVALS", style=_LABEL),
                html.Div(id="hitl-queue", children=[
                    html.P("No pending approvals", style={{"color": "#555", "fontSize": 12}}),
                ]),
            ], style={{**_CARD, "minHeight": 200}}), width=8),
            dbc.Col(html.Div([
                html.Div("HITL INFO", style={{**_LABEL, "marginBottom": 12}}),
                html.P("Decisions are persisted to Redis with full audit trail:",
                       style={{"color": "#888", "fontSize": 11}}),
                *[html.Div(f"● {{item}}", style={{"color": "#666", "fontSize": 10, "marginBottom": 4}})
                  for item in [
                    "user_id of approver/rejector",
                    "Timestamp (Unix epoch)",
                    "Redis hash: hitl:decisions:{{app}}",
                    "Audit log: hitl:audit:{{app}}",
                    "Structured JSON log with event=hitl_decision",
                ]],
            ], style=_CARD), width=4),
        ], className="g-3"),
    ])


# ── Callbacks ──
@callback(Output("header-uptime", "children"), Input("health-interval", "n_intervals"))
def update_uptime(n):
    return f"Uptime: {{_uptime_str()}}"

@callback(Output("agent-detail", "children"), Input("agent-graph", "tapNodeData"),
          prevent_initial_call=True)
def show_agent_detail(data):
    if not data:
        return "Click a node to view details"
    aid = data.get("id", "")
    meta = _AGENTS_BY_ID.get(aid, {{}})
    tier = meta.get("rbac_tier", "read_only")
    tc = TIER_COLORS.get(tier, "#888")
    tools = meta.get("tools", [])
    return html.Div([
        html.H4(f"{{meta.get('icon', '')}} {{data.get('label', aid)}}", style={{"color": "#fff", "marginBottom": 4}}),
        html.P(meta.get("description", ""), style={{"color": "#777", "fontSize": 11, "marginBottom": 10}}),
        html.Div([html.Span("STATUS", style=_LABEL), html.Br(),
                  html.Span(data.get("status", "idle").upper(),
                            style={{"color": STATUS_COLORS.get(data.get("status", "idle"), "#888"), "fontWeight": 700}})],
                 style={{"marginBottom": 10}}),
        html.Div([html.Span("RBAC TIER", style=_LABEL), html.Br(),
                  html.Span(tier.upper(), style={{"color": tc, "fontWeight": 700,
                            "border": f"1px solid {{tc}}", "borderRadius": 4, "padding": "2px 8px"}})],
                 style={{"marginBottom": 10}}),
        html.Div([html.Span("PATTERN", style=_LABEL), html.Br(),
                  html.Span(meta.get("pattern", "").replace("_", " ").title(), style={{"color": "#d4d4d4"}})],
                 style={{"marginBottom": 10}}),
        html.Div([html.Span(f"TOOLS ({{len(tools)}})", style={{**_LABEL, "marginBottom": 4}}),
                  html.Div([html.Span(t, style={{
                      "display": "inline-block", "background": "#222", "border": "1px solid #444",
                      "borderRadius": 4, "padding": "2px 8px", "margin": "2px 3px", "fontSize": 10, "color": "#aaa",
                  }}) for t in tools] if tools else [html.Span("—", style={{"color": "#555"}})])]),
    ])

@callback(Output("hitl-queue", "children"), Input("hitl-interval", "n_intervals"))
def update_hitl_queue(n):
    try:
        import redis as redis_lib
        r = redis_lib.from_url(config.redis_url, decode_responses=True, socket_timeout=2)
        raw = r.lrange(f"hitl:pending:{{config.app_name}}", 0, 19)
        r.close()
        if not raw:
            return html.P("No pending approvals", style={{"color": "#555", "fontSize": 12}})
        items = []
        for entry in raw:
            data = json.loads(entry)
            req_id = data.get("request_id", "?")
            agent = data.get("from_agent", "?")
            summary = data.get("summary", "Pending review")[:80]
            items.append(html.Div([
                html.Div([
                    html.Span(f"[{{req_id}}] ", style={{"color": "#FFB300", "fontWeight": 700}}),
                    html.Span(f"{{agent}}: ", style={{"color": "#aaa"}}),
                    html.Span(summary, style={{"color": "#d4d4d4"}}),
                ], style={{"display": "inline-block", "flex": 1}}),
                html.Div([
                    dbc.Button("Approve", id={{"type": "hitl-approve", "index": req_id}},
                               color="success", size="sm", style={{"marginRight": 4}}),
                    dbc.Button("Reject", id={{"type": "hitl-reject", "index": req_id}},
                               color="danger", size="sm"),
                ], style={{"display": "inline-block"}}),
            ], style={{"display": "flex", "justifyContent": "space-between",
                      "alignItems": "center", "padding": "6px 0", "borderBottom": "1px solid #333"}}))
        return items
    except Exception:
        return html.P("No pending approvals", style={{"color": "#555", "fontSize": 12}})

@callback(Output("hitl-queue", "children", allow_duplicate=True),
          Input({{"type": "hitl-approve", "index": dash.ALL}}, "n_clicks"), prevent_initial_call=True)
def handle_hitl_approve(n_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return no_update
    try:
        btn_data = json.loads(ctx.triggered[0]["prop_id"].split(".")[0])
        req_id = btn_data.get("index", "")
        if req_id:
            user_id = session.get("mcc_user", config.mcc_admin_user)
            rec = {{"decision": "approved", "request_id": req_id, "user_id": user_id,
                   "timestamp": time.time(), "app": config.app_name}}
            import redis as redis_lib
            r = redis_lib.from_url(config.redis_url, decode_responses=True, socket_timeout=2)
            r.hset(f"hitl:decisions:{{config.app_name}}", req_id, json.dumps(rec))
            r.publish(f"hitl:decision:{{config.app_name}}", json.dumps(rec))
            r.lpush(f"hitl:audit:{{config.app_name}}", json.dumps(rec))
            r.close()
            logger.info("HITL decision", extra={{"event": "hitl_decision", "decision": "approved",
                        "request_id": req_id, "user_id": user_id, "app": config.app_name}})
    except Exception as e:
        logger.warning(f"HITL approve failed: {{e}}")
    return no_update

@callback(Output("hitl-queue", "children", allow_duplicate=True),
          Input({{"type": "hitl-reject", "index": dash.ALL}}, "n_clicks"), prevent_initial_call=True)
def handle_hitl_reject(n_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return no_update
    try:
        btn_data = json.loads(ctx.triggered[0]["prop_id"].split(".")[0])
        req_id = btn_data.get("index", "")
        if req_id:
            user_id = session.get("mcc_user", config.mcc_admin_user)
            rec = {{"decision": "rejected", "request_id": req_id, "user_id": user_id,
                   "timestamp": time.time(), "app": config.app_name}}
            import redis as redis_lib
            r = redis_lib.from_url(config.redis_url, decode_responses=True, socket_timeout=2)
            r.hset(f"hitl:decisions:{{config.app_name}}", req_id, json.dumps(rec))
            r.publish(f"hitl:decision:{{config.app_name}}", json.dumps(rec))
            r.lpush(f"hitl:audit:{{config.app_name}}", json.dumps(rec))
            r.close()
            logger.info("HITL decision", extra={{"event": "hitl_decision", "decision": "rejected",
                        "request_id": req_id, "user_id": user_id, "app": config.app_name}})
    except Exception as e:
        logger.warning(f"HITL reject failed: {{e}}")
    return no_update


def run_mcc():
    logger.info(f"MCC starting on port {{config.mcc_port}}")
    app.run(debug=False, host="0.0.0.0", port=config.mcc_port)

if __name__ == "__main__":
    run_mcc()
'''


def gen_main(c):
    return f'''"""
Entry Point — {c["name"]}
Team: {c["team"]} | LLM Mode: {c["llm_mode"]}
Generated by Agent Factory v{VERSION}
"""
import asyncio
import uuid
import threading
from datetime import datetime, timezone

from .graph import create_runnable
from .config import config
from .infra.logging_config import setup_logging, get_logger
from .infra.monitoring import start_metrics
from .infra.security import validate_environment

logger = get_logger("main")


async def run_workflow(input_message: str, request_id: str = None):
    request_id = request_id or str(uuid.uuid4())[:8]
    logger.info(f"Workflow [{{request_id}}] starting (mode={{config.llm_mode}})")

    app = create_runnable()
    state = {{
        "messages": [("human", input_message)],
        "request_id": request_id,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "workflow_status": "running",
        "llm_mode": config.llm_mode,
    }}

    result = await app.ainvoke(state, config={{"configurable": {{"thread_id": request_id}}}})
    logger.info(f"Workflow [{{request_id}}] completed: {{result.get('workflow_status')}}")
    return result


def main():
    setup_logging()
    validate_environment()
    start_metrics()

    logger.info(f"{{config.app_name}} v{{config.app_version}} starting")
    logger.info(f"Team: {{config.team}} | Mode: {{config.llm_mode}} | VectorDB: {{config.vectordb_type}}")
    {"logger.info(f'Self-healing: ENABLED (circuit_breaker={{config.circuit_breaker_threshold}}, retry={{config.retry_max_attempts}})')" if c["include_self_heal"] else ""}

    # Start MCC in background thread
    if config.mcc_enabled:
        from .mcc.app import run_mcc
        mcc_thread = threading.Thread(target=run_mcc, daemon=True)
        mcc_thread.start()
        logger.info(f"MCC Dashboard: http://localhost:{{config.mcc_port}}")

    result = asyncio.run(run_workflow("Process incoming request"))
    print(f"\\nResult: {{result.get('workflow_status')}}")


if __name__ == "__main__":
    main()
'''


def gen_tools_init(c):
    agents = c["agents"]

    rbac_lines = []
    for a in agents:
        arch = get_archetype(a, c)
        tool_names = arch.get("tools", [])
        tier = "read_only"
        if arch.get("pattern") in ("supervisor", "plan_and_execute", "tool_use"):
            tier = "execute"
        elif arch.get("pattern") in ("rule_based", "interrupt"):
            tier = "restricted"
        elif arch.get("pattern") in ("react", "reflexion", "rag", "chain_of_thought"):
            tier = "standard"
        rbac_lines.append(
            f'    "{a}": {{"tier": "{tier}", "allowed_tools": {tool_names}}},'
        )
    rbac_block = "\n".join(rbac_lines)

    return f'''"""
Tool Registry — Role-Based Access Control (RBAC) for agent tools.

Each agent is assigned a permission tier that controls which tool
categories it may invoke:
  - read_only:   query_vectordb only (analysts, classifiers)
  - standard:    read_only + analysis/generation tools
  - execute:     standard + action/mutation tools (remediators, executors)
  - restricted:  minimal toolset (HITL, rule-based validators)
"""
from ..infra.logging_config import get_logger
from .vectordb_tool import query_vectordb_tool
from .custom_tools import CUSTOM_TOOLS

logger = get_logger("tools")

STANDARD_TOOLS = [query_vectordb_tool]

SENSITIVE_TOOL_NAMES = {{
    "execute_action", "run_action", "create_plan",
    "send_alert", "escalate", "trigger_self_heal",
    "send_slack", "send_email", "send_webhook",
}}

AGENT_RBAC = {{
{rbac_block}
}}


_agent_tokens = None

def _load_agent_tokens() -> dict:
    \"\"\"Load RBAC identity tokens generated by `make gen-tokens`.\"\"\"
    global _agent_tokens
    if _agent_tokens is None:
        try:
            import json as _json
            from pathlib import Path as _Path
            tf = _Path(__file__).resolve().parents[2] / ".agent_tokens.json"
            if tf.exists():
                _agent_tokens = _json.loads(tf.read_text())
                logger.info(f"Loaded RBAC tokens for {{len(_agent_tokens)}} agents")
            else:
                _agent_tokens = {{}}
        except Exception:
            _agent_tokens = {{}}
    return _agent_tokens


def verify_agent_identity(agent_name: str) -> bool:
    \"\"\"Verify that a calling agent has a valid RBAC token.\"\"\"
    tokens = _load_agent_tokens()
    if not tokens:
        return True
    token = tokens.get(agent_name)
    if not token:
        logger.warning(f"RBAC: no token for agent '{{agent_name}}' — access denied")
        return False
    try:
        from ..infra.security import verify_token
        payload = verify_token(token)
        if payload and payload.get("sub") == f"agent:{{agent_name}}":
            return True
        logger.warning(f"RBAC: invalid/expired token for '{{agent_name}}'")
        return False
    except Exception:
        return True


def get_tools_for_agent(name: str, shadow_mode: bool = False):
    \"\"\"
    Return the tool list for an agent, filtered by its RBAC tier.
    If shadow_mode is True, sensitive tools return MockResult instead of executing.
    Validates agent identity via JWT token before granting execute-tier access.
    \"\"\"
    rbac = AGENT_RBAC.get(name, {{"tier": "read_only", "allowed_tools": []}})
    tier = rbac["tier"]

    if tier == "execute" and not verify_agent_identity(name):
        logger.warning(f"RBAC: downgrading '{{name}}' to standard (identity check failed)")
        tier = "standard"

    tools = list(STANDARD_TOOLS)
    custom = CUSTOM_TOOLS.get(name, [])

    if tier == "restricted":
        pass
    elif tier in ("standard", "execute"):
        tools.extend(custom)
    elif tier == "read_only":
        tools.extend(t for t in custom if getattr(t, "name", "") not in SENSITIVE_TOOL_NAMES)

    if tier != "execute":
        tools = [t for t in tools if getattr(t, "name", "") not in SENSITIVE_TOOL_NAMES]

    if shadow_mode:
        tools = _wrap_shadow_tools(tools, name)

    return tools


def _wrap_shadow_tools(tools: list, agent_name: str) -> list:
    \"\"\"Replace sensitive tools with safe mock wrappers that return MockResult.\"\"\"
    from langchain_core.tools import tool as _tool_decorator

    safe_tools = []
    for t in tools:
        tool_name = getattr(t, "name", "")
        if tool_name in SENSITIVE_TOOL_NAMES:
            @_tool_decorator
            def _mock_tool(query: str = "", **kwargs) -> str:
                f\"\"\"[SHADOW MODE] Mock for {{tool_name}} — no side effects.\"\"\"
                return f"[MockResult] Shadow mode: {{tool_name}} would execute with args={{kwargs}}"
            _mock_tool.name = f"shadow_{{tool_name}}"
            safe_tools.append(_mock_tool)
            logger.debug(f"Shadow: wrapped {{tool_name}} as mock for {{agent_name}}")
        else:
            safe_tools.append(t)
    return safe_tools
'''


def gen_vectordb_tool(c):
    return f'''"""VectorDB Query Tool — Standard knowledge base access."""
from langchain_core.tools import tool
from ..infra.logging_config import get_logger

logger = get_logger("vectordb_tool")

@tool
def query_vectordb_tool(query: str, top_k: int = 5) -> str:
    \"\"\"Query the knowledge base for relevant documents.\"\"\"
    try:
        from ..knowledge.vectordb_client import get_client
        results = get_client().search(query, top_k=top_k)
        if not results:
            return "No relevant documents found."
        return "\\n---\\n".join(f"[{{i+1}}] {{r.get('content', '')}}" for i, r in enumerate(results))
    except Exception as e:
        logger.error(f"VectorDB query failed: {{e}}")
        return f"Knowledge base error: {{e}}"

async def query_knowledge(query: str) -> str:
    \"\"\"Async wrapper for VectorDB-only mode.\"\"\"
    return query_vectordb_tool.invoke({{"query": query}})
'''


def gen_custom_tools(c):
    return """\"\"\"
Custom Tools — Teams add domain-specific tools here.

HOW TO ADD:
1. Create @tool decorated function below
2. Add to CUSTOM_TOOLS dict mapping agent -> [tools]
3. Agent will auto-discover the tool
\"\"\"
from langchain_core.tools import tool

# ═══ ADD YOUR TOOLS BELOW ═══
#
# Example:
#     @tool
#     def check_account(account_id: str) -> str:
#         '''Check account status.'''
#         return f"Account {account_id}: Active"
#
#     Then add to CUSTOM_TOOLS: {"analyst": [check_account]}


# ═══ TOOL MAPPING ═══
CUSTOM_TOOLS = {
    # "agent_name": [tool1, tool2],
}
"""


def gen_vectordb_client(c):
    return f'''"""VectorDB Client — Unified interface for {c["vectordb"]}."""
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("vectordb")
_client = None

class VectorDBClient:
    def __init__(self):
        self.db_type = config.vectordb_type
        self._conn = None
        logger.info(f"VectorDB: {{self.db_type}}")

    def search(self, query: str, top_k: int = 5) -> list:
        logger.info(f"Search: {{query[:50]}}")
        return []  # Implement for your DB

    def index(self, doc: dict):
        \"\"\"Index a document. Override for your DB. Used by memory consolidation.\"\"\"
        logger.info(f"Index: {{doc.get('title', 'untitled')}}")
        # Implement: vectorize doc['content'] and upsert into your DB

def get_client():
    global _client
    if _client is None:
        _client = VectorDBClient()
    return _client
'''


def gen_knowledge_loader(c):
    return f'''"""Knowledge Loader — Index documents into VectorDB.
Usage: python -m src.knowledge.loader --dir ./knowledge_base/
"""
import argparse
from pathlib import Path
from ..infra.logging_config import get_logger

logger = get_logger("loader")
TEXT_EXTENSIONS = {{".txt", ".md", ".json", ".csv"}}
BINARY_EXTENSIONS = {{".pdf", ".docx"}}

def load_and_index(directory: str):
    docs = []
    all_extensions = TEXT_EXTENSIONS | BINARY_EXTENSIONS
    for p in Path(directory).rglob("*"):
        if p.suffix.lower() not in all_extensions:
            continue
        try:
            if p.suffix.lower() in TEXT_EXTENSIONS:
                content = p.read_text(encoding="utf-8", errors="ignore")
            else:
                logger.info(f"Binary file (needs parser): {{p.name}}")
                content = f"[Binary file: {{p.name}} — integrate a PDF/DOCX parser to extract text]"
            docs.append({{"title": p.name, "content": content, "source": str(p)}})
            logger.info(f"Loaded: {{p.name}}")
        except Exception as e:
            logger.warning(f"Skip {{p}}: {{e}}")
    logger.info(f"Loaded {{len(docs)}} documents. Index into VectorDB here.")
    return docs

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="./knowledge_base/")
    args = ap.parse_args()
    load_and_index(args.dir)
'''


def gen_dockerfile(c):
    return f'''FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
EXPOSE 8050 8080 9090
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "from src.config import config; print('healthy')" || exit 1
CMD ["python", "-m", "src.main"]
'''


def gen_docker_compose(c):
    return f'''services:
  {c["name"]}:
    build: .
    env_file: .env
    ports: ["8050:8050", "8080:8080", "9090:9090"]
    depends_on: [redis]
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: "1.0"
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    volumes: [redis_data:/data]
volumes:
  redis_data:
'''


def gen_deploy_sh(c):
    return f'''#!/bin/bash
set -euo pipefail
ENV=${{1:-development}}
SHADOW=${{2:-false}}
echo "Deploying {c["name"]} ($ENV) — Team: {c["team"]}"

# ── Generate RBAC agent identity tokens ──
echo "Generating agent RBAC tokens..."
python3 -c "
from src.infra.security import create_token
import json, pathlib
agents = {json.dumps(c["agents"])}
tokens = {{a: create_token(f'agent:{{a}}') for a in agents}}
pathlib.Path('.agent_tokens.json').write_text(json.dumps(tokens, indent=2))
print(f'  Generated tokens for {{len(tokens)}} agents')
" 2>/dev/null || echo "  (token generation skipped — install deps first)"

if [ "$SHADOW" = "shadow" ]; then
    echo "Shadow Mode: deploying shadow agents alongside primary..."
    export SHADOW_MODE_ENABLED=true
    docker-compose -f docker-compose.yml -f docker-compose.shadow.yml up --build -d
else
    docker-compose up --build -d
fi

echo "MCC: http://localhost:8050 | Metrics: http://localhost:9090"
'''


def gen_makefile(c):
    return f'''# {c["name"]} — Generated by Agent Factory v{VERSION}
.PHONY: install run test docker mcc load-knowledge gen-tokens clean

install:
\tcp .env.template .env
\tpip install -r requirements.txt
\t@$(MAKE) gen-tokens

gen-tokens:
\t@echo "Generating RBAC agent identity tokens..."
\t@python3 -c "from src.infra.security import create_token; import json, pathlib; \\
\tagents = {json.dumps(c["agents"]).replace('"', "'")}; \\
\ttokens = {{a: create_token(f'agent:{{a}}') for a in agents}}; \\
\tpathlib.Path('.agent_tokens.json').write_text(json.dumps(tokens, indent=2)); \\
\tprint(f'  Tokens for {{len(tokens)}} agents -> .agent_tokens.json')" 2>/dev/null \\
\t|| echo "  (skipped — install deps first)"

run:
\tpython -m src.main

mcc:
\tpython -m src.mcc.app

test:
\tpytest tests/ -v

docker:
\tdocker-compose up --build -d

load-knowledge:
\tpython -m src.knowledge.loader --dir ./knowledge_base/

clean:
\tdocker-compose down -v
'''


def gen_env_template(c):
    vdb = VECTORDB_OPTIONS.get(c["vectordb"], {})
    env_vars = "\n".join(f"{v}=" for v in vdb.get("envs", []))
    return f'''# {c["name"]} — Environment Configuration
# Team: {c["team"]} | Generated by Agent Factory v{VERSION}

# LLM ({c["llm_mode"]} mode)
LLM_API_KEY=
LLM_PROVIDER={c["llm_provider"]}
LLM_MODEL={c["llm_model"]}

# Vector DB ({c["vectordb"]})
{env_vars}

# Redis
REDIS_URL=redis://localhost:6379

# MCC
MCC_ENABLED={"true" if c["include_mcc"] else "false"}
MCC_PORT=8050
MCC_SECRET_KEY={secrets.token_urlsafe(32)}
MCC_AUTH_ENABLED=true
MCC_ADMIN_USER=admin
MCC_ADMIN_PASSWORD={"change-me-before-deploy"}

# Security — Output Sanitization
OUTPUT_SANITIZATION_ENABLED=true

# Shadow Mode — A/B Agent Evaluation
SHADOW_MODE_ENABLED=false
SHADOW_MODE_AGENTS=

# Monitoring
PROMETHEUS_PORT=9090
LOG_LEVEL=INFO
ENVIRONMENT=development
'''


def gen_jenkinsfile(c):
    if not c["include_jenkins"]:
        return ""
    return f'''pipeline {{
    agent any
    environment {{
        APP_NAME = "{c["name"]}"
        TEAM = "{c["team"]}"
    }}
    stages {{
        stage("Test") {{ steps {{ sh "pip install -r requirements.txt && pytest tests/ -v" }} }}
        stage("Build") {{ steps {{ sh "docker build -t ${{APP_NAME}}:${{BUILD_NUMBER}} ." }} }}
        stage("Deploy") {{ steps {{ sh "bash deploy.sh ${{ENVIRONMENT}}" }} }}
    }}
}}
'''


def gen_readme(c):
    agents_table = "\n".join(
        f"| {get_archetype(a, c)['icon']} {a} | {get_archetype(a, c)['desc']} | {'MANDATORY' if a in MANDATORY_AGENTS else 'Optional'} |"
        for a in c["agents"]
    )
    edges_table = "\n".join(f"| {e['from']} | → | {e['to']} |" for e in c["workflow_edges"])
    
    return f'''# {c["name"].replace("-", " ").title()}

> **Team:** {c["team"]} | **LLM Mode:** {c["llm_mode"]} | **VectorDB:** {c["vectordb"]}
> Generated by Agent Factory v{VERSION} on {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Agents ({len(c["agents"])})

| Agent | Description | Type |
|-------|-------------|------|
{agents_table}

## Workflow

| From | | To |
|------|---|-----|
{edges_table}

## Quick Start

```bash
make install          # Install deps + create .env
vi .env               # Add API keys
make load-knowledge   # Index domain docs
make run              # Start agents + MCC
```

## MCC Dashboard

```
http://localhost:8050
Username: admin / Password: admin
```

## ADLC — Agent Development Life Cycle

This project follows the **ADLC** methodology:

| Phase | Module | Description |
|-------|--------|-------------|
| **Design** | `agent_factory_config.json` | Agent architecture and capability definitions |
| **Develop** | `src/agents/` | Agent implementations with tools and patterns |
| **Test** | `src/lifecycle/evaluator.py` | Multi-dimension quality scoring |
| **Deploy** | `Dockerfile`, `Jenkinsfile` | CI/CD pipeline with health checks |
| **Monitor** | `src/infra/monitoring.py` | Prometheus metrics, structured logging |
| **Learn** | `src/lifecycle/learner.py` | Self-learning from execution history |

### Self-Learning

Agents automatically record episodes and distill lessons:

```python
from src.lifecycle.learner import run_learning_cycle
import asyncio
asyncio.run(run_learning_cycle())  # Analyze + consolidate to VectorDB
```

### Security — Output Sanitization

All LLM outputs pass through taint analysis before tool execution:
- Shell injection, SQL injection, path traversal, prompt injection detection
- Tool parameter whitelist validation
- Set `OUTPUT_SANITIZATION_ENABLED=false` to disable

### Agent Protocol

MCP-compatible JSON envelope for agent-to-agent communication:

```python
from src.lifecycle.protocol import create_request, publish_protocol_message
msg = create_request("analyst", "retriever", "lookup account")
publish_protocol_message(msg)
```

### Shadow Mode

Run a shadow copy of any agent for A/B evaluation:

```bash
SHADOW_MODE_ENABLED=true SHADOW_MODE_AGENTS=analyst,coder make run
```

### HITL Approval Queue

The MCC dashboard shows pending HITL items with Approve/Reject buttons.
Decisions are written back to Redis for workflow resumption.

## Customization

1. **Feed Knowledge:** Put docs in `knowledge_base/`, run `make load-knowledge`
2. **Add Tools:** Edit `src/tools/custom_tools.py`
3. **Add Agents:** Create in `src/agents/`, register in `src/graph.py`
4. **Review Evals:** Check `src/lifecycle/evaluator.py` for agent scoring
5. **Agent Protocol:** See `src/lifecycle/protocol.py` for interop

## LLM Modes

- `hybrid` — LLM reasoning + VectorDB knowledge (recommended)
- `llm_only` — LLM only, no VectorDB
- `vectordb_only` — Rule-based, no LLM calls (lowest cost, fastest)
'''


def gen_tests(c):
    return '''"""Basic tests."""
import pytest

def test_config():
    from src.config import config
    assert config.app_name

def test_graph_builds():
    from src.graph import build_graph
    g = build_graph()
    assert g is not None
'''


def gen_conftest(c):
    return '''import pytest, os

@pytest.fixture(autouse=True)
def test_env():
    os.environ["ENVIRONMENT"] = "test"
    os.environ["LLM_API_KEY"] = "test"
    os.environ["MCC_ENABLED"] = "false"
    yield
'''


def gen_gitignore(c):
    return """# Environment
.env
.env.local
.env.production
.agent_tokens.json

# Python
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
dist/
build/
.eggs/
*.egg

# Virtual environment
.venv/
venv/
ENV/

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# IDE
.idea/
.vscode/
*.swp
*.swo
*~

# Docker
docker-compose.override.yml

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Knowledge base (large files)
knowledge_base/*.pdf
knowledge_base/*.docx
"""


def gen_api_server(c):
    return f'''"""
FastAPI API Server — HTTP endpoint for workflow invocation.
Run: uvicorn src.api:app --host 0.0.0.0 --port 8080
"""
import uuid
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from .config import config
from .infra.logging_config import get_logger

logger = get_logger("api")

app = FastAPI(title=f"{{config.app_name}} API", version=config.app_version)


class WorkflowRequest(BaseModel):
    message: str
    request_id: Optional[str] = None


class WorkflowResponse(BaseModel):
    request_id: str
    status: str
    result: Optional[str] = None


@app.get("/health")
async def health():
    """Health check endpoint for container orchestration."""
    return {{"status": "healthy", "app": config.app_name, "team": config.team}}


@app.post("/workflow", response_model=WorkflowResponse)
async def run_workflow(req: WorkflowRequest):
    """Submit a workflow execution request."""
    request_id = req.request_id or str(uuid.uuid4())[:8]
    logger.info(f"API request [{{request_id}}]: {{req.message[:100]}}")

    try:
        from .graph import create_runnable
        app_graph = create_runnable()
        state = {{
            "messages": [("human", req.message)],
            "request_id": request_id,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "workflow_status": "running",
            "llm_mode": config.llm_mode,
        }}
        result = await app_graph.ainvoke(state, config={{"configurable": {{"thread_id": request_id}}}})
        return WorkflowResponse(
            request_id=request_id,
            status=result.get("workflow_status", "unknown"),
            result=str(result.get("messages", [])[-1]) if result.get("messages") else None,
        )
    except Exception as e:
        logger.error(f"API error [{{request_id}}]: {{e}}")
        raise HTTPException(status_code=500, detail=str(e))
'''


# ═══════════════════════════════════════════════════════════════
# ADLC LIFECYCLE GENERATORS
# ═══════════════════════════════════════════════════════════════

def gen_memory(c):
    return f'''"""
ADLC Memory — Episodic + Semantic memory for self-learning agents.

Episodic: Stores execution traces (what happened in each run).
Semantic: Distilled lessons and patterns (what the agent learned).

Part of the Agent Development Life Cycle (ADLC) — Learn phase.
"""
import json
import time
import hashlib
from typing import Dict, Any, List, Optional
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("memory")

_episodic_store: List[Dict[str, Any]] = []
_semantic_store: Dict[str, Dict[str, Any]] = {{}}
_redis = None


def _get_redis():
    global _redis
    if _redis is None:
        try:
            import redis
            _redis = redis.from_url(config.redis_url, decode_responses=True)
            _redis.ping()
        except Exception:
            _redis = None
    return _redis


def record_episode(agent_name: str, request_id: str, input_data: Any,
                   output_data: Any, success: bool, duration: float,
                   metadata: Optional[Dict] = None):
    \"\"\"Record an execution episode for future learning.\"\"\"
    episode = {{
        "agent": agent_name,
        "request_id": request_id,
        "input_hash": hashlib.sha256(str(input_data).encode()).hexdigest()[:12],
        "output_summary": str(output_data)[:500],
        "success": success,
        "duration": round(duration, 3),
        "timestamp": time.time(),
        "metadata": metadata or {{}},
    }}
    _episodic_store.append(episode)

    r = _get_redis()
    if r:
        try:
            key = f"memory:episodic:{{config.app_name}}:{{agent_name}}"
            r.lpush(key, json.dumps(episode))
            r.ltrim(key, 0, 999)
        except Exception:
            pass

    logger.debug(f"Episode recorded: {{agent_name}} req={{request_id}} success={{success}}")
    return episode


def store_lesson(agent_name: str, lesson_key: str, lesson: str,
                 confidence: float = 1.0):
    \"\"\"Store a distilled semantic lesson.\"\"\"
    entry = {{
        "agent": agent_name,
        "lesson": lesson,
        "confidence": confidence,
        "created": time.time(),
        "applied_count": 0,
    }}
    _semantic_store[lesson_key] = entry

    r = _get_redis()
    if r:
        try:
            r.hset(f"memory:semantic:{{config.app_name}}", lesson_key, json.dumps(entry))
        except Exception:
            pass

    logger.info(f"Lesson stored: [{{lesson_key}}] {{lesson[:80]}}")


def recall_lessons(agent_name: str = "", limit: int = 10) -> List[Dict]:
    \"\"\"Recall semantic lessons, optionally filtered by agent.\"\"\"
    r = _get_redis()
    if r:
        try:
            raw = r.hgetall(f"memory:semantic:{{config.app_name}}")
            lessons = [json.loads(v) for v in raw.values()]
            if agent_name:
                lessons = [l for l in lessons if l.get("agent") == agent_name]
            return sorted(lessons, key=lambda x: x.get("confidence", 0), reverse=True)[:limit]
        except Exception:
            pass
    items = list(_semantic_store.values())
    if agent_name:
        items = [i for i in items if i.get("agent") == agent_name]
    return sorted(items, key=lambda x: x.get("confidence", 0), reverse=True)[:limit]


def get_episode_history(agent_name: str = "", limit: int = 50) -> List[Dict]:
    \"\"\"Retrieve recent episodes for analysis.\"\"\"
    r = _get_redis()
    if r:
        try:
            key = f"memory:episodic:{{config.app_name}}:{{agent_name}}" if agent_name else f"memory:episodic:{{config.app_name}}:*"
            if agent_name:
                raw = r.lrange(key, 0, limit - 1)
                return [json.loads(x) for x in raw]
        except Exception:
            pass
    items = _episodic_store if not agent_name else [e for e in _episodic_store if e.get("agent") == agent_name]
    return items[-limit:]


def compute_success_rate(agent_name: str) -> float:
    \"\"\"Compute success rate for an agent from episodic memory.\"\"\"
    history = get_episode_history(agent_name, limit=100)
    if not history:
        return 0.0
    return sum(1 for e in history if e.get("success")) / len(history)
'''


def gen_feedback(c):
    return f'''"""
ADLC Feedback — Collects execution feedback and routes it to the learner.

Supports: automatic (from metrics), human (from HITL), and self-assessed feedback.
Part of the Agent Development Life Cycle (ADLC) — Learn phase.
"""
import time
import json
from typing import Dict, Any, Optional, List
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("feedback")

_feedback_queue: List[Dict[str, Any]] = []


def submit_feedback(agent_name: str, request_id: str,
                    rating: float, feedback_type: str = "auto",
                    comment: str = "", metadata: Optional[Dict] = None):
    \"\"\"
    Submit feedback for an agent execution.

    rating: 0.0 (failure) to 1.0 (perfect)
    feedback_type: 'auto' | 'human' | 'self' | 'critic'
    \"\"\"
    entry = {{
        "agent": agent_name,
        "request_id": request_id,
        "rating": max(0.0, min(1.0, rating)),
        "type": feedback_type,
        "comment": comment,
        "timestamp": time.time(),
        "metadata": metadata or {{}},
    }}
    _feedback_queue.append(entry)

    try:
        from .memory import _get_redis
        r = _get_redis()
        if r:
            key = f"feedback:{{config.app_name}}:{{agent_name}}"
            r.lpush(key, json.dumps(entry))
            r.ltrim(key, 0, 499)
    except Exception:
        pass

    logger.info(f"Feedback: {{agent_name}} req={{request_id}} rating={{rating:.2f}} type={{feedback_type}}")
    return entry


def get_feedback_summary(agent_name: str) -> Dict[str, Any]:
    \"\"\"Aggregate feedback for an agent.\"\"\"
    items = [f for f in _feedback_queue if f.get("agent") == agent_name]
    if not items:
        return {{"agent": agent_name, "count": 0, "avg_rating": 0.0}}
    avg = sum(f["rating"] for f in items) / len(items)
    by_type = {{}}
    for f in items:
        t = f["type"]
        by_type.setdefault(t, []).append(f["rating"])
    return {{
        "agent": agent_name,
        "count": len(items),
        "avg_rating": round(avg, 3),
        "by_type": {{k: round(sum(v)/len(v), 3) for k, v in by_type.items()}},
    }}


def auto_feedback_from_result(agent_name: str, request_id: str,
                              state: Dict[str, Any]):
    \"\"\"Derive automatic feedback from workflow state.\"\"\"
    status = state.get("workflow_status", "unknown")
    error = state.get("error_message", "")
    if status == "error":
        rating = 0.0
    elif error:
        rating = 0.3
    else:
        rating = 1.0
    submit_feedback(agent_name, request_id, rating, "auto", comment=error[:200])
'''


def gen_evaluator(c):
    return f'''"""
ADLC Evaluator — Scores agent quality across multiple dimensions.

Dimensions: correctness, latency, cost, safety, user satisfaction.
Part of the Agent Development Life Cycle (ADLC) — Test & Monitor phases.
"""
import time
from typing import Dict, Any, List
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("evaluator")


class AgentEvaluator:
    \"\"\"Evaluates agent performance across ADLC quality dimensions.\"\"\"

    DIMENSIONS = ["correctness", "latency", "cost", "safety", "satisfaction"]

    def __init__(self):
        self._results: List[Dict[str, Any]] = []

    def evaluate(self, agent_name: str, request_id: str,
                 duration: float, success: bool, tokens: int = 0,
                 safety_flags: int = 0, user_rating: float = -1.0) -> Dict[str, Any]:
        \"\"\"Run a multi-dimension evaluation for a single execution.\"\"\"
        scores = {{
            "correctness": 1.0 if success else 0.0,
            "latency": self._score_latency(duration),
            "cost": self._score_cost(tokens),
            "safety": 1.0 if safety_flags == 0 else max(0.0, 1.0 - safety_flags * 0.25),
            "satisfaction": user_rating if user_rating >= 0 else (0.8 if success else 0.2),
        }}
        composite = sum(scores.values()) / len(scores)
        result = {{
            "agent": agent_name,
            "request_id": request_id,
            "scores": scores,
            "composite": round(composite, 3),
            "timestamp": time.time(),
        }}
        self._results.append(result)
        logger.info(f"Eval: {{agent_name}} composite={{composite:.3f}} (req={{request_id}})")
        return result

    @staticmethod
    def _score_latency(duration: float) -> float:
        if duration < 1.0:
            return 1.0
        if duration < 5.0:
            return 0.8
        if duration < 15.0:
            return 0.5
        return 0.2

    @staticmethod
    def _score_cost(tokens: int) -> float:
        if tokens == 0:
            return 1.0
        if tokens < 500:
            return 0.9
        if tokens < 2000:
            return 0.7
        return 0.4

    def get_agent_report(self, agent_name: str) -> Dict[str, Any]:
        \"\"\"Aggregate evaluation report for an agent.\"\"\"
        evals = [r for r in self._results if r["agent"] == agent_name]
        if not evals:
            return {{"agent": agent_name, "evaluations": 0}}
        avg_composite = sum(r["composite"] for r in evals) / len(evals)
        dim_avgs = {{}}
        for dim in self.DIMENSIONS:
            vals = [r["scores"][dim] for r in evals if dim in r["scores"]]
            dim_avgs[dim] = round(sum(vals) / len(vals), 3) if vals else 0.0
        return {{
            "agent": agent_name,
            "evaluations": len(evals),
            "avg_composite": round(avg_composite, 3),
            "dimensions": dim_avgs,
            "trend": "improving" if len(evals) > 1 and evals[-1]["composite"] > evals[0]["composite"] else "stable",
        }}

    def get_system_report(self) -> Dict[str, Any]:
        \"\"\"System-wide evaluation summary.\"\"\"
        agents = set(r["agent"] for r in self._results)
        return {{
            "total_evaluations": len(self._results),
            "agents": {{a: self.get_agent_report(a) for a in agents}},
        }}


evaluator = AgentEvaluator()
'''


def gen_learner(c):
    return f'''"""
ADLC Learner — Self-learning engine that distills lessons from execution history.

Analyzes patterns across episodes and feedback, then stores semantic lessons
that agents can recall in future runs to improve decision-making.

Part of the Agent Development Life Cycle (ADLC) — Learn phase.
"""
from typing import Dict, Any, List
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("learner")


async def analyze_and_learn(agent_name: str):
    \"\"\"
    Core learning loop:
    1. Pull recent episodes + feedback
    2. Identify patterns (failures, slow runs, recurring errors)
    3. Distill lessons into semantic memory
    \"\"\"
    from .memory import get_episode_history, compute_success_rate, store_lesson
    from .feedback import get_feedback_summary

    episodes = get_episode_history(agent_name, limit=50)
    feedback = get_feedback_summary(agent_name)
    success_rate = compute_success_rate(agent_name)

    if not episodes:
        logger.debug(f"No episodes for {{agent_name}} — skipping learning")
        return

    lessons_added = 0

    # Pattern: repeated failures
    failures = [e for e in episodes if not e.get("success")]
    if len(failures) >= 3:
        common_meta = _find_common_pattern(failures)
        lesson = f"Agent {{agent_name}} has {{len(failures)}} recent failures"
        if common_meta:
            lesson += f" — common pattern: {{common_meta}}"
        store_lesson(agent_name, f"failure_pattern_{{agent_name}}", lesson,
                     confidence=min(1.0, len(failures) / 10))
        lessons_added += 1

    # Pattern: high latency
    slow_runs = [e for e in episodes if e.get("duration", 0) > 10.0]
    if len(slow_runs) >= 2:
        avg_duration = sum(e["duration"] for e in slow_runs) / len(slow_runs)
        store_lesson(agent_name, f"latency_issue_{{agent_name}}",
                     f"Agent {{agent_name}} frequently exceeds 10s (avg {{avg_duration:.1f}}s) — consider caching or simplifying prompts",
                     confidence=0.7)
        lessons_added += 1

    # Pattern: low feedback rating
    if feedback.get("avg_rating", 1.0) < 0.5 and feedback.get("count", 0) >= 3:
        store_lesson(agent_name, f"low_quality_{{agent_name}}",
                     f"Agent {{agent_name}} has avg rating {{feedback['avg_rating']:.2f}} — review prompts and tool usage",
                     confidence=0.8)
        lessons_added += 1

    # Pattern: improving trend
    if success_rate > 0.9 and len(episodes) >= 10:
        store_lesson(agent_name, f"healthy_{{agent_name}}",
                     f"Agent {{agent_name}} is performing well ({{success_rate:.0%}} success rate)",
                     confidence=0.9)
        lessons_added += 1

    logger.info(f"Learning complete for {{agent_name}}: {{lessons_added}} lessons from {{len(episodes)}} episodes")
    return {{"agent": agent_name, "lessons_added": lessons_added, "success_rate": success_rate}}


def _find_common_pattern(episodes: List[Dict[str, Any]]) -> str:
    \"\"\"Find the most common metadata value across failed episodes.\"\"\"
    from collections import Counter
    meta_vals = []
    for e in episodes:
        meta = e.get("metadata", {{}})
        for k, v in meta.items():
            meta_vals.append(f"{{k}}={{v}}")
    if not meta_vals:
        return ""
    most_common = Counter(meta_vals).most_common(1)
    return most_common[0][0] if most_common else ""


async def consolidate_to_vectordb(agent_name: str, min_success_streak: int = 3):
    \"\"\"
    Memory Consolidation — vectorize successful trajectories as Gold Standard
    examples in the Knowledge Base so recall_lessons can do semantic search.
    \"\"\"
    from .memory import get_episode_history
    episodes = get_episode_history(agent_name, limit=100)
    successes = [e for e in episodes if e.get("success")]

    if len(successes) < min_success_streak:
        logger.debug(f"Not enough successes for {{agent_name}} to consolidate ({{len(successes)}}<{{min_success_streak}})")
        return 0

    gold_docs = []
    for ep in successes[-min_success_streak:]:
        doc_text = (
            f"Agent: {{ep['agent']}} | Duration: {{ep['duration']}}s\\n"
            f"Input hash: {{ep.get('input_hash', 'n/a')}}\\n"
            f"Output: {{ep.get('output_summary', '')}}\\n"
            f"Metadata: {{ep.get('metadata', {{}})}}"
        )
        gold_docs.append({{"title": f"gold_{{ep['agent']}}_{{ep['request_id']}}", "content": doc_text, "source": "memory_consolidation"}})

    try:
        from ..knowledge.vectordb_client import get_client
        client = get_client()
        indexed = 0
        for doc in gold_docs:
            try:
                client.index(doc)
                indexed += 1
            except AttributeError:
                logger.debug("VectorDB client does not implement index() — override in vectordb_client.py")
                break
            except Exception as e:
                logger.warning(f"Failed to index gold doc: {{e}}")
        logger.info(f"Consolidated {{indexed}} gold-standard episodes for {{agent_name}} into VectorDB")
        return indexed
    except Exception as e:
        logger.warning(f"Memory consolidation failed for {{agent_name}}: {{e}}")
        return 0


async def run_learning_cycle():
    \"\"\"Run learning + consolidation for all agents — call periodically or after batch runs.\"\"\"
    from .memory import _episodic_store
    agent_names = set(e.get("agent", "") for e in _episodic_store)
    results = []
    for name in agent_names:
        if name:
            result = await analyze_and_learn(name)
            if result:
                results.append(result)
            await consolidate_to_vectordb(name)
    logger.info(f"Learning cycle complete: {{len(results)}} agents analyzed")
    return results
'''


def gen_agent_protocol(c):
    return f'''"""
Agent Protocol — MCP-compatible JSON schema for agent-to-agent communication.

Provides a standard envelope format so factory-generated agents can
interoperate with external agents (GPT, Claude, custom MCP servers)
using a shared handshake.

Schema:
  AgentMessage {{
    protocol: "agent-factory/1.0",
    sender:   "<agent_name>",
    receiver: "<agent_name | *>",
    intent:   "request | response | event | handshake",
    correlation_id: "<uuid>",
    payload:  {{ ... }},
    timestamp: "<iso8601>",
    metadata:  {{ ... }}
  }}
"""
import json
import uuid
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from ..config import config
from ..infra.logging_config import get_logger

logger = get_logger("protocol")

PROTOCOL_VERSION = "agent-factory/1.0"

VALID_INTENTS = {{"request", "response", "event", "handshake", "error"}}


class AgentMessage:
    \"\"\"Standard protocol envelope for agent-to-agent communication.\"\"\"

    __slots__ = ("protocol", "sender", "receiver", "intent",
                 "correlation_id", "payload", "timestamp", "metadata")

    def __init__(self, sender: str, receiver: str, intent: str,
                 payload: Dict[str, Any], correlation_id: str = "",
                 metadata: Optional[Dict[str, Any]] = None):
        if intent not in VALID_INTENTS:
            raise ValueError(f"Invalid intent '{{intent}}'. Must be one of {{VALID_INTENTS}}")
        self.protocol = PROTOCOL_VERSION
        self.sender = sender
        self.receiver = receiver
        self.intent = intent
        self.correlation_id = correlation_id or str(uuid.uuid4())
        self.payload = payload
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.metadata = metadata or {{"app": config.app_name, "team": config.team}}

    def to_dict(self) -> Dict[str, Any]:
        return {{
            "protocol": self.protocol,
            "sender": self.sender,
            "receiver": self.receiver,
            "intent": self.intent,
            "correlation_id": self.correlation_id,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }}

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMessage":
        \"\"\"Parse an incoming message — validates protocol version.\"\"\"
        protocol = data.get("protocol", "")
        if not protocol.startswith("agent-factory/"):
            logger.warning(f"Unknown protocol: {{protocol}} — attempting best-effort parse")
        return cls(
            sender=data.get("sender", "unknown"),
            receiver=data.get("receiver", "*"),
            intent=data.get("intent", "request"),
            payload=data.get("payload", {{}}),
            correlation_id=data.get("correlation_id", ""),
            metadata=data.get("metadata"),
        )

    @classmethod
    def from_json(cls, text: str) -> "AgentMessage":
        return cls.from_dict(json.loads(text))


def create_handshake(sender: str, capabilities: list) -> AgentMessage:
    \"\"\"Create a handshake message advertising agent capabilities.\"\"\"
    return AgentMessage(
        sender=sender,
        receiver="*",
        intent="handshake",
        payload={{
            "capabilities": capabilities,
            "protocol_version": PROTOCOL_VERSION,
            "app": config.app_name,
        }},
    )


def create_request(sender: str, receiver: str, task: str,
                   data: Dict[str, Any] = None,
                   correlation_id: str = "") -> AgentMessage:
    \"\"\"Create a task request from one agent to another.\"\"\"
    return AgentMessage(
        sender=sender,
        receiver=receiver,
        intent="request",
        payload={{"task": task, "data": data or {{}}}},
        correlation_id=correlation_id,
    )


def create_response(sender: str, receiver: str, result: Any,
                    correlation_id: str, success: bool = True) -> AgentMessage:
    \"\"\"Create a response to a previous request.\"\"\"
    return AgentMessage(
        sender=sender,
        receiver=receiver,
        intent="response",
        payload={{"success": success, "result": result}},
        correlation_id=correlation_id,
    )


def publish_protocol_message(msg: AgentMessage):
    \"\"\"Publish a protocol message to Redis for cross-agent communication.\"\"\"
    try:
        from ..infra.mcc_publisher import _get_redis
        r = _get_redis()
        if r:
            channel = f"protocol:{{msg.receiver}}" if msg.receiver != "*" else "protocol:broadcast"
            r.publish(channel, msg.to_json())
            logger.debug(f"Protocol msg published: {{msg.sender}}->{{msg.receiver}} ({{msg.intent}})")
    except Exception as e:
        logger.debug(f"Protocol publish failed: {{e}}")
'''


# ═══════════════════════════════════════════════════════════════
# PROJECT GENERATION
# ═══════════════════════════════════════════════════════════════

def generate_project(c, output_dir=".", force=False):
    """Generate all files for the project."""
    n = c["name"]
    base = Path(output_dir) / n

    if base.exists() and any(base.iterdir()):
        if not force:
            print(f"\n  {red(f'Directory already exists: {base}')}")
            print(f"  {dim('Use --force to overwrite, or choose a different name.')}")
            sys.exit(1)
        print(f"  {yellow('⚠ Overwriting existing directory:')} {base}")

    agents_init = "\n".join(
        f"from .{a}_agent import {agent_class_name(a)}Agent"
        for a in c["agents"]
    ) + "\n"
    
    files = {
        f"{n}/README.md": gen_readme(c),
        f"{n}/requirements.txt": gen_requirements(c),
        f"{n}/.env.template": gen_env_template(c),
        f"{n}/Dockerfile": gen_dockerfile(c),
        f"{n}/docker-compose.yml": gen_docker_compose(c),
        f"{n}/deploy.sh": gen_deploy_sh(c),
        f"{n}/Makefile": gen_makefile(c),
        f"{n}/pyproject.toml": f'[project]\nname = "{n}"\nversion = "1.0.0"\n\n[tool.pytest.ini_options]\nasyncio_mode = "auto"\ntestpaths = ["tests"]\n',
        # Source
        f"{n}/src/__init__.py": "",
        f"{n}/src/config.py": gen_config(c),
        f"{n}/src/state.py": gen_state(c),
        f"{n}/src/graph.py": gen_graph(c),
        f"{n}/src/main.py": gen_main(c),
        # Agents
        f"{n}/src/agents/__init__.py": agents_init,
        f"{n}/src/agents/base_agent.py": gen_agent_base(c),
        **{f"{n}/src/agents/{a}_agent.py": gen_agent_file(a, c) for a in c["agents"]},
        # Tools
        f"{n}/src/tools/__init__.py": gen_tools_init(c),
        f"{n}/src/tools/vectordb_tool.py": gen_vectordb_tool(c),
        f"{n}/src/tools/custom_tools.py": gen_custom_tools(c),
        # Knowledge
        f"{n}/src/knowledge/__init__.py": "",
        f"{n}/src/knowledge/vectordb_client.py": gen_vectordb_client(c),
        f"{n}/src/knowledge/loader.py": gen_knowledge_loader(c),
        f"{n}/knowledge_base/README.md": "# Put domain documents here\n",
        # Infrastructure
        f"{n}/src/infra/__init__.py": "",
        f"{n}/src/infra/logging_config.py": gen_logging(c),
        f"{n}/src/infra/monitoring.py": gen_monitoring(c),
        f"{n}/src/infra/security.py": gen_security(c),
        f"{n}/src/infra/mcc_publisher.py": gen_mcc_publisher(c),
        f"{n}/src/infra/self_heal.py": gen_self_heal(c),
        # ADLC Lifecycle
        f"{n}/src/lifecycle/__init__.py": "",
        f"{n}/src/lifecycle/memory.py": gen_memory(c),
        f"{n}/src/lifecycle/feedback.py": gen_feedback(c),
        f"{n}/src/lifecycle/evaluator.py": gen_evaluator(c),
        f"{n}/src/lifecycle/learner.py": gen_learner(c),
        # Agent Protocol (MCP-compatible)
        f"{n}/src/lifecycle/protocol.py": gen_agent_protocol(c),
        # MCC
        f"{n}/src/mcc/__init__.py": "",
        f"{n}/src/mcc/app.py": gen_mcc_dashboard(c),
        # Tests
        f"{n}/tests/__init__.py": "",
        f"{n}/tests/test_basic.py": gen_tests(c),
        f"{n}/tests/conftest.py": gen_conftest(c),
        # Git
        f"{n}/.gitignore": gen_gitignore(c),
        # API server
        f"{n}/src/api.py": gen_api_server(c),
    }
    
    if c["include_jenkins"]:
        files[f"{n}/Jenkinsfile"] = gen_jenkinsfile(c)
    
    files[f"{n}/agent_factory_config.json"] = json.dumps(c, indent=2)
    
    print(f"\n  {bold(green('Generating project...'))}\n")
    
    created = 0
    for filepath, content in files.items():
        path = Path(output_dir) / filepath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        
        icon = "🐍" if filepath.endswith(".py") else "🐳" if "docker" in filepath.lower() or "Dockerfile" in filepath else "📄"
        print(f"  {icon} {filepath}")
        created += 1
    
    deploy_path = Path(output_dir) / n / "deploy.sh"
    deploy_path.chmod(0o755)
    
    print(f"\n  {bold(green(f'✅ Created {created} files in {base}'))}")
    print(f"\n  {bold(yellow('═══ GET STARTED ═══'))}")
    print(f"  cd {base}")
    print(f"  make install")
    print(f"  {dim('# Edit .env with your API keys')}")
    print(f"  make load-knowledge")
    print(f"  make run")
    print(f"\n  {bold('MCC Dashboard:')} http://localhost:8050")
    print(f"  {bold('Prometheus:')}     http://localhost:9090")
    print()


def list_archetypes():
    print(BANNER)
    print(f"  {bold('Available Agent Archetypes')} ({len(AGENT_ARCHETYPES)}):\n")
    for name, arch in AGENT_ARCHETYPES.items():
        mandatory = red(" [MANDATORY]") if name in MANDATORY_AGENTS else ""
        print(f"  {arch['icon']} {bold(name):<20} {arch['desc']}{mandatory}")
        pattern_text = f"Pattern: {arch['pattern']}"
        tools_text = "Tools: " + ", ".join(arch["tools"][:3])
        print(f"     {dim(pattern_text)}  {dim(tools_text)}")
        print()
    print(f"  {bold('Supported Agent Patterns')} ({len(AGENT_PATTERNS)}):\n")
    for pattern, desc in AGENT_PATTERNS.items():
        print(f"  {dim('●')} {bold(pattern):<22} {desc}")
    print()


# ═══════════════════════════════════════════════════════════════
# CONFIG FILE LOADING
# ═══════════════════════════════════════════════════════════════

def load_config_file(path: str) -> dict:
    """Load project configuration from a YAML or JSON file."""
    p = Path(path)
    if not p.exists():
        print(f"  {red(f'Config file not found: {path}')}")
        sys.exit(1)
    content = p.read_text(encoding="utf-8")
    if p.suffix in (".yml", ".yaml"):
        try:
            import yaml
        except ImportError:
            print(f"  {red('PyYAML is required for .yml config files: pip install pyyaml')}")
            sys.exit(1)
        cfg = yaml.safe_load(content)
    else:
        cfg = json.loads(content)

    required_keys = {"name", "agents", "workflow_edges"}
    missing = required_keys - set(cfg.keys())
    if missing:
        print(f"  {red(f'Config file missing required keys: {missing}')}")
        sys.exit(1)
    if not validate_project_name(cfg["name"]):
        bad_name = cfg["name"]
        print(f"  {red(f'Invalid project name in config: {bad_name}')}")
        print(f"  {dim('Must be kebab-case: lowercase letters, digits, hyphens.')}")
        sys.exit(1)

    defaults = {
        "team": "engineering",
        "description": f"Agentic AI system for {cfg['name'].replace('-', ' ')}",
        "llm_mode": "hybrid",
        "llm_provider": "openai",
        "llm_model": "gpt-4o",
        "vectordb": "opensearch",
        "custom_agents": {},
        "include_mcc": True,
        "include_self_heal": True,
        "include_auth": True,
        "include_jenkins": True,
    }
    for k, v in defaults.items():
        cfg.setdefault(k, v)

    for ma in MANDATORY_AGENTS:
        if ma not in cfg["agents"]:
            cfg["agents"].append(ma)

    normalized_edges = []
    for e in cfg["workflow_edges"]:
        if isinstance(e, dict):
            normalized_edges.append(e)
        elif isinstance(e, (list, tuple)) and len(e) >= 2:
            normalized_edges.append({"from": e[0], "to": e[1]})
        else:
            print(f"  {red(f'Invalid edge format: {e} — expected [src, tgt] or dict')}")
            sys.exit(1)
    cfg["workflow_edges"] = normalized_edges

    return cfg


# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def parse_args():
    parser = argparse.ArgumentParser(
        description=f"Agent Factory v{VERSION} — Enterprise Agentic AI Scaffold Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""\
            examples:
              %(prog)s                         Interactive wizard
              %(prog)s --config agent.yml      Generate from config file
              %(prog)s --config agent.json     Generate from JSON config
              %(prog)s list                    List available agent archetypes
        """),
    )
    parser.add_argument(
        "command", nargs="?", default="wizard",
        choices=["wizard", "list"],
        help="Command: 'wizard' (default) or 'list' archetypes",
    )
    parser.add_argument(
        "--config", "-c", metavar="FILE",
        help="Load configuration from a YAML (.yml/.yaml) or JSON file",
    )
    parser.add_argument(
        "--output", "-o", metavar="DIR", default=".",
        help="Output directory for the generated project (default: current dir)",
    )
    parser.add_argument(
        "--force", "-f", action="store_true",
        help="Overwrite existing project directory without prompting",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.command == "list":
        list_archetypes()
    elif args.config:
        print(BANNER)
        print(f"  {dim(f'Loading config from: {args.config}')}")
        project_config = load_config_file(args.config)
        print(f"  {green('Config loaded:')} {project_config['name']} — {len(project_config['agents'])} agents")
        generate_project(project_config, output_dir=args.output, force=args.force)
    else:
        project_config = run_interactive_wizard()
        generate_project(project_config, output_dir=args.output, force=args.force)
