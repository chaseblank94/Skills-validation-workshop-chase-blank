"""Integration tests for Challenge 4 DIY Assistant Agent."""
import pytest
from app.agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


@pytest.fixture
def session_service():
    """Provides an in-memory session service for testing."""
    return InMemorySessionService()


@pytest.fixture
def runner(session_service):
    """Provides an ADK Runner initialized with the root agent."""
    return Runner(agent=root_agent, session_service=session_service, app_name="app")


@pytest.mark.asyncio
async def test_calculate_square_footage_integration(runner, session_service):
    """Test agent correctly selects and executes calculate_square_footage."""
    session = await session_service.create_session(app_name="app", user_id="test_user")
    
    prompt = types.Content(
        role="user",
        parts=[types.Part.from_text(text="What is the square footage of a 14 feet by 12 feet room?")],
    )
    
    events = []
    async for event in runner.run_async(session_id=session.id, user_id="test_user", new_message=prompt):
        events.append(event)
    
    # Verify function call and response were emitted
    function_calls = []
    function_responses = []
    final_texts = []
    
    for event in events:
        content = getattr(event, "content", None)
        if not content:
            continue
        for part in getattr(content, "parts", []):
            if getattr(part, "function_call", None):
                function_calls.append(part.function_call)
            if getattr(part, "function_response", None):
                function_responses.append(part.function_response)
            if getattr(part, "text", None):
                final_texts.append(part.text)
                
    assert len(function_calls) >= 1
    assert function_calls[0].name == "calculate_square_footage"
    assert function_calls[0].args["length_ft"] == 14
    assert function_calls[0].args["width_ft"] == 12
    
    assert len(function_responses) >= 1
    assert function_responses[0].response["result"] == 168.0
    
    full_reply = " ".join(final_texts)
    assert "168" in full_reply


@pytest.mark.asyncio
async def test_estimate_paint_gallons_integration(runner, session_service):
    """Test agent correctly selects and executes estimate_paint_gallons."""
    session = await session_service.create_session(app_name="app", user_id="test_user")
    
    prompt = types.Content(
        role="user",
        parts=[types.Part.from_text(
            text="How many gallons of paint do I need for 700 sq ft of walls with 2 coats?"
        )],
    )
    
    events = []
    async for event in runner.run_async(session_id=session.id, user_id="test_user", new_message=prompt):
        events.append(event)
        
    function_calls = [
        part.function_call
        for event in events
        for part in getattr(getattr(event, "content", None), "parts", [])
        if getattr(part, "function_call", None)
    ]
    
    assert len(function_calls) >= 1
    assert function_calls[0].name == "estimate_paint_gallons"
    assert function_calls[0].args["square_feet"] == 700.0
    
    final_texts = [
        part.text
        for event in events
        for part in getattr(getattr(event, "content", None), "parts", [])
        if getattr(part, "text", None)
    ]
    full_reply = " ".join(final_texts)
    assert "4" in full_reply


@pytest.mark.asyncio
async def test_multi_turn_renovation_flow(runner, session_service):
    """Test multi-turn conversational session maintaining state and executing sequential tools."""
    session = await session_service.create_session(app_name="app", user_id="test_user")
    
    # Turn 1: Area calculation
    turn1_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="I have a room 20 feet long and 15 feet wide. What is the floor area?")],
    )
    turn1_events = []
    async for event in runner.run_async(session_id=session.id, user_id="test_user", new_message=turn1_msg):
        turn1_events.append(event)
        
    turn1_reply = " ".join([
        part.text
        for event in turn1_events
        for part in getattr(getattr(event, "content", None), "parts", [])
        if getattr(part, "text", None)
    ])
    assert "300" in turn1_reply
    
    # Turn 2: Follow-up question using the same session
    turn2_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="Now estimate the paint needed if the wall area is 600 sq ft with 2 coats.")],
    )
    turn2_events = []
    async for event in runner.run_async(session_id=session.id, user_id="test_user", new_message=turn2_msg):
        turn2_events.append(event)
        
    turn2_function_calls = [
        part.function_call
        for event in turn2_events
        for part in getattr(getattr(event, "content", None), "parts", [])
        if getattr(part, "function_call", None)
    ]
    assert len(turn2_function_calls) >= 1
    assert turn2_function_calls[0].name == "estimate_paint_gallons"
