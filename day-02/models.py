
import os
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel


def get_model():
    provider = os.getenv("LLM_PROVIDER", "openai")

    print(f"[PROVIDER] {provider}")

    if provider == "openai":
        return os.environ["OPENAI_MODEL"]

    elif provider == "solheim":
        client = AsyncOpenAI(
            api_key=os.environ["SOLHEIM_API_KEY"],
            base_url=os.environ["SOLHEIM_BASE_URL"]
        )

        return OpenAIChatCompletionsModel(
            model=os.environ["SOLHEIM_MODEL"],
            openai_client=client
        )

    else:
        raise ValueError(f"Unknown provider: {provider}")
