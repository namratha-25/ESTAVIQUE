from typing import Literal

from pydantic import BaseModel, Field


class Property(BaseModel):
    """Structured representation of a property listing."""

    property_id: str

    title: str

    purpose: Literal["buy", "rent", "invest"]

    property_type: Literal[
        "apartment",
        "villa",
        "plot",
        "commercial",
        "other"
    ]

    location: str

    bedrooms: int | None = Field(default=None, ge=0)

    price: float = Field(gt=0)

    currency: Literal["INR"] = "INR"

    features: list[str] = Field(default_factory=list)

    availability_status: Literal[
        "available",
        "unavailable",
        "under_construction",
        "unknown"
    ] = "unknown"

    verification_status: Literal[
        "verified",
        "unverified",
        "sample"
    ] = "unverified"