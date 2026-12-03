"""Seed script to populate the fictional building codes datastore in BigQuery."""
import os
from dotenv import load_dotenv
from google import genai
from google.cloud import bigquery
from auth_helper import get_credentials

load_dotenv()

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-02-1254d746efa8")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
DATASET_ID = os.environ.get("BIGQUERY_DATASET", "fictional_building_codes")
TABLE_ID = os.environ.get("BIGQUERY_TABLE", "building_codes")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-004")

FICTIONAL_CODES = [
    {
        "code_id": "FBC-DECK-101",
        "category": "Deck Construction",
        "title": "Residential Deck Post Footing Depth and Diameter",
        "content": (
            "Section 101.1: All exterior residential deck support posts must be set on concrete footings extending "
            "at least 36 inches (914 mm) below finished grade or 6 inches below the local frost line, whichever is greater. "
            "Footing diameter must be a minimum of 12 inches for single-story tributary deck loads and 16 inches for two-story "
            "elevated decks. Posts must be mechanically anchored to footings with galvanized standoff brackets to prevent ground moisture contact."
        ),
        "applicable_projects": "Decks, Patios, Porches"
    },
    {
        "code_id": "FBC-DECK-102",
        "category": "Deck Construction",
        "title": "Deck Joist Spacing, Cantilever, and Fasteners",
        "content": (
            "Section 102.3: Deck floor joists using 2x8 Southern Yellow Pine #2 must not exceed 16 inches on-center spacing "
            "for perpendicular decking boards, or 12 inches on-center for diagonal (45 degree) decking patterns. "
            "Joist cantilevers may not exceed L/4 of the actual joist span. "
            "All structural framing fasteners must be hot-dipped galvanized (ASTM A153) or 316-grade stainless steel when "
            "in direct contact with ACQ or copper azole pressure-treated lumber."
        ),
        "applicable_projects": "Decks, Framing"
    },
    {
        "code_id": "FBC-RAIL-201",
        "category": "Guardrails and Handrails",
        "title": "Residential Deck and Stair Guardrail Height and Baluster Spacing",
        "content": (
            "Section 201.2: A protective guardrail system is mandatory for any deck, porch, or walking surface located "
            "more than 30 inches (762 mm) above adjacent grade at any point within 36 inches horizontally. "
            "Residential guardrails must measure a minimum of 36 inches in height measured vertically from the deck surface. "
            "Balusters or infill panels must be spaced such that a 4-inch (102 mm) sphere cannot pass through any opening. "
            "Handrails on stairs with 4 or more risers must be positioned between 34 and 38 inches above stair tread nosing."
        ),
        "applicable_projects": "Decks, Stairs, Porches, Balconies"
    },
    {
        "code_id": "FBC-ELEC-301",
        "category": "Electrical Safety",
        "title": "Exterior Outlets and GFCI Protection for Outdoor Living Spaces",
        "content": (
            "Section 301.4: All outdoor 15-amp and 20-amp 120-volt receptacles installed on residential decks, porches, "
            "and patios must have Ground-Fault Circuit-Interrupter (GFCI) protection and weather-resistant (WR) rating. "
            "Exterior receptacles in wet or damp locations must be installed in an extra-duty weatherproof while-in-use enclosure. "
            "At least one accessible exterior GFCI outlet is required adjacent to any residential deck larger than 20 sq ft."
        ),
        "applicable_projects": "Outdoor Electrical, Decks, Lighting"
    },
    {
        "code_id": "FBC-FIRE-401",
        "category": "Fire Separation",
        "title": "Residential Garage Fire Barrier and Drywall Specifications",
        "content": (
            "Section 401.1: The common wall separating an attached residential garage from the living residence must be protected "
            "with minimum 1/2-inch (12.7 mm) Type X gypsum board applied to the garage side. "
            "Garages beneath habitable living spaces must have ceilings protected by not less than 5/8-inch (15.9 mm) Type X gypsum board. "
            "All penetrations through the drywall membrane (pipes, conduits, HVAC ducts) must be sealed with listed fire-caulk (ASTM E814)."
        ),
        "applicable_projects": "Garage Remodel, Drywall, Additions"
    },
    {
        "code_id": "FBC-PLUMB-501",
        "category": "Plumbing and Drainage",
        "title": "Exterior Hose Bibbs and Backflow Prevention",
        "content": (
            "Section 501.2: All exterior sillcocks, hose bibbs, and hydrants serving residential structures must be equipped "
            "with an integrated vacuum breaker or backflow prevention device complying with ASSE 1019. "
            "In freezing climates, frost-free sillcocks with shutoff valves positioned inside the conditioned thermal envelope "
            "are mandatory to prevent winter pipe rupture."
        ),
        "applicable_projects": "Outdoor Plumbing, Irrigation, Hose Bibbs"
    }
]

def seed_database():
    creds = get_credentials()
    print(f"Connecting to Vertex AI in {LOCATION} for project {PROJECT_ID}...")
    genai_client = genai.Client(vertexai=True, project=PROJECT_ID, location=LOCATION, credentials=creds)
    bq_client = bigquery.Client(project=PROJECT_ID, credentials=creds)

    # 1. Compute embeddings for each fictional code
    print(f"Generating embeddings using {EMBEDDING_MODEL}...")
    texts = [f"{c['title']}: {c['content']}" for c in FICTIONAL_CODES]
    resp = genai_client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts
    )
    embeddings = [emb.values for emb in resp.embeddings]

    for item, emb in zip(FICTIONAL_CODES, embeddings):
        item["embedding"] = emb

    # 2. Create BigQuery table if not exists
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    schema = [
        bigquery.SchemaField("code_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("title", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("content", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("applicable_projects", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("embedding", "FLOAT64", mode="REPEATED"),
    ]
    
    table = bigquery.Table(table_ref, schema=schema)
    print(f"Creating or updating BigQuery table: {table_ref}...")
    bq_client.delete_table(table_ref, not_found_ok=True)
    bq_client.create_table(table)

    # 3. Insert rows into BigQuery
    print(f"Inserting {len(FICTIONAL_CODES)} building code records...")
    errors = bq_client.insert_rows_json(table_ref, FICTIONAL_CODES)
    if errors:
        raise RuntimeError(f"Failed to insert rows: {errors}")
    print("Successfully populated BigQuery building codes datastore!")

if __name__ == "__main__":
    seed_database()
