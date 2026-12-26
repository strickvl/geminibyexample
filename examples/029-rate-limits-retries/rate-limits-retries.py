# Rate limits and retries
# Configure automatic exponential backoff retries and request timeouts for transient API errors and rate limits.

from google import genai
from google.genai import types
from google.genai._interactions import APIError, APIStatusError

# Configure HTTP timeouts (in milliseconds) and exponential backoff retries directly on
# the client. The SDK automatically retries matching transient status codes (like `429`
# rate limits and `5xx` server errors) with jittered delays.
client = genai.Client(
    http_options=types.HttpOptions(
        timeout=30_000,
        retry_options=types.HttpRetryOptions(
            attempts=5,
            initial_delay=1.0,
            max_delay=60.0,
            exp_base=2.0,
            jitter=1.0,
            http_status_codes=[408, 429, 500, 502, 503, 504],
        ),
    )
)

# Note on exception types: `client.interactions.*` raises `google.genai._interactions.APIError`
# (and its subclass `APIStatusError` for HTTP status failures), whereas `client.models.*`
# raises `google.genai.errors.APIError`.
try:
    interaction = client.interactions.create(
        model="gemini-helium",
        input="Tell me a short, funny story about a cat chasing a laser pointer.",
    )
    print(interaction.output_text)
except APIStatusError as e:
    print(f"API request failed with HTTP {e.status_code}: {e.message}")
except APIError as e:
    print(f"API error after retries: {e}")
