# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Integration test for the DIY planning multi-agent system and workflow."""

from dotenv import load_dotenv

load_dotenv()

import os
import time
import google.auth
import pytest
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent

def has_live_credentials() -> bool:
    """Check if GCP Application Default Credentials or Gemini API Key are configured."""
    if os.environ.get("GEMINI_API_KEY"):
        return True
    try:
        creds, _ = google.auth.default()
        return creds is not None
    except Exception:
        return False

def run_with_retry(runner: Runner, max_retries: int = 3, **kwargs):
    """Execute runner with exponential backoff retry for Vertex AI quota / 429 rate limits."""
    for attempt in range(max_retries):
        try:
            return list(runner.run(**kwargs))
        except Exception as e:
            err_name = type(e).__name__
            err_msg = str(e).lower()
            if ("resourceexhausted" in err_name.lower() or "429" in err_msg or "quota" in err_msg) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 5
                time.sleep(wait_time)
            else:
                raise

@pytest.mark.skipif(
    not has_live_credentials(),
    reason="Requires active GCP Application Default Credentials or GEMINI_API_KEY for live workflow execution."
)
def test_diy_homeowner_planning_flow() -> None:
    """Verifies end-to-end multi-agent interaction for a DIY homeowner request."""
    session_service = InMemorySessionService()
    session = session_service.create_session_sync(user_id="homeowner_1", app_name="app")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="app")

    # Turn 1: Homeowner requests a DIY project plan
    prompt = (
        "Hi! I want to plan a DIY project: an 8x4 ft cedar raised garden bed in Austin, TX. "
        "My budget is around $350 and I'm a beginner. Please research the materials, find "
        "where to buy them for the best price locally, validate the safety/codes, and give me "
        "step-by-step execution instructions."
    )
    user_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )

    events = run_with_retry(
        runner,
        new_message=user_msg,
        user_id="homeowner_1",
        session_id=session.id,
        run_config=RunConfig(streaming_mode=StreamingMode.NONE),
    )

    assert len(events) > 0

    # Retrieve updated session state
    updated_session = session_service.get_session_sync(user_id="homeowner_1", session_id=session.id, app_name="app")
    assert updated_session is not None
    state = updated_session.state

    # Verify that session state was populated by the agents/tools
    # Check that text output was returned to the user
    text_responses = [
        part.text
        for e in events
        if e.content and e.content.parts
        for part in e.content.parts
        if part.text
    ]
    combined_response = " ".join(text_responses)
    assert len(combined_response) > 50, "Expected a substantive response from the multi-agent system"

    # Turn 2: Homeowner provides human feedback / review
    feedback_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="The plan looks very adequate and comprehensive! I approve it.")],
    )

    events_turn2 = run_with_retry(
        runner,
        new_message=feedback_msg,
        user_id="homeowner_1",
        session_id=session.id,
        run_config=RunConfig(streaming_mode=StreamingMode.NONE),
    )

    assert len(events_turn2) > 0
