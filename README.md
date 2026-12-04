
# ESTAVIQUE
### Intelligence for the Built World

**ESTAVIQUE** is an AI-powered real estate intelligence platform designed to streamline property enquiry processing, customer requirement analysis, lead qualification, and property matching.

The platform uses a modular multi-agent architecture to convert unstructured customer enquiries into structured requirements and route them through an intelligent workflow.

---

## 1. Problem Statement

Real estate businesses receive enquiries through multiple channels. Manually understanding customer requirements, qualifying leads, and identifying suitable properties can be time-consuming and inconsistent.

ESTAVIQUE addresses this challenge through an AI-driven workflow that:

- Extracts customer requirements from natural-language enquiries.
- Identifies essential missing information.
- Evaluates lead readiness.
- Matches qualified leads against property inventory.
- Generates follow-up instructions for incomplete enquiries.

## 2. Core Features

### AI-Powered Lead Qualification
- Extracts purchase purpose and property type.
- Identifies preferred locations and bedroom requirements.
- Understands customer budget and purchase timeline.
- Captures additional property preferences.

### Intelligent Lead Supervision
- Evaluates whether essential requirements are available.
- Separates property-matching readiness from contact completeness.
- Routes incomplete leads to information collection.
- Routes qualified leads to property matching.

### Property Matching Engine
- Filters properties by purpose and type.
- Checks preferred locations and bedroom requirements.
- Evaluates budget compatibility.
- Checks availability status.
- Normalizes equivalent feature descriptions.
- Calculates feature compatibility scores.
- Ranks matching properties.

### Workflow Orchestration
- Uses LangGraph to coordinate the qualification, supervision, and matching stages.
- Supports conditional routing based on lead completeness.

### API Integration
- FastAPI backend.
- Interactive Swagger documentation.
- Structured JSON request and response formats.

---

## 3. System Architecture

```text
                 CUSTOMER ENQUIRY
                         |
                         v
                FASTAPI APPLICATION
                         |
                         v
                LEAD QUALIFICATION
                    (LLM Agent)
                         |
                         v
                  LEAD SUPERVISOR
                         |
                  Conditional Routing
                    /          \
                   /            \
                  v              v
          INCOMPLETE LEAD    QUALIFIED LEAD
                  |              |
                  v              v
          REQUEST MISSING    PROPERTY MATCHING
          INFORMATION           ENGINE
                                   |
                                   v
                            PROPERTY INVENTORY
                                   |
                                   v
                            FEATURE SCORING
                                   |
                                   v
                             RANKED RESULTS
                                   |
                                   v
                            JSON API RESPONSE
```

## 4. Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| LLM Integration | LangChain |
| Workflow Orchestration | LangGraph |
| LLM Provider | Groq |
| Additional Provider Support | Gemini, OpenAI, Anthropic |
| Data Validation | Pydantic |
| Backend API | FastAPI |
| API Server | Uvicorn |
| Property Storage | JSON sample inventory |
| Testing | Python test modules |

The LLM provider is configurable through environment variables.

## 5. Project Structure

```text
ESTAVIQUE-Agent/
|
├── agents/
|   ├── lead_qualification.py
|   ├── lead_supervisor.py
|   └── property_matching.py
|
├── app/
|   ├── main.py
|   └── prompts.py
|
├── data/
|   └── properties.json
|
├── integrations/
|   ├── llm.py
|   └── property_inventory.py
|
├── models/
|   ├── lead.py
|   └── property.py
|
├── tests/
|   ├── test_llm_connection.py
|   ├── test_lead_model.py
|   ├── test_lead_qualification.py
|   ├── test_lead_supervisor.py
|   ├── test_property_model.py
|   ├── test_property_inventory.py
|   ├── test_property_matching.py
|   ├── test_lead_workflow.py
|   └── test_incomplete_lead_route.py
|
├── workflows/
|   └── lead_workflow.py
|
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Installation and Setup

### Prerequisites

- Python 3.12+
- pip
- Git
- Groq API key

### Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ESTAVIQUE-Agent
```

### Create virtual environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root.

```env
LLM_PROVIDER=groq
LLM_MODEL=openai/gpt-oss-20b
LLM_TEMPERATURE=0.2

GROQ_API_KEY=your_groq_api_key

GOOGLE_API_KEY=
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
```

Never commit API keys or your `.env` file to GitHub.

### Run the application

```bash
python -m uvicorn app.main:app --reload
```

Application URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

---

## 7. API Documentation

### GET /

Returns the platform status.

### GET /health

Checks API health.

Example response:

```json
{
  "status": "healthy",
  "service": "ESTAVIQUE API"
}
```

### POST /leads/process

Accepts a customer enquiry and executes the complete lead-processing workflow.

Example request:

```json
{
  "enquiry": "I want to buy a 3 BHK apartment in Rajahmundry with a budget around 80 lakh. I prefer a gated community with parking."
}
```

The response contains:

- Qualified lead information.
- Supervisor decision.
- Workflow status.
- Matched properties.
- Feature compatibility scores.
- Follow-up message when required.

---

## 8. Testing and Validation

The following tests have been executed successfully:

- Lead model validation.
- Lead qualification and supervision.
- Property model validation.
- Property inventory loading.
- Property matching.
- Budget and availability filtering.
- Location and bedroom filtering.
- Incomplete lead routing.
- End-to-end API execution.
- Feature synonym normalization.

### Verified Workflow Scenarios

**Scenario A: Qualified Lead**

Customer provides sufficient property requirements.

Expected result:
- Lead qualified.
- Property matching initiated.
- Matching properties returned.
- Results ranked by feature compatibility.

**Scenario B: Incomplete Lead**

Customer provides insufficient information.

Expected result:
- Lead marked incomplete.
- Property matching skipped.
- Missing requirements identified.
- Follow-up message generated.

---

## 9. Data Integrity and Current Limitations

The current property inventory contains fictional sample records for development and testing.

Records marked `sample` must not be interpreted as verified real-world listings.

The current prototype does not yet include:

- Live property database integration.
- Customer authentication.
- Persistent lead storage.
- Production property verification.
- Frontend dashboard.
- Automated customer notifications.
- Human approval and CRM integrations.

Property matching currently uses predefined filtering and feature compatibility rules. It is not a production-grade recommendation model.

---

## 10. Future Development Roadmap

### Phase 1 — Backend Expansion
- Database integration.
- Persistent lead management.
- Improved API architecture.

### Phase 2 — Advanced Intelligence
- Weighted property ranking.
- Semantic feature matching.
- Explainable property recommendations.
- Better location intelligence.

### Phase 3 — Business Automation
- Automated follow-ups.
- Customer communication integrations.
- Site-visit coordination.
- Human approval workflows.

### Phase 4 — Enterprise Platform
- Role-based access control.
- Multi-tenant architecture.
- Developer and agency dashboards.
- Analytics and reporting.

### Phase 5 — Production Deployment
- Cloud deployment.
- Monitoring and logging.
- Security hardening.
- Real-world pilot validation.

---

## 11. Vision

ESTAVIQUE aims to transform conventional real estate enquiry management into an intelligent, structured, and workflow-driven experience.

**ESTAVIQUE — Intelligence for the Built World.**
