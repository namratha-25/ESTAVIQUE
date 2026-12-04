from models.property import Property


def main():

    property_data = {
        "property_id": "EST-001",
        "title": "3 BHK Apartment in Rajahmundry",
        "purpose": "buy",
        "property_type": "apartment",
        "location": "Rajahmundry",
        "bedrooms": 3,
        "price": 7800000,
        "currency": "INR",
        "features": ["gated community", "parking"],
        "availability_status": "available",
        "verification_status": "sample"
    }

    property_record = Property.model_validate(property_data)

    print("PROPERTY MODEL VALIDATION")
    print("-" * 40)
    print(property_record.model_dump_json(indent=2))

    print("\nProperty model test passed!")


if __name__ == "__main__":
    main()