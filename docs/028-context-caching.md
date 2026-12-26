> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [028-context-caching/](https://geminibyexample.com/028-context-caching/)

# Context caching

Reduce latency and input token costs on repeated queries over large documents using Gemini 4 implicit context caching.

## Code

```python
from google import genai

# Initialize the client (reads `GEMINI_API_KEY` from the environment automatically).
client = genai.Client()

# Gemini 4 uses implicit context caching automatically — explicit `client.caches.create()`
# is not supported on Gemini 4 models. Any shared request prefix of at least 4,096 tokens
# is cached automatically with a 95% read discount, zero storage fee, and up to 12 hours
# of encrypted SSD durability.

# Upload a large document once via the Files API so we can reuse its URI across queries.
manual = client.files.upload(file="manual.pdf")
print(f"Uploaded {manual.name} ({manual.mime_type})")

# Keep the static system instruction and uploaded document identical and FIRST in every
# request, placing each varying question LAST so the prefix stays cacheable.
system_instruction = (
    "You are a technical documentation assistant. Answer questions concisely "
    "using only the provided product manual."
)

questions = [
    "What are the safety precautions before first startup?",
    "How do I reset the device to factory defaults?",
]

try:
    for index, question in enumerate(questions, start=1):
        # Uses `gemini-4-neon` (paid tier; swap to `gemini-helium` on the free tier).
        interaction = client.interactions.create(
            model="gemini-4-neon",
            system_instruction=system_instruction,
            input=[
                {
                    "type": "document",
                    "uri": manual.uri,
                    "mime_type": "application/pdf",
                },
                {"type": "text", "text": question},
            ],
        )

        # Compare `total_cached_tokens` across requests to observe the implicit cache hit.
        usage = interaction.usage
        cached = usage.total_cached_tokens if usage else 0
        total_in = usage.total_input_tokens if usage else 0
        print(f"\nQuery {index}: {question}")
        print(f"  Input tokens:  {total_in:,} (cached: {cached:,})")
        print(f"  Answer: {interaction.output_text}")
finally:
    # Delete the uploaded file when you are finished querying it.
    client.files.delete(name=manual.name)
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` and a local `manual.pdf` with 4,096+ tokens)
$ uv run context-caching.py
Uploaded files/9k3x2m8q4p1a (application/pdf)

Query 1: What are the safety precautions before first startup?
  Input tokens:  48,236 (cached: 0)
  Answer: Verify the power supply matches the rated voltage, keep vents unobstructed, and place the unit on a dry, level surface before turning it on.

Query 2: How do I reset the device to factory defaults?
  Input tokens:  48,235 (cached: 48,210)
  Answer: Hold the Reset button on the rear panel for 10 seconds while powered on until the status LED flashes amber three times.
```

## Further Information

- [Gemini API Docs: Caching](https://aistudio.google.com/docs/caching)
