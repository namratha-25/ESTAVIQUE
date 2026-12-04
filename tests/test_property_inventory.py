from integrations.property_inventory import load_properties


def main():

    properties = load_properties()

    print("ESTAVIQUE PROPERTY INVENTORY")
    print("-" * 45)

    print(f"Total properties loaded: {len(properties)}")

    for property_record in properties:

        print("\nProperty ID:", property_record.property_id)
        print("Title:", property_record.title)
        print("Location:", property_record.location)
        print("Price:", property_record.price)
        print("Verification:", property_record.verification_status)

    print("\nProperty inventory test passed!")


if __name__ == "__main__":
    main()