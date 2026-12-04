from models.lead import LeadQualification
from models.property import Property
from agents.property_matching import match_properties


def create_lead():
    return LeadQualification(
        enquiry="Looking for a 3 BHK apartment in Rajahmundry.",
        purpose="buy",
        property_type="apartment",
        bedrooms=3,
        preferred_locations=["Rajahmundry"],
        budget_reference=8000000,
        budget_is_approximate=True,
        additional_requirements=[
            "gated community",
            "parking"
        ],
        qualification_summary="Buyer seeking a 3 BHK apartment."
    )


def create_property(
    property_id,
    location="Rajahmundry",
    bedrooms=3,
    price=7800000,
    availability="available"
):
    return Property(
        property_id=property_id,
        title="Test Apartment",
        purpose="buy",
        property_type="apartment",
        location=location,
        bedrooms=bedrooms,
        price=price,
        currency="INR",
        features=["gated community", "parking"],
        availability_status=availability,
        verification_status="sample"
    )


def main():

    lead = create_lead()

    test_properties = [
        create_property("EST-101", price=7800000),
        create_property("EST-102", price=9500000),
        create_property("EST-103", availability="unavailable"),
        create_property("EST-104", location="Hyderabad"),
        create_property("EST-105", bedrooms=2)
    ]

    results = match_properties(lead, test_properties)

    matched_ids = [
        result["property"].property_id
        for result in results
    ]

    print("ESTAVIQUE MATCHING EDGE CASE TESTS")
    print("-" * 45)

    print("Matched property IDs:", matched_ids)

    assert matched_ids == ["EST-101"]

    print("\nTEST 1: Out-of-budget property rejected")
    assert "EST-102" not in matched_ids

    print("TEST 2: Unavailable property rejected")
    assert "EST-103" not in matched_ids

    print("TEST 3: Wrong location rejected")
    assert "EST-104" not in matched_ids

    print("TEST 4: Wrong bedroom count rejected")
    assert "EST-105" not in matched_ids

    print("\nAll matching edge case tests passed!")


if __name__ == "__main__":
    main()