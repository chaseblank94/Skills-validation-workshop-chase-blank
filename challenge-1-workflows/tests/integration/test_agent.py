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
                time.sleep((attempt + 1) * 5)
            else:
                raise

@pytest.mark.skipif(
    not has_live_credentials(),
    reason="Requires active GCP Application Default Credentials or GEMINI_API_KEY for live LLM streaming."
)
def test_agent_stream() -> None:
    """
    Integration test for the agent stream functionality.
    Tests that the agent returns valid streaming responses.
    """

    session_service = InMemorySessionService()

    session = session_service.create_session_sync(user_id="test_user", app_name="test")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="test")

    message = types.Content(
        role="user", parts=[types.Part.from_text(text="Why is the sky blue?")]
    )

    events = run_with_retry(
        runner,
        new_message=message,
        user_id="test_user",
        session_id=session.id,
        run_config=RunConfig(streaming_mode=StreamingMode.SSE),
    )
    assert len(events) > 0, "Expected at least one message"

    has_text_content = False
    for event in events:
        if (
            event.content
            and event.content.parts
            and any(part.text for part in event.content.parts)
        ):
            has_text_content = True
            break
    assert has_text_content, "Expected at least one message with text content"
