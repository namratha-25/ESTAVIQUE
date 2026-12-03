# Day 4 — Tools, Pydantic lead records and saving data

## Objective
Give the assistant tools it can call, validate a lead with Pydantic, and persist the record. Local CSV is the default; Google Sheets is supported when credentials are configured.

## Run
```bash
python day_04/main.py
```

## Try
- “I’m Ananya. I’m looking for a 2-bedroom apartment in Rajahmundry with a budget of 45 to 55 lakh in the next six months.”
- “Can you guarantee a property is available?”
- “Book a site visit for tomorrow.”

The assistant should collect and validate lead details. It must not claim a site visit is confirmed.

## Optional structured extraction
The program also demonstrates `llm.with_structured_output(LeadProfile)` to convert a free-form enquiry into a validated data object. Review the extracted fields before saving.
