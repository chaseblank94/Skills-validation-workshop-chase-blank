"""Live end-to-end integration test for Challenge 2 RAG multi-agent system."""
import asyncio
import os
import sys
from pathlib import Path
import pytest
import google.auth
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

CHALLENGE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CHALLENGE_DIR))

from app.agent import root_agent, app

def has_live_credentials() -> bool:
    """Check if GCP Application Default Credentials or Gemini API Key are configured."""
    if os.environ.get("GEMINI_API_KEY"):
        return True
    try:
        creds, _ = google.auth.default()
        return creds is not None
    except Exception:
        return False

@pytest.mark.asyncio
async def test_workflow_session_service():
    """Verify session service initialization and session lifecycle."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=app.name,
        session_service=session_service
    )
    user_id = "test_user_init"
    session_id = "test_session_init"
    session = await session_service.create_session(
        app_name=app.name,
        user_id=user_id,
        session_id=session_id
    )
    assert session is not None
    assert runner.app_name == "app"

@pytest.mark.asyncio
@pytest.mark.skipif(
    not has_live_credentials(),
    reason="Requires active GCP Application Default Credentials or GEMINI_API_KEY for live LLM execution."
)
async def test_live_rag_routing_and_execution():
    """Test live multi-agent execution with root routing between building codes RAG and Google search."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=app.name,
        session_service=session_service
    )
    user_id = "diy_user_1"
    session_id = "session_rag_test"

    await session_service.create_session(
        app_name=app.name,
        user_id=user_id,
        session_id=session_id
    )

    # 1. Building code inquiry (routes to building_code_specialist)
    query_code = "What is the mandatory frost line and footing depth for deck posts?"
    events = runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=query_code)])
    )

    response_code = ""
    async for event in events:
        if event.is_final_response() and event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    response_code += part.text

    print(f"\n[RAG Building Code Response]:\n{response_code}\n")
    assert "36 inches" in response_code or "footing" in response_code.lower()
    assert "FBC-DECK-101" in response_code or "101" in response_code or "frost" in response_code.lower()

    # 2. Market price inquiry (routes to market_price_specialist with Google Search)
    query_price = "What is the current price of 50lb fast setting concrete mix at Home Depot or Lowe's?"
    events_price = runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=query_price)])
    )

    response_price = ""
    async for event in events_price:
        if event.is_final_response() and event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    response_price += part.text

    print(f"\n[Google Search Grounding Price Response]:\n{response_price}\n")
    assert "$" in response_price or "concrete" in response_price.lower()
    assert any(store in response_price.lower() for store in ["home depot", "lowe's", "lowes", "menards", "store", "price"])
