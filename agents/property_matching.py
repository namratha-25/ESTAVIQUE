
from models.lead import LeadQualification
from models.property import Property
from integrations.property_inventory import load_properties


# Normalize equivalent feature descriptions.
FEATURE_ALIASES = {
    "parking facilities": "parking",
    "parking facility": "parking",
    "car parking": "parking",
    "gated community": "gated community",
    "security facilities": "security",
    "24/7 security": "security",
}


def normalize_feature(feature: str) -> str:
    """Normalize feature descriptions for consistent comparison."""

    normalized = feature.lower().strip()

    return FEATURE_ALIASES.get(normalized, normalized)


def match_properties(
    lead: LeadQualification,
    properties: list[Property] | None = None
) -> list[dict]:
    """
    Match qualified customer requirements against property inventory.

    Filters properties using:
    1. Purpose
    2. Property type
    3. Preferred location
    4. Number of bedrooms
    5. Budget
    6. Availability

    Ranks matching properties using feature compatibility
    and property price.
    """

    if properties is None:
        properties = load_properties()

    matching_results = []

    for property_record in properties:

        # 1. Check purpose.
        if property_record.purpose != lead.purpose:
            continue

        # 2. Check property type.
        if property_record.property_type != lead.property_type:
            continue

        # 3. Check location.
        location_match = any(
            preferred.lower().strip() in property_record.location.lower().strip()
            or property_record.location.lower().strip() in preferred.lower().strip()
            for preferred in lead.preferred_locations
        )

        if not location_match:
            continue

        # 4. Check bedrooms.
        if (
            lead.bedrooms is not None
            and property_record.bedrooms != lead.bedrooms
        ):
            continue

        # 5. Check budget.
        budget_min = lead.budget_min
        budget_max = lead.budget_max

        # Apply ±10% tolerance for approximate budgets.
        if (
            lead.budget_is_approximate
            and lead.budget_reference is not None
        ):
            tolerance = 0.10

            budget_min = lead.budget_reference * (1 - tolerance)
            budget_max = lead.budget_reference * (1 + tolerance)

        if (
            budget_max is not None
            and property_record.price > budget_max
        ):
            continue

        if (
            budget_min is not None
            and property_record.price < budget_min
        ):
            continue

        # 6. Check availability.
        if property_record.availability_status != "available":
            continue

        # 7. Normalize and compare requested features.
        requested_features = {
            normalize_feature(feature)
            for feature in lead.additional_requirements
        }

        available_features = {
            normalize_feature(feature)
            for feature in property_record.features
        }

        matched_features = (
            requested_features & available_features
        )

        missing_features = (
            requested_features - available_features
        )

        # 8. Calculate feature compatibility score.
        feature_score = (
            len(matched_features) / len(requested_features) * 100
            if requested_features
            else 100
        )

        matching_results.append({
            "property": property_record,
            "feature_score": round(feature_score, 2),
            "matched_features": sorted(matched_features),
            "missing_features": sorted(missing_features)
        })

    # 9. Rank by feature score, then lower property price.
    matching_results.sort(
        key=lambda result: (
            -result["feature_score"],
            result["property"].price
        )
    )

    return matching_results
