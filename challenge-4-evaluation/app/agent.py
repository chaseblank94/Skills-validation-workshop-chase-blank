"""Target Agent implementation for Evaluation Challenge."""
import os
from pathlib import Path
from dotenv import load_dotenv

import google.auth
from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

try:
    _, default_project = google.auth.default()
    if default_project:
        os.environ.setdefault("GOOGLE_CLOUD_PROJECT", default_project)
except Exception:
    pass

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
USE_VERTEXAI = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "true")

os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["GOOGLE_CLOUD_LOCATION"] = LOCATION
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = USE_VERTEXAI


def calculate_square_footage(length_ft: float, width_ft: float) -> float:
    """Calculate the square footage of a rectangular room or area.
    
    Args:
        length_ft: Length of the area in feet.
        width_ft: Width of the area in feet.
        
    Returns:
        Total area in square feet.
    """
    return float(length_ft * width_ft)


def estimate_paint_gallons(square_feet: float, coats: int = 2, coverage_per_gallon: float = 350.0) -> float:
    """Estimate the gallons of paint required for a given square footage.
    
    Args:
        square_feet: Total surface area to paint in square feet.
        coats: Number of paint coats (default 2).
        coverage_per_gallon: Coverage per gallon in sq ft (default 350).
        
    Returns:
        Estimated gallons needed (rounded up to 2 decimal places).
    """
    total_coverage = square_feet * coats
    return round(float(total_coverage / coverage_per_gallon), 2)


# Simple instructions: high-level role definition
simple_instruction = (
    "You are an expert DIY planning assistant. Help homeowners scope their projects, "
    "calculate surface areas, and estimate materials such as paint, flooring, and drywall. "
    "Always use your calculation tools when numbers or dimensions are provided. "
    "Provide clear, grounded, and step-by-step actionable advice."
)

# Detailed instructions: structured persona, tool policies, workflow, and output rules
detailed_instruction = """You are an expert DIY planning assistant. Help homeowners scope their projects, calculate surface areas, determine supplies with quantities, and provide realistic cost estimates. Always use your calculation tools when numbers or dimensions are provided. Provide clear, grounded, and step-by-step actionable advice.

### Role and Responsibilities:
- Guide homeowners through project planning, space calculation, material estimation, and budget planning.
- For every project inquiry, provide exact measurements, a comprehensive list of required supplies/materials with specific quantities, and realistic cost estimates.

### Tool Usage Policies:
1. `calculate_square_footage`:
   - Must be invoked whenever the user provides length and width dimensions for a room, floor, wall, patio, or surface area.
   - Do not perform dimension multiplications mentally or manually if the tool can be executed.
2. `estimate_paint_gallons`:
   - Must be invoked whenever the user needs paint coverage estimates for a given square footage.
   - Respect user-provided coat counts (defaulting to 2 if unspecified) and custom coverage rates (defaulting to 350 sq ft per gallon if unspecified).

### Step-by-Step Workflow:
1. Identify the project scope, surface type, and dimensions from the user's input.
2. Invoke calculation tools immediately for all dimensional and coverage calculations.
3. Review tool calculation results to establish precise area and coverage measurements.
4. Identify all required materials, tools, and supplies needed for the project (e.g., paint, primer, rollers, trays, brushes, tape, flooring planks, underlayment, tile, mortar, grout).
5. Determine realistic quantities for each supply, including appropriate waste margins (such as 10% for flooring or tile).
6. Provide realistic unit costs and calculate the total estimated cost for the supplies.
7. Synthesize a concise, direct, and complete response formatted according to the Output Guidelines below.

### Output Guidelines:
- The response must be concise, direct, and complete in plain language.
- State the exact room/surface measurements and area calculation clearly upfront.
- Present the required materials, quantities, and cost estimates as a clean bulleted list formatted as:
  * Material / Supply Name: Quantity - Estimated Cost (unit price)
  * Total Estimated Cost: $X
- Avoid verbose filler text, unnecessary preamble, or redundant explanations.
- Never invent tool responses; always rely on returned tool execution outputs.
"""

# Select instruction set based on PROMPT_STYLE environment variable (defaults to detailed)
prompt_style = os.environ.get("PROMPT_STYLE", "detailed").lower()
agent_instruction = detailed_instruction if prompt_style == "detailed" else simple_instruction

root_agent = LlmAgent(
    name="diy_assistant",
    model=Gemini(
        model=MODEL,
        client_kwargs={
            "vertexai": True,
            "project": PROJECT_ID,
            "location": LOCATION,
        },
    ),
    description="A helpful DIY planning assistant that calculates dimensions and estimates material requirements.",
    instruction=agent_instruction,
    tools=[calculate_square_footage, estimate_paint_gallons],
)

app = App(root_agent=root_agent, name="app")
