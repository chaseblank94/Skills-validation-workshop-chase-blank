"""ADK Multi-Agent RAG System for Challenge 2.

Architecture (aligned with ADV Agent Dev Challenge 2 reference):
- Root Coordinator (diy_rag_coordinator): Routes homeowner DIY inquiries to specialist agent tools.
- Private RAG Sub-agent (building_code_specialist): Queries the BigQuery vector datastore of fictional building codes.
- Live Web Search Sub-agent (market_price_specialist): Grounds responses with real-time Google Search.
- Root uses AgentTool wrappers for specialists (avoiding built-in tool delegation limits).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

import google.auth
from google.adk.agents import LlmAgent
from google.adk.apps import App, ResumabilityConfig
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool

from .tools import search_building_codes_datastore
from .tools import search_market_prices

# 1. Environment and Project Configuration
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

try:
    _, default_project = google.auth.default()
    if default_project:
        os.environ.setdefault("GOOGLE_CLOUD_PROJECT", default_project)
except Exception:
    pass

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-02-1254d746efa8")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

USE_VERTEXAI = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "true")
os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["GOOGLE_CLOUD_LOCATION"] = LOCATION
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = USE_VERTEXAI

# 2. Private RAG Sub-agent (Fictional Building Codes in BigQuery)
building_code_agent = LlmAgent(
    name="building_code_specialist",
    model=MODEL,
    description="Answers homeowner questions using the private fictional residential building codes datastore.",
    instruction="""You are the Building Code Specialist for DIY homeowner projects.
Use search_building_codes_datastore to query private residential building codes.
Always cite specific Section IDs (e.g., FBC-DECK-101, FBC-RAIL-201), exact dimensions (footing depths, joist spans, baluster spacing), and compliance standards.
If the datastore does not contain the answer, say you could not find it in private building codes.
""",
    tools=[search_building_codes_datastore],
)

# 3. Live Web Search Sub-agent (Google Search Grounding)
market_price_agent = LlmAgent(
    name="market_price_specialist",
    model=MODEL,
    description="Answers homeowner questions using live Google Search for current retail prices and availability.",
    instruction="""You are the Live Market Price Specialist for DIY homeowner projects.
Use search_market_prices for up-to-date public information on material prices, store availability (Home Depot, Lowe's, Menards), and retail specifications.
Cite what you found succinctly with estimated prices per unit.
""",
    tools=[search_market_prices],
)

# 4. Root Router Agent (Routes using AgentTool wrappers)
root_agent = LlmAgent(
    name="diy_rag_coordinator",
    model=MODEL,
    description="Routes DIY homeowner questions to private datastore or live web search using specialist agent tools.",
    instruction="""You are the DIY RAG Coordinator assistant.
Use building_code_specialist for questions about internal or local building codes, permits, footing depth, joist spacing, or safety clearances.
Use market_price_specialist for current market prices, lumber costs, hardware availability, or when private building codes likely do not contain the answer.
If unsure, try building_code_specialist first, then market_price_specialist.
For questions requiring both building codes and price estimates, call both specialist tools and synthesize a complete, safety-first response.
""",
    sub_agents=[building_code_agent, market_price_agent],
    tools=[
        AgentTool(agent=building_code_agent),
        AgentTool(agent=market_price_agent),
    ],
)

app = App(
    name="app",
    root_agent=root_agent,
    resumability_config=ResumabilityConfig(is_resumable=True),
)
