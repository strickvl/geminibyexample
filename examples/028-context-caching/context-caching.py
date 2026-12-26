# Context caching
# Reduce latency and input token costs on repeated queries over large documents using Gemini 4 implicit context caching.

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
