# Multi-Tool Retail Customer Concierge Agent (Google ADK + Vertex AI Search + MCP Toolbox)

Domain-guarded retail customer concierge agent built with **Google Agent Development Kit (ADK)** and **Gemini 2.5 Flash**—unifying **MCP Database Toolbox** parameterized MySQL inventory/pricing queries, **Vertex AI Search (Discovery Engine)** chunked RAG with query expansion & local PDF fallback, and **Google Search** grounded sub-agent delegation (`AgentTool`).

![Multi-Tool Session Overview](screenshots/01-session-overview.png)

---

## Multi-Tool Architecture & Guardrails

```mermaid
flowchart TD
    U["Customer Multi-Turn Session<br/>(InMemorySessionService)"] --> R["Root Concierge Agent<br/>(Gemini 2.5 Flash + Domain Guardrails)"]
    R -- "Store Hours, Staff, Policies" --> V["search_documents<br/>(Vertex AI Discovery Engine CHUNKS + PDF Fallback)"]
    R -- "Product Inventory & Pricing" --> M["get_product_price<br/>(MCP Toolbox Parameterized MySQL)"]
    R -- "General Avian Care & Diet" --> S["bird_search_agent<br/>(AgentTool + Google Search Grounding)"]
```

- **SQL Injection Prevention (`boutique_agent/tools.yaml`)**: Parameterized MCP Toolbox MySQL toolset (`LIKE CONCAT('%', ?, '%')`) isolating database credentials from LLM context.
- **Resilient Hybrid RAG (`boutique_agent/datastore.py`)**: Queries Vertex AI Discovery Engine (`CHUNKS` mode, `AUTO` query expansion + spell correction) with automatic fallback to local `pypdf` indexing over `boutique_agent/docs/*.pdf`.
- **Strict Domain & Pronoun Disambiguation (`boutique_agent/agent-prompt.txt`)**: Enforces polite refusal on off-domain topics, clarifies ambiguous cart references (*"Can I buy that from you?"*) prior to quoting prices, and preserves multi-turn entity memory (*"Who is Betty?"* → *"What kind of bird did she own?"* → *"What do they eat?"*).
- **Automated Contract Verification (`tests/test_agent_verification.py`)**: Validates MCP YAML parameterization, Discovery Engine chunk config, `AgentTool` sub-agent wiring, session state continuity, and 6-turn tool routing (`100%` pass).

---

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Start MCP Database Toolbox (MySQL 8.0) and ADK Web UI
./toolbox --tools-file boutique_agent/tools.yaml &
adk web

# Run automated architecture & tool-routing contract verification
python tests/test_agent_verification.py
```

## License

MIT License — see [LICENSE](LICENSE).
