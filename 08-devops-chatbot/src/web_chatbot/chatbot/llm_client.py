import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

SYSTEM_PROMPT = {
    "role": "system",
    "content": "You are a helpful assistant. You reply with concise answers.",
}

_client: Groq | None = None


def _get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set.")
        _client = Groq(api_key=api_key)
    return _client


def get_response(conversation_history):
    client = _get_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[SYSTEM_PROMPT] + conversation_history,
    )
    return response.choices[0].message.content
