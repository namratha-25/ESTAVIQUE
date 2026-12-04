
from agents.lead_qualification import qualify_lead


def main():
    enquiry = """
    Hi, I am looking to buy a 3 BHK apartment in Rajahmundry.
    My budget is around 80 lakhs.
    I would like to purchase within the next 6 months.
    I prefer a gated community with parking.
    """

    print("ESTAVIQUE Lead Qualification Agent")
    print("-" * 45)

    lead = qualify_lead(enquiry)

    print("\nQUALIFIED LEAD:")
    print(lead.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
