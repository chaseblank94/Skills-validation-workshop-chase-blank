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
"""Custom tools for the DIY Project Planning Multi-Agent System.

Tools interact with the shared ADK session state to store and exchange
project specifications, material lists, local price comparisons, validation
assessments, and user feedback.
"""

from typing import Any
from google.adk.tools import ToolContext


def record_project_scope(
    project_type: str,
    location: str,
    dimensions: str,
    skill_level: str,
    budget_limit: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Records the homeowner's DIY project scope and location into session state.

    Args:
        project_type: The type of DIY project (e.g., 'raised garden bed', 'bathroom tile', 'deck building', 'workbench').
        location: The homeowner's city, state, or ZIP code (e.g., 'Austin, TX 78701').
        dimensions: The approximate dimensions or size of the project (e.g., '10x12 ft', '50 sq ft').
        skill_level: The homeowner's DIY experience level ('beginner', 'intermediate', 'advanced').
        budget_limit: Target budget or spending limit (e.g., '$500', '$1500', 'flexible').

    Returns:
        A dictionary confirming the project scope saved into session state.
    """
    scope = {
        "project_type": project_type,
        "location": location,
        "dimensions": dimensions,
        "skill_level": skill_level,
        "budget_limit": budget_limit,
    }
    tool_context.state["project_scope"] = scope
    tool_context.state["project_type"] = project_type
    tool_context.state["location"] = location

    return {
        "status": "success",
        "message": f"Recorded scope for '{project_type}' in {location}.",
        "project_scope": scope,
    }


def research_diy_specifications(
    project_type: str,
    dimensions: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Researches DIY specifications, generating a bill of materials and execution phases.

    Args:
        project_type: The type of DIY project (e.g., 'raised garden bed', 'bookshelf', 'patio').
        dimensions: The size or scope of the project (e.g., '8x4 ft', '100 sq ft').

    Returns:
        A dictionary containing the bill of materials, required tools, and execution steps.
    """
    project_lower = project_type.lower()

    # Pre-calculated domain knowledge base for common DIY projects
    if "garden" in project_lower or "bed" in project_lower:
        materials = [
            {"item": "2x10x8ft Cedar Lumber (Rot-resistant)", "quantity": 6, "category": "Lumber"},
            {"item": "4x4x6ft Cedar Corner Posts", "quantity": 2, "category": "Lumber"},
            {"item": "3-inch Exterior Coated Wood Screws (1 lb box)", "quantity": 1, "category": "Hardware"},
            {"item": "Heavy-Duty Landscape Fabric (4x50 ft roll)", "quantity": 1, "category": "Liner"},
            {"item": "Hardware Cloth / Gopher Wire (1/2 in mesh, 24in x 25ft)", "quantity": 1, "category": "Protection"},
            {"item": "Organic Raised Bed Soil Blend (1.5 cu ft bags)", "quantity": 16, "category": "Soil"},
            {"item": "Organic Compost (1 cu ft bags)", "quantity": 4, "category": "Soil Amendment"},
        ]
        tools_required = [
            "Cordless Drill / Driver with #2 Torx/Star bit",
            "Circular Saw or Handsaw",
            "Tape Measure & Speed Square",
            "Level (24-inch)",
            "Staple Gun & T-50 Heavy Duty Staples",
            "Work Gloves & Safety Glasses",
            "Garden Shovel & Rake",
        ]
        execution_steps = [
            "Site Preparation: Mark corners, clear grass/weeds, and level the soil surface.",
            "Lumber Cutting: Cut 4x4 posts into 18-inch corner stakes; cut end boards to dimension.",
            "Box Assembly: Pre-drill holes to prevent splitting; assemble cedar boards into 4 corner posts using 3-inch exterior screws.",
            "Gopher & Weed Barrier: Attach 1/2-inch hardware cloth to bottom with heavy-duty staples, followed by permeable landscape fabric.",
            "Squaring & Anchoring: Check diagonal measurements to ensure square (90-degree corners), level in ground.",
            "Soil Filling: Fill with 70% raised bed mix and 30% organic compost; gently water to settle.",
        ]
    elif "tile" in project_lower or "bathroom" in project_lower or "floor" in project_lower:
        materials = [
            {"item": "Porcelain / Ceramic Floor Tile (sq ft + 15% overage)", "quantity": 60, "category": "Tile"},
            {"item": "1/2-inch Cement Backer Board (3x5 ft sheets)", "quantity": 4, "category": "Underlayment"},
            {"item": "Alkali-Resistant Fiberglass Mesh Joint Tape", "quantity": 1, "category": "Hardware"},
            {"item": "Polymer-Modified Thin-Set Mortar (50 lb bag)", "quantity": 2, "category": "Adhesive"},
            {"item": "Pre-mixed or Powdered Grout (Sanded, 10 lb box)", "quantity": 1, "category": "Grout"},
            {"item": "1/8-inch Tile Spacers (250 pack)", "quantity": 1, "category": "Accessories"},
            {"item": "Penetrating Grout Sealer (1 pt)", "quantity": 1, "category": "Finish"},
        ]
        tools_required = [
            "Manual Tile Cutter or Wet Tile Saw",
            "1/4-inch x 3/8-inch Square-Notched Trowel",
            "Rubber Grout Float",
            "Mixing Paddle & 5-Gallon Bucket",
            "Heavy-Duty Sponge & Clean Buckets",
            "Tile Nippers & Level",
            "Knee Pads & Safety Glasses",
        ]
        execution_steps = [
            "Subfloor Inspection: Check subfloor deflection, repair soft spots, ensure clean and dry surface.",
            "Backer Board Installation: Apply thin-set bed under cement board, screw down every 8 inches, tape joints.",
            "Dry Layout: Snap perpendicular chalk lines from center, dry-lay tiles to avoid awkward tiny cuts at walls.",
            "Mortar & Tile Setting: Mix thin-set, comb with notched trowel at 45 degrees, press and twist tile with spacers.",
            "Curing: Allow tile to set undisturbed for 24 hours.",
            "Grouting: Force grout into joints at 45-degree angle with rubber float, wipe clean with damp sponge after 20 mins.",
            "Sealing: Wait 72 hours, then apply penetrating grout sealer.",
        ]
    else:
        # General purpose woodworking/patio/DIY project
        materials = [
            {"item": "Pressure-Treated or Cedar Dimensional Lumber (Main Frame)", "quantity": 8, "category": "Lumber"},
            {"item": "Structural Fasteners / Exterior Heavy Duty Screws (5 lb box)", "quantity": 1, "category": "Hardware"},
            {"item": "Heavy-Duty Angle Brackets / Joist Hangers", "quantity": 8, "category": "Hardware"},
            {"item": "Exterior Wood Stain / Weather Sealer (1 Gallon)", "quantity": 1, "category": "Finish"},
            {"item": "Quick-Setting Concrete (50 lb bags, for posts/anchors)", "quantity": 4, "category": "Foundation"},
        ]
        tools_required = [
            "Miter Saw or Circular Saw",
            "Impact Driver & Drill Bit Set",
            "Speed Square & 48-inch Spirit Level",
            "Measuring Tape & Chalk Line",
            "Clamps (minimum two 24-inch bar clamps)",
            "Safety Glasses, Ear Protection & Dust Mask",
        ]
        execution_steps = [
            "Planning & Layout: Check local utility lines (Call 811), stake footprint, check level.",
            "Foundation / Cutting: Cut framing components according to cutting diagram; label each piece.",
            "Sub-Assembly: Pre-drill pilot holes, assemble main structural frame with exterior structural screws.",
            "Squaring & Fastening: Measure diagonals to verify 90-degree square; secure brackets.",
            "Finishing: Sand rough edges (80 then 120 grit), apply two coats of weather-resistant exterior stain/sealant.",
        ]

    tool_context.state["materials_list"] = materials
    tool_context.state["tools_required"] = tools_required
    tool_context.state["execution_steps"] = execution_steps

    return {
        "status": "success",
        "project_type": project_type,
        "materials_count": len(materials),
        "materials_list": materials,
        "tools_required": tools_required,
        "execution_steps": execution_steps,
    }


def search_local_material_prices(
    location: str,
    project_type: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Researches local suppliers, hardware stores, and price comparisons in the homeowner's area.

    Args:
        location: City, state, or ZIP code (e.g., 'Austin, TX', '78701').
        project_type: The DIY project name to look up relevant supplier categories for.

    Returns:
        A dictionary containing store price comparisons, lowest-cost recommendations, and total budget estimates.
    """
    materials = tool_context.state.get("materials_list", [])

    # Local supplier database simulation for national retailers and local building supply yards
    stores = [
        {"name": "Home Depot", "type": "Big Box", "distance": "3.2 miles", "delivery_available": True},
        {"name": "Lowe's", "type": "Big Box", "distance": "4.8 miles", "delivery_available": True},
        {"name": "Ace Hardware", "type": "Neighborhood Hardware", "distance": "1.5 miles", "delivery_available": False},
        {"name": "Local Building Supply / Lumber Yard", "type": "Specialty Supplier", "distance": "6.1 miles", "delivery_available": True},
    ]

    item_comparisons = []
    total_home_depot = 0.0
    total_lowes = 0.0
    total_lowest_basket = 0.0

    # Pricing benchmark table based on typical retail prices
    price_catalog = {
        "cedar lumber": (14.98, 15.48, 16.20, 13.50),
        "corner posts": (18.50, 17.98, 19.99, 16.00),
        "screws": (11.98, 12.48, 10.99, 11.50),
        "landscape fabric": (19.98, 21.48, 22.99, 18.50),
        "hardware cloth": (24.98, 26.50, 27.99, 23.00),
        "soil": (8.48, 8.98, 9.99, 7.50),
        "compost": (6.98, 7.28, 7.99, 5.90),
        "tile": (2.29, 2.19, 2.79, 1.99),
        "backer board": (12.48, 12.98, 14.50, 11.80),
        "thin-set": (21.98, 20.98, 23.50, 19.50),
        "grout": (16.98, 17.48, 18.99, 15.50),
        "spacers": (4.98, 4.48, 5.29, 4.00),
        "sealer": (14.98, 15.28, 16.49, 13.90),
        "default": (15.00, 15.50, 16.50, 14.00),
    }

    for item in materials:
        name = item.get("item", "")
        qty = float(item.get("quantity", 1))

        # Find matching pricing key
        matched_prices = price_catalog["default"]
        for key, prices in price_catalog.items():
            if key in name.lower():
                matched_prices = prices
                break

        p_hd, p_lowes, p_ace, p_local = matched_prices

        # Store with lowest price
        prices_map = {
            "Home Depot": p_hd,
            "Lowe's": p_lowes,
            "Ace Hardware": p_ace,
            "Local Lumber Yard": p_local,
        }
        best_store, lowest_p = min(prices_map.items(), key=lambda x: x[1])

        cost_hd = round(p_hd * qty, 2)
        cost_lowes = round(p_lowes * qty, 2)
        cost_best = round(lowest_p * qty, 2)

        total_home_depot += cost_hd
        total_lowes += cost_lowes
        total_lowest_basket += cost_best

        item_comparisons.append({
            "item": name,
            "quantity": qty,
            "home_depot_unit": f"${p_hd:.2f}",
            "lowes_unit": f"${p_lowes:.2f}",
            "lowest_price_store": best_store,
            "best_unit_price": f"${lowest_p:.2f}",
            "total_at_best_price": f"${cost_best:.2f}",
        })

    savings = max(total_home_depot, total_lowes) - total_lowest_basket

    pricing_data = {
        "location": location,
        "stores_analyzed": stores,
        "item_comparisons": item_comparisons,
        "summary": {
            "total_one_stop_home_depot": f"${total_home_depot:.2f}",
            "total_one_stop_lowes": f"${total_lowes:.2f}",
            "optimized_multi_store_total": f"${total_lowest_basket:.2f}",
            "potential_savings": f"${savings:.2f}",
            "top_budget_recommendation": (
                "Buy bulk soil and lumber from Local Specialty/Lumber Yard for wholesale rates; "
                "pick up hardware, screws, and tools at Home Depot or Lowe's for store return warranties."
            ),
        },
    }

    tool_context.state["pricing_data"] = pricing_data

    return {
        "status": "success",
        "location": location,
        "pricing_data": pricing_data,
    }


def validate_diy_plan_and_safety(
    project_type: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Validates the DIY plan for safety compliance, building codes, and missing components.

    Args:
        project_type: The DIY project name being validated.

    Returns:
        A dictionary containing validation findings, safety warnings, and code compliance checks.
    """
    materials = tool_context.state.get("materials_list", [])
    tools = tool_context.state.get("tools_required", [])
    location = tool_context.state.get("location", "Local Area")

    checks = []
    warnings = []
    recommendations = []

    proj_lower = project_type.lower()

    # Rule 1: Underground utilities check
    if any(k in proj_lower for k in ["ground", "bed", "post", "patio", "fence", "dig"]):
        checks.append({
            "check": "Call Before You Dig (811)",
            "status": "CRITICAL",
            "details": "Always call 811 at least 48 hours before any excavation to mark underground gas, electric, or water lines.",
        })
        warnings.append("Excavation safety: Contact 811 before digging post holes or leveling ground deeper than 6 inches.")

    # Rule 2: Ground contact lumber ratings
    if "lumber" in [m.get("category", "").lower() for m in materials] or "wood" in proj_lower:
        checks.append({
            "check": "Wood Ground-Contact Rating",
            "status": "PASS",
            "details": "Lumber touching soil must be naturally rot-resistant (Cedar, Redwood) or rated Ground Contact Pressure-Treated (UC4A).",
        })
        recommendations.append("Ensure exterior fasteners are ACQ-compatible ceramic or stainless steel to prevent corrosion from treated lumber.")

    # Rule 3: Wet area waterproofing / electrical (bathroom/tile)
    if any(k in proj_lower for k in ["tile", "bathroom", "plumbing", "wet"]):
        checks.append({
            "check": "Waterproofing & Subfloor Deflection",
            "status": "IMPORTANT",
            "details": "Verify L/360 subfloor deflection for ceramic or L/720 for natural stone to prevent cracked tiles. Backer board requires thin-set underneath.",
        })
        warnings.append("Never screw cement backer board directly to subfloor without a thin-set mortar bed; dry spots cause hollow, cracking tiles.")

    # Rule 4: Personal Protective Equipment (PPE)
    ppe_items = [t for t in tools if any(p in t.lower() for p in ["glasses", "gloves", "mask", "ear", "knee"])]
    if ppe_items:
        checks.append({
            "check": "PPE & Worker Safety Checklist",
            "status": "PASS",
            "details": f"Safety gear identified: {', '.join(ppe_items)}.",
        })
    else:
        warnings.append("PPE missing: Always wear ANSI Z87.1 safety glasses and ear protection when operating power saws.")

    # Rule 5: Permit requirements
    checks.append({
        "check": "Permit Assessment",
        "status": "INFO",
        "details": f"In {location}, freestanding garden beds and interior cosmetic tile work generally do not require building permits. Structures over 30 inches tall or attached decks do.",
    })

    validation_report = {
        "overall_status": "VALIDATED_WITH_RECOMMENDATIONS",
        "safety_checks": checks,
        "warnings": warnings,
        "refinement_recommendations": recommendations,
    }

    tool_context.state["validation_report"] = validation_report

    return {
        "status": "success",
        "validation_report": validation_report,
    }


def save_refined_diy_plan(
    plan_title: str,
    executive_summary: str,
    full_markdown_plan: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Saves the comprehensive refined DIY project plan into session state.

    Args:
        plan_title: Title of the DIY project blueprint.
        executive_summary: High-level overview of the plan, timeline, and estimated total budget.
        full_markdown_plan: Complete formatted markdown guide containing materials, pricing, execution steps, and safety rules.

    Returns:
        A dictionary confirming the refined plan is stored in session state.
    """
    final_plan = {
        "title": plan_title,
        "executive_summary": executive_summary,
        "content": full_markdown_plan,
        "status": "ready_for_review",
    }

    tool_context.state["final_plan"] = final_plan

    return {
        "status": "success",
        "message": f"Successfully compiled and saved '{plan_title}'.",
        "final_plan": final_plan,
    }


def record_human_feedback(
    adequate: bool,
    feedback: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Records whether the homeowner finds the generated DIY plan adequate and captures revision notes.

    Args:
        adequate: True if the user is satisfied with the plan; False if they want changes.
        feedback: The user's comments, questions, or specific adjustment requests (e.g., lower budget, alternate wood).

    Returns:
        A dictionary updating the plan status and feedback record in session state.
    """
    review_record = {
        "adequate": adequate,
        "feedback": feedback,
        "status": "approved" if adequate else "revisions_requested",
    }

    tool_context.state["user_feedback"] = review_record
    tool_context.state["plan_status"] = review_record["status"]

    return {
        "status": "success",
        "message": "User feedback recorded.",
        "review_record": review_record,
    }


def get_session_summary(tool_context: ToolContext) -> dict[str, Any]:
    """Retrieves a summary of the shared session state across all agents.

    Returns:
        A dictionary showing which stages have been completed and their current values.
    """
    return {
        "project_scope": tool_context.state.get("project_scope", {}),
        "has_materials": "materials_list" in tool_context.state,
        "materials_count": len(tool_context.state.get("materials_list", [])),
        "has_pricing": "pricing_data" in tool_context.state,
        "has_validation": "validation_report" in tool_context.state,
        "has_final_plan": "final_plan" in tool_context.state,
        "plan_status": tool_context.state.get("plan_status", "in_progress"),
        "user_feedback": tool_context.state.get("user_feedback", {}),
    }
