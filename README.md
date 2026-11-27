<div align="center">
  <img src="assets/hero-banner.svg" alt="Google ADK Retail Concierge Agent" width="100%" />
  <br/><br/>
  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Agent-Google%20ADK%20%2B%20Gemini%202.5%20Flash-4285F4?style=flat-square&amp;logo=googlecloud&amp;logoColor=white" alt="Google ADK" />
    <img src="https://img.shields.io/badge/SQL-MCP%20Database%20Toolbox%20MySQL-0D9488?style=flat-square" alt="MCP Toolbox" />
    <img src="https://img.shields.io/badge/RAG-Vertex%20AI%20Discovery%20Engine-2563EB?style=flat-square" alt="RAG" />
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-475569?style=flat-square" alt="License" /></a>
  </p>
</div>

---

![Google ADK Multi-Tool Retail Concierge — MCP & Vertex RAG](docs/images/architecture_blueprint.png)

Domain-guarded retail customer concierge agent built with **Google Agent Development Kit (ADK)** and **Gemini 2.5 Flash**—unifying **MCP Database Toolbox** parameterized MySQL inventory/pricing queries, **Vertex AI Search (Discovery Engine)** chunked RAG (`AUTO` query expansion + spell correction + local `pypdf` fallback), and **Google Search** grounded sub-agent delegation (`AgentTool`).

![Concierge Tool Routing Telemetry](docs/images/concierge_tool_routing_telemetry.png)

---

## 1. Multi-Tool Routing & Guardrail Architecture

```mermaid
flowchart TD
    U["Customer Multi-Turn Session<br/>(InMemorySessionService)"] --> R["Root Concierge Agent<br/>(Gemini 2.5 Flash + Guardrail Prompt)"]
    R -- "Hours, Returns, Founder Bio" --> V["search_documents<br/>(Vertex AI Discovery Engine CHUNKS + PDF Fallback)"]
    R -- "SKU Stock & Exact Pricing" --> M["get_product_price<br/>(MCP Toolbox Parameterized MySQL 8.0)"]
    R -- "Avian Species Care & Diet" --> S["bird_search_agent<br/>(AgentTool + Google Search Grounding)"]
```

---

## 2. Live ADK Dev UI Multi-Tool Execution Gallery (`screenshots/`)

| Full Multi-Tool Session & Trace View | Store Hours & Return Policy (`search_documents` RAG) |
| :---: | :---: |
| ![Session Overview](screenshots/01-session-overview.png) | ![Thursday Hours](screenshots/02-thursday-hours.png) |

| Ambiguity Clarification & MySQL Pricing (`get_product_price`) | Grounded Avian Care Sub-Agent (`bird_search_agent`) |
| :---: | :---: |
| ![Product Price](screenshots/06-product-price.png) | ![Bird Diet](screenshots/05-bird-diet.png) |

---

## 3. Quick Start & Automated Contract Verification

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Launch MCP Database Toolbox + ADK Web UI
./toolbox --tools-file boutique_agent/tools.yaml &
adk web

# Run automated architecture & 6-turn tool-routing contract checks
python tests/test_agent_verification.py
```

## License

MIT License — see [LICENSE](LICENSE).
