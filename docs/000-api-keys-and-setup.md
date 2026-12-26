> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [000-api-keys-and-setup/](https://geminibyexample.com/000-api-keys-and-setup/)

# API keys, setup & model choices

Understand Gemini API key types, environment variable precedence, `v1` vs `v1beta` endpoints, and which model to pick across free and paid tiers.

## Code

```python
import os

from google import genai

# 1. Environment variable precedence: `GOOGLE_API_KEY` vs `GEMINI_API_KEY`.
# `genai.Client()` checks `GOOGLE_API_KEY` first, then `GEMINI_API_KEY`.
# If both are set in your shell, `GOOGLE_API_KEY` wins and the SDK logs a warning—
# a common reason requests hit the wrong Google Cloud project or billing tier.
google_key = os.getenv("GOOGLE_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

if google_key and gemini_key:
    print("Warning: Both GOOGLE_API_KEY and GEMINI_API_KEY are set; GOOGLE_API_KEY wins.")
elif google_key:
    print("Auth source: GOOGLE_API_KEY")
elif gemini_key:
    print("Auth source: GEMINI_API_KEY")
else:
    raise SystemExit(
        "No key found. Create an Authorization key at https://aistudio.google.com/apikey "
        "and run: export GEMINI_API_KEY='your-key'"
    )

# 2. Standard keys vs Authorization keys (May 2026+):
# New keys created in Google AI Studio are service-account-bound Authorization keys,
# scoped to the Gemini API by default. Unrestricted legacy standard keys are rejected.
# Tip: brand-new Authorization keys can take up to 60 seconds to activate—if your
# first call returns `HTTP 401` (`UNAUTHENTICATED`), wait a minute and retry.

# 3. Default `v1` client (Python `>=3.11`, `google-genai` `>=3.12.0`).
# Most examples use the Interactions API (`client.interactions.create`), which is now
# Google's default interface; `client.models.*` handles model metadata, token counting,
# embeddings, and batches.
client = genai.Client()

# 4. Choosing a model (free tier vs paid tier):
# - `gemini-helium`: free + paid default used for introductory examples.
# - `gemini-4-neon`: flagship paid model used in reasoning, tool-use, code-execution,
#   and caching examples (swap to `gemini-helium` if you are on a free key).
# - `gemini-3.5-flash-lite`: fastest, lowest-cost model for high-volume tasks.
# - `gemini-4-carbon`: heaviest paid model for hard math, science, and SWE.
interaction = client.interactions.create(
    model="gemini-helium",
    input="Reply with OK if my API key works.",
    generation_config={"max_output_tokens": 32},
)
print("v1 Interactions check:", interaction.output_text.strip())

# 5. `v1` vs `v1beta` endpoints:
# Starting in `google-genai` 3.0, the SDK defaults to API version `v1`.
# Preview/beta features (Decisions API, Deep Research, TTS, Lyria 4, Live API,
# Managed Agents, Tool Retrieval, Mid-conversation instructions, and
# Nano Banana 3 transparency/SVG/masks) require `v1beta`—either per client below
# or globally via `export GOOGLE_GENAI_API_VERSION=v1beta`.
beta_client = genai.Client(http_options={"api_version": "v1beta"})
print("v1beta client configured for beta/preview endpoints.")

# 6. Google AI Studio vs Vertex AI:
# The examples on this site use Google AI Studio API keys (`genai.Client()`).
# To run against Vertex AI instead, authenticate with Application Default Credentials
# and pass `vertexai=True`, `project="your-gcp-project"`, `location="global"`
# (or set `GOOGLE_GENAI_USE_VERTEXAI=true`).
```

## Running the Example

```shell
# Install the Google GenAI SDK (requires Python `>=3.11`)
$ uv pip install google-genai

# Create an Authorization key in Google AI Studio (https://aistudio.google.com/apikey)
# and export `GEMINI_API_KEY` (unset `GOOGLE_API_KEY` to avoid precedence surprises)
$ export GEMINI_API_KEY="your-api-key"

# Verify your key, env-var precedence, and SDK setup
$ uv run api-keys-and-setup.py
Auth source: GEMINI_API_KEY
v1 Interactions check: OK
v1beta client configured for beta/preview endpoints.
```

## Further Information

- [Gemini API Docs: Api Key](https://aistudio.google.com/docs/api-key)
- [Gemini API Docs: Choosing A Model](https://aistudio.google.com/docs/choosing-a-model)
- [Gemini API Docs: Interactions Overview](https://aistudio.google.com/docs/interactions-overview)
