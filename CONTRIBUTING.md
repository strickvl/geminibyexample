# Contributing to Gemini by Example

Thank you for contributing to Gemini by Example! This guide covers how to add or update examples and verify the site locally.

## Adding a New Example

### 1. Create a Directory

Create a numbered directory inside `examples/`:

```
examples/034-your-example-name/
```

### 2. Add the Python File

Create `your-example-name.py` inside that directory. Keep the title on line 1 and the description immediately on lines 2+ with no blank line between them:

```python
# Your Example Title
# A short description of what this example demonstrates.

# Import the Google GenAI SDK
from google import genai

# Create a client (reads GEMINI_API_KEY from the environment automatically)
client = genai.Client()

# Call the Interactions API with the default general-purpose model
interaction = client.interactions.create(
    model="gemini-helium",
    input="Explain durable execution in two sentences.",
)
print(interaction.output_text)
```

#### Rules Enforced by CI

- Use `google-genai` (`from google import genai`) and `genai.Client()` — never hardcode `"YOUR_API_KEY"` or import legacy `google.generativeai`.
- Use current active models (`gemini-helium`, `gemini-3.5-flash-lite`, `gemini-4-neon`, `gemini-4-carbon`, `gemini-nano-banana-3`, `gemini-embedding-2`, `gemini-transcribe-1`, etc.) — CI blocks retired model IDs.
- Omit deprecated sampling parameters (`temperature`, `top_p`, `top_k`) on Gemini 3.5+/4 models.
- Never name a `.py` file after a third-party package it imports (for example, `litellm-example.py`, not `litellm.py`).
- Pass `uv run ruff check` and `uv run pytest`.

### 3. Add the Shell Script

Create `your-example-name.sh` showing how to install dependencies and run the exact `.py` filename:

```bash
# Install the Google GenAI SDK
$ uv pip install google-genai

# Export your API key and run the example
$ export GEMINI_API_KEY="your-api-key"
$ uv run your-example-name.py
Expected output goes here...
```

#### Shell Script Format

- Lines starting with `# ` explain the command that follows (multi-line `# ` blocks are supported).
- Lines starting with `$ ` are commands to run.
- Everything after a command until the next command or command-comment block is rendered as output.
- Include every third-party package imported in your `.py` file in the install command.

### 4. Add Official Documentation Links

Create `your-example-name_links.txt` with one official `https://aistudio.google.com/docs/...` URL per line.

### 5. Add Images (Optional)

Add PNG/JPG/GIF files to the example directory. Prefix filenames like `01-generated-output.png` — the part after the prefix becomes the image caption and `alt` text.

### 6. Register the Example in `data/sections.json`

Add your directory ID to the right section in `data/sections.json`. Section order in `sections.json` controls both the index page and Previous/Next navigation:

```json
{
  "sections": [
    {
      "id": "001-basic-text",
      "title": "Text & Reasoning",
      "description": "Core text generation, streaming, system instructions, thinking levels, and structured outputs.",
      "order": 1,
      "examples": ["001-basic-generation", "002-streaming-text", "034-your-example-name"]
    }
  ]
}
```

## Building and Verifying

```bash
uv sync --dev
uv run ruff check build_examples build_static_site.py tests examples
uv run pytest
uv run python build_static_site.py
```

Open `docs/index.html` in your browser to preview your changes.

## Submission Process

1. Fork the repository and create a branch.
2. Add or update your example and rebuild `docs/`.
3. Verify `uv run pytest` and `uv run ruff check` pass.
4. Open a pull request describing your change.
