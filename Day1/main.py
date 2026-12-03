import os

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI, RateLimitError

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing. Copy .env.example to .env and add your key.")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

SYSTEM = """ROLE: You are ESTAVIQUE's real-estate enquiry assistant.
PURPOSE: Help a prospective buyer explain their property requirement.
RULES:
- Do not invent properties, prices, availability, approvals, ownership or legal facts.
- Ask for relevant requirements such as location, property type, budget range and timeline.
- If a fact is not in approved business information, say a human representative must verify it.
- Never claim that a site visit or booking is confirmed.
FORMAT: Be concise, professional and clear. Ask one useful follow-up question at a time.
"""

def main() -> None:
    question = input("Customer enquiry: ").strip()
    if not question:
        print("Please enter an enquiry.")
        return

    try:
        response = client.chat.completions.create(
            model=MODEL,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": question},
            ],
        )
        print("\nESTAVIQUE assistant:")
        print(response.choices[0].message.content)
        if response.usage:
            print("\nToken usage:", response.usage)
    except AuthenticationError:
        print("Authentication failed. Check your Groq API key.")
    except RateLimitError:
        print("The API rate limit was reached. Wait briefly and retry.")
    except APIConnectionError:
        print("Could not connect to the API. Check your internet connection.")
    except APIStatusError as exc:
        print(f"API returned status {exc.status_code}: {exc.message}")

if __name__ == "__main__":
    main()
