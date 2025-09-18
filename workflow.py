from __future__ import annotations
from typing import Callable, Dict, Any, Union

from langraphmultiagent.graph_state.state import GraphState
from langraphmultiagent.agents.email_comprehension_agent import EmailComprehensionAgent
from langraphmultiagent.agents.document_intelligence_agent import DocumentIntelligenceAgent
from langraphmultiagent.agents.policy_validation_agent import PolicyValidationAgent
from langraphmultiagent.agents.servicing_agent import ServicingAgent
from langraphmultiagent.agents.data_synapse_agent import DataSynapseAgent
from langraphmultiagent.utils.utils import get_logger

logger = get_logger(__name__)

# Optional: Use LangGraph if available, else fall back to linear runner
try:
    from langgraph.graph import StateGraph, END
    _USE_LANGGRAPH = True
except Exception:
    StateGraph = None  # type: ignore
    END = None  # type: ignore
    _USE_LANGGRAPH = False


def _node(fn: Callable[[GraphState], GraphState]) -> Callable[[Union[Dict[str, Any], GraphState]], Dict[str, Any]]:
    def wrapper(state_in: Union[Dict[str, Any], GraphState]) -> Dict[str, Any]:
        gs = state_in if isinstance(state_in, GraphState) else GraphState(**state_in)
        updated = fn(gs)
        # Merge back into prior state so partial updates persist
        merged = gs.merge(updated)
        return merged.model_dump()
    return wrapper


def build_workflow():
    ec = EmailComprehensionAgent()
    di = DocumentIntelligenceAgent()
    pv = PolicyValidationAgent()
    sv = ServicingAgent()
    ds = DataSynapseAgent()

    if _USE_LANGGRAPH:
        sg = StateGraph(GraphState)
        sg.add_node("email", _node(ec.run))
        sg.add_node("doc", _node(di.run))
        sg.add_node("validate", _node(pv.run))
        sg.add_node("service", _node(sv.run))
        sg.add_node("data", _node(ds.run))

        sg.set_entry_point("email")
        sg.add_edge("email", "doc")
        sg.add_edge("doc", "validate")
        sg.add_edge("validate", "service")
        sg.add_edge("service", "data")
        sg.add_edge("data", END)
        return sg.compile()

    # Fallback linear workflow
    def run(initial: Dict[str, Any]) -> Dict[str, Any]:
        state = GraphState(**initial)
        for agent in (ec, di, pv, sv, ds):
            state = state.merge(agent.run(state))
        return state.model_dump()

    return run
