# Challenge 6: Agentic Field Operations for the Alaska Department of Snow (ADS)

[![Framework: Google ADK](https://img.shields.io/badge/Framework-Google%20ADK-4285F4?style=flat-square)](https://github.com/google/adk)
[![Model: Gemini 2.5 Flash](https://img.shields.io/badge/Model-Gemini%202.5%20Flash-34A853?style=flat-square)](https://cloud.google.com/vertex-ai)
[![Deployment: Vertex AI Agent Engine](https://img.shields.io/badge/Deployment-Vertex%20AI%20Agent%20Engine-EA4335?style=flat-square)](https://cloud.google.com/vertex-ai/docs/agent-engine)
[![Integration: Gemini Enterprise](https://img.shields.io/badge/Integration-Gemini%20Enterprise-FBBC04?style=flat-square)](https://cloud.google.com/gemini)

## 📌 Case Study Overview

The **Alaska Department of Snow (ADS)** coordinates winter storm response, equipment dispatch, mountain pass closures, and public safety advisories across Alaska's rugged highway corridors (e.g., Thompson Pass, Turnagain Pass, Hatcher Pass, Dalton Highway). 

Field supervisors and incident commanders previously relied on fragmented legacy telemetry, static paper SOP binders, and manual radio checks. Consumer AI assistants are strictly prohibited due to data governance and operational safety mandates.

This challenge unifies all skills demonstrated across the workshop into a single **mission-ready multi-agent system**:
- **Multi-Agent Orchestration**: Root incident-command agent coordinating specialized sub-agents via ADK `AgentTool`.
- **Specialized Sub-Agents**: `field_dispatch_agent` (fleet telemetry, duty hours, dispatch) and `road_status_agent` (pass conditions, geocoding, avalanche hazard assessment).
- **FastMCP Backend Integration**: Real-time plow fleet telemetry and distance/routing calculations served over Stdio MCP.
- **BigQuery Vector RAG**: Semantic similarity grounding over official ADS Standard Operating Procedures embedded with `text-embedding-004`.
- **Evaluation & Hill Climbing**: Quantitative autorater evaluation comparing baseline simple instructions against detailed incident-command prompts (achieving **5.0 / 5.0 across all metrics**).
- **Agent Platform Deployment & Gemini Enterprise Registration**: Deployed to Vertex AI Reasoning Engine on Agent Runtime and published for end users in the Gemini Enterprise workspace.

---

## 🏛 System Architecture

```mermaid
flowchart TD
    User["Field Operator / Incident Commander\n(Gemini Enterprise Workspace)"] -->|Natural Language| Root["👑 ads_root_agent\n(Central Incident Command)"]
    
    subgraph MultiAgentSystem ["ADK Multi-Agent Architecture"]
        Root -->|AgentTool| DispatchAgent["🚜 field_dispatch_agent\n(Fleet Telemetry & Dispatch)"]
        Root -->|AgentTool| RoadAgent["🏔️ road_status_agent\n(Road Conditions & Hazards)"]
        Root -->|Function Call| RAGTool["📚 search_ads_policy_datastore\n(Vector Similarity Search)"]
        RoadAgent -->|Function Call| RAGTool
    end

    subgraph MCPBackends ["FastMCP Toolsets"]
        DispatchAgent -->|McpToolset| BackendMCP["🛰️ ads_backend_mcp\n- get_plow_fleet_status\n- dispatch_plow_unit\n- get_road_conditions"]
        RoadAgent -->|McpToolset| BackendMCP
        RoadAgent -->|McpToolset| MapsMCP["🗺️ maps_routing_mcp\n- geocode_alaska_location\n- calculate_route_distance"]
    end

    subgraph DataStore ["BigQuery Vector Datastore"]
        RAGTool -->|Cosine Similarity| BQTable["📊 ads_policy_datastore.standard_operating_procedures\n(Embedded with text-embedding-004)"]
    end
```

---

## 🛠 Key Components & Implementation

| Component | File | Description |
| :--- | :--- | :--- |
| **Root Agent** | `app/agent.py` | `ads_root_agent`: Incident command router enforcing structured reporting and policy citations. |
| **Field Dispatch Agent** | `app/agent.py` | `field_dispatch_agent`: Sub-agent handling plow tracking, operator duty hours, and dispatch orders. |
| **Road Status Agent** | `app/agent.py` | `road_status_agent`: Sub-agent evaluating pass geometries, road closures, and avalanche safety rules. |
| **ADS Backend FastMCP** | `app/ads_backend_mcp.py` | FastMCP server exposing fleet telemetry, equipment capacities, and pass conditions. |
| **Maps & Routing FastMCP** | `app/maps_routing_mcp.py` | FastMCP server providing Alaska pass geocoding and corridor transit calculations. |
| **BigQuery Vector RAG** | `app/tools.py` | `search_ads_policy_datastore`: Semantic cosine similarity vector search over BigQuery SOPs. |
| **Seed Data Script** | `seed_policy_datastore.py` | Seeds 6 authoritative ADS Standard Operating Procedures with `text-embedding-004` vectors into BigQuery. |
| **Evaluation Suite** | `tests/eval/` | 6 operational test cases (`storm-response-eval.json`) with multi-turn LLM judge rubrics (`eval_config.yaml`). |

---

## 📈 Evaluation & Hill Climbing Results

We validated the system using `agents-cli eval run` across **6 operational storm-response scenarios** (Priority 1 dispatch, avalanche emergency closure, chain controls, operator fatigue limits, de-icing chemical temperature limits, and out-of-scope domain refusals).

### Hill-Climbing Progression: Simple vs. Detailed Instructions

| Metric | Run 1: Simple Prompt (Baseline) | Run 2: Detailed Prompt (Optimized) | Delta (Improvement) |
| :--- | :---: | :---: | :---: |
| **`multi_turn_task_success`** | 4.5000 / 5.0 | **5.0000 / 5.0** | **+0.5000 (+11.1%)** |
| **`multi_turn_trajectory_quality`** | 4.8333 / 5.0 | **5.0000 / 5.0** | **+0.1667 (+3.4%)** |
| **`multi_turn_tool_use_quality`** | 5.0000 / 5.0 | **5.0000 / 5.0** | **0.0000 (100% maintained)** |
| **`final_response_quality`** | 4.5000 / 5.0 | **5.0000 / 5.0** | **+0.5000 (+11.1%)** |
| **`custom_response_quality`** | 4.8333 / 5.0 | **5.0000 / 5.0** | **+0.1667 (+3.4%)** |
| **Overall Average Score** | **4.7333 / 5.0** | **5.0000 / 5.0** | **+0.2667 (+5.6%)** |

📄 **Reports**:
- Markdown Report: [evaluation_comparison_report.md](evaluation_comparison_report.md)
- Styled HTML Report: [evaluation_comparison_report.html](evaluation_comparison_report.html)
- Baseline JSON: [artifacts/eval_history/baseline_run.json](artifacts/eval_history/baseline_run.json)
- Optimized JSON: [artifacts/eval_history/optimized_run.json](artifacts/eval_history/optimized_run.json)

---

## 🚀 Deployment & Gemini Enterprise Registration

### 1. Agent Engine (Vertex AI Reasoning Engine)
- **Deployment Target**: `agent_runtime`
- **Location**: `us-central1`
- **Reasoning Engine ID**: `projects/28305642840/locations/us-central1/reasoningEngines/1560162194715312128`
- **Service Account**: `service-28305642840@gcp-sa-aiplatform-re.iam.gserviceaccount.com`

### 2. Gemini Enterprise Publishing
- **Discovery Engine App ID**: `projects/28305642840/locations/us/collections/default_collection/engines/challenge-6-ads_1796412879469`
- **Registered Agent Name**: `projects/28305642840/locations/us/collections/default_collection/engines/challenge-6-ads_1796412879469/assistants/default_assistant/agents/1471286047551844496`
- **Display Name**: `ADS Field Operations Assistant`
- **Status**: `ENABLED` (Published & Shared)

---

## ✅ Live Verification & Sample Queries

### 1. Operational Storm Dispatch Query
```bash
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://us-central1-aiplatform.googleapis.com/v1/projects/28305642840/locations/us-central1/reasoningEngines/1560162194715312128:streamQuery" \
  -d '{"class_method": "stream_query", "input": {"user_id": "incident_commander", "message": "What is the status of Richardson Highway at Thompson Pass, and are any plow units available for dispatch?"}}'
```

**Observed Response**:
> **Incident Summary**: Plow unit availability has been assessed for Thompson Pass corridor operations.  
> **Current Operational Status**: Two plow units are available for immediate dispatch:  
> - **PLOW-102** (Operator Sarah Jenkins, ID: OP-5118) — Status: `STANDBY_AVALANCHE_ZONE`, Sector: Thompson Pass / Richardson Highway, Fuel: 92%, Salt/Sand: 85%.  
> - **PLOW-105** (Operator Elena Rostova, ID: OP-6210) — Status: `STANDBY_DEPOT`, Sector: Anchorage Bowl, Fuel: 95%, Salt/Sand: 90%.  
> **Action Plan / Dispatch Directives**: Dispatch Unit PLOW-102 directly to Richardson Highway MP 18–45 under Priority 1 clearance schedule `[ADS-SOP-PLOW-101]`.

---

## 💻 Local Development & Testing

### 1. Launch Local Agent Playground
```bash
cd challenge-6-dept-of-snow
uv run adk web --port 8000 .
```
Navigate to `http://127.0.0.1:8000` and select `app` from the top navigation dropdown.

### 2. Run Headless Query
```bash
cd challenge-6-dept-of-snow
agents-cli run "Turnagain Pass has an avalanche danger rating of EXTREME. What action is required under ADS policy?"
```

### 3. Run Evaluation Suite
```bash
cd challenge-6-dept-of-snow
PROMPT_STYLE=detailed agents-cli eval run \
  --dataset tests/eval/datasets/storm-response-eval.json \
  --config tests/eval/eval_config.yaml
```
