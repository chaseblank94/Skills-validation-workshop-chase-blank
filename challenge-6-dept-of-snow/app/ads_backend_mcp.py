"""ADS Backend FastMCP Server.

Exposes live plow fleet telemetry, dispatch actions, and road condition monitoring
over stdio using FastMCP.
"""

from typing import Any, Dict, List, Optional
import fastmcp
from fastmcp import FastMCP

# Disable update check to prevent sandbox permission errors
fastmcp.settings.check_for_updates = "off"

mcp = FastMCP("ADS-Backend-Telemetry-MCP")

# In-memory mock database representing live ADS operational backend systems
FLEET_DATABASE = {
    "PLOW-101": {
        "plow_id": "PLOW-101",
        "type": "Tandem Heavy V-Plow with Wing",
        "sector": "Seward Highway / Turnagain Arm",
        "current_milepost": 98.4,
        "status": "ACTIVE_PLOWING",
        "operator": "Dave Miller (ID: OP-4402)",
        "shift_hours_worked": 6.5,
        "fuel_percent": 78,
        "sand_salt_capacity_percent": 65,
        "last_sweep_timestamp": "12 minutes ago",
    },
    "PLOW-102": {
        "plow_id": "PLOW-102",
        "type": "Rotary Snow Blower",
        "sector": "Thompson Pass / Richardson Highway",
        "current_milepost": 26.1,
        "status": "STANDBY_AVALANCHE_ZONE",
        "operator": "Sarah Jenkins (ID: OP-5118)",
        "shift_hours_worked": 4.0,
        "fuel_percent": 92,
        "sand_salt_capacity_percent": 85,
        "last_sweep_timestamp": "28 minutes ago",
    },
    "PLOW-103": {
        "plow_id": "PLOW-103",
        "type": "Standard Tow Plow",
        "sector": "Glenn Highway / Palmer Corridor",
        "current_milepost": 34.0,
        "status": "ACTIVE_PLOWING",
        "operator": "Mark Stevens (ID: OP-3891)",
        "shift_hours_worked": 8.0,
        "fuel_percent": 55,
        "sand_salt_capacity_percent": 40,
        "last_sweep_timestamp": "15 minutes ago",
    },
    "PLOW-104": {
        "plow_id": "PLOW-104",
        "type": "Arctic Grader with Carbide Blade",
        "sector": "Dalton Highway / Atigun Pass",
        "current_milepost": 244.7,
        "status": "MAINTENANCE",
        "operator": "Unassigned",
        "shift_hours_worked": 0.0,
        "fuel_percent": 100,
        "sand_salt_capacity_percent": 100,
        "last_sweep_timestamp": "4 hours ago",
    },
    "PLOW-105": {
        "plow_id": "PLOW-105",
        "type": "Heavy Reversible Plow & Sand Spreader",
        "sector": "Anchorage Bowl / Hospital Arterial Zone",
        "current_milepost": 3.2,
        "status": "STANDBY_DEPOT",
        "operator": "Elena Rostova (ID: OP-6210)",
        "shift_hours_worked": 2.5,
        "fuel_percent": 95,
        "sand_salt_capacity_percent": 90,
        "last_sweep_timestamp": "45 minutes ago",
    },
}

ROADWAY_SECTORS = {
    "seward_highway": {
        "corridor_name": "Seward Highway (AK-1)",
        "priority_level": 1,
        "mileposts": "MP 0.0 (Seward) to MP 127.0 (Anchorage)",
        "current_status": "RESTRICTED_CHAIN_REQUIRED",
        "chain_control_level": "Level 2 (Chains Required for Commercial >10k lbs)",
        "active_avalanche_danger": "Considerable (Level 3)",
        "pavement_surface_temp_f": 12.0,
        "assigned_plows": ["PLOW-101"],
    },
    "thompson_pass": {
        "corridor_name": "Richardson Highway (AK-4) / Thompson Pass",
        "priority_level": 1,
        "mileposts": "MP 12.0 to MP 45.0 (Valdez to Tonsina)",
        "current_status": "EMERGENCY_CLOSED_AVALANCHE",
        "chain_control_level": "Level 2 (All Vehicles Prohibited)",
        "active_avalanche_danger": "Extreme (Level 5)",
        "pavement_surface_temp_f": -4.0,
        "assigned_plows": ["PLOW-102"],
    },
    "glenn_highway": {
        "corridor_name": "Glenn Highway (AK-1)",
        "priority_level": 1,
        "mileposts": "MP 0.0 (Anchorage) to MP 189.0 (Glennallen)",
        "current_status": "OPEN_HAZARDOUS_SNOWPACK",
        "chain_control_level": "Level 1 (Traction Tires Required)",
        "active_avalanche_danger": "Low (Level 1)",
        "pavement_surface_temp_f": 18.0,
        "assigned_plows": ["PLOW-103"],
    },
    "dalton_highway": {
        "corridor_name": "Dalton Highway (AK-11) / Atigun Pass",
        "priority_level": 1,
        "mileposts": "MP 0.0 (Livengood) to MP 414.0 (Deadhorse)",
        "current_status": "RESTRICTED_WHITEOUT_ADVISORY",
        "chain_control_level": "Level 2 (Mandatory Chains for Heavy Commercial)",
        "active_avalanche_danger": "High (Level 4)",
        "pavement_surface_temp_f": -18.0,
        "assigned_plows": ["PLOW-104"],
    },
    "anchorage_hospital_loop": {
        "corridor_name": "Providence / Alaska Native Medical Center Emergency Arterials",
        "priority_level": 1,
        "mileposts": "Tudor Rd, Bragaw St, 36th Ave",
        "current_status": "OPEN_CONTINUOUS_PLOWING",
        "chain_control_level": "Level 1 (Traction Tires Recommended)",
        "active_avalanche_danger": "None",
        "pavement_surface_temp_f": 22.0,
        "assigned_plows": ["PLOW-105"],
    },
}


@mcp.tool()
def get_plow_fleet_status(sector_filter: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve real-time telemetry, location, fuel, and status of ADS plow fleet units.

    Args:
        sector_filter: Optional corridor or sector name to filter units (e.g. 'Seward', 'Thompson Pass', 'Anchorage').

    Returns:
        A dictionary with active plow fleet units, statuses, shift hours, and capacities.
    """
    units = list(FLEET_DATABASE.values())
    if sector_filter:
        flt = sector_filter.lower()
        units = [u for u in units if flt in u["sector"].lower() or flt in u["plow_id"].lower()]

    return {
        "status": "success",
        "total_units_found": len(units),
        "fleet": units,
    }


@mcp.tool()
def dispatch_plow_unit(
    plow_id: str,
    target_corridor: str,
    target_milepost: float,
    priority_level: int,
    action_type: str = "SWEEP_AND_SAND",
) -> Dict[str, Any]:
    """Dispatch or reassign an ADS plow unit to an emergency corridor or route segment.

    Args:
        plow_id: ID of the plow unit (e.g. 'PLOW-101', 'PLOW-105').
        target_corridor: Target highway corridor or street segment.
        target_milepost: Target milepost or location marker.
        priority_level: Highway priority level (1 = Critical/Highway/Hospital, 2 = Arterial, 3 = Residential).
        action_type: Directive action ('SWEEP_AND_SAND', 'BLADE_SCRAPE', 'BLOW_AVALANCHE_SNOW', 'ESCORT_AMBULANCE').

    Returns:
        Dispatch confirmation with order ID, unit tracking, and assigned shift metrics.
    """
    unit = FLEET_DATABASE.get(plow_id.upper())
    if not unit:
        return {
            "status": "error",
            "message": f"Plow unit '{plow_id}' not found in active fleet registry.",
        }

    # Verify operator shift hours safety
    if unit["shift_hours_worked"] >= 12.0:
        return {
            "status": "rejected",
            "reason": (
                f"Operator {unit['operator']} has worked {unit['shift_hours_worked']} hours. "
                "Per ADS-SOP-SAFE-301, exceeding 12 hours without Incident Commander emergency waiver is prohibited."
            ),
        }

    # Update simulated unit state
    unit["status"] = "EN_ROUTE_DISPATCH"
    unit["sector"] = f"{target_corridor} (MP {target_milepost})"

    order_id = f"ADS-DISPATCH-{plow_id.upper()}-8821"
    return {
        "status": "confirmed",
        "dispatch_order_id": order_id,
        "plow_id": plow_id.upper(),
        "assigned_operator": unit["operator"],
        "target_corridor": target_corridor,
        "target_milepost": target_milepost,
        "priority_level": priority_level,
        "action_type": action_type,
        "fuel_remaining_percent": unit["fuel_percent"],
        "sand_salt_capacity_percent": unit["sand_salt_capacity_percent"],
        "directive": f"Unit {plow_id.upper()} dispatched to {target_corridor} MP {target_milepost} with Priority {priority_level} protocol.",
    }


@mcp.tool()
def get_road_conditions(corridor_key: Optional[str] = None) -> Dict[str, Any]:
    """Get authoritative road conditions, chain control status, pavement temperatures, and closures.

    Args:
        corridor_key: Specific corridor name ('seward_highway', 'thompson_pass', 'glenn_highway', 'dalton_highway', 'anchorage_hospital_loop').
                     If omitted, returns all major monitored corridors.

    Returns:
        A dictionary containing condition reports, avalanche ratings, and active restrictions.
    """
    if corridor_key and corridor_key.lower() in ROADWAY_SECTORS:
        data = {corridor_key.lower(): ROADWAY_SECTORS[corridor_key.lower()]}
    else:
        data = ROADWAY_SECTORS

    return {
        "status": "success",
        "source": "ADS Central Road Weather Information System (RWIS)",
        "corridors": data,
    }


if __name__ == "__main__":
    mcp.run(show_banner=False)
