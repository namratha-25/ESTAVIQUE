
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


load_dotenv()

PROVIDER_KEY_MAP = {
    "groq": "GROQ_API_KEY",
    "google_genai": "GOOGLE_API_KEY",
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}


def get_chat_model():
    """Create a chat model using the configured LLM provider."""

    provider = os.getenv("LLM_PROVIDER", "groq").strip().lower()
    model_name = os.getenv("LLM_MODEL", "").strip()

    if provider not in PROVIDER_KEY_MAP:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            f"Supported providers: {', '.join(PROVIDER_KEY_MAP)}"
        )

    if not model_name:
        raise ValueError("LLM_MODEL is missing from the .env file.")

    api_key_name = PROVIDER_KEY_MAP[provider]
    api_key = os.getenv(api_key_name)

    if not api_key:
        raise ValueError(
            f"{api_key_name} is missing from the .env file."
        )

    temperature = float(os.getenv("LLM_TEMPERATURE", "0.2"))

    return init_chat_model(
    model=model_name,
    model_provider=provider,
    api_key=api_key,
    temperature=temperature,
    model_kwargs={
        "response_format": {"type": "json_object"}
    } if provider == "groq" else {},
)
