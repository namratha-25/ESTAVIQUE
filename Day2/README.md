# Day 2 — Prompts, conversation history and Python foundations

## Objective
Build on Day 1 by adding a role/facts/rules/format system prompt, manual conversation history, a helper function with type hints and docstrings, and polite API error handling.

## Run
```bash
python day_02/main.py
```

## Try
1. Tell the assistant your name and property requirement.
2. Ask a follow-up such as “What budget did I mention?”
3. Ask it to guarantee an available property. It must refuse to guess and hand off for verification.
4. Type `exit` to stop.

## Limitation
History is held in process memory. Closing the program clears it. Day 5 introduces thread-based checkpoint memory.
