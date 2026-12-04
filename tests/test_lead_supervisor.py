
from models.lead import LeadQualification
from agents.lead_supervisor import supervise_lead


def main():

    # TEST 1: Matching-ready lead with missing customer name

    lead_without_name = LeadQualification(
        enquiry="Looking for a 3 BHK apartment in Rajahmundry.",
        purpose="buy",
        property_type="apartment",
        bedrooms=3,
        preferred_locations=["Rajahmundry"],
        budget_reference=8000000,
        budget_is_approximate=True,
        purchase_timeline="Within 6 months",
        missing_information=["customer_name"],
        qualification_summary="Buyer seeking a 3 BHK apartment."
    )

    result_one = supervise_lead(lead_without_name)

    print("\nTEST 1: MATCHING-READY LEAD")
    print(result_one)

    assert result_one["status"] == "qualified"
    assert result_one["next_action"] == "property_matching"
    assert result_one["contact_missing_fields"] == ["customer_name"]

    # TEST 2: Lead missing essential property information

    incomplete_lead = LeadQualification(
        enquiry="I am looking for a property.",
        purpose="unknown",
        property_type="unknown",
        qualification_summary="Customer is looking for a property."
    )

    result_two = supervise_lead(incomplete_lead)

    print("\nTEST 2: INCOMPLETE PROPERTY REQUIREMENTS")
    print(result_two)

    assert result_two["status"] == "incomplete"
    assert result_two["next_action"] == "request_information"

    print("\nAll supervisor tests passed!")


if __name__ == "__main__":
    main()
