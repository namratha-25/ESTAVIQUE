import json
import os
from pathlib import Path
from typing import Literal, Optional

import chromadb
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is missing. Configure your .env file.")

ROOT = Path(__file__).resolve().parents[1]
FAQ_PATH = ROOT / "data" / "faqs.json"
CHROMA_PATH = ROOT / "data" / "chroma"
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

llm = ChatGroq(model=MODEL, temperature=0.1, max_retries=2)

# ---------- Approved knowledge base ----------
with FAQ_PATH.open("r", encoding="utf-8") as file:
    FAQS = json.load(file)

CHROMA_PATH.mkdir(parents=True, exist_ok=True)
chroma_client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = chroma_client.get_or_create_collection(name="estavique_approved_faqs")
if collection.count() == 0:
    collection.add(
        ids=[item["id"] for item in FAQS],
        documents=[item["text"] for item in FAQS],
    )


@tool
def search_faq(question: str) -> str:
    """Search approved ESTAVIQUE process notes about lead qualification, privacy, property verification and site visits."""
    results = collection.query(query_texts=[question], n_results=min(3, collection.count()))
    docs = results.get("documents", [[]])[0]
    return "\n".join(docs) if docs else "No approved answer found; ask a human representative."


# ---------- Focused agents ----------
FAQ_PROMPT = """You answer ESTAVIQUE process and policy questions.
Use search_faq for relevant approved information. Do not invent property facts.
If the answer is not found, say a human representative must verify it.
Do not promise availability or site visits. Keep the answer concise."""

LEAD_PROMPT = """You qualify buyer enquiries for ESTAVIQUE.
Collect preferred location, property type, budget range and purchase timeline.
Ask for missing details one at a time. Do not request identity documents or bank details.
Do not invent property listings, prices or availability.
Do not claim a lead is saved unless a save tool is available and confirms success.
Do not confirm a site visit or booking. Keep the answer concise."""

faq_agent = create_agent(
    model=llm,
    tools=[search_faq],
    system_prompt=FAQ_PROMPT,
)

lead_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=LEAD_PROMPT,
)


# ---------- Shared graph state and classifier ----------
class EstaviqueState(TypedDict):
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    intent: Literal["lead", "faq", "other"] = Field(
        description=(
            "lead = a buyer is describing a requirement, asking to buy, or sharing "
            "budget/location/property preferences; faq = asks about ESTAVIQUE's "
            "process, privacy, verification or site-visit rules; other = greeting "
            "or unrelated request"
        )
    )


classifier = llm.with_structured_output(Intent)


def classify(state: EstaviqueState) -> dict:
    """Classify the incoming message into a supported workflow branch."""
    result = classifier.invoke(state["message"])
    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    """Invoke one focused agent and return its final text."""
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    return result["messages"][-1].content


def answer_faq(state: EstaviqueState) -> dict:
    return {"reply": ask_agent(faq_agent, state["message"])}


def qualify_lead(state: EstaviqueState) -> dict:
    return {"reply": ask_agent(lead_agent, state["message"])}


def other(state: EstaviqueState) -> dict:
    return {
        "reply": (
            "Hello from ESTAVIQUE. I can help organise a property enquiry or explain "
            "our lead-qualification and verification process."
        )
    }


def route(state: EstaviqueState) -> str:
    return state["intent"]


builder = StateGraph(EstaviqueState)
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("lead", qualify_lead)
builder.add_node("other", other)

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route,
    {
        "faq": "faq",
        "lead": "lead",
        "other": "other",
    },
)
builder.add_edge("faq", END)
builder.add_edge("lead", END)
builder.add_edge("other", END)

graph = builder.compile()


def main() -> None:
    print("ESTAVIQUE Day 6 LangGraph workflow. Type 'exit' to stop.")
    while True:
        message = input("\nCustomer: ").strip()
        if message.lower() in {"exit", "quit", "bye"}:
            break
        if not message:
            continue

        print("\nWorkflow trace:")
        final_state = None
        try:
            for update in graph.stream(
                {"message": message, "intent": "", "reply": ""},
                stream_mode="updates",
            ):
                print(update)
                for node_update in update.values():
                    if "reply" in node_update:
                        final_state = node_update["reply"]
            print("\nESTAVIQUE:", final_state or "No response was produced.")
        except Exception as exc:
            print(f"Workflow error: {exc}")


if __name__ == "__main__":
    main()
