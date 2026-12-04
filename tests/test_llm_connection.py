
from integrations.llm import get_chat_model


def main():
    print("Connecting to ESTAVIQUE LLM...")

    model = get_chat_model()

    response = model.invoke(
        "You are ESTAVIQUE, a real-estate intelligence platform. "
        "Introduce yourself in one sentence."
    )

    print("\nESTAVIQUE RESPONSE:")
    print(response.content)


if __name__ == "__main__":
    main()
