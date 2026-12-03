# Day 5 — Conversation memory and RAG with ChromaDB

## Objective
Give the assistant two distinct forms of memory:
1. Conversation memory: a checkpointer stores messages by `thread_id`.
2. Knowledge retrieval: ChromaDB searches approved FAQ text by meaning.

## Run
```bash
python day_05/main.py
```

## Try
1. Enter thread ID `buyer-01`; tell the assistant a fictional buyer name and requirement.
2. Ask a follow-up that depends on the earlier message.
3. Switch to `buyer-02` and ask what the first buyer said. It must not know.
4. Ask about availability or site visits. The assistant must refer to the approved FAQ and human verification.

## Important
`InMemorySaver` keeps conversation state only while the process is running. It is not durable production storage. Day 7 introduces checkpointing and resume behaviour for the VS Code workflow.
