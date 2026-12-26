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
