"""Maps and Routing FastMCP Server for Alaska Corridors and Mountain Passes.

Provides geocoding, distance matrices, and mountain pass geometry checks.
"""

from typing import Any, Dict, List, Optional
import fastmcp
from fastmcp import FastMCP

fastmcp.settings.check_for_updates = "off"

mcp = FastMCP("Alaska-Maps-Routing-MCP")

# Geographic reference locations in Alaska
ALASKA_NODES = {
    "anchorage": {"lat": 61.2181, "lon": -149.9003, "elevation_ft": 102},
    "girdwood": {"lat": 60.9422, "lon": -149.1678, "elevation_ft": 150},
    "turnagain_pass": {"lat": 60.7925, "lon": -149.2086, "elevation_ft": 988},
    "seward": {"lat": 60.1042, "lon": -149.4422, "elevation_ft": 10},
    "palmer": {"lat": 61.5997, "lon": -149.1128, "elevation_ft": 230},
    "valdez": {"lat": 61.1308, "lon": -146.3483, "elevation_ft": 98},
    "thompson_pass": {"lat": 61.1297, "lon": -145.7381, "elevation_ft": 2805},
    "fairbanks": {"lat": 64.8378, "lon": -147.7164, "elevation_ft": 446},
    "atigun_pass": {"lat": 68.1294, "lon": -149.4819, "elevation_ft": 4739},
    "deadhorse": {"lat": 70.2002, "lon": -148.4597, "elevation_ft": 52},
}

CORRIDOR_DISTANCES = {
    ("anchorage", "girdwood"): {"distance_miles": 38.5, "typical_minutes": 45, "route": "Seward Highway (AK-1 South)"},
    ("anchorage", "seward"): {"distance_miles": 127.0, "typical_minutes": 140, "route": "Seward Highway (AK-1 / AK-9)"},
    ("anchorage", "palmer"): {"distance_miles": 42.0, "typical_minutes": 48, "route": "Glenn Highway (AK-1 North)"},
    ("valdez", "thompson_pass"): {"distance_miles": 26.5, "typical_minutes": 35, "route": "Richardson Highway (AK-4 North)"},
    ("fairbanks", "deadhorse"): {"distance_miles": 498.0, "typical_minutes": 660, "route": "Elliott Hwy to Dalton Hwy (AK-11)"},
}


@mcp.tool()
def geocode_alaska_location(location_name: str) -> Dict[str, Any]:
    """Look up coordinates, elevation, and key pass data for Alaska towns, passes, and depots.

    Args:
        location_name: Name of the town, pass, or facility (e.g. 'Thompson Pass', 'Turnagain Pass', 'Seward', 'Anchorage').

    Returns:
        Coordinates, elevation, and highway route identifier.
    """
    cleaned = location_name.lower().replace(" ", "_").replace("-", "_")
    matched_key = None
    for k in ALASKA_NODES:
        if k in cleaned or cleaned in k:
            matched_key = k
            break

    if matched_key:
        node = ALASKA_NODES[matched_key]
        return {
            "status": "success",
            "location": location_name,
            "matched_key": matched_key,
            "latitude": node["lat"],
            "longitude": node["lon"],
            "elevation_ft": node["elevation_ft"],
            "is_mountain_pass": node["elevation_ft"] > 900,
        }

    return {
        "status": "not_found",
        "message": f"Location '{location_name}' not found in standard ADS highway waypoint database.",
    }


@mcp.tool()
def calculate_route_distance(origin: str, destination: str) -> Dict[str, Any]:
    """Calculate distance, standard driving transit time, and mountain pass crossings between two points.

    Args:
        origin: Origin city or pass name.
        destination: Destination city or pass name.

    Returns:
        Distance in miles, estimated travel time, route highway name, and pass elevation hazards.
    """
    orig_clean = origin.lower().replace(" ", "_")
    dest_clean = destination.lower().replace(" ", "_")

    key1 = (orig_clean, dest_clean)
    key2 = (dest_clean, orig_clean)

    route_info = CORRIDOR_DISTANCES.get(key1) or CORRIDOR_DISTANCES.get(key2)

    if route_info:
        return {
            "status": "success",
            "origin": origin,
            "destination": destination,
            "distance_miles": route_info["distance_miles"],
            "estimated_minutes_clear": route_info["typical_minutes"],
            "estimated_minutes_severe_storm": int(route_info["typical_minutes"] * 2.2),
            "primary_corridor": route_info["route"],
            "high_avalanche_zone": "thompson" in str(route_info).lower() or "turnagain" in str(route_info).lower(),
        }

    return {
        "status": "estimated",
        "origin": origin,
        "destination": destination,
        "distance_miles": 85.0,
        "estimated_minutes_clear": 95,
        "estimated_minutes_severe_storm": 210,
        "primary_corridor": "Alaska State Highway Corridor",
        "high_avalanche_zone": True,
        "note": "Estimated based on average inter-depot distance.",
    }


if __name__ == "__main__":
    mcp.run(show_banner=False)
