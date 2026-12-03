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
"""Unit tests verifying the multi-agent hierarchy, routing, and handoff configuration."""

from app.agent import (
    app,
    human_review_agent,
    pricing_agent,
    refinement_agent,
    research_agent,
    root_agent,
    validation_agent,
)


def test_root_agent_configuration() -> None:
    """Verifies that the root agent is properly named and has all sub-agents attached."""
    assert root_agent.name == "diy_planner"
    assert app.name == "app"

    sub_agent_names = [sa.name for sa in root_agent.sub_agents]
    expected_sub_agents = [
        "diy_researcher",
        "local_price_specialist",
        "diy_validator",
        "diy_refiner",
        "human_review_specialist",
    ]
    for expected in expected_sub_agents:
        assert expected in sub_agent_names, f"Expected {expected} in sub-agents"


def test_subagent_handoff_and_peer_transfer_enabled() -> None:
    """Verifies that sub-agents can hand off to peers and transfer back to parent."""
    all_agents = [
        research_agent,
        pricing_agent,
        validation_agent,
        refinement_agent,
        human_review_agent,
    ]

    for agent in all_agents:
        assert agent.disallow_transfer_to_parent is False, (
            f"Agent {agent.name} must be allowed to transfer to parent"
        )
        assert agent.disallow_transfer_to_peers is False, (
            f"Agent {agent.name} must be allowed to transfer to peers for workflow handoffs"
        )
        assert agent.description and len(agent.description) > 10, (
            f"Agent {agent.name} must have a descriptive purpose for routing"
        )
        assert agent.output_key is not None, (
            f"Agent {agent.name} must have an output_key for state persistence"
        )


def test_subagent_specialization() -> None:
    """Verifies that each subagent has tools specific to its task."""
    def get_tool_name(t):
        return t.__name__ if hasattr(t, "__name__") else t.name

    research_tool_names = [get_tool_name(t) for t in research_agent.tools]
    assert "research_diy_specifications" in research_tool_names

    pricing_tool_names = [get_tool_name(t) for t in pricing_agent.tools]
    assert "search_local_material_prices" in pricing_tool_names

    validation_tool_names = [get_tool_name(t) for t in validation_agent.tools]
    assert "validate_diy_plan_and_safety" in validation_tool_names

    refinement_tool_names = [get_tool_name(t) for t in refinement_agent.tools]
    assert "save_refined_diy_plan" in refinement_tool_names

    review_tool_names = [get_tool_name(t) for t in human_review_agent.tools]
    assert "record_human_feedback" in review_tool_names
