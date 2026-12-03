# DIY Project Planning Multi-Agent System (Google ADK)

A specialized multi-agent system built with the **Google Agent Development Kit (ADK)** designed to guide homeowners through planning DIY home improvement projects.

The system gathers project vision and dimensions, executes an automated research → sourcing & pricing → validation → refinement workflow, maintains shared session state across the full conversation, and includes human-in-the-loop review to ensure homeowner satisfaction.

---

## 🎯 Architecture Overview

```
                               ┌─────────────────────────────────┐
                               │   Homeowner / User Request      │
                               └────────────────┬────────────────┘
                                                │
                                                ▼
                       ┌─────────────────────────────────────────────────┐
                       │          diy_planner (Root Coordinator)         │
                       │ - Welcome & project scoping                     │
                       │ - Manages agent handoffs & session state        │
                       │ - Dynamic query routing                         │
                       └──────────────┬────────────────────────┬─────────┘
                                      │                        │
               ┌──────────────────────┴───────┐                │
               │ (Full Planning Workflow)     │                │ (Targeted Queries)
               ▼                              ▼                ▼
     ┌─────────────────────┐        ┌─────────────────────┐
     │   diy_researcher    │ ─────► │local_price_specialist│
     │ - Scope & Dimensions│ Handoff│ - Store comparisons │
     │ - Itemized BOM      │        │ - Lowest unit price │
     │ - Tool list & steps │        │ - Multi-store basket│
     └─────────────────────┘        └──────────┬──────────┘
                                               │ Handoff
                                               ▼
     ┌─────────────────────┐        ┌─────────────────────┐
     │     diy_refiner     │ ◄───── │    diy_validator    │
     │ - Master Blueprint  │ Handoff│ - Building codes    │
     │ - 5-Section Guide   │        │ - Call 811 safety   │
     │ - Budget & Savings  │        │ - PPE & feasibility │
     └──────────┬──────────┘        └─────────────────────┘
                │ Handoff
                ▼
     ┌───────────────────────────────┐
     │    human_review_specialist    │
     │ - Executive summary review    │
     │ - "Is this response adequate?"│
     │ - Records feedback / revision │
     └───────────────────────────────┘
```

---

## 🤖 Specialized Sub-Agents

| Agent | Name | Role & Responsibility | Primary Tools | Output Key |
|---|---|---|---|---|
| **Root Coordinator** | `diy_planner` | Welcomes homeowner, captures location/dimensions, routes queries, manages handoffs, maintains session state. | `record_project_scope`, `get_session_summary` | Default |
| **Research Specialist** | `diy_researcher` | Analyzes project requirements, creates detailed Bill of Materials (BOM), required tools list, and initial execution phases. | `research_diy_specifications`, `record_project_scope`, `get_session_summary` | `research_summary` |
| **Sourcing & Pricing Specialist** | `local_price_specialist` | Queries local retailers (Home Depot, Lowe's, Ace Hardware, local lumber yards), finds lowest prices, and compares basket totals. | `search_local_material_prices`, `get_session_summary` | `pricing_summary` |
| **Safety & Code Validator** | `diy_validator` | Verifies building codes, permit guidelines, PPE requirements, material ratings (ground contact), and excavation safety (Call 811). | `validate_diy_plan_and_safety`, `get_session_summary` | `validation_summary` |
| **Plan Refiner** | `diy_refiner` | Synthesizes research, pricing, and safety notes into a professional 5-section master DIY execution blueprint. | `save_refined_diy_plan`, `get_session_summary` | `final_plan_summary` |
| **Human Review Specialist** | `human_review_specialist` | Presents the final plan, asks the user whether the response is adequate, and records user feedback into session state. | `record_human_feedback`, `get_session_summary` | `review_summary` |

---

## 💾 Shared Session State Flow

Data is continuously passed between sub-agents through the shared ADK `Session.state`:

```text
Turn 1: Homeowner Request
  ├── session.state["project_scope"]   <- diy_planner & diy_researcher
  ├── session.state["materials_list"]  <- diy_researcher
  ├── session.state["tools_required"]  <- diy_researcher
  ├── session.state["execution_steps"] <- diy_researcher
  │
  ├── session.state["pricing_data"]    <- local_price_specialist
  │     ├── stores_analyzed (Home Depot, Lowe's, Ace, Local Yard)
  │     ├── item_comparisons (lowest store & unit price per item)
  │     └── summary (one-stop vs optimized basket savings)
  │
  ├── session.state["validation_report"] <- diy_validator
  │     ├── safety_checks (Call 811, lumber ratings, PPE)
  │     └── warnings & code recommendations
  │
  └── session.state["final_plan"]      <- diy_refiner
        ├── title & executive summary
        ├── 5-section complete markdown guide
        └── status: ready_for_review

Turn 2: Human Input & Review
  └── session.state["user_feedback"]   <- human_review_specialist
        ├── adequate: True / False
        ├── feedback: "<homeowner comments>"
        └── status: "approved" / "revisions_requested"
```

---

## 🛠 Project Structure

```
challenge-1/
├── app/
│   ├── __init__.py            # Package initialization
│   ├── agent.py               # Root coordinator & specialized sub-agents
│   ├── fast_api_app.py        # FastAPI server & A2A endpoint setup
│   ├── tools.py               # Session state tools (research, pricing, safety, review)
│   └── app_utils/             # ADK service initializers
├── tests/
│   ├── unit/
│   │   ├── test_agent_structure.py  # Hierarchy, peer transfer & routing tests
│   │   ├── test_tools.py            # Tool execution & session state tests
│   │   └── test_dummy.py
│   └── integration/
│       ├── test_agent.py            # ADK streaming integration test
│       └── test_diy_workflow.py     # End-to-end multi-agent DIY planning test
├── .env                       # Local environment variables
├── agents-cli-manifest.yaml   # agents-cli project configuration
├── pyproject.toml             # Python dependencies (google-adk, fastapi, uv)
└── README.md                  # System documentation
```

---

## 🚀 Getting Started

### 1. Installation

Ensure Python 3.11+ and `uv` are installed:

```bash
# Sync virtual environment and dependencies
uv sync
```

### 2. Configure Environment

Ensure credentials and project settings in `.env`:

```bash
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=global
```

Or for Google AI Studio API key:
```bash
GEMINI_API_KEY=your-api-key
```

### 3. Run Tests

```bash
# Run unit tests
uv run pytest tests/unit

# Run end-to-end integration tests
uv run pytest tests/integration
```

### 4. Interactive Testing (CLI Playground or Web)

Launch the ADK web interface:

```bash
agents-cli playground
# Or using ADK CLI directly:
uv run adk web app
```
