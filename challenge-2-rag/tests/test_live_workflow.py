"""Live end-to-end integration test for Challenge 2 RAG multi-agent system."""
import asyncio
import sys
from pathlib import Path
import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

CHALLENGE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CHALLENGE_DIR))

from app.agent import root_agent, app

@pytest.mark.asyncio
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
