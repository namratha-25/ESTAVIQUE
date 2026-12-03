# Day 3 — First LangChain assistant and tests

## Objective
Replace the direct API call with a LangChain prompt → model → output-parser chain. Keep chat history and test the assistant with a CSV test set.

## Run
```bash
python day_03/main.py
```

## Run tests only
```bash
python day_03/main.py --test
```

## Test design
Each row has a question and a phrase that should appear in the response. LLM wording can vary, so these are basic smoke tests—not a complete evaluation system. Review failed responses manually and improve the prompt or test criteria.
