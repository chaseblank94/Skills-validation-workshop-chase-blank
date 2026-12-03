"""Unit tests for Challenge 2 RAG multi-agent system."""
import sys
from pathlib import Path

# Add challenge-2-rag directory to sys.path
CHALLENGE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CHALLENGE_DIR))

from app.agent import root_agent, building_code_agent, market_price_agent, app
from app.tools import search_building_codes_datastore, search_market_prices

def test_agent_hierarchy():
    """Verify root router and sub-agent registration."""
    assert root_agent.name == "diy_rag_coordinator"
    sub_agent_names = [a.name for a in root_agent.sub_agents]
    assert "building_code_specialist" in sub_agent_names
    assert "market_price_specialist" in sub_agent_names
    assert app.root_agent.name == "diy_rag_coordinator"

    # Verify AgentTool wrappers are registered on root agent (matches reference architecture)
    root_tool_names = [t.name if hasattr(t, "name") else str(t) for t in root_agent.tools]
    assert "building_code_specialist" in root_tool_names
    assert "market_price_specialist" in root_tool_names

def test_subagent_tool_assignment():
    """Verify private search and Google Search grounding tools are assigned to specialists."""
    def get_tool_names(agent):
        names = []
        for t in agent.tools:
            names.append(t.__name__ if hasattr(t, "__name__") else getattr(t, "name", str(t)))
        return names

    code_tools = get_tool_names(building_code_agent)
    assert "search_building_codes_datastore" in code_tools

    price_tools = get_tool_names(market_price_agent)
    assert any(
        name in ["search_market_prices", "google_search"] or "search" in name.lower() or "price" in name.lower()
        for name in price_tools
    )

def test_market_prices_tool_execution():
    """Verify market prices tool executes and returns formatted pricing info."""
    res = search_market_prices("2x8 pressure treated lumber 12ft")
    assert "item_description" in res
    assert "market_summary" in res
    assert len(res["market_summary"]) > 0

def test_rag_tool_execution():
    """Verify building codes vector RAG datastore retrieval."""
    res = search_building_codes_datastore("What is the required guardrail height for an elevated deck?")
    assert res["matched_count"] > 0
    top = res["results"][0]
    assert top["code_id"] == "FBC-RAIL-201"
    assert "36 inches" in top["content"]
    assert top["similarity_score"] > 0.4
