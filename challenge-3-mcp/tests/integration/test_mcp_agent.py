"""Integration tests for MCP Toolsets, Sub-Agents, and Root Coordinator Routing."""

import pytest
from app.agent import root_agent, custom_calc_agent, osm_routing_agent, custom_mcp_toolset, osm_mcp_toolset
from app.custom_mcp_server import calculate_deck_materials, calculate_concrete_slab, calculate_drywall_materials
from app.osm_mcp_server import osm_geocode, osrm_route, osrm_distance_matrix, osm_search_nearby_suppliers


@pytest.mark.asyncio
async def test_custom_mcp_toolset_discovery():
    """Validates that ADK McpToolset successfully connects to FastMCP and discovers all custom calculation tools."""
    tools = await custom_mcp_toolset.get_tools()
    assert len(tools) == 3
    tool_names = {t.name for t in tools}
    assert "calculate_deck_materials" in tool_names
    assert "calculate_concrete_slab" in tool_names
    assert "calculate_drywall_materials" in tool_names
    
    for tool in tools:
        assert tool.description is not None
        assert len(tool.description) > 10


@pytest.mark.asyncio
async def test_osm_mcp_toolset_discovery():
    """Validates that ADK McpToolset successfully connects to OSM/OSRM FastMCP and discovers all routing tools."""
    tools = await osm_mcp_toolset.get_tools()
    assert len(tools) == 4
    tool_names = {t.name for t in tools}
    assert "osm_geocode" in tool_names
    assert "osrm_route" in tool_names
    assert "osrm_distance_matrix" in tool_names
    assert "osm_search_nearby_suppliers" in tool_names

    for tool in tools:
        assert tool.description is not None
        assert len(tool.description) > 10


def test_custom_and_osm_tool_functions():
    """Validates that tools compute accurate engineering BOMs and OSRM routes."""
    deck_bom = calculate_deck_materials(length_ft=12.0, width_ft=16.0, elevation_ft=2.0)
    assert deck_bom["status"] == "success"
    assert deck_bom["bill_of_materials"]["support_posts_4x4_8ft"] == 9

    route = osrm_route(-122.4194, 37.7749, -122.4089, 37.7699, profile="driving")
    assert route["status"] == "success"
    assert route["summary"]["distance_miles"] > 0


def test_coordinator_agent_structure():
    """Validates the root coordinator configuration and agent tool wrapping."""
    assert root_agent.name == "mcp_coordinator"
    assert len(root_agent.sub_agents) == 2
    assert len(root_agent.tools) == 2
    
    sub_agent_names = {sa.name for sa in root_agent.sub_agents}
    assert "custom_calculator_specialist" in sub_agent_names
    assert "osm_routing_specialist" in sub_agent_names

    tool_names = {t.name for t in root_agent.tools}
    assert "custom_calculator_specialist" in tool_names
    assert "osm_routing_specialist" in tool_names
