# Token counting
# Count text and multimodal input tokens before sending a request, then inspect the billed token usage returned by the Interactions API.

from pathlib import Path

from google import genai
from google.genai import types

# Initialize the client (reads `GEMINI_API_KEY` from the environment automatically).
client = genai.Client()
model = "gemini-helium"

# Token counting uses `client.models.count_tokens` (there is no
# `client.interactions.count_tokens` method).
prompt = "Explain why cats purr in three concise bullet points."
text_count = client.models.count_tokens(model=model, contents=prompt)
print(f"Text prompt tokens: {text_count.total_tokens}")

# Count tokens for multimodal input by combining text with raw image bytes.
image_bytes = Path("cat.jpg").read_bytes()
multimodal_count = client.models.count_tokens(
    model=model,
    contents=[
        "Describe this cat in one sentence.",
        types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
    ],
)
print(f"Multimodal prompt tokens (text + image): {multimodal_count.total_tokens}")

# Run the interaction and inspect the actual billed token counts in `interaction.usage`.
interaction = client.interactions.create(model=model, input=prompt)
print(f"\nResponse:\n{interaction.output_text}")

usage = interaction.usage
if usage:
    print("\nBilled token usage:")
    print(f"  Input tokens:   {usage.total_input_tokens}")
    print(f"  Output tokens:  {usage.total_output_tokens}")
    print(f"  Thought tokens: {usage.total_thought_tokens}")
    print(f"  Total tokens:   {usage.total_tokens}")
