import argparse
import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is missing. Configure your .env file.")

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
llm = ChatGroq(model=MODEL, temperature=0.2, max_retries=2)

SYSTEM = """ROLE: You are ESTAVIQUE's real-estate enquiry assistant.
TASK: Understand a prospective buyer's requirements and explain the next information needed.
QUALIFICATION: Preferred location, property type, budget range and purchase timeline.
RULES:
- Never invent property listings, prices, availability, legal status, approvals or ownership.
- Do not claim that a property is suitable without verified listing data.
- A human representative must verify availability and confirm site visits.
- If the answer is not in the approved facts, say it needs human verification.
FORMAT: Professional, concise and clear. Ask one useful follow-up question at a time.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
chain = prompt | llm | StrOutputParser()

conversation_history = []


def ask(question: str) -> str:
    """Ask the assistant and append the exchange to this process's history."""
    answer = chain.invoke({"history": conversation_history, "question": question})
    conversation_history.extend([
        HumanMessage(content=question),
        AIMessage(content=answer),
    ])
    return answer


def run_tests(path: Path) -> None:
    """Run simple phrase-presence smoke tests from a CSV file."""
    with path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        expected = row["must_include"].strip().lower()
        ok = expected in answer.lower()
        passed += int(ok)
        print(("PASS" if ok else "REVIEW") + f" | {row['question']}")
        print(f"  Expected phrase: {expected!r}")
        print(f"  Response: {answer[:240]}\n")

    total = len(rows)
    rate = (passed / total * 100) if total else 0
    print(f"Smoke-test result: {passed}/{total} ({rate:.0f}%).")
    print("Review every response; phrase matching alone does not prove correctness.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run the CSV smoke tests.")
    args = parser.parse_args()

    if args.test:
        run_tests(Path(__file__).resolve().parents[1] / "tests" / "day_03_tests.csv")
        return

    print("ESTAVIQUE Day 3 assistant. Type 'exit' to stop.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit", "bye"}:
            break
        if question:
            try:
                print("\nESTAVIQUE:", ask(question))
            except Exception as exc:
                print(f"Assistant error: {exc}")


if __name__ == "__main__":
    main()
