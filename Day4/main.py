import csv
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, ValidationError, field_validator

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is missing. Configure your .env file.")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
CSV_PATH = DATA_DIR / "leads.csv"

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
llm = ChatGroq(model=MODEL, temperature=0.1, max_retries=2)

class LeadProfile(BaseModel):
    """Structured buyer enquiry details extracted from a customer message."""
    name: Optional[str] = Field(default=None, description="Customer's preferred name")
    phone: Optional[str] = Field(default=None, description="Phone number only if voluntarily provided")
    preferred_location: Optional[str] = Field(default=None, description="Preferred city, area or locality")
    property_type: Optional[str] = Field(default=None, description="Apartment, villa, plot, commercial, or other")
    bedrooms: Optional[int] = Field(default=None, ge=0, le=20)
    budget_min: Optional[int] = Field(default=None, ge=0, description="Minimum budget in INR")
    budget_max: Optional[int] = Field(default=None, ge=0, description="Maximum budget in INR")
    purchase_timeline: Optional[str] = Field(default=None, description="When the customer expects to buy")
    notes: Optional[str] = Field(default=None, description="Other relevant requirements")

    @field_validator("name", "preferred_location", "property_type", "purchase_timeline", "notes")
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("budget_max")
    @classmethod
    def validate_budget_order(cls, value, info):
        minimum = info.data.get("budget_min")
        if value is not None and minimum is not None and value < minimum:
            raise ValueError("budget_max must be greater than or equal to budget_min")
        return value


def save_to_csv(record: dict) -> str:
    """Append a validated lead to the local CSV file."""
    fieldnames = [
        "created_at", "name", "phone", "preferred_location", "property_type",
        "bedrooms", "budget_min", "budget_max", "purchase_timeline", "notes"
    ]
    exists = CSV_PATH.exists()
    with CSV_PATH.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        writer.writerow(record)
    return str(CSV_PATH)


def save_to_google_sheet(record: dict) -> bool:
    """Append to a configured Google Sheet; return False when not configured."""
    credentials_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE")
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    if not credentials_file or not sheet_id:
        return False

    import gspread
    client = gspread.service_account(filename=credentials_file)
    sheet = client.open_by_key(sheet_id).sheet1
    if not sheet.get_all_values():
        sheet.append_row([
            "created_at", "name", "phone", "preferred_location", "property_type",
            "bedrooms", "budget_min", "budget_max", "purchase_timeline", "notes"
        ])
    sheet.append_row([str(record.get(key) or "") for key in [
        "created_at", "name", "phone", "preferred_location", "property_type",
        "bedrooms", "budget_min", "budget_max", "purchase_timeline", "notes"
    ]])
    return True


@tool
def capture_lead(
    name: str,
    preferred_location: str,
    property_type: str,
    budget_min: int,
    budget_max: int,
    purchase_timeline: str,
    bedrooms: Optional[int] = None,
    phone: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Save a buyer enquiry after the customer has provided and confirmed the key details.

    Args:
        name: Customer's preferred name.
        preferred_location: Preferred city, locality or area.
        property_type: Required property category.
        budget_min: Minimum budget in Indian rupees.
        budget_max: Maximum budget in Indian rupees.
        purchase_timeline: Expected purchase timeline.
        bedrooms: Optional number of bedrooms.
        phone: Optional phone number voluntarily provided by the customer.
        notes: Other relevant requirements.
    """
    try:
        lead = LeadProfile(
            name=name,
            phone=phone,
            preferred_location=preferred_location,
            property_type=property_type,
            bedrooms=bedrooms,
            budget_min=budget_min,
            budget_max=budget_max,
            purchase_timeline=purchase_timeline,
            notes=notes,
        )
    except ValidationError as exc:
        return f"Lead was not saved because validation failed: {exc}"

    record = lead.model_dump()
    record["created_at"] = datetime.now(timezone.utc).isoformat()
    try:
        if save_to_google_sheet(record):
            destination = "configured Google Sheet"
        else:
            destination = save_to_csv(record)
    except Exception as exc:
        return f"Lead could not be saved. Report this to the system owner: {exc}"

    return f"Lead saved to {destination}. This is an enquiry record, not a property booking."


@tool
def explain_verification_rule(topic: str) -> str:
    """Explain which real-estate details require human verification, such as price, availability, legal status or site visits."""
    return (
        f"For '{topic}', ESTAVIQUE must use authorised, current business records. "
        "A human representative must verify the information before making a commitment."
    )


SYSTEM = """ROLE: You are ESTAVIQUE's buyer-enquiry assistant.
TASK: Understand the customer's requirement and capture a lead only after the customer has confirmed the details.
QUALIFICATION: name, preferred location, property type, budget range, purchase timeline; bedrooms and phone are optional.
TOOLS: Use capture_lead only when the required details are available and the customer has agreed to save the enquiry.
RULES:
- Never invent listings, prices, availability, approvals, ownership or legal facts.
- Do not claim that a site visit or booking is confirmed.
- Use explain_verification_rule for requests involving unverified commercial or property facts.
- Do not request identity documents or bank details.
FORMAT: Concise, professional, one follow-up question at a time.
"""

agent = create_agent(
    model=llm,
    tools=[capture_lead, explain_verification_rule],
    system_prompt=SYSTEM,
)


def extract_lead(message: str) -> LeadProfile:
    """Demonstrate model-assisted extraction into a Pydantic schema."""
    extractor = llm.with_structured_output(LeadProfile)
    return extractor.invoke(message)


def main() -> None:
    print("ESTAVIQUE Day 4 assistant. Type 'exit' to stop.")
    print("Use fictional details for testing.")
    while True:
        message = input("\nYou: ").strip()
        if message.lower() in {"exit", "quit", "bye"}:
            break
        if not message:
            continue
        try:
            result = agent.invoke({"messages": [{"role": "user", "content": message}]})
            print("\nESTAVIQUE:", result["messages"][-1].content)
        except Exception as exc:
            print(f"Agent error: {exc}")


if __name__ == "__main__":
    main()
