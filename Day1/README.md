# Day 1 — First LLM API call

## Objective
Connect to the Groq API using the OpenAI-compatible Python client, send a system prompt and user message, and print the model response and token usage.

## Run
From the project root:
```bash
python day_01/main.py
```

## What to verify
- The program loads `GROQ_API_KEY` from `.env`.
- It sends the ESTAVIQUE system instructions and a sample property enquiry.
- It prints the response and token usage.
- It does not contain a hard-coded API key.

## Workshop adaptation
The workshop uses Google Colab Secrets. In VS Code, `python-dotenv` loads the key from `.env`, which is excluded from Git.
