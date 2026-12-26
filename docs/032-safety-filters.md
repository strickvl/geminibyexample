> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [032-safety-filters/](https://geminibyexample.com/032-safety-filters/)

# Safety settings and filters

Configure per-category safety thresholds on the Interactions API and inspect interaction status cleanly.

## Code

```python
from google import genai

# Initialize the client (reads `GEMINI_API_KEY` from the environment automatically).
client = genai.Client()

# Gemini 2.5+ and Gemini 4 models default configurable safety filters to `off`,
# relying on built-in model safety unless you tighten specific categories.
# Supported categories include: `hate_speech`, `dangerous_content`, `harassment`,
# `sexually_explicit`, and `civic_integrity`.
# Thresholds: `block_low_and_above`, `block_medium_and_above`, `block_only_high`, `block_none`, `off`.
interaction = client.interactions.create(
    model="gemini-helium",
    input="Write a lighthearted reminder about keeping a community forum welcoming.",
    safety_settings=[
        {"type": "hate_speech", "threshold": "block_low_and_above"},
        {"type": "dangerous_content", "threshold": "block_medium_and_above"},
    ],
)

# Check `interaction.status` and `output_text` to handle blocked or incomplete responses cleanly.
print(f"Status: {interaction.status}")
if interaction.status == "completed" and interaction.output_text:
    print(interaction.output_text)
else:
    print("Response was blocked or did not produce text output.")
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` in your environment)
$ uv run safety-filters.py
Status: completed
Welcome! Treat everyone with respect, assume good intent when reading replies, and keep debates focused on ideas rather than people.
```

## Further Information

- [Gemini API Docs: Safety Settings](https://aistudio.google.com/docs/safety-settings)
