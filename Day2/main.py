import os
from functools import wraps

from dotenv import load_dotenv
from openai import APIConnectionError, AuthenticationError, OpenAI, RateLimitError

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing. Configure your .env file.")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

BUSINESS_FACTS = {
    "company": "ESTAVIQUE is a real-estate intelligence platform concept.",
    "workflow": "The assistant helps capture and organise buyer enquiries.",
    "qualification_fields": ["preferred location", "property type", "budget range", "purchase timeline"],
    "availability_rule": "Property availability must be checked against authorised current records.",
    "site_visit_rule": "A site visit is confirmed only by an authorised human representative.",
}

SYSTEM = f"""ROLE: You are ESTAVIQUE's buyer-enquiry assistant.
FACTS: {BUSINESS_FACTS}
RULES:
- Ask for missing qualification details one at a time.
- Never invent listings, prices, availability, legal status, approvals or ownership.
- Do not promise a site visit, booking, discount or callback.
- If the user asks for an unverified fact, explain that a human representative must confirm it.
- Do not ask for identity documents, bank details or other sensitive information.
MEMORY: Use the recent conversation history to understand follow-up questions.
FORMAT: Professional, concise and clear. Match the customer's language where practical.
"""

MAX_HISTORY_MESSAGES = 12
history = [{"role": "system", "content": SYSTEM}]


def log_call(func):
    """Print a small diagnostic line after a helper function runs."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[local function] {func.__name__} -> {result!r}")
        return result
    return wrapper


@log_call
def normalise_budget(minimum: int, maximum: int) -> str:
    """Validate and format a buyer's budget range in Indian rupees."""
    if minimum < 0 or maximum < 0:
        raise ValueError("Budget values cannot be negative.")
    if minimum > maximum:
        raise ValueError("Minimum budget cannot exceed maximum budget.")
    return f"₹{minimum:,}–₹{maximum:,}"


def chat(user_text: str) -> str:
    """Send a message with recent history and return the assistant response."""
    history.append({"role": "user", "content": user_text})
    recent_history = [history[0]] + history[1:][-MAX_HISTORY_MESSAGES:]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            temperature=0.2,
            messages=recent_history,
        )
        reply = response.choices[0].message.content or "I could not generate a response."
    except RateLimitError:
        reply = "The service is busy. Please try again in a minute."
    except AuthenticationError:
        reply = "There is an API configuration problem. Please contact the system owner."
    except APIConnectionError:
        reply = "I cannot reach the service right now. Please try again shortly."

    history.append({"role": "assistant", "content": reply})
    return reply


def main() -> None:
    print("ESTAVIQUE Day 2 assistant. Type 'exit' to stop.")
    print("Budget helper example:", normalise_budget(4_000_000, 6_000_000))
    while True:
        user_text = input("\nYou: ").strip()
        if user_text.lower() in {"exit", "quit", "bye"}:
            print("Assistant: Thank you. A property professional can help with the next step.")
            break
        if not user_text:
            continue
        print("\nESTAVIQUE:", chat(user_text))


if __name__ == "__main__":
    main()
