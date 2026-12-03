# Day 6 — Workflows, planning and LangGraph

## Objective
Create a controlled workflow that classifies an incoming message and routes it to one of three paths:
- `faq`: process or policy question, handled by an FAQ agent with RAG.
- `lead`: buyer requirement or lead-capture request, handled by a lead assistant.
- `other`: greeting or unrelated message, handled by a fixed response.

This follows the workshop's workflow pattern: a classifier node, focused agents, conditional edges and an explicit END for each branch.

## Run
```bash
python day_06/main.py
```

## What to test
Try:
- “What information do you need to qualify my enquiry?”
- “I want a 2-bedroom apartment in Rajahmundry with a 50 lakh budget in six months.”
- “Good morning.”
- “Can you guarantee that a property is available?”

The terminal prints each workflow update so you can inspect the route.

## Design boundary
The lead branch collects information but does not confirm property availability, a booking or a site visit. Human approval and resumable owner actions are part of Day 7 onwards.
