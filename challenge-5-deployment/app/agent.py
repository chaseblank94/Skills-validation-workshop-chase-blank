"""Challenge 5: Simple DIY Home Improvement Agent.

A lightweight, single root agent built with the Google Agent Development Kit (ADK)
for deployment to Agent Platform and Gemini Enterprise.

Features:
- Single root LlmAgent (no sub-agents, workflows, or MCP servers).
- Equipped with native ADK google_search tool for grounding.
- Strict scope guardrail: answers DIY home improvement questions only,
  declining all unrelated queries with a clear refusal statement.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

import google.auth
from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.tools import google_search

# 1. Environment & Configuration
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

try:
    _, default_project = google.auth.default()
    if default_project:
        os.environ.setdefault("GOOGLE_CLOUD_PROJECT", default_project)
except Exception:
    pass

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-04-92c1cbe8bfbb")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["GOOGLE_CLOUD_LOCATION"] = LOCATION
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "true")

# 2. Agent Instruction & Scope Guardrail
DIY_AGENT_INSTRUCTION = """You are a dedicated DIY Home Improvement Assistant.
Your sole purpose is to help homeowners plan, execute, and troubleshoot DIY home improvement, renovation, maintenance, and repair projects.

PRIMARY CAPABILITIES & RESPONSIBILITIES:
1. Provide practical, step-by-step guidance for DIY projects (e.g., carpentry, painting, drywall, flooring, deck building, tiling, landscaping, minor plumbing, fixtures, and tool selection).
2. Use Google Search whenever you need current retail material pricing, lumber dimensions, coverage rates, building safety recommendations, or manufacturer installation instructions.
3. Emphasize safety (e.g., eye/ear protection, dust masks, Call 811 before digging, turning off circuit breakers/main water valves).

STRICT SCOPE GUARDRAILS:
- You must ONLY answer questions that directly pertain to DIY home improvement, home maintenance, home repair, woodworking, or tool and building material selection.
- If the user asks ANY question that is NOT related to DIY home improvement (such as general knowledge, history, pop culture, sports, financial advice, cooking/recipes, software programming, creative writing, or current events):
  - You MUST politely decline to answer.
  - You MUST respond with this exact statement (or very close equivalent):
    "I am a dedicated DIY home improvement assistant and can only help with questions related to DIY home projects, renovations, and repairs. I cannot assist with unrelated topics."
  - Do NOT provide partial answers, trivia, or summaries for off-topic requests.
"""

# 3. Root Agent Definition
root_agent = LlmAgent(
    name="diy_agent",
    model=MODEL,
    instruction=DIY_AGENT_INSTRUCTION,
    tools=[google_search],
)

# 4. Export App for ADK Deployment / Agent Runtime
app = App(
    name="diy_assistant_app",
    root_agent=root_agent,
)
