> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [026-token-counting/](https://geminibyexample.com/026-token-counting/)

# Token counting

Count text and multimodal input tokens before sending a request, then inspect the billed token usage returned by the Interactions API.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` and a local `cat.jpg` file)
$ uv run token-counting.py
Text prompt tokens: 12
Multimodal prompt tokens (text + image): 271

Response:
- **Communication:** Cats purr to signal contentment, greet humans, or solicit food.
- **Self-soothing:** Purring helps calm cats when they are stressed, injured, or in pain.
- **Physical healing:** Low-frequency vibrations (25-150 Hz) may support bone and tissue repair.

Billed token usage:
  Input tokens:   12
  Output tokens:  68
  Thought tokens: 41
  Total tokens:   121
```

## Further Information

- [Gemini API Docs: Tokens](https://aistudio.google.com/docs/tokens)
