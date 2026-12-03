# Challenge 3: Multi-Agent System with Custom FastMCP and OpenStreetMap / OSRM Routing MCP

This project implements an advanced multi-agent system built on **Google Agent Development Kit (ADK)** and **Vertex AI** that integrates both a **Custom Python FastMCP Server** for construction calculations and an **OpenStreetMap (OSM) & OSRM Routing MCP Server** based on the [OSRM HTTP API Specification](https://project-osrm.org/docs/v26.6.1/http).

---

## 🎯 Architecture Overview

```mermaid
flowchart TD
    User["User / Homeowner Query"] --> Root["mcp_coordinator<br/>(Root Router Agent)"]
    
    subgraph MultiAgentSystem["ADK Multi-Agent System (app/agent.py)"]
        Root -->|"AgentTool Call"| CustomCalcAgent["custom_calculator_specialist<br/>(Custom MCP Sub-Agent)"]
        Root -->|"AgentTool Call"| OSMAgent["osm_routing_specialist<br/>(OSM & OSRM MCP Sub-Agent)"]
    end

    subgraph MCPServers["Model Context Protocol (MCP) Servers"]
        CustomCalcAgent -->|"Stdio McpToolset<br/>(python app/custom_mcp_server.py)"| CustomMCP["Custom Python FastMCP Server<br/>• calculate_deck_materials<br/>• calculate_concrete_slab<br/>• calculate_drywall_materials"]
        OSMAgent -->|"Stdio McpToolset<br/>(python app/osm_mcp_server.py)"| OSMMCP["OSM & OSRM Routing MCP Server<br/>• osm_geocode<br/>• osrm_route<br/>• osrm_distance_matrix<br/>• osm_search_nearby_suppliers"]
    end
```

---

## 🤖 Specialized Sub-Agents & MCP Servers

| Agent / Server | Type | Role & Responsibility | Transport & Tools |
|---|---|---|---|
| **Root Coordinator** (`mcp_coordinator`) | `LlmAgent` | Routes user inquiries between material estimation and location/OSRM routing, synthesizing composite answers. | `AgentTool(custom_calculator_specialist)`, `AgentTool(osm_routing_specialist)` |
| **Custom Calculations Sub-Agent** (`custom_calculator_specialist`) | `LlmAgent` | Computes itemized Bill of Materials (BOM), lumber cuts, concrete volume, and drywall sheets. | Stdio `McpToolset` connected to `app/custom_mcp_server.py` (`FastMCP`) |
| **OpenStreetMap & OSRM Sub-Agent** (`osm_routing_specialist`) | `LlmAgent` | Geocodes addresses, finds nearby suppliers, calculates driving routes, duration/ETA, and distance matrices via OSRM. | Stdio `McpToolset` connected to `app/osm_mcp_server.py` (`FastMCP` + OSRM HTTP API) |

---

## 🛠 Project Structure

```text
challenge-3-mcp/
├── app/
│   ├── __init__.py            # Package entrypoint exposing root_agent
│   ├── agent.py               # Root coordinator and sub-agents with McpToolset
│   ├── custom_mcp_server.py   # Standalone Python FastMCP server for calculations
│   └── osm_mcp_server.py      # Standalone Python FastMCP server for OSM & OSRM routing
├── tests/
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_custom_mcp.py # Unit tests for calculation tools
│   │   └── test_osm_mcp.py    # Unit tests for OSM & OSRM routing tools
│   └── integration/
│       ├── __init__.py
│       └── test_mcp_agent.py  # End-to-end tests for McpToolset discovery & routing
├── .env                       # Local environment variables
├── .env.example               # Template environment configuration
├── agents-cli-manifest.yaml   # agents-cli project manifest
├── pyproject.toml             # Python dependencies (google-adk[mcp], fastmcp)
└── README.md                  # System architecture and run instructions
```

---

## 🚀 Getting Started

### 1. Installation & Environment Configuration

Configure your `.env` with Google Cloud Vertex AI credentials:

```bash
# Vertex AI Configuration
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=global
```

*(No external API keys are required for OSM & OSRM tools — they utilize open-source endpoints per project-osrm.org HTTP API).*

### 2. Run Tests

Execute the full automated test suite covering calculation tools, OSM/OSRM geocoding/routing, and MCP toolset discovery:

```bash
# Run all 13 unit and integration tests
PYTHONPATH=challenge-3-mcp uv run python -m pytest challenge-3-mcp/tests -v
```

### 3. Run with agents-cli

```bash
cd challenge-3-mcp
agents-cli run "Calculate the materials needed for a 12x16 deck and find the nearest Home Depot to 94103 with driving route"
```
