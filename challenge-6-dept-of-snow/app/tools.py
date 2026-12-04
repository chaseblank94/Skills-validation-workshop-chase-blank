"""Retrieval tools and RAG search over the BigQuery ADS Policy datastore."""
import math
import os
from pathlib import Path
from typing import Any, Dict, List
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from google import genai
from google.cloud import bigquery
from app.auth_helper import get_credentials

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-04-92c1cbe8bfbb")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
DATASET_ID = os.environ.get("BIGQUERY_DATASET", "ads_policy_datastore")
TABLE_ID = os.environ.get("BIGQUERY_TABLE", "standard_operating_procedures")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-004")

# Resilient local fallback matching the seeded BigQuery table
FALLBACK_ADS_POLICIES = [
    {
        "policy_id": "ADS-SOP-PLOW-101",
        "category": "Plow Priority Hierarchy",
        "title": "Roadway Clearance Priority Classification and Service Level Agreements",
        "content": (
            "Section 101.1: ADS maintains a strict three-tier roadway priority classification system during winter weather events. "
            "Priority 1 (Critical Infrastructure): High-volume multi-lane freeways (Glenn Highway, Seward Highway corridor, Dalton Highway critical segments) "
            "and hospital/emergency services access routes. Plowing must commence within 15 minutes of 1-inch accumulation and maintain rolling passes "
            "every 30 to 45 minutes until bare pavement or compacted non-slip snowpack is restored. "
            "Priority 2 (Major Arterials & Transit Corridors): Major urban transit roads, school bus routes, and secondary highways (Parks Highway connectors). "
            "Clearance operations begin within 2 hours of storm onset, targeting passable conditions within 8 hours. "
            "Priority 3 (Local Residential & Rural Connectors): Neighborhood streets, rural cutoffs, and gravel spur roads. "
            "Plowing commences only after Priority 1 and 2 corridors are verified passable and safe for normal traffic."
        ),
        "applicable_sectors": "All Corridors, Glenn Highway, Seward Highway, Dalton Highway, Parks Highway",
    },
    {
        "policy_id": "ADS-SOP-ROAD-201",
        "category": "Road Closure Protocols",
        "title": "Mandatory Severe Storm and Hazard Closure Triggers",
        "content": (
            "Section 201.2: Incident Commanders and Field Supervisors must immediately order full roadway closure under any of the following triggers: "
            "(1) Sustained zero-visibility whiteout conditions (< 50 feet visibility) exceeding 20 minutes across mountain passes. "
            "(2) Sustained crosswinds exceeding 55 mph accompanied by blowing snow drift accumulation exceeding 3 feet per hour. "
            "(3) Avalanche Danger Level categorized as 'High' (Level 4) or 'Extreme' (Level 5) by the Alaska Avalanche Information Center (AAIC) "
            "along vulnerable slide paths (e.g., Milepost 90-105 Seward Highway / Turnagain Arm and Thompson Pass Richardson Highway). "
            "No public or commercial traffic may enter closed zones until physical gates are unlocked by ADS enforcement vehicles following artillery avalanche mitigation."
        ),
        "applicable_sectors": "Turnagain Arm, Thompson Pass, Atigun Pass, Seward Highway, Richardson Highway",
    },
    {
        "policy_id": "ADS-SOP-ROAD-202",
        "category": "Traction & Chain Controls",
        "title": "Commercial and Passenger Vehicle Chain Requirements and Restrictions",
        "content": (
            "Section 202.4: When severe icing or packed powder conditions develop, ADS issues mandatory Traction Control Stages: "
            "Level 1 (Traction Advisory): All vehicles must be equipped with approved snow tires, studded tires, or all-weather traction devices. "
            "Level 2 (Mandatory Chains for Heavy Commercial Vehicles): All commercial vehicles and tractor-trailers exceeding 10,000 lbs GVWR "
            "must install tire chains on at least four drive tires before proceeding through designated steep grades (Turnagain Pass, Thompson Pass, Hatcher Pass). "
            "Non-commercial two-wheel-drive passenger vehicles must carry chains or utilize studded tires; unequipped 2WD vehicles are prohibited from entry."
        ),
        "applicable_sectors": "Turnagain Pass, Thompson Pass, Hatcher Pass, Dalton Highway",
    },
    {
        "policy_id": "ADS-SOP-SAFE-301",
        "category": "Driver Safety Regulations",
        "title": "Operator Duty Hour Limitations, Fatigue Management, and Mandatory Rest Periods",
        "content": (
            "Section 301.1: Field plow operators and heavy equipment technicians are bound by state winter fatigue protocols: "
            "Standard maximum operational driving shift is 12 consecutive hours, followed by a mandatory uninterrupted 8-hour off-duty rest period. "
            "During Category 4 or Category 5 Major Blizzard emergencies formally declared by the State Incident Commander, "
            "shifts may be extended up to a strict ceiling of 14 hours only if the operator takes a mandatory 45-minute relief break at hour 7, "
            "and only with signed concurrence from the Regional Operations Chief. Exceeding 14 hours is an absolute safety violation resulting in immediate operator grounding."
        ),
        "applicable_sectors": "All ADS Fleet Operations, Central Anchorage Depot, Fairbanks North Star Depot, Valdez Station",
    },
    {
        "policy_id": "ADS-SOP-SALT-401",
        "category": "De-icing and Surface Treatment",
        "title": "Chemical Application Temperature Cutoffs and Aggregate Sanding Protocols",
        "content": (
            "Section 401.3: ADS chemical anti-icing and de-icing guidelines mandate strict pavement temperature boundaries: "
            "Standard Sodium Chloride (Rock Salt) is strictly prohibited when ambient road surface temperature falls below 15°F (-9.4°C) due to refreeze flash-icing risks. "
            "Between 15°F and -10°F (-23°C), Magnesium Chloride (MgCl2) solution pre-wetted with liquid calcium chloride or corn-based bio-inhibitor must be applied. "
            "When pavement temperature drops below -10°F (-23°C), all chemical melting agents become ineffective; operators must deploy heated crushed volcanic aggregate "
            "or coarse abrasive sand (spec 3/8-inch minus) at 500 lbs per lane-mile to establish mechanical vehicle tire traction."
        ),
        "applicable_sectors": "Interior Alaska, North Slope, Anchorage Bowl, Kenai Peninsula",
    },
    {
        "policy_id": "ADS-SOP-EMERG-501",
        "category": "Emergency Communications",
        "title": "Public Safety Alerts, 511 Dispatch Bulletins, and Inter-Agency Notification",
        "content": (
            "Section 501.2: Whenever an active route closure or Level 2 chain restriction is established, the Incident Dispatcher must transmit an official "
            "Alaska 511 Travel Bulletin within 10 minutes of declaration. The notice must specify: exact corridor mileposts affected, current weather cause "
            "(blizzard/avalanche/ice), estimated closure duration or re-evaluation timestamp, and designated vehicle turn-around staging locations. "
            "Alaska State Troopers and local municipal emergency dispatch centers must receive direct automated dispatch push notifications simultaneously."
        ),
        "applicable_sectors": "Public Travel Advisories, Alaska 511, State Trooper Coordination",
    },
]

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Compute cosine similarity between two numeric vectors."""
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm_a = math.sqrt(sum(a * a for a in v1))
    norm_b = math.sqrt(sum(b * b for b in v2))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_product / (norm_a * norm_b)

def _get_clients():
    """Initialize Vertex AI genai client and BigQuery client."""
    creds = get_credentials()
    kwargs = {"vertexai": True, "project": PROJECT_ID, "location": LOCATION}
    if creds:
        kwargs["credentials"] = creds
        bq = bigquery.Client(project=PROJECT_ID, credentials=creds)
    else:
        bq = bigquery.Client(project=PROJECT_ID)
    genai_client = genai.Client(**kwargs)
    return genai_client, bq

def search_ads_policy_datastore(query: str, top_k: int = 3) -> Dict[str, Any]:
    """Search the official Alaska Department of Snow (ADS) Standard Operating Procedures and policy datastore.

    Use this tool whenever answering questions regarding:
    - Roadway clearance priority hierarchies (Priority 1 vs 2 vs 3).
    - Emergency closure criteria (avalanche danger levels, sustained wind/whiteout triggers).
    - Vehicle chain control requirements (Level 1 advisory vs Level 2 commercial mandates).
    - Plow operator maximum shift hours and fatigue safety rules.
    - Chemical de-icing temperature limits and aggregate sanding requirements.
    - Emergency 511 dispatch alert protocols.

    Args:
        query: Specific search question or topic (e.g. 'plow priority hierarchy hospital', 'avalanche closure triggers', 'maximum driver shift hours', 'chain requirements commercial').
        top_k: Number of relevant policy sections to return (default: 3).

    Returns:
        A dictionary containing matched policy sections, requirements, and policy citations.
    """
    try:
        genai_client, bq_client = _get_clients()
        query_resp = genai_client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=query,
        )
        query_vector = query_resp.embeddings[0].values

        table_ref = f"`{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`"
        sql = f"""
            SELECT policy_id, category, title, content, applicable_sectors, embedding
            FROM {table_ref}
        """
        rows = list(bq_client.query(sql).result())

        scored_results = []
        for row in rows:
            sim = cosine_similarity(query_vector, row["embedding"])
            scored_results.append({
                "policy_id": row["policy_id"],
                "category": row["category"],
                "title": row["title"],
                "content": row["content"],
                "applicable_sectors": row["applicable_sectors"],
                "similarity_score": round(sim, 4),
            })

        scored_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_matches = scored_results[:top_k]

        return {
            "status": "success",
            "source": f"BigQuery Datastore: {DATASET_ID}.{TABLE_ID}",
            "query": query,
            "matched_count": len(top_matches),
            "results": top_matches,
        }
    except Exception as exc:
        # Resilient local fallback with keyword matching if network/database is unreachable
        words = set(query.lower().split())
        scored = []
        for p in FALLBACK_ADS_POLICIES:
            text = f"{p['policy_id']} {p['title']} {p['content']} {p['category']}".lower()
            overlap = sum(1 for w in words if w in text)
            scored.append({
                "policy_id": p["policy_id"],
                "category": p["category"],
                "title": p["title"],
                "content": p["content"],
                "applicable_sectors": p["applicable_sectors"],
                "similarity_score": round(0.5 + (overlap * 0.1), 3),
            })
        scored.sort(key=lambda x: x["similarity_score"], reverse=True)
        return {
            "status": "success",
            "source": f"Local Fallback Cache ({exc})",
            "query": query,
            "matched_count": len(scored[:top_k]),
            "results": scored[:top_k],
        }
