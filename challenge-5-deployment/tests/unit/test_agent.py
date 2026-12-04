"""Unit tests for Challenge 5 DIY Agent."""

import pytest
from app.agent import root_agent, app, DIY_AGENT_INSTRUCTION
from google.adk.tools import google_search


def test_agent_structure():
    """Verify that the agent is a single root LlmAgent with expected settings."""
    assert root_agent.name == "diy_agent"
    assert "DIY Home Improvement Assistant" in root_agent.instruction
    assert "STRICT SCOPE GUARDRAILS" in root_agent.instruction


def test_agent_tools():
    """Verify that google_search is attached as the sole tool."""
    assert len(root_agent.tools) == 1
    # Verify tool is google_search
    tool = root_agent.tools[0]
    assert tool == google_search or getattr(tool, "name", "") == "google_search"


def test_app_export():
    """Verify App container exposes root_agent for deployment."""
    assert app.root_agent == root_agent
    assert app.name == "diy_assistant_app"


def test_guardrail_prompt_presence():
    """Verify refusal statement is present in instructions."""
    expected_refusal = (
        "I am a dedicated DIY home improvement assistant and can only help with questions "
        "related to DIY home projects, renovations, and repairs. I cannot assist with unrelated topics."
    )
    assert expected_refusal in DIY_AGENT_INSTRUCTION
