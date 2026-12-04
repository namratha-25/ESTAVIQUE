
from models.lead import LeadQualification


def supervise_lead(lead: LeadQualification) -> dict:
    """
    Evaluate property-matching eligibility separately
    from customer contact completeness.
    """

    matching_missing_fields = []
    contact_missing_fields = []

    # 1. Check requirements essential for property matching.

    if lead.purpose == "unknown":
        matching_missing_fields.append("purpose")

    if lead.property_type == "unknown":
        matching_missing_fields.append("property_type")

    if not lead.preferred_locations:
        matching_missing_fields.append("preferred_location")

    has_budget = any([
        lead.budget_min is not None,
        lead.budget_max is not None,
        lead.budget_reference is not None
    ])

    if not has_budget:
        matching_missing_fields.append("budget")

    # 2. Check customer contact completeness separately.

    if not lead.customer_name:
        contact_missing_fields.append("customer_name")

    # 3. Determine property-matching eligibility.

    if matching_missing_fields:
        return {
            "status": "incomplete",
            "next_action": "request_information",
            "missing_fields": matching_missing_fields,
            "contact_missing_fields": contact_missing_fields,
            "message": (
                "Essential property requirements are missing. "
                "Additional information is required before matching."
            )
        }

    return {
        "status": "qualified",
        "next_action": "property_matching",
        "missing_fields": [],
        "contact_missing_fields": contact_missing_fields,
        "message": (
            "Property-matching requirements are complete. "
            "The lead is ready for property matching."
        )
    }
