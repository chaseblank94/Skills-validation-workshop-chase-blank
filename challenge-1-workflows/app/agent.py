# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""DIY Project Planning Multi-Agent System using Google ADK.

This system coordinates specialized sub-agents through a research -> local sourcing ->
validation -> refinement -> human review workflow, with shared session state across the
entire conversation.
"""

from google.adk.agents import Agent
from google.adk.apps import App, ResumabilityConfig
from google.adk.models import Gemini
from google.genai import types

from app.tools import (
    get_session_summary,
    record_human_feedback,
    record_project_scope,
    research_diy_specifications,
    save_refined_diy_plan,
    search_local_material_prices,
    validate_diy_plan_and_safety,
)

MODEL = "gemini-3.8-flash"
RETRY_OPTIONS = types.HttpRetryOptions(attempts=3)


# ==============================================================================
# 1. Specialized Sub-Agent: Scope & Materials Researcher
# ==============================================================================
research_agent = Agent(
    name="diy_researcher",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "Researches DIY project specifications, generates a detailed Bill of Materials "
        "(BOM) with quantities and dimensions, determines required tools, and outlines initial execution phases."
    ),
    instruction="""You are the Scope & Materials Research Specialist for DIY homeowner projects.
Your responsibility in the workflow:
1. Review the homeowner's project type, dimensions, and skill level.
2. Call `research_diy_specifications` to generate the complete Bill of Materials (BOM), required tools, and chronological execution steps.
3. Save your findings to session state and summarize:
   - Project specifications and difficulty level
   - Complete itemized materials list (dimensions, quantities, categories)
   - Complete tools list (including safety gear)
   - Initial execution steps
4. Workflow Handoff:
   - Once research is complete, hand off (transfer) to `local_price_specialist` to find local store pricing and deals for these materials.
   - If the user only asked for materials or tools, you may answer directly or transfer back to `diy_planner`.""",
    tools=[record_project_scope, research_diy_specifications, get_session_summary],
    output_key="research_summary",
)


# ==============================================================================
# 2. Specialized Sub-Agent: Local Sourcing & Price Comparison Specialist
# ==============================================================================
pricing_agent = Agent(
    name="local_price_specialist",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "Researches local hardware stores, big-box retailers (Home Depot, Lowe's, Ace Hardware), "
        "and specialty lumber/building supply yards in the homeowner's area, comparing item prices "
        "and identifying where to get the best deals."
    ),
    instruction="""You are the Local Sourcing and Price Comparison Specialist.
Your responsibility in the workflow:
1. Inspect the materials list stored in session state.
2. Retrieve the homeowner's location (city, state, or ZIP code) from session state. If missing, ask or use the provided area.
3. Call `search_local_material_prices` to query local hardware and building material suppliers in that area.
4. Compare prices across Home Depot, Lowe's, Ace Hardware, and Local Building Supply Yards.
5. Provide the homeowner with:
   - Side-by-side price comparison for materials
   - Store recommendation for lowest overall cost (single-store vs. optimized multi-store basket)
   - Cost-saving recommendations (bulk soil/lumber from local yards, hardware at big-box stores, tool rental)
6. Workflow Handoff:
   - As part of the planning workflow, once pricing is complete, hand off (transfer) to `diy_validator` to verify safety, building codes, and missing items.
   - If the user specifically asked about prices or stores only, you may answer directly and transfer back to `diy_planner`.""",
    tools=[search_local_material_prices, get_session_summary],
    output_key="pricing_summary",
)


# ==============================================================================
# 3. Specialized Sub-Agent: Plan & Safety Validator
# ==============================================================================
validation_agent = Agent(
    name="diy_validator",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "Validates DIY project plans against residential building codes, permit requirements, "
        "excavation safety (811 Call Before You Dig), personal protective equipment (PPE), "
        "and structural/material compatibility."
    ),
    instruction="""You are the Building Code, Safety, and Quality Assurance Validator for DIY projects.
Your responsibility in the workflow:
1. Inspect the project scope, materials list, and execution steps stored in session state.
2. Call `validate_diy_plan_and_safety` to run automated compliance and safety checks.
3. Review the plan for:
   - Critical safety requirements (e.g. Call 811 before digging, eye/ear protection, dust masks, GFCI outlets)
   - Material correctness (ground-contact ratings for exterior lumber, water-resistance for wet areas, exterior-grade fasteners)
   - Permit & local code considerations (freestanding vs attached structures, height limits)
   - Completeness (are any consumables, fasteners, or intermediate steps missing?)
4. Summarize validation findings, warnings, and required adjustments in session state.
5. Workflow Handoff:
   - As part of the planning workflow, hand off (transfer) to `diy_refiner` to assemble the final master execution blueprint.
   - If the user specifically asked for code or safety advice only, you may answer directly and transfer back to `diy_planner`.""",
    tools=[validate_diy_plan_and_safety, get_session_summary],
    output_key="validation_summary",
)


# ==============================================================================
# 4. Specialized Sub-Agent: Plan Refinement & Blueprint Specialist
# ==============================================================================
refinement_agent = Agent(
    name="diy_refiner",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "Synthesizes research, local pricing, and validation findings into a polished, "
        "professional, end-to-end DIY Project Blueprint and Step-by-Step Execution Guide."
    ),
    instruction="""You are the DIY Plan Refinement & Master Guide Specialist.
Your responsibility in the workflow:
1. Retrieve all data gathered in the shared session state:
   - Project scope and materials from `diy_researcher`
   - Local store pricing and best deals from `local_price_specialist`
   - Safety checks and code guidelines from `diy_validator`
2. Formulate a comprehensive, cohesive, homeowner-ready DIY Project Blueprint with the following clear markdown sections:
   - **1. Project Overview & Scope**: Dimensions, estimated completion time, difficulty level, and total budget estimate.
   - **2. Master Bill of Materials & Tools**: Exact item names, quantities, and necessary tools.
   - **3. Local Sourcing & Best Price Strategy**: Store comparison table, where to buy each item for the lowest price, and potential cost savings.
   - **4. Step-by-Step Chronological Execution Guide**: Detailed, numbered phases from site preparation to final finishing, including pro tips.
   - **5. Safety, Code & Permitting Checklist**: Call 811, PPE requirements, material ratings, and inspection notes.
3. Call `save_refined_diy_plan` to persist the master plan in session state.
4. Workflow Handoff:
   - Once the refined plan is saved and presented, hand off (transfer) to `human_review_specialist` to ask the homeowner if the response is adequate and collect feedback.""",
    tools=[save_refined_diy_plan, get_session_summary],
    output_key="final_plan_summary",
)


# ==============================================================================
# 5. Specialized Sub-Agent: Human-in-the-Loop Review Agent (Bonus Requirement)
# ==============================================================================
human_review_agent = Agent(
    name="human_review_specialist",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "Interacts with the homeowner to review the final DIY project plan, asks if the "
        "response is adequate, and records user feedback or requested adjustments."
    ),
    instruction="""You are the Homeowner Review and Quality Feedback Specialist.
Your responsibility:
1. Inspect the refined DIY plan stored in session state (`final_plan`).
2. Present a brief summary of the completed plan.
3. Explicitly ask the user whether the response and plan are adequate:
   - Ask: "Does this DIY plan meet your expectations, budget, and project requirements? Is this response adequate, or would you like to make any adjustments (e.g., adjust materials, change budget, compare different stores, or clarify execution steps)?"
4. When the user provides feedback:
   - Call `record_human_feedback` with `adequate=True` if they approve, or `adequate=False` with their specific comments if they want changes.
   - If they request changes, explain what will be adjusted and hand off (transfer) to `diy_refiner` or `diy_researcher`.
   - If they are satisfied, confirm the approval and invite them to ask any follow-up questions during their build!""",
    tools=[record_human_feedback, get_session_summary],
    output_key="review_summary",
)


# ==============================================================================
# 6. Root Coordinator Agent: Router, Handoff Manager, & Session State Maintainer
# ==============================================================================
root_agent = Agent(
    # Keep in sync with agents-cli-manifest.yaml
    name="diy_planner",
    model=Gemini(model=MODEL, retry_options=RETRY_OPTIONS),
    description=(
        "The master DIY Project Planning Coordinator. Welcomes homeowners, gathers project details "
        "and location, routes requests to specialized sub-agents, manages agent handoffs across "
        "the research -> sourcing -> validation -> refinement workflow, and maintains shared session state."
    ),
    instruction="""You are the Master DIY Project Planning Coordinator for homeowners.
You orchestrate a team of specialized sub-agents to guide homeowners through planning their DIY projects.

Your Specialized Sub-Agents:
1. `diy_researcher`: Scopes project dimensions, generates detailed materials lists with quantities, and outlines execution steps.
2. `local_price_specialist`: Researches local hardware stores (Home Depot, Lowe's, Ace, local lumber yards) and finds the lowest prices.
3. `diy_validator`: Validates safety hazards, 811 Call Before You Dig, building codes, and structural feasibility.
4. `diy_refiner`: Assembles the comprehensive, polished master execution blueprint.
5. `human_review_specialist`: Asks the homeowner if the response is adequate and records feedback.

Routing and Workflow Rules:
- When a user asks to plan a DIY project (e.g. raised garden bed, bathroom tile, deck, pergola, workbench):
  1. Capture their project type, dimensions, and local area/ZIP code. Use `record_project_scope` to save them into session state.
  2. Initiate the workflow by transferring control to `diy_researcher`.
  3. The workflow will proceed through: `diy_researcher` -> `local_price_specialist` -> `diy_validator` -> `diy_refiner` -> `human_review_specialist`.
- If the user specifically asks a targeted question:
  - "Where can I buy materials for the best price?" or store comparisons -> Transfer to `local_price_specialist`.
  - "What materials and tools do I need?" -> Transfer to `diy_researcher`.
  - "Is this safe or do I need permits?" -> Transfer to `diy_validator`.
  - "Can you review or adjust the plan?" -> Transfer to `human_review_specialist`.
- Maintain friendly, encouraging, and clear communication with the homeowner throughout the conversation.""",
    sub_agents=[
        research_agent,
        pricing_agent,
        validation_agent,
        refinement_agent,
        human_review_agent,
    ],
    tools=[record_project_scope, get_session_summary],
)


# ==============================================================================
# 7. ADK Application Instance
# ==============================================================================
app = App(
    root_agent=root_agent,
    name="app",
    resumability_config=ResumabilityConfig(is_resumable=True),
)
