"""Unit tests for Custom FastMCP Tools and Multi-Agent Hierarchy."""

import pytest
from app.custom_mcp_server import (
    calculate_deck_materials,
    calculate_concrete_slab,
    calculate_drywall_materials,
)
from app.agent import root_agent, custom_calc_agent, osm_routing_agent


def test_calculate_deck_materials():
    result = calculate_deck_materials(length_ft=12.0, width_ft=16.0)
    assert result["status"] == "success"
    assert result["project_type"] == "outdoor_deck"
    assert result["dimensions"]["area_sqft"] == 192.0
    assert result["dimensions"]["perimeter_ft"] == 56.0
    assert "support_posts_4x4_8ft" in result["bill_of_materials"]
    assert "concrete_bags_50lb" in result["bill_of_materials"]
    assert "deck_boards_5_4x6_16ft" in result["bill_of_materials"]
    assert result["bill_of_materials"]["support_posts_4x4_8ft"] > 0
    assert result["bill_of_materials"]["concrete_bags_50lb"] == result["bill_of_materials"]["support_posts_4x4_8ft"] * 2


def test_calculate_concrete_slab():
    result = calculate_concrete_slab(length_ft=10.0, width_ft=10.0, thickness_inches=4.0)
    assert result["status"] == "success"
    assert result["project_type"] == "concrete_slab"
    assert result["dimensions"]["area_sqft"] == 100.0
    assert result["volume_required"]["cubic_yards_with_waste"] > 1.0
    assert result["premix_bag_options"]["bags_80lb"] > 50
    assert result["premix_bag_options"]["bags_60lb"] > result["premix_bag_options"]["bags_80lb"]
    assert "gravel_base_cubic_yards" in result["sub_base_and_reinforcement"]


def test_calculate_drywall_materials():
    standard = calculate_drywall_materials(wall_length_ft=40.0, wall_height_ft=8.0, room_type="standard")
    assert standard["status"] == "success"
    assert standard["wall_dimensions"]["total_sqft"] == 320.0
    assert standard["material_specifications"]["sheets_4x8_count"] >= 10
    assert "Standard Gypsum" in standard["material_specifications"]["sheet_type"]

    bathroom = calculate_drywall_materials(wall_length_ft=20.0, wall_height_ft=8.0, room_type="bathroom")
    assert "Moisture-Resistant" in bathroom["material_specifications"]["sheet_type"]

    garage = calculate_drywall_materials(wall_length_ft=50.0, wall_height_ft=9.0, room_type="garage")
    assert "Fire-Rated" in garage["material_specifications"]["sheet_type"]


def test_agent_hierarchy_and_tools():
    assert root_agent.name == "mcp_coordinator"
    sub_agent_names = [sa.name for sa in root_agent.sub_agents]
    assert "custom_calculator_specialist" in sub_agent_names
    assert "osm_routing_specialist" in sub_agent_names

    tool_names = [t.name for t in root_agent.tools]
    assert "custom_calculator_specialist" in tool_names
    assert "osm_routing_specialist" in tool_names

    assert custom_calc_agent.name == "custom_calculator_specialist"
    assert len(custom_calc_agent.tools) == 1

    assert osm_routing_agent.name == "osm_routing_specialist"
    assert len(osm_routing_agent.tools) == 1
