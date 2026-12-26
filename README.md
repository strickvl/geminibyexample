# Gemini by Example

A hands-on introduction to the Google Gemini API in Python through annotated example programs.

## Overview

Gemini by Example provides step-by-step tutorials for learning the Google Gemini API with the `google-genai` Python SDK (`>=3.12.0`, Python `>=3.11`). New workflows default to the **Interactions API** (`client.interactions.create`), with `client.models.*` used for model metadata, token counting, embeddings, and local MCP sessions.

The project features:

- Introductory examples use `gemini-helium` (works on both free and paid API tiers)
- Flagship reasoning, tool-use, code-execution, and context-caching examples use `gemini-4-neon` (paid tier; swap to `gemini-helium` on a free key)
- Budget high-throughput examples use `gemini-3.5-flash-lite`
- Annotated Python examples paired side by side with explanations
- Runnable shell commands with expected outputs
- Examples organized into logical sections
- Automated verification tests (`pytest` and `ruff`)
- Agent-friendly Markdown exports: per-page `.md` URLs (`<example>.md` and `<example>/index.html.md`), `docs/llms.txt`, `docs/llms-full.txt` (`docs/llms-ctx.txt` alias), `robots.txt`, and `sitemap.xml`

## Project Structure

```
geminibyexample/
├── .github/workflows/ci.yml # Lint, test, and build checks
├── build_examples/
│   └── build_examples.py    # Compiles examples/ into data/examples.json
├── build_static_site.py     # Builds data/examples.json and static site in docs/
├── data/
│   ├── examples.json        # Compiled example data
│   └── sections.json        # Section definitions and example ordering
├── docs/                    # Generated static site (GitHub Pages)
│   ├── index.html
│   ├── index.html.md        # Markdown homepage mirror
│   ├── llms.txt             # Agent directory linking to per-page .md files
│   ├── llms-full.txt        # Full single-file code context (aliased at llms-ctx.txt)
│   ├── robots.txt           # Crawler rules and sitemap pointer
│   ├── sitemap.xml          # XML sitemap of all pages
│   └── ...                  # <id>/index.html, <id>.md, and <id>/index.html.md
├── examples/                # Source examples (001-basic-generation/, etc.)
├── generate_new_example.py  # Helper to draft a new example from official docs
├── pyproject.toml           # Project dependencies and tool config (uv)
└── tests/                   # Unit and repo-wide example quality tests
```

## Quickstart

Install dependencies with [`uv`](https://docs.astral.sh/uv/), run verification checks, and build the static site:

```bash
uv sync --dev
uv run ruff check build_examples build_static_site.py generate_new_example.py tests examples
uv run pytest
uv run python build_static_site.py
open docs/index.html
```

To run any individual example locally, export your Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey):

```bash
export GEMINI_API_KEY="your-api-key"
uv run examples/001-basic-generation/basic-generation.py
```

## Working with Examples

Each example lives in `examples/NNN-example-name/` with a `.py` file, a `.sh` file, and a `<example-name>_links.txt` file:

```python
# Title of the Example
# One or two sentences describing what this example shows.

# Comments explain the code block that follows
from google import genai

client = genai.Client()
```

- The first comment block (with no blank line between title and description) becomes the page title and intro paragraph.
- Each following comment block appears in the left column alongside the code below it.
- The **Copy All Python** button and `llms-ctx.txt` copy the exact runnable source file verbatim.

For full guidelines, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
