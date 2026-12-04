
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from agents.lead_qualification import qualify_lead
from agents.lead_supervisor import supervise_lead
from agents.property_matching import match_properties


class LeadWorkflowState(TypedDict, total=False):
    enquiry: str
    qualified_lead: Any
    supervisor_decision: dict
    matched_properties: list
    final_status: str
    next_action: str
    follow_up_message: str


def qualification_node(state: LeadWorkflowState):
    """Extract structured lead information."""

    lead = qualify_lead(state["enquiry"])

    return {
        "qualified_lead": lead
    }


def supervisor_node(state: LeadWorkflowState):
    """Evaluate the extracted lead."""

    decision = supervise_lead(state["qualified_lead"])

    return {
        "supervisor_decision": decision,
        "final_status": decision["status"],
        "next_action": decision["next_action"]
    }


def route_lead(state: LeadWorkflowState):
    """Determine the next workflow destination."""

    if state["next_action"] == "request_information":
        return "request_information"

    return "property_matching"


def request_information_node(state: LeadWorkflowState):
    """Prepare a request for missing customer information."""

    missing = state["supervisor_decision"]["missing_fields"]

    return {
        "final_status": "awaiting_information",
        "next_action": "request_information",
        "follow_up_message": (
            "We need the following information to proceed: "
            + ", ".join(missing)
        )
    }


def property_matching_node(state: LeadWorkflowState):
    """Find and rank suitable properties."""

    lead = state["qualified_lead"]

    results = match_properties(lead)

    return {
        "matched_properties": results,
        "final_status": (
            "properties_found" if results
            else "no_matching_properties"
        ),
        "next_action": (
            "review_matches" if results
            else "request_alternative_preferences"
        )
    }


def build_lead_workflow():
    """Construct the ESTAVIQUE lead qualification workflow."""

    graph = StateGraph(LeadWorkflowState)

    graph.add_node("qualification", qualification_node)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("request_information", request_information_node)
    graph.add_node("property_matching", property_matching_node)

    graph.add_edge(START, "qualification")
    graph.add_edge("qualification", "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_lead,
        {
            "request_information": "request_information",
            "property_matching": "property_matching"
        }
    )

    graph.add_edge("request_information", END)
    graph.add_edge("property_matching", END)

    return graph.compile()
