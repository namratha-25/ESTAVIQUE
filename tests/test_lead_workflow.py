
from workflows.lead_workflow import build_lead_workflow


def main():

    workflow = build_lead_workflow()

    initial_state = {
        "enquiry": """
        Hi, I am looking to buy a 3 BHK apartment in Rajahmundry.
        My budget is around 80 lakhs.
        I want to purchase within the next 6 months.
        I prefer a gated community with parking.
        """
    }

    result = workflow.invoke(initial_state)

    print("ESTAVIQUE LEAD WORKFLOW")
    print("-" * 45)

    print("\nQUALIFIED LEAD:")
    print(result["qualified_lead"].model_dump_json(indent=2))

    print("\nSUPERVISOR DECISION:")
    print(result["supervisor_decision"])

    print("\nFINAL STATUS:")
    print(result["final_status"])

    print("\nNEXT ACTION:")
    print(result["next_action"])

    print("\nMATCHED PROPERTIES:")

    for match in result.get("matched_properties", []):

        property_record = match["property"]

        print("\nProperty ID:", property_record.property_id)
        print("Title:", property_record.title)
        print("Price:", property_record.price)
        print("Feature Score:", match["feature_score"])
        print("Matched Features:", match["matched_features"])
        print("Missing Features:", match["missing_features"])
        print("Verification:", property_record.verification_status)

    print("\nWorkflow execution completed!")


if __name__ == "__main__":
    main()
