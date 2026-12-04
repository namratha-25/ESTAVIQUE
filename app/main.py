
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from workflows.lead_workflow import build_lead_workflow


app = FastAPI(
    title="ESTAVIQUE API",
    description="Real Estate Intelligence Platform",
    version="0.1.0"
)

# Build the workflow once when the application starts.
workflow = build_lead_workflow()


class EnquiryRequest(BaseModel):
    enquiry: str = Field(
        min_length=10,
        max_length=5000,
        description="Customer's original property enquiry"
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to ESTAVIQUE",
        "platform": "Real Estate Intelligence",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ESTAVIQUE API"
    }


@app.post("/leads/process")
def process_lead(request: EnquiryRequest):

    try:
        # Execute the complete LangGraph workflow.
        result = workflow.invoke({
            "enquiry": request.enquiry
        })

        lead = result.get("qualified_lead")
        matches = result.get("matched_properties", [])

        # Convert matched properties into JSON-compatible dictionaries.
        formatted_matches = []

        for match in matches:
            property_data = match["property"].model_dump(mode="json")

            formatted_matches.append({
                **property_data,
                "feature_score": match["feature_score"],
                "matched_features": match["matched_features"],
                "missing_features": match["missing_features"]
            })

        return {
            "platform": "ESTAVIQUE",
            "final_status": result.get("final_status"),
            "next_action": result.get("next_action"),
            "qualified_lead": (
                lead.model_dump(mode="json") if lead else None
            ),
            "supervisor_decision": result.get(
                "supervisor_decision"
            ),
            "matched_properties": formatted_matches,
            "follow_up_message": result.get("follow_up_message"),
            "data_notice": (
                "Property records marked 'sample' are fictional "
                "test data, not verified real-estate listings."
            )
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Lead processing failed. Check server logs."
        )
