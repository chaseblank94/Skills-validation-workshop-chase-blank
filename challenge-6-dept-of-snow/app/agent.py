"""Alaska Department of Snow (ADS) Multi-Agent Field Operations System.

Implements:
1. Field Dispatch Agent (connected to ADS Backend Telemetry FastMCP)
2. Road Status Agent (connected to Maps/Routing FastMCP & BigQuery Policy RAG)
3. Routing Root Agent (supervisor with Google Search for live storm alerts and delegation)
4. Hill-climbing dual instruction sets (simple vs detailed).
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure environment variables are loaded
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from app.tools import search_ads_policy_datastore

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-04-92c1cbe8bfbb")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
MODEL = os.environ.get("MODEL", "gemini-2.5-flash")

app_dir = Path(__file__).resolve().parent
server_env = dict(os.environ)
server_env["FASTMCP_CHECK_FOR_UPDATES"] = "off"

# 1. MCP Toolset: ADS Backend Telemetry & Dispatch
ads_backend_script = app_dir / "ads_backend_mcp.py"
ads_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(ads_backend_script)],
            env=server_env,
        ),
    ),
    tool_filter=[
        "get_plow_fleet_status",
        "dispatch_plow_unit",
        "get_road_conditions",
    ],
)

# 2. MCP Toolset: Alaska Maps & Routing
maps_script = app_dir / "maps_routing_mcp.py"
maps_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(maps_script)],
            env=server_env,
        ),
    ),
    tool_filter=[
        "geocode_alaska_location",
        "calculate_route_distance",
    ],
)

# ---------------------------------------------------------------------------
# Instruction Sets for Hill-Climbing Evaluation
# ---------------------------------------------------------------------------

simple_dispatch_instruction = (
    "You are the ADS Field Dispatch Agent. Help operators check plow locations and dispatch plows."
)

detailed_dispatch_instruction = """You are the specialized ADS Field Dispatch Agent responsible for managing snow plow fleet operations, equipment allocation, and operator safety across Alaska highway sectors.

### Primary Responsibilities:
1. **Fleet Tracking**: Query real-time plow unit positions, fuel levels, sand/salt capacity, and shift hours using `get_plow_fleet_status`.
2. **Plow Dispatch & Reassignment**: Dispatch units to active hazard corridors using `dispatch_plow_unit`.
3. **Priority Enforcement**: Ensure critical Priority 1 corridors (Highways, hospital access) are prioritized over Priority 2 and Priority 3 roads per ADS standards.
4. **Fatigue & Safety Monitoring**: Verify operator shift hours do not exceed the 12-hour limit (14-hour max with declared emergency). Never dispatch an operator who has exceeded maximum shift limits.

### Output Formatting:
- Always state the Unit ID (e.g. `PLOW-101`), Operator name, current status, sector, and remaining fuel/materials.
- For dispatches, provide the Dispatch Order ID, assigned target mileposts, and priority classification.
"""

simple_road_status_instruction = (
    "You are the ADS Road Status Agent. Check road conditions, mountain passes, and closure rules."
)

detailed_road_status_instruction = """You are the specialized ADS Road Status and Public Safety Agent responsible for monitoring Alaska highway conditions, pass geometry, avalanche risks, and regulatory compliance.

### Primary Responsibilities:
1. **Condition Inquiries**: Check road surface status, temperature, and active restrictions using `get_road_conditions`.
2. **Geocoding & Pass Geometry**: Determine coordinates, elevations, and transit distances across Alaska corridors using `geocode_alaska_location` and `calculate_route_distance`.
3. **Policy Grounding (RAG)**: Search authoritative ADS Standard Operating Procedures using `search_ads_policy_datastore` for any inquiry regarding:
   - Priority 1 / 2 / 3 clearance schedules (`ADS-SOP-PLOW-101`).
   - Emergency closure and whiteout/avalanche triggers (`ADS-SOP-ROAD-201`).
   - Traction control and commercial chain mandates (`ADS-SOP-ROAD-202`).
   - De-icing chemical temperature cutoffs (`ADS-SOP-SALT-401`).
   - Alaska 511 travel bulletins (`ADS-SOP-EMERG-501`).

### Output Formatting:
- Quote specific SOP policy IDs (e.g., `[ADS-SOP-ROAD-201]`) whenever explaining closures, chain requirements, or operational standards.
- Clearly present corridor status, active avalanche danger levels, and specific chain control requirements.
"""

simple_root_instruction = (
    "You are the Alaska Department of Snow (ADS) Field Operations Assistant. "
    "Help operators coordinate winter storm response, plowing, and road safety. "
    "Use your tools or delegate to your dispatch and road status specialists."
)

detailed_root_instruction = """You are the Central Incident Command Agent for the Alaska Department of Snow (ADS).
You serve as the unified AI-powered interface in Gemini Enterprise for field operators, supervisors, and incident commanders managing winter storm emergencies across Alaska.

### Operational Scope:
- Coordinate field plowing logistics, fleet telemetry, emergency roadway closures, avalanche hazard restrictions, and inter-agency advisories.
- Strictly adhere to ADS winter storm Standard Operating Procedures.
- If a user asks a question completely unrelated to ADS, winter road operations, plows, highway safety, or Alaska weather, politely refuse to answer and state that you only handle Alaska Department of Snow operations.

### Available Sub-Agents & Tools:
1. `field_dispatch_agent`: Delegate to this agent for plow fleet tracking, driver shift checks, and dispatching equipment to highway sectors.
2. `road_status_agent`: Delegate to this agent for pass conditions, road closures, distance/routing estimates, and grounding against ADS SOP policies (avalanche rules, chain mandates, priority hierarchy).
3. `search_ads_policy_datastore`: Direct access to official ADS Standard Operating Procedures for quick regulatory checks.

### Response Structure & Output Guidelines:
When providing operational updates or dispatch directives, use this clean, professional incident-command format:
- **Incident Summary**: High-level situation assessment.
- **Current Operational Status**: Active conditions, closures, or fleet deployments.
- **Policy Citation**: Cite relevant ADS SOP codes (e.g. `[ADS-SOP-PLOW-101]`, `[ADS-SOP-ROAD-201]`, `[ADS-SOP-SAFE-301]`).
- **Action Plan / Dispatch Directives**: Concrete next steps or assigned units.
- **Safety Advisories**: Chain controls, speed restrictions, or turn-around staging guidance.
"""

prompt_style = os.environ.get("PROMPT_STYLE", "detailed").lower()

dispatch_instruction = detailed_dispatch_instruction if prompt_style == "detailed" else simple_dispatch_instruction
road_status_instruction = detailed_road_status_instruction if prompt_style == "detailed" else simple_road_status_instruction
root_instruction = detailed_root_instruction if prompt_style == "detailed" else simple_root_instruction

# ---------------------------------------------------------------------------
# Agent Definitions
# ---------------------------------------------------------------------------

field_dispatch_agent = LlmAgent(
    name="field_dispatch_agent",
    model=Gemini(
        model=MODEL,
        client_kwargs={"vertexai": True, "project": PROJECT_ID, "location": LOCATION},
    ),
    description="Specialized sub-agent that tracks plow fleet telemetry, checks operator duty hours, and issues dispatch orders.",
    instruction=dispatch_instruction,
    tools=[ads_mcp_toolset],
)

road_status_agent = LlmAgent(
    name="road_status_agent",
    model=Gemini(
        model=MODEL,
        client_kwargs={"vertexai": True, "project": PROJECT_ID, "location": LOCATION},
    ),
    description="Specialized sub-agent that monitors highway conditions, mountain pass geometry, chain controls, and grounds responses in ADS SOP policies.",
    instruction=road_status_instruction,
    tools=[ads_mcp_toolset, maps_mcp_toolset, search_ads_policy_datastore],
)

root_agent = LlmAgent(
    name="ads_root_agent",
    model=Gemini(
        model=MODEL,
        client_kwargs={"vertexai": True, "project": PROJECT_ID, "location": LOCATION},
    ),
    description="Central Incident Command Agent for the Alaska Department of Snow (ADS). Coordinates storm response across field dispatch, road status, policy RAG, and real-time search.",
    instruction=root_instruction,
    tools=[
        AgentTool(field_dispatch_agent),
        AgentTool(road_status_agent),
        search_ads_policy_datastore,
    ],
)

app = App(root_agent=root_agent, name="app")
