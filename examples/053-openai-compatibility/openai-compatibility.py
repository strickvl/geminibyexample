# OpenAI SDK compatibility
# Call Gemini chat completions, reasoning controls, Pydantic structured outputs, and embeddings through the OpenAI Python SDK.

import os

from openai import OpenAI
from pydantic import BaseModel

# Point the standard OpenAI client at Gemini's OpenAI-compatible endpoint using your Gemini API key.
client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# 1. Chat completions with `reasoning_effort` mapped to Gemini's `thinking_level`.
# Supported values map to thinking levels (`low`, `medium`, `high`);
# `minimal` is only supported on `gemini-helium` (which also works on the free tier).
chat = client.chat.completions.create(
    model="gemini-4-neon",
    reasoning_effort="medium",
    messages=[
        {"role": "system", "content": "You are a concise software architecture advisor."},
        {
            "role": "user",
            "content": "Give two practical reasons to prefer idempotent webhook handlers.",
        },
    ],
)
print(chat.choices[0].message.content)


# 2. Structured outputs with Pydantic using `client.beta.chat.completions.parse`.
class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]


completion = client.beta.chat.completions.parse(
    model="gemini-helium",
    messages=[
        {"role": "system", "content": "Extract the event details."},
        {
            "role": "user",
            "content": "Alice and Bob are hosting a Gemini API workshop on Friday, June 12.",
        },
    ],
    response_format=CalendarEvent,
)
event = completion.choices[0].message.parsed
print(f"\nParsed event: {event}")

# 3. Embeddings through the same OpenAI client using `gemini-embedding-2`.
embedding = client.embeddings.create(
    model="gemini-embedding-2",
    input="Gemini works with the OpenAI Python SDK.",
)
print(f"\nEmbedding vector dimension: {len(embedding.data[0].embedding)}")
