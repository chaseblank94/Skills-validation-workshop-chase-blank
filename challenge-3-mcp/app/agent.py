"""ADK Multi-Agent MCP System for Challenge 3.

Architecture:
- Root Coordinator (mcp_coordinator): Routes homeowner DIY inquiries between custom calculations and OpenStreetMap / OSRM routing and supplier lookups.
- Custom Calculation Sub-Agent (custom_calculator_specialist): Connects via Stdio McpToolset to the FastMCP Python server (custom_mcp_server.py).
- OpenStreetMap / OSRM Sub-Agent (osm_routing_specialist): Connects via Stdio McpToolset to the OSM/OSRM FastMCP server (osm_mcp_server.py).
- Root Coordinator uses AgentTool wrappers around both specialist sub-agents for deterministic routing.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

import google.auth
from google.adk.agents import LlmAgent
from google.adk.apps import App, ResumabilityConfig
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# 1. Environment & Project Configuration
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

try:
    _, default_project = google.auth.default()
    if default_project:
        os.environ.setdefault("GOOGLE_CLOUD_PROJECT", default_project)
except Exception:
    pass

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "genai-development-sprint")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
USE_VERTEXAI = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "true")

os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["GOOGLE_CLOUD_LOCATION"] = LOCATION
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = USE_VERTEXAI

app_dir = Path(__file__).resolve().parent

# 2. Configure Custom Calculation MCP Toolset
custom_server_script = app_dir / "custom_mcp_server.py"

server_env = dict(os.environ)
server_env["FASTMCP_CHECK_FOR_UPDATES"] = "off"

custom_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(custom_server_script)],
            env=server_env,
        ),
    ),
    tool_filter=[
        "calculate_deck_materials",
        "calculate_concrete_slab",
        "calculate_drywall_materials",
    ],
)

# 3. Configure OpenStreetMap (OSM) & OSRM Routing MCP Toolset
osm_server_script = app_dir / "osm_mcp_server.py"

osm_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(osm_server_script)],
            env=server_env,
        ),
    ),
    tool_filter=[
        "osm_geocode",
        "osrm_route",
        "osrm_distance_matrix",
        "osm_search_nearby_suppliers",
    ],
)

# 4. Custom Calculations Sub-Agent
custom_calc_agent = LlmAgent(
    name="custom_calculator_specialist",
    model=MODEL,
    description="Calculates exact material quantities, Bill of Materials (BOM), and dimension specs for DIY decks, concrete slabs, and drywall projects using the Custom MCP Server.",
    instruction="""You are the Custom Construction & Estimating Specialist.
You have access to specialized estimation tools via the Custom MCP Server:
- `calculate_deck_materials`: Computes itemized lumber, concrete footing bags, joists, and screws for outdoor decks.
- `calculate_concrete_slab`: Computes cubic yards, premix bag counts (60lb/80lb), gravel sub-base, and rebar for patios and slabs.
- `calculate_drywall_materials`: Computes 4x8 sheet counts, moisture/fire ratings, joint compound buckets, and tape for drywall finishing.

Always use these tools to provide precise, structured material estimates and labor hour projections.
""",
    tools=[custom_mcp_toolset],
)

# 5. OpenStreetMap & OSRM Routing Sub-Agent
osm_routing_agent = LlmAgent(
    name="osm_routing_specialist",
    model=MODEL,
    description="Finds nearby hardware stores, geocodes addresses, calculates OSRM driving routes, ETA, and distance matrices using OpenStreetMap & OSRM MCP.",
    instruction="""You are the OpenStreetMap (OSM) & OSRM Routing Specialist.
You have access to OpenStreetMap and OSRM tools via the OSM MCP Server:
- `osm_search_nearby_suppliers`: Finds local retailers, lumber yards, and home centers for a postal code or city.
- `osm_geocode`: Converts place names, stores, or addresses into latitude/longitude coordinates.
- `osrm_route`: Calculates driving/cycling/walking routes, total distance (miles/km), ETA (duration in minutes), and step-by-step maneuvers.
- `osrm_distance_matrix`: Computes multi-destination travel matrices to rank and identify the nearest suppliers.

Provide accurate store locations, travel distances, and routing directions to help homeowners plan pickups and deliveries.
""",
    tools=[osm_mcp_toolset],
)

# 6. Root Coordinator Agent (Routes using AgentTool wrappers)
root_agent = LlmAgent(
    name="mcp_coordinator",
    model=MODEL,
    description="Routes homeowner DIY questions to custom construction calculations or OpenStreetMap/OSRM routing services using specialist agent tools.",
    instruction="""You are the Master DIY MCP Coordinator assistant.
Your goal is to answer homeowner and contractor questions by coordinating specialist tools:

1. Use `custom_calculator_specialist` for:
   - Calculating building materials, lumber dimensions, deck framing, concrete yardage/bags, and drywall sheets.
   - Producing structured Bill of Materials (BOM) for DIY projects.

2. Use `osm_routing_specialist` for:
   - Finding nearby home improvement retailers (Home Depot, Lowe's, local lumber yards).
   - Looking up store addresses, coordinates, geocoding postal codes, OSRM driving routes, and distance/travel time.

3. For composite inquiries (e.g., "Calculate materials for a 12x16 deck and find the nearest Home Depot to 94103"):
   - Call both specialist tools.
   - Synthesize the results into a cohesive, organized, step-by-step DIY project summary with both the material breakdown and supplier routing details.
""",
    sub_agents=[custom_calc_agent, osm_routing_agent],
    tools=[
        AgentTool(agent=custom_calc_agent),
        AgentTool(agent=osm_routing_agent),
    ],
)

app = App(
    name="app",
    root_agent=root_agent,
    resumability_config=ResumabilityConfig(is_resumable=True),
)
