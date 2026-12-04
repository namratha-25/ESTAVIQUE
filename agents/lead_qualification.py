

import json

from langchain_core.prompts import ChatPromptTemplate

from integrations.llm import get_chat_model
from models.lead import LeadQualification
from app.prompts import ESTAVIQUE_SYSTEM_PROMPT


LEAD_QUALIFICATION_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", ESTAVIQUE_SYSTEM_PROMPT),
        (
            "human",
            """
You are ESTAVIQUE's Lead Qualification Agent.

Your task is to extract structured information from a
real-estate customer enquiry.

STRICT EXTRACTION RULES:

1. Extract every detail explicitly mentioned by the customer.

2. Do not mark a field as unknown when its value is clearly
   available in the enquiry.

3. Use these exact field names from the supplied JSON Schema.
   Never create alternative field names.

4. PURPOSE:
   - Looking to buy means "buy".
   - Looking to rent means "rent".
   - Looking to invest means "invest".
   - Use "unknown" only when the purpose is genuinely unclear.

5. PROPERTY TYPE:
   - Apartment or flat means "apartment".
   - Villa means "villa".
   - Plot means "plot".
   - Commercial property means "commercial".
   - Use "other" or "unknown" only when appropriate.

6. BEDROOMS:
   - Extract the numeric bedroom count.
   - For example, 3 BHK means bedrooms = 3.

7. LOCATION:
   - Extract every explicitly mentioned preferred location.
   - Store locations as a list of strings.

8. BUDGET:
   - Convert Indian budget amounts into INR numeric values.
   - "Around 80 lakhs" means budget_reference = 8000000
     and budget_is_approximate = true.
   - Do not invent minimum or maximum boundaries.

9. TIMELINE:
   - Preserve the customer's stated purchase timeline.

10. REQUIREMENTS:
    - Extract preferences such as parking, gated community,
      amenities, furnishing and property size.
    - Do not invent requirements.

11. MISSING INFORMATION:
    - List important details that the customer has not supplied.
    - Do not list information that is already present.

12. SUMMARY:
    - Write a concise summary based on the actual enquiry.

13. OUTPUT:
    - Return only one valid JSON object.
    - Include the exact schema fields.
    - Do not use Markdown fences or explanatory text.

EXPECTED JSON SCHEMA:

{schema}

CUSTOMER ENQUIRY:

{enquiry}
"""
        ),
    ]
)


def create_lead_qualification_agent():
    """Create the lead qualification agent with explicit schema guidance."""

    model = get_chat_model()

    schema = json.dumps(
        LeadQualification.model_json_schema(),
        indent=2
    )

    prompt = LEAD_QUALIFICATION_PROMPT.partial(
        schema=schema
    )

    return prompt | model


import json



import json



import json


def qualify_lead(enquiry: str) -> LeadQualification:
    """Extract, normalize and validate customer enquiry data."""

    if not enquiry or not enquiry.strip():
        raise ValueError("Customer enquiry cannot be empty.")

    original_enquiry = enquiry.strip()

    agent = create_lead_qualification_agent()

    response = agent.invoke({
        "enquiry": original_enquiry
    })

    content = response.content

    if isinstance(content, list):
        content = "".join(
            item["text"]
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    try:
        parsed_data = json.loads(content)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(
            "The LLM did not return valid JSON."
        ) from exc

    # STEP 1: Normalize alternative field names.

    if "customer_name" not in parsed_data:
        parsed_data["customer_name"] = parsed_data.pop(
            "buyer_name", None
        )

    # STEP 2: Normalize property type.

    raw_property_type = str(
        parsed_data.get("property_type", "unknown")
    ).lower()

    if "apartment" in raw_property_type or "flat" in raw_property_type:
        parsed_data["property_type"] = "apartment"

    elif "villa" in raw_property_type:
        parsed_data["property_type"] = "villa"

    elif "plot" in raw_property_type:
        parsed_data["property_type"] = "plot"

    elif "commercial" in raw_property_type:
        parsed_data["property_type"] = "commercial"

    elif raw_property_type in {"other", "unknown"}:
        parsed_data["property_type"] = raw_property_type

    else:
        parsed_data["property_type"] = "unknown"

    # STEP 3: Preserve the original customer enquiry.

    parsed_data["enquiry"] = original_enquiry

    # STEP 4: Ensure a summary exists.

    if not parsed_data.get("qualification_summary"):
        parsed_data["qualification_summary"] = (
        "Customer enquiry received. "
        "Review the extracted requirements."
    )
    # STEP 5: Validate against our Pydantic schema.

    return LeadQualification.model_validate(parsed_data)
