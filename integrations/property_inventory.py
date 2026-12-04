import json
from pathlib import Path

from models.property import Property


# Locate the project root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate the property inventory file.
PROPERTY_FILE = BASE_DIR / "data" / "properties.json"


def load_properties() -> list[Property]:
    """
    Load property records from JSON and validate them.
    """

    if not PROPERTY_FILE.exists():
        raise FileNotFoundError(
            f"Property inventory not found: {PROPERTY_FILE}"
        )

    with open(PROPERTY_FILE, "r", encoding="utf-8") as file:
        property_data = json.load(file)

    if not isinstance(property_data, list):
        raise ValueError(
            "Property inventory must contain a JSON list."
        )

    properties = [
        Property.model_validate(record)
        for record in property_data
    ]

    return properties