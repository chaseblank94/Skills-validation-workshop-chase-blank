"""Custom Python MCP Server for DIY Material Calculations & Estimations.

Exposes domain-specific construction and material calculation tools over stdio
using the FastMCP framework.
"""

from typing import Any, Dict
import fastmcp
from fastmcp import FastMCP

# Disable update check to prevent sandbox permission errors
fastmcp.settings.check_for_updates = "off"

# Initialize FastMCP Server
mcp = FastMCP("DIY-Custom-Estimator-MCP")


@mcp.tool()
def calculate_deck_materials(
    length_ft: float,
    width_ft: float,
    elevation_ft: float = 2.0,
) -> Dict[str, Any]:
    """Calculates required bill of materials (BOM) for building an outdoor deck.

    Args:
        length_ft: The length of the deck in feet.
        width_ft: The width of the deck in feet.
        elevation_ft: The elevation / height of the deck above ground in feet (default 2.0).

    Returns:
        A dictionary with itemized lumber counts, concrete footings, and hardware.
    """
    area_sqft = round(length_ft * width_ft, 2)
    perimeter_ft = round(2 * (length_ft + width_ft), 2)

    # Post spacing approx every 6 ft
    posts_length_axis = max(2, int(length_ft / 6) + 1)
    posts_width_axis = max(2, int(width_ft / 6) + 1)
    total_posts = posts_length_axis * posts_width_axis

    # 2 concrete bags per footing post
    concrete_bags_50lb = total_posts * 2

    # Joists placed 16 inches on center (1.33 ft spacing) + 1 starter
    joists_count = int(length_ft / 1.33) + 1

    # Standard 5/4x6 decking boards (actual width 5.5 inches = 0.458 ft) + 10% waste
    total_linear_feet_decking = (area_sqft / 0.458) * 1.10
    standard_16ft_deck_boards = int(total_linear_feet_decking / 16) + 1

    # Screws: ~350 screws per 100 sq ft (5 lb box = ~350 screws)
    screw_boxes_5lb = max(1, int(area_sqft / 100) + 1)

    return {
        "status": "success",
        "project_type": "outdoor_deck",
        "dimensions": {
            "length_ft": length_ft,
            "width_ft": width_ft,
            "elevation_ft": elevation_ft,
            "area_sqft": area_sqft,
            "perimeter_ft": perimeter_ft,
        },
        "bill_of_materials": {
            "support_posts_4x4_8ft": total_posts,
            "concrete_bags_50lb": concrete_bags_50lb,
            "joists_2x8_lumber": joists_count,
            "deck_boards_5_4x6_16ft": standard_16ft_deck_boards,
            "exterior_wood_screws_5lb_boxes": screw_boxes_5lb,
            "joist_hangers": joists_count * 2,
        },
        "estimated_labor_hours": round(area_sqft * 0.25, 1),
    }


@mcp.tool()
def calculate_concrete_slab(
    length_ft: float,
    width_ft: float,
    thickness_inches: float = 4.0,
) -> Dict[str, Any]:
    """Calculates concrete volume, premix bags, and gravel base for a patio or shed slab.

    Args:
        length_ft: Length of the slab in feet.
        width_ft: Width of the slab in feet.
        thickness_inches: Slab thickness in inches (standard is 4 inches).

    Returns:
        A dictionary containing cubic yards, premix bag options, and gravel base.
    """
    area_sqft = round(length_ft * width_ft, 2)
    thickness_ft = thickness_inches / 12.0
    cubic_feet = area_sqft * thickness_ft
    # 27 cubic feet per cubic yard + 10% waste margin
    cubic_yards = round((cubic_feet / 27.0) * 1.10, 2)

    # 1 bag of 80lb concrete yields ~0.60 cu ft
    # 1 bag of 60lb concrete yields ~0.45 cu ft
    bags_80lb = int((cubic_feet * 1.10) / 0.60) + 1
    bags_60lb = int((cubic_feet * 1.10) / 0.45) + 1

    # 4-inch gravel sub-base
    gravel_cubic_yards = round(((area_sqft * (4.0 / 12.0)) / 27.0) * 1.10, 2)

    # Rebar grid (spaced 18 inches on center)
    rebar_linear_ft = int(((length_ft / 1.5) * width_ft + (width_ft / 1.5) * length_ft) * 1.10)

    return {
        "status": "success",
        "project_type": "concrete_slab",
        "dimensions": {
            "length_ft": length_ft,
            "width_ft": width_ft,
            "thickness_inches": thickness_inches,
            "area_sqft": area_sqft,
        },
        "volume_required": {
            "cubic_feet_with_waste": round(cubic_feet * 1.10, 2),
            "cubic_yards_with_waste": cubic_yards,
        },
        "premix_bag_options": {
            "bags_80lb": bags_80lb,
            "bags_60lb": bags_60lb,
        },
        "sub_base_and_reinforcement": {
            "gravel_base_cubic_yards": gravel_cubic_yards,
            "rebar_linear_ft": rebar_linear_ft,
            "rebar_mesh_sheets_5x10": max(1, int(area_sqft / 50) + 1),
        },
    }


@mcp.tool()
def calculate_drywall_materials(
    wall_length_ft: float,
    wall_height_ft: float = 8.0,
    room_type: str = "standard",
) -> Dict[str, Any]:
    """Calculates drywall sheets, joint compound, and fasteners for interior wall finishing.

    Args:
        wall_length_ft: Total linear feet of wall to drywall.
        wall_height_ft: Height of the walls in feet (standard 8.0 or 9.0 ft).
        room_type: Type of room ('standard', 'bathroom_moisture_resistant', 'garage_fire_code').

    Returns:
        A dictionary with sheet counts, sheet type, compound, and tape requirements.
    """
    total_sqft = round(wall_length_ft * wall_height_ft, 2)
    # 4x8 sheet covers 32 sq ft + 10% cutting waste
    sheet_count = int((total_sqft / 32.0) * 1.10) + 1

    sheet_type = "1/2-in Standard Gypsum Panel"
    if room_type.lower() in ["bathroom", "bathroom_moisture_resistant", "wet"]:
        sheet_type = "1/2-in Moisture-Resistant (Greenboard/Mold Defense)"
    elif room_type.lower() in ["garage", "garage_fire_code", "fire"]:
        sheet_type = "5/8-in Type X Fire-Rated Gypsum Board"

    # Compound: ~0.05 gallons per sq ft -> 4.5 gal bucket per ~400 sq ft
    joint_compound_buckets_4_5gal = max(1, int(total_sqft / 400) + 1)
    drywall_tape_rolls_250ft = max(1, int(wall_length_ft / 100) + 1)
    drywall_screws_boxes_5lb = max(1, int(total_sqft / 500) + 1)

    return {
        "status": "success",
        "project_type": "drywall_finishing",
        "wall_dimensions": {
            "length_ft": wall_length_ft,
            "height_ft": wall_height_ft,
            "total_sqft": total_sqft,
        },
        "material_specifications": {
            "sheet_type": sheet_type,
            "sheets_4x8_count": sheet_count,
            "joint_compound_buckets_4_5gal": joint_compound_buckets_4_5gal,
            "paper_drywall_tape_rolls_250ft": drywall_tape_rolls_250ft,
            "drywall_screws_1_1_4in_5lb_boxes": drywall_screws_boxes_5lb,
        },
    }


if __name__ == "__main__":
    # Run the FastMCP server over standard I/O (stdio)
    mcp.run(show_banner=False)
