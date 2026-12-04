
from models.lead import LeadQualification


def test_lead_model():
    lead = LeadQualification(
        enquiry="Looking for a 3 BHK apartment in Rajahmundry",
        purpose="buy",
        property_type="apartment",
        bedrooms=3,
        preferred_locations=["Rajahmundry"],
        budget_min=7000000,
        budget_max=8000000,
        purchase_timeline="Within 6 months",
        qualification_summary="Buyer seeking a 3 BHK apartment."
    )

    assert lead.property_type == "apartment"
    assert lead.bedrooms == 3
    assert lead.budget_max == 8000000

    print("Lead model validation successful!")
    print(lead.model_dump_json(indent=2))


if __name__ == "__main__":
    test_lead_model()
