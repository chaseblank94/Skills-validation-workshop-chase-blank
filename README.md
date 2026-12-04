# Skills Validation Workshop

Welcome to the Skills Validation Workshop repository. This repository contains the complete implementation, configuration, and evaluation for six autonomous agent challenges built with the **Google Agent Development Kit (ADK)** and **Vertex AI**.

---

## 📋 Agent Review & Grading Guide

Quick-reference review guide for evaluating and grading each agent against workshop requirements.

### [Challenge 1: Workflows — DIY Project Planning Multi-Agent System](challenge-1-workflows/README.md)
- **Role**: Guides homeowners through complete DIY project scoping, pricing, building code compliance, and blueprint generation.
- **Components**:
  - `diy_planner` (Root coordinator for query routing & state management)
  - `diy_researcher` (Scoping, dimensions, and itemized Bill of Materials)
  - `local_price_specialist` (Multi-store price comparisons & basket optimization)
  - `diy_validator` (Local building code compliance, Call 811 checks, and PPE safety)
  - `diy_refiner` (Consolidates a 5-section Master Project Blueprint)
  - `human_review_specialist` (Human-in-the-loop review and revision checkpoint)
- **How It Works**: Dynamically routes user requests, maintains shared multi-turn session state across agent handoffs, executes automated research & validation pipelines, and pauses for human confirmation before finalizing plans.

### [Challenge 2: RAG — Multi-Agent System with Building Codes & Live Search Grounding](challenge-2-rag/README.md)
- **Role**: Delivers grounded home improvement advice by combining private regulatory standards with real-time retail pricing.
- **Components**:
  - `diy_rag_coordinator` (Root router wrapping sub-agents with `AgentTool` to prevent delegation loops)
  - `building_code_specialist` (Private BigQuery vector search over residential building codes)
  - `market_price_specialist` (Live web grounding via ADK's native `google_search` tool)
- **How It Works**: Analyzes homeowner queries, retrieves relevant building codes (e.g., footing depths, joist spans, GFCI standards) via BigQuery semantic embeddings, searches live retail inventory, and synthesizes a fully code-compliant recommendation.

### [Challenge 3: MCP — Multi-Agent System with Custom FastMCP & OpenStreetMap / OSRM MCP](challenge-3-mcp/README.md)
- **Role**: Provides precise structural material calculations alongside location-based supplier routing and logistics.
- **Components**:
  - `mcp_coordinator` (Root router managing sub-agent dispatch and answer synthesis)
  - `custom_calculator_specialist` (McpToolset connected to `app/custom_mcp_server.py` via Stdio)
  - `osm_routing_specialist` (McpToolset connected to `app/osm_mcp_server.py` via Stdio)
- **How It Works**: Receives homeowner project parameters, delegates framing/slab/drywall computations to the custom FastMCP calculation server, delegates supplier geocoding and OSRM route/ETA queries to the OpenStreetMap MCP server, and outputs an integrated bill-of-materials and supply run plan.

### [Challenge 4: Evaluation — Agent Evaluation API & Quality Flywheel](challenge-4-evaluation/README.md)
- **Role**: Automates room/flooring estimation while implementing an end-to-end evaluation and optimization pipeline.
- **Components**:
  - Estimation Agent (`app/agent.py` with `calculate_area` and `calculate_perimeter` tools)
  - Evaluation Dataset (`basic-dataset.json` with multi-turn scenarios and golden references)
  - Evaluation Rubrics (`eval_config.yaml` with LLM-as-a-judge criteria and `custom_metrics.py` code metrics)
- **How It Works**: Computes square footage via tools, adds a 10% material buffer for waste and pricing estimates, formats concise bulleted outputs, and uses the `agents-cli eval` Quality Flywheel to continuously grade task success, trajectory efficiency, and response quality ([HTML Report](challenge-4-evaluation/evaluation_comparison_report.html)).

### [Challenge 5: Deployment — Gemini Enterprise Deployment](challenge-5-deployment/README.md)
- **Role**: Provides a focused DIY home improvement assistant deployed directly to Google Agent Platform and registered for invocation inside Gemini Enterprise workspace.
- **Components**:
  - Single Root Agent (`app/agent.py` using `gemini-2.5-flash` on Vertex AI)
  - Grounding Tool (`google_search` for real-time pricing and material specifications)
  - Refusal Guardrail (Strict refusal logic rejecting all non-DIY queries)
- **How It Works**: Deploys as a Vertex AI Reasoning Engine on Agent Runtime, registers natively with Gemini Enterprise via ADK `:streamQuery`, and provides grounded answers for DIY questions while strictly declining off-topic prompts.

### [Challenge 6: Multi-Agent System — Alaska Department of Snow (ADS)](challenge-6-dept-of-snow/README.md)
- **Role**: Mission-ready incident command and winter storm field operations platform unifying all workshop skills (Workflows, Sub-Agents, FastMCP, Vector RAG, Autorater Evaluation, and Gemini Enterprise Deployment).
- **Components**:
  - `ads_root_agent` (Central incident command coordinator with incident-command output templates)
  - `field_dispatch_agent` (Sub-agent managing fleet telemetry, driver hours, and equipment dispatch)
  - `road_status_agent` (Sub-agent monitoring mountain pass geometries, closures, and avalanche hazards)
  - FastMCP Toolsets (`ads_backend_mcp` for fleet data and `maps_routing_mcp` for pass routing)
  - BigQuery Vector RAG (`ads_policy_datastore.standard_operating_procedures` with `text-embedding-004`)
- **How It Works**: Coordinates storm emergency response, dispatches plows based on priority schedules, enforces mandatory driver fatigue limits, closes hazardous passes, grounds in official ADS SOPs, demonstrates hill climbing (**5.0 / 5.0 across all metrics**), and deploys to Vertex AI Agent Runtime with Gemini Enterprise registration ([HTML Report](challenge-6-dept-of-snow/evaluation_comparison_report.html)).

---

## 🗂 Workshop Structure & Navigation

- **[Challenge 1: Workflows](challenge-1-workflows/README.md)**: Sequential planning workflows, shared session state, and human-in-the-loop review.
- **[Challenge 2: RAG](challenge-2-rag/README.md)**: Private BigQuery vector search and live web search grounding via `AgentTool`.
- **[Challenge 3: MCP](challenge-3-mcp/README.md)**: Stdio `McpToolset` integration with custom Python FastMCP and OSRM routing servers.
- **[Challenge 4: Evaluation](challenge-4-evaluation/README.md)**: Golden datasets, LLM-as-a-judge rubrics, trace scoring, and hill-climbing optimization reports ([HTML Report](challenge-4-evaluation/evaluation_comparison_report.html)).
- **[Challenge 5: Deployment](challenge-5-deployment/README.md)**: Agent Runtime deployment and native ADK publishing to Gemini Enterprise.
- **[Challenge 6: Dept of Snow](challenge-6-dept-of-snow/README.md)**: Complete end-to-end multi-agent field operations system deployed to Agent Platform and Gemini Enterprise ([HTML Report](challenge-6-dept-of-snow/evaluation_comparison_report.html)).
