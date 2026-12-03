import json
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is missing. Configure your .env file.")

ROOT = Path(__file__).resolve().parents[1]
FAQ_PATH = ROOT / "data" / "faqs.json"
CHROMA_PATH = ROOT / "data" / "chroma"
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

llm = ChatGroq(model=MODEL, temperature=0.1, max_retries=2)

with FAQ_PATH.open("r", encoding="utf-8") as file:
    FAQS = json.load(file)

CHROMA_PATH.mkdir(parents=True, exist_ok=True)
chroma_client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = chroma_client.get_or_create_collection(name="estavique_approved_faqs")

existing = collection.count()
if existing == 0:
    collection.add(
        ids=[item["id"] for item in FAQS],
        documents=[item["text"] for item in FAQS],
        metadatas=[{"source": "project_faq_seed"} for _ in FAQS],
    )


@tool
def search_faq(question: str) -> str:
    """Search ESTAVIQUE's approved FAQ notes for lead qualification, privacy, property verification and site-visit process. Use for policy and process questions, not for live inventory or prices."""
    results = collection.query(query_texts=[question], n_results=min(3, collection.count()))
    documents = results.get("documents", [[]])[0]
    if not documents:
        return "No approved FAQ information was found. A human representative must verify the answer."
    return "\n".join(f"- {document}" for document in documents)


SYSTEM = """ROLE: You are ESTAVIQUE's real-estate enquiry assistant.
MEMORY: Remember the current customer's conversation within the supplied thread.
KNOWLEDGE: For process or policy questions, use search_faq and answer only from the retrieved text.
RULES:
- Never invent property listings, prices, availability, approvals, ownership or legal status.
- If the FAQ does not contain the answer, say a human representative must verify it.
- Do not mix information from different thread IDs.
- Do not claim that a site visit or booking is confirmed.
FORMAT: Professional, concise and clear.
"""

agent = create_agent(
    model=llm,
    tools=[search_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver(),
)


def chat(thread_id: str, message: str) -> str:
    """Run one turn in a distinct conversation thread."""
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config,
    )
    return result["messages"][-1].content


def main() -> None:
    print("ESTAVIQUE Day 5 assistant. Type 'exit' to stop.")
    print("Use a separate thread ID for each fictional customer.")
    while True:
        thread_id = input("\nThread ID (e.g. buyer-01): ").strip()
        if thread_id.lower() in {"exit", "quit", "bye"}:
            break
        if not thread_id:
            print("Thread ID cannot be empty.")
            continue
        message = input("You: ").strip()
        if message.lower() in {"exit", "quit", "bye"}:
            break
        if not message:
            continue
        try:
            print("\nESTAVIQUE:", chat(thread_id, message))
        except Exception as exc:
            print(f"Agent error: {exc}")


if __name__ == "__main__":
    main()
