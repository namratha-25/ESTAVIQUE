
from typing import Literal

from pydantic import BaseModel, Field


class LeadQualification(BaseModel):
    """Structured information extracted from a real-estate enquiry."""

    customer_name: str | None = None

    enquiry: str = Field(
        description="The original property enquiry from the customer."
    )

    purpose: Literal["buy", "rent", "invest", "unknown"] = "unknown"

    property_type: Literal[
        "apartment",
        "villa",
        "plot",
        "commercial",
        "other",
        "unknown"
    ] = "unknown"

    bedrooms: int | None = Field(default=None, ge=0)

    preferred_locations: list[str] = Field(default_factory=list)

    budget_min: float | None = Field(default=None, ge=0)

    budget_max: float | None = Field(default=None, ge=0)

    purchase_timeline: str | None = None

    additional_requirements: list[str] = Field(default_factory=list)

    missing_information: list[str] = Field(default_factory=list)

    qualification_summary: str = Field(
        description="A concise summary of the customer's requirements."
    )
    budget_reference: float | None = Field(default=None, ge=0)
    budget_is_approximate: bool = False