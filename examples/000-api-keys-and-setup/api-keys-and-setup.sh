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
