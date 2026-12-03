# Challenge 2: Multi-Agent RAG System with Building Codes & Google Search Grounding

This project implements a multi-agent system built on **Google Agent Development Kit (ADK)** and **Vertex AI** with two complementary grounding tools, following the reference design pattern from the Advanced Agent Development curriculum:

1. **Private RAG Datastore Sub-agent (`building_code_specialist`)**:
   - Queries a Google Cloud BigQuery vector datastore populated with fictional residential building codes (`fictional_building_codes.building_codes`).
   - Retrieves authoritative residential standards: deck post footing depth below frost line (36 inches), joist spans and cantilevers, guardrail heights (36 inches) and baluster spacing (4-inch sphere), exterior GFCI outlets, and garage drywall fire barriers.
2. **Live Web Search Sub-agent (`market_price_specialist`)**:
   - Grounded with ADK's native `google_search` tool to retrieve real-time retail prices, lumber dimensions, concrete bag costs, and store inventory (Home Depot, Lowe's, Menards).
3. **Root Router Agent (`diy_rag_coordinator`)**:
   - Routes homeowner questions using `AgentTool` wrappers around both specialist sub-agents (following the reference repository pattern to eliminate built-in tool delegation limits and autonomous transfer loops).

---

## Architecture Diagram

```mermaid
flowchart TD
    User["Homeowner DIY Question"] --> Root["diy_rag_coordinator<br/>(Root Agent Router)"]
    Root -->|"AgentTool Call"| CodeSpecialist["building_code_specialist<br/>(Private RAG Sub-Agent)"]
    Root -->|"AgentTool Call"| PriceSpecialist["market_price_specialist<br/>(Live Search Sub-Agent)"]
    CodeSpecialist -->|"Semantic Retrieval"| BQ["Google Cloud BigQuery<br/>(fictional_building_codes.building_codes)"]
    PriceSpecialist -->|"Grounding"| GoogleSearch["ADK google_search<br/>(Live Retail Pricing & Availability)"]
```

---

## Key Refactoring Highlights (Aligned with Reference Repo)

1. **Clean Root Router Architecture with `AgentTool`**:
   - Instead of fragile peer-to-peer autonomous handoffs (`TransferToAgent`), the root coordinator wraps both sub-agents with `AgentTool(agent=...)` just like the reference solution (`aurora_bay_chat`).
   - This provides deterministic, direct routing where the coordinator can seamlessly query either specialist or both, synthesizing composite answers without transfer deadlocks.
2. **Native ADK Google Search Tool**:
   - Sub-agent `market_price_specialist` directly utilizes ADK's native `google_search` tool (`from google.adk.tools import google_search`).
3. **De-duplicated Single Source of Truth**:
   - Agent logic lives cleanly inside the packaged application folder (`app/agent.py`, `app/tools.py`, `app/auth_helper.py`), matching `agents-cli-manifest.yaml` (`agent_directory: 'app'`).
   - Top-level files forward to `app` modules so CLI tools, testing scripts, and `agents-cli` work interchangeably without diverging code.
4. **Resilient Credentials & Retrieval**:
   - `auth_helper.py` attempts standard Application Default Credentials (ADC) first, falling back to `gcloud auth print-access-token` only if needed, with graceful offline handling.

---

## File Structure

- `app/agent.py`: Multi-agent definition with `diy_rag_coordinator`, `building_code_specialist`, and `market_price_specialist`.
- `app/tools.py`: Semantic retrieval over BigQuery fictional building codes datastore.
- `app/auth_helper.py`: Safe OAuth2 credential helper.
- `seed_datastore.py`: Seed script populating the BigQuery datastore with fictional residential building codes and embeddings.
- `chat.py`: Interactive CLI to test multi-turn conversations with the multi-agent system.
- `tests/test_rag_system.py`: Unit tests validating agent hierarchy, tool assignments, and vector retrieval.
- `tests/test_live_workflow.py`: End-to-end integration test validating routing between RAG and Google Search.

---

## Running and Testing

### 1. Run Unit Tests
```bash
pytest tests/test_rag_system.py -v
```

### 2. Interactive CLI Chat
```bash
python chat.py
```

### 3. Run with agents-cli
```bash
agents-cli run "What is the mandatory footing depth for deck posts?"
agents-cli run "What is the current price of 50lb fast setting concrete mix at Home Depot?"
```
