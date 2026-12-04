from workflows.lead_workflow import (
    route_lead,
    request_information_node
)


def main():

    test_state = {
        "next_action": "request_information",
        "supervisor_decision": {
            "missing_fields": [
                "purpose",
                "property_type",
                "preferred_location",
                "budget"
            ]
        }
    }

    # Test routing
    destination = route_lead(test_state)

    print("ESTAVIQUE INCOMPLETE LEAD ROUTING")
    print("-" * 45)

    print("Workflow destination:", destination)

    assert destination == "request_information"

    # Test follow-up generation
    result = request_information_node(test_state)

    print("\nFINAL STATUS:", result["final_status"])
    print("NEXT ACTION:", result["next_action"])
    print("FOLLOW-UP MESSAGE:", result["follow_up_message"])

    assert result["final_status"] == "awaiting_information"
    assert result["next_action"] == "request_information"

    print("\nAll incomplete-lead route tests passed!")


if __name__ == "__main__":
    main()