"""Unit tests for OpenStreetMap & OSRM Routing MCP Tools."""

import pytest
from app.osm_mcp_server import (
    osm_geocode,
    osrm_route,
    osrm_distance_matrix,
    osm_search_nearby_suppliers,
)
from app.agent import root_agent, custom_calc_agent, osm_routing_agent


def test_osm_geocode():
    result = osm_geocode(query="94103", limit=2)
    assert result["status"] == "success"
    assert result["query"] == "94103"
    assert len(result["results"]) >= 1
    first = result["results"][0]
    assert "latitude" in first
    assert "longitude" in first
    assert isinstance(first["latitude"], float)
    assert isinstance(first["longitude"], float)


def test_osrm_route_driving():
    # San Francisco coordinates
    start_lon, start_lat = -122.4194, 37.7749
    end_lon, end_lat = -122.4089, 37.7699

    route = osrm_route(
        start_lon=start_lon,
        start_lat=start_lat,
        end_lon=end_lon,
        end_lat=end_lat,
        profile="driving",
        steps=True,
    )
    assert route["status"] == "success"
    assert route["profile"] == "driving"
    assert "summary" in route
    assert route["summary"]["distance_miles"] > 0
    assert route["summary"]["duration_minutes"] > 0
    assert "steps" in route
    assert len(route["steps"]) >= 1


def test_osrm_distance_matrix():
    origin_lon, origin_lat = -122.4194, 37.7749
    destinations = [
        {"name": "Home Depot", "longitude": -122.4044, "latitude": 37.7869},
        {"name": "Lowe's", "longitude": -122.4404, "latitude": 37.7569},
    ]

    matrix = osrm_distance_matrix(
        origin_lon=origin_lon,
        origin_lat=origin_lat,
        destinations=destinations,
        profile="driving",
    )
    assert matrix["status"] == "success"
    assert matrix["destinations_count"] == 2
    assert "closest_destination" in matrix
    assert matrix["closest_destination"]["duration_minutes"] <= matrix["ranked_destinations"][1]["duration_minutes"]


def test_osm_search_nearby_suppliers():
    suppliers = osm_search_nearby_suppliers(supplier_category="home_improvement", city_or_zip="94103")
    assert suppliers["status"] == "success"
    assert suppliers["suppliers_found"] >= 2
    first_supplier = suppliers["suppliers"][0]
    assert "name" in first_supplier
    assert "latitude" in first_supplier
    assert "longitude" in first_supplier
    assert "specialties" in first_supplier


def test_agent_hierarchy():
    assert root_agent.name == "mcp_coordinator"
    sub_agent_names = {sa.name for sa in root_agent.sub_agents}
    assert "custom_calculator_specialist" in sub_agent_names
    assert "osm_routing_specialist" in sub_agent_names

    tool_names = {t.name for t in root_agent.tools}
    assert "custom_calculator_specialist" in tool_names
    assert "osm_routing_specialist" in tool_names
