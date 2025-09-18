from __future__ import annotations
from typing import Protocol
from langraphmultiagent.graph_state.state import GraphState

class Agent(Protocol):
    def run(self, state: GraphState) -> GraphState:
        ...
