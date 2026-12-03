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
"""Unit tests for DIY project tools and session state passing."""

from unittest.mock import MagicMock
import pytest
from app.tools import (
    get_session_summary,
    record_human_feedback,
    record_project_scope,
    research_diy_specifications,
    save_refined_diy_plan,
    search_local_material_prices,
    validate_diy_plan_and_safety,
)


class MockToolContext:
    """Mock ToolContext providing a dict-like state object."""

    def __init__(self, initial_state: dict | None = None):
        self.state = initial_state or {}


def test_record_project_scope() -> None:
    ctx = MockToolContext()
    res = record_project_scope(
        project_type="raised garden bed",
        location="Austin, TX 78701",
        dimensions="8x4 ft",
        skill_level="beginner",
        budget_limit="$350",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert ctx.state["project_type"] == "raised garden bed"
    assert ctx.state["location"] == "Austin, TX 78701"
    assert ctx.state["project_scope"]["dimensions"] == "8x4 ft"
    assert ctx.state["project_scope"]["budget_limit"] == "$350"


def test_research_diy_specifications() -> None:
    ctx = MockToolContext()
    res = research_diy_specifications(
        project_type="raised garden bed",
        dimensions="8x4 ft",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert "materials_list" in ctx.state
    assert len(ctx.state["materials_list"]) > 0
    assert "tools_required" in ctx.state
    assert len(ctx.state["tools_required"]) > 0
    assert "execution_steps" in ctx.state
    assert len(ctx.state["execution_steps"]) > 0


def test_search_local_material_prices() -> None:
    ctx = MockToolContext({
        "materials_list": [
            {"item": "2x10x8ft Cedar Lumber", "quantity": 6, "category": "Lumber"},
            {"item": "3-inch Exterior Coated Wood Screws", "quantity": 1, "category": "Hardware"},
        ],
        "location": "Austin, TX",
    })

    res = search_local_material_prices(
        location="Austin, TX",
        project_type="raised garden bed",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert "pricing_data" in ctx.state
    pricing = ctx.state["pricing_data"]
    assert "stores_analyzed" in pricing
    assert len(pricing["stores_analyzed"]) > 0
    assert "item_comparisons" in pricing
    assert len(pricing["item_comparisons"]) == 2
    assert "summary" in pricing
    assert "top_budget_recommendation" in pricing["summary"]


def test_validate_diy_plan_and_safety() -> None:
    ctx = MockToolContext({
        "materials_list": [
            {"item": "Cedar Lumber", "category": "Lumber"},
        ],
        "tools_required": ["Safety Glasses", "Work Gloves"],
        "location": "Denver, CO",
    })

    res = validate_diy_plan_and_safety(
        project_type="ground patio and garden bed",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert "validation_report" in ctx.state
    report = ctx.state["validation_report"]
    assert report["overall_status"] == "VALIDATED_WITH_RECOMMENDATIONS"
    assert len(report["safety_checks"]) > 0

    # Critical 811 check triggered for ground excavation
    check_names = [c["check"] for c in report["safety_checks"]]
    assert any("811" in name for name in check_names)


def test_save_refined_diy_plan() -> None:
    ctx = MockToolContext()
    res = save_refined_diy_plan(
        plan_title="8x4 Cedar Raised Garden Bed Master Guide",
        executive_summary="Weekend beginner build under $300 in Austin, TX.",
        full_markdown_plan="# Blueprint\n1. Prep\n2. Assemble",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert "final_plan" in ctx.state
    assert ctx.state["final_plan"]["title"] == "8x4 Cedar Raised Garden Bed Master Guide"
    assert ctx.state["final_plan"]["status"] == "ready_for_review"


def test_record_human_feedback() -> None:
    ctx = MockToolContext()
    res = record_human_feedback(
        adequate=True,
        feedback="Looks thorough and within my $350 budget!",
        tool_context=ctx,
    )

    assert res["status"] == "success"
    assert ctx.state["plan_status"] == "approved"
    assert ctx.state["user_feedback"]["adequate"] is True

    # Test revision request
    res2 = record_human_feedback(
        adequate=False,
        feedback="Can we swap Cedar for Redwood?",
        tool_context=ctx,
    )
    assert ctx.state["plan_status"] == "revisions_requested"
    assert ctx.state["user_feedback"]["adequate"] is False


def test_get_session_summary() -> None:
    ctx = MockToolContext({
        "project_scope": {"type": "deck"},
        "materials_list": [{"item": "2x4"}],
        "pricing_data": {"summary": {}},
        "plan_status": "in_progress",
    })

    summary = get_session_summary(ctx)
    assert summary["has_materials"] is True
    assert summary["materials_count"] == 1
    assert summary["has_pricing"] is True
    assert summary["has_validation"] is False
    assert summary["plan_status"] == "in_progress"
