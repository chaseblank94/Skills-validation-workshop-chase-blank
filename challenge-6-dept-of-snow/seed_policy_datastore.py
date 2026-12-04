"""Seed script to populate the fictional ADS Policy and Standard Operating Procedures datastore in BigQuery."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

from google import genai
from google.cloud import bigquery
from app.auth_helper import get_credentials

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-04-92c1cbe8bfbb")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
DATASET_ID = os.environ.get("BIGQUERY_DATASET", "ads_policy_datastore")
TABLE_ID = os.environ.get("BIGQUERY_TABLE", "standard_operating_procedures")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-004")

FICTIONAL_POLICIES = [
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
        "applicable_sectors": "All Corridors, Glenn Highway, Seward Highway, Dalton Highway, Parks Highway"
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
        "applicable_sectors": "Turnagain Arm, Thompson Pass, Atigun Pass, Seward Highway, Richardson Highway"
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
        "applicable_sectors": "Turnagain Pass, Thompson Pass, Hatcher Pass, Dalton Highway"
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
        "applicable_sectors": "All ADS Fleet Operations, Central Anchorage Depot, Fairbanks North Star Depot, Valdez Station"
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
        "applicable_sectors": "Interior Alaska, North Slope, Anchorage Bowl, Kenai Peninsula"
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
        "applicable_sectors": "Public Travel Advisories, Alaska 511, State Trooper Coordination"
    }
]

def seed_database():
    creds = get_credentials()
    print(f"Connecting to Vertex AI in {LOCATION} for project {PROJECT_ID}...")
    genai_client = genai.Client(vertexai=True, project=PROJECT_ID, location=LOCATION, credentials=creds)
    bq_client = bigquery.Client(project=PROJECT_ID, credentials=creds)

    # 1. Compute embeddings for each fictional policy
    print(f"Generating embeddings using {EMBEDDING_MODEL}...")
    texts = [f"{c['title']}: {c['content']}" for c in FICTIONAL_POLICIES]
    resp = genai_client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts
    )
    embeddings = [emb.values for emb in resp.embeddings]

    for item, emb in zip(FICTIONAL_POLICIES, embeddings):
        item["embedding"] = emb

    # 2. Create BigQuery dataset if not exists
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US" # match multi-region US or us-central1
    try:
        bq_client.create_dataset(dataset, exists_ok=True)
        print(f"Dataset {dataset_ref} confirmed.")
    except Exception as e:
        print(f"Dataset notice: {e}")

    # 3. Create BigQuery table
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    schema = [
        bigquery.SchemaField("policy_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("title", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("content", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("applicable_sectors", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("embedding", "FLOAT64", mode="REPEATED"),
    ]
    
    table = bigquery.Table(table_ref, schema=schema)
    print(f"Creating or replacing BigQuery table: {table_ref}...")
    bq_client.delete_table(table_ref, not_found_ok=True)
    bq_client.create_table(table)

    # 4. Insert rows into BigQuery
    print(f"Inserting {len(FICTIONAL_POLICIES)} ADS SOP policy records...")
    errors = bq_client.insert_rows_json(table_ref, FICTIONAL_POLICIES)
    if errors:
        raise RuntimeError(f"Failed to insert rows: {errors}")
    print("Successfully populated BigQuery ADS Policy and Procedures datastore!")

if __name__ == "__main__":
    seed_database()
