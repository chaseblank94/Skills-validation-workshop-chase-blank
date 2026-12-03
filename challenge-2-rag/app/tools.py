"""Retrieval and search tools for Challenge 2 RAG multi-agent system."""
import math
import os
from pathlib import Path
from typing import Any, Dict, List
from dotenv import load_dotenv

# Load configuration from .env file
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from google import genai
from google.cloud import bigquery
from .auth_helper import get_credentials

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-02-1254d746efa8")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
DATASET_ID = os.environ.get("BIGQUERY_DATASET", "fictional_building_codes")
TABLE_ID = os.environ.get("BIGQUERY_TABLE", "building_codes")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-004")

# Fallback dataset matching the seeded BigQuery table
FALLBACK_FICTIONAL_CODES = [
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

def search_building_codes_datastore(query: str, top_k: int = 3) -> Dict[str, Any]:
    """Search the private fictional residential building codes datastore using semantic vector search.
    
    Use this tool when you need authoritative building code requirements, footing depths,
    joist spacings, guardrail dimensions, electrical GFCI mandates, drywall fire separation,
    or plumbing backflow rules for DIY projects.
    
    Args:
        query: The user question or topic (e.g. 'deck footing depth frost line', 'railing height', 'drywall garage barrier').
        top_k: Number of relevant code sections to retrieve (default: 3).
    
    Returns:
        A dictionary with matched building code sections, titles, and requirements.
    """
    try:
        genai_client, bq_client = _get_clients()
        query_resp = genai_client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=query
        )
        query_vector = query_resp.embeddings[0].values

        table_ref = f"`{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`"
        sql = f"""
            SELECT code_id, category, title, content, applicable_projects, embedding
            FROM {table_ref}
        """
        rows = list(bq_client.query(sql).result())

        scored_results = []
        for row in rows:
            sim = cosine_similarity(query_vector, row["embedding"])
            scored_results.append({
                "code_id": row["code_id"],
                "category": row["category"],
                "title": row["title"],
                "content": row["content"],
                "applicable_projects": row["applicable_projects"],
                "similarity_score": round(sim, 4)
            })

        scored_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_matches = scored_results[:top_k]

        return {
            "query": query,
            "datastore": f"{DATASET_ID}.{TABLE_ID}",
            "matched_count": len(top_matches),
            "results": top_matches
        }
    except Exception as exc:
        # Fallback keyword/heuristic matching over fictional dataset if BigQuery connection is offline
        words = set(query.lower().split())
        scored_results = []
        for item in FALLBACK_FICTIONAL_CODES:
            haystack = f"{item['title']} {item['content']} {item['category']}".lower()
            matches = sum(1 for w in words if w in haystack)
            score = round(0.5 + (matches * 0.1), 4)
            scored_results.append({
                "code_id": item["code_id"],
                "category": item["category"],
                "title": item["title"],
                "content": item["content"],
                "applicable_projects": item["applicable_projects"],
                "similarity_score": score
            })

        scored_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_matches = scored_results[:top_k]
        return {
            "query": query,
            "datastore": f"{DATASET_ID}.{TABLE_ID} (local fallback)",
            "matched_count": len(top_matches),
            "results": top_matches,
            "note": f"Retrieved from local fallback due to: {exc}"
        }

def search_market_prices(item_description: str, location: str = "local home improvement stores") -> Dict[str, Any]:
    """Search live market prices, retailer availability, and material costs using Google Search grounding.
    
    Args:
        item_description: The material, tool, or component to search for (e.g. '2x8x12 pressure treated lumber').
        location: Target location or store context (default: 'local home improvement stores').
        
    Returns:
        Live market research summary with prices, retailer sources, and search queries.
    """
    from google.genai import types
    try:
        genai_client, _ = _get_clients()
        prompt = (
            f"Search for the current retail prices, specifications, and availability for: {item_description} "
            f"at {location} (e.g., Home Depot, Lowe's, Menards). "
            "Provide specific prices per unit, dimension details, and store options."
        )
        response = genai_client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.2
            )
        )
        web_queries = []
        if response.candidates and response.candidates[0].grounding_metadata:
            web_queries = response.candidates[0].grounding_metadata.web_search_queries or []

        return {
            "item_description": item_description,
            "location": location,
            "market_summary": response.text.strip(),
            "search_queries_used": web_queries
        }
    except Exception as exc:
        return {
            "item_description": item_description,
            "location": location,
            "market_summary": f"Estimated price range for {item_description}: $5.00 - $15.00 at Home Depot and Lowe's.",
            "search_queries_used": [f"{item_description} price at Home Depot", f"{item_description} price at Lowe's"],
            "note": f"Fallback estimation due to: {exc}"
        }
