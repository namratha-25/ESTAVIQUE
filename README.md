# ESTAVIQUE — AI Lead Intelligence Assistant (Days 1–6)

**Product direction:** Real Estate Intelligence Platform  
**Tagline:** Intelligence for the Built World.  
**Initial workflow:** capture and qualify property enquiries, then route them to the right human workflow.

This repository adapts the AI Agents Workshop Days 1–6 from the Sweet Crumbs bakery case study to ESTAVIQUE. The daily learning progression is preserved:

| Day | Workshop concept | ESTAVIQUE implementation |
|---|---|---|
| 1 | First LLM API call | Ask a real-estate enquiry assistant one question |
| 2 | Prompts, history and Python foundations | Add ESTAVIQUE rules, conversation history, helper functions and error handling |
| 3 | First LangChain assistant and tests | Build a prompt chain and run a small test suite |
| 4 | Tools and structured data | Extract a lead profile, validate it with Pydantic and save a lead |
| 5 | Memory and RAG | Remember separate conversations and retrieve approved FAQs |
| 6 | Workflows and LangGraph | Route enquiries to FAQ, lead-qualification or fallback paths |

## Important scope and safety rules

- This is a learning MVP, not a production CRM.
- The repository contains no live property inventory. It must not invent listings, prices, availability, ownership, approvals or legal status.
- The sample FAQs describe ESTAVIQUE's intended workflow, not verified policies of a real estate agency.
- A site visit is not confirmed until a human representative verifies and confirms it.
- Use fictional test data while learning. Do not commit real customer data or API keys.
- Day 7 in the workshop adds VS Code hand-offs and owner approval. This Days 1–6 project intentionally stops before that approval workflow.

## Requirements

- Python 3.11 or 3.12 recommended
- VS Code
- A Groq API key
- Internet access for model calls and the first ChromaDB embedding-model download

## Setup in VS Code

### 1. Open the project

Unzip the project, then open the `estavique_ai_agent_days_1_to_6` folder in VS Code.

### 2. Create a virtual environment

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the API key

Copy `.env.example` to `.env`, then replace the placeholder with your own Groq API key.

**Never upload `.env` to GitHub.** It is excluded by `.gitignore`.

### 5. Run each day in order

From the project root:

```bash
python day_01/main.py
python day_02/main.py
python day_03/main.py
python day_04/main.py
python day_05/main.py
python day_06/main.py
```

Day 5 creates a local ChromaDB directory on first run. Day 4 saves leads to `data/leads.csv` by default.

## Optional Google Sheets connection (Day 4)

The workshop introduces Google Sheets. This project keeps local CSV as the default so the first run does not depend on cloud credentials. To enable Sheets:

1. Create a Google Cloud service account and enable the Google Sheets API and Google Drive API.
2. Download its JSON key securely. Do not commit it.
3. Share your target Google Sheet with the service account email.
4. Set `GOOGLE_SERVICE_ACCOUNT_FILE` and `GOOGLE_SHEET_ID` in `.env`.

If both variables are configured, Day 4 onwards attempts to append records to the configured sheet. Otherwise, it uses the local CSV file.

## Project structure

```text
estavique_ai_agent_days_1_to_6/
├── day_01/
│   ├── main.py
│   └── README.md
├── day_02/
│   ├── main.py
│   └── README.md
├── day_03/
│   ├── main.py
│   └── README.md
├── day_04/
│   ├── main.py
│   └── README.md
├── day_05/
│   ├── main.py
│   └── README.md
├── day_06/
│   ├── main.py
│   └── README.md
├── data/
│   └── faqs.json
├── tests/
│   └── day_03_tests.csv
├── .env.example
├── .gitignore
└── requirements.txt
```

## Troubleshooting

- **Missing API key:** check that `.env` exists and contains `GROQ_API_KEY=...`.
- **Model not found:** check the current model name available to your Groq account and update `GROQ_MODEL` in `.env`.
- **429 / rate limit:** wait and retry; avoid repeatedly running the same request.
- **Google Sheets error:** leave the two Google Sheets variables blank to use CSV, or verify service-account permissions.
- **ChromaDB first run is slow:** its default embedding model may need to download once.
- **PowerShell activation blocked:** use the VS Code terminal with an allowed activation policy, or run the environment's Python executable directly.

## Completion checklist

- [ ] Day 1 API call works.
- [ ] Day 2 assistant follows the ESTAVIQUE system rules and retains recent conversation history.
- [ ] Day 3 tests run and a pass rate is recorded.
- [ ] Day 4 lead fields are validated and a lead record is saved.
- [ ] Day 5 separate thread IDs do not mix conversation histories; RAG answers only from the FAQ collection.
- [ ] Day 6 workflow routes FAQ, lead and unrelated messages to the correct branch.
- [ ] No API key or real customer data is committed.

## Next stage

Day 7: move from a single-process workflow to a VS Code hand-off architecture with validated state, LangGraph checkpointing, and explicit human approval before consequential owner actions.
