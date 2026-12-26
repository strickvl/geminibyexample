> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [053-openai-compatibility/](https://geminibyexample.com/053-openai-compatibility/)

# OpenAI SDK compatibility

Call Gemini chat completions, reasoning controls, Pydantic structured outputs, and embeddings through the OpenAI Python SDK.

## Code

```python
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
```

## Running the Example

```shell
# Install the OpenAI SDK and Pydantic
$ uv pip install openai pydantic

# Set your Gemini API key
$ export GEMINI_API_KEY="your-api-key"

# Run the OpenAI compatibility example
$ uv run openai-compatibility.py
1. Safe retries: webhook providers retry failed or timed-out deliveries, so an idempotent handler avoids duplicate writes or charges.
2. Out-of-order resilience: keying updates on event IDs and timestamps prevents stale retries from overwriting newer state.

Parsed event: name='Gemini API workshop' date='Friday, June 12' participants=['Alice', 'Bob']

Embedding vector dimension: 3072
```

## Further Information

- [Gemini API Docs: Openai](https://aistudio.google.com/docs/openai)
