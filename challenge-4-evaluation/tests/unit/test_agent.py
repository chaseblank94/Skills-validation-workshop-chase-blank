"""Unit tests for Challenge 4 agent tools and configuration."""
import pytest
from app.agent import calculate_square_footage, estimate_paint_gallons, root_agent, app


class TestCalculateSquareFootage:
    """Tests for calculate_square_footage tool."""

    def test_standard_dimensions(self):
        area = calculate_square_footage(10.0, 15.0)
        assert area == 150.0

    def test_floating_point_dimensions(self):
        area = calculate_square_footage(12.5, 8.2)
        assert area == pytest.approx(102.5)

    def test_square_room(self):
        area = calculate_square_footage(12.0, 12.0)
        assert area == 144.0

    def test_zero_dimensions(self):
        assert calculate_square_footage(0.0, 15.0) == 0.0
        assert calculate_square_footage(10.0, 0.0) == 0.0

    def test_small_closet(self):
        area = calculate_square_footage(3.5, 4.0)
        assert area == 14.0


class TestEstimatePaintGallons:
    """Tests for estimate_paint_gallons tool."""

    def test_standard_defaults(self):
        # 700 sq ft, 2 coats, 350 sq ft/gal = 1400 / 350 = 4.0 gallons
        gallons = estimate_paint_gallons(700.0, coats=2, coverage_per_gallon=350.0)
        assert gallons == 4.0

    def test_single_coat(self):
        # 700 sq ft, 1 coat, 350 sq ft/gal = 700 / 350 = 2.0 gallons
        gallons = estimate_paint_gallons(700.0, coats=1, coverage_per_gallon=350.0)
        assert gallons == 2.0

    def test_multiple_coats_custom_coverage(self):
        # 350 sq ft, 3 coats, 300 sq ft/gal = 1050 / 300 = 3.5 gallons
        gallons = estimate_paint_gallons(350.0, coats=3, coverage_per_gallon=300.0)
        assert gallons == 3.5

    def test_rounding_precision(self):
        # 100 sq ft, 2 coats, 350 sq ft/gal = 200 / 350 = 0.5714... -> 0.57
        gallons = estimate_paint_gallons(100.0, coats=2, coverage_per_gallon=350.0)
        assert gallons == 0.57

    def test_zero_square_footage(self):
        gallons = estimate_paint_gallons(0.0)
        assert gallons == 0.0


class TestAgentConfiguration:
    """Tests for agent and app initialization."""

    def test_agent_properties(self):
        assert root_agent.name == "diy_assistant"
        assert len(root_agent.tools) == 2
        tool_names = [tool.__name__ for tool in root_agent.tools]
        assert "calculate_square_footage" in tool_names
        assert "estimate_paint_gallons" in tool_names

    def test_agent_instructions(self):
        assert "DIY planning assistant" in root_agent.instruction
        assert "calculation tools" in root_agent.instruction

    def test_app_properties(self):
        assert app.name == "app"
        assert app.root_agent is root_agent
