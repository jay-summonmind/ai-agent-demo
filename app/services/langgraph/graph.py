from __future__ import annotations

from typing import Literal, TypedDict

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover
    END = "__end__"
    START = "__start__"
    StateGraph = None


class GraphState(TypedDict, total=False):
    session_id: str
    route: Literal["technical_support", "warranty", "repair", "faq"]
    current_step: str
    issue_type: str
    warranty_active: bool


def router_agent(state: GraphState) -> GraphState:
    route = state.get("route") or "faq"
    return {**state, "route": route}


def warranty_agent(state: GraphState) -> GraphState:
    return {**state, "current_step": "warranty"}


def technical_support_agent(state: GraphState) -> GraphState:
    return {**state, "current_step": "technical_issue"}


def repair_agent(state: GraphState) -> GraphState:
    return {**state, "current_step": "repair_choice"}


def faq_agent(state: GraphState) -> GraphState:
    return {**state, "current_step": "router"}


def route_from_state(state: GraphState) -> str:
    return state.get("route", "faq")


def build_support_graph():
    if StateGraph is None:
        return None
    graph = StateGraph(GraphState)
    graph.add_node("router_agent", router_agent)
    graph.add_node("warranty_agent", warranty_agent)
    graph.add_node("technical_support_agent", technical_support_agent)
    graph.add_node("repair_agent", repair_agent)
    graph.add_node("faq_agent", faq_agent)
    graph.add_edge(START, "router_agent")
    graph.add_conditional_edges(
        "router_agent",
        route_from_state,
        {
            "warranty": "warranty_agent",
            "technical_support": "technical_support_agent",
            "repair": "repair_agent",
            "faq": "faq_agent",
        },
    )
    graph.add_edge("warranty_agent", END)
    graph.add_edge("technical_support_agent", END)
    graph.add_edge("repair_agent", END)
    graph.add_edge("faq_agent", END)
    return graph.compile()
