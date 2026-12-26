> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [052-webhooks/](https://geminibyexample.com/052-webhooks/)

# Event-driven webhooks

Receive push notifications for background interactions and batch jobs with static webhooks, dynamic per-request webhooks, and HMAC-SHA256 verification.

## Code

```python
import base64
import hashlib
import hmac
import time

from google import genai

# Initialize the default `v1` client using `GEMINI_API_KEY` from the environment.
client = genai.Client()


# Helper to verify Standard Webhooks HMAC-SHA256 signatures on static webhook deliveries.
# Static webhooks sign payloads with HMAC-SHA256 (`v1,...`), whereas dynamic webhooks
# sign payloads with Ed25519 keys published via JWKS (`v1a,...`).
def verify_static_webhook(
    raw_body: bytes,
    webhook_id: str,
    timestamp: str,
    signature_header: str,
    secret: str,
) -> bool:
    try:
        ts = int(timestamp)
    except ValueError:
        return False

    # Reject deliveries outside a 5-minute replay window.
    if abs(time.time() - ts) > 300:
        return False

    # Decode the signing secret after stripping the `whsec_` prefix.
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signed_content = f"{webhook_id}.{timestamp}.".encode() + raw_body
    expected = base64.b64encode(hmac.new(key, signed_content, hashlib.sha256).digest()).decode()

    # The `webhook-signature` header may hold space-separated versioned signatures during rotation.
    for entry in signature_header.split(" "):
        version, _, sig = entry.partition(",")
        if version == "v1" and hmac.compare_digest(sig, expected):
            return True
    return False


# 1. Static webhook lifecycle: register an endpoint for project-wide events.
wh = client.webhooks.create(
    name="nightly-jobs",
    uri="https://my-api.example.com/gemini-webhook",
    subscribed_events=[
        "interaction.completed",
        "interaction.failed",
        "batch.succeeded",
    ],
)

try:
    # Store `new_signing_secret` immediately — the API returns it ONLY ONCE at creation time.
    signing_secret = wh.new_signing_secret
    print(f"Created static webhook: {wh.id} (secret received: {bool(signing_secret)})")

    # List registered webhooks via `.webhooks` (`client.webhooks.list()` returns a `WebhookListResponse`).
    for existing in client.webhooks.list().webhooks or []:
        print(f"Registered webhook: {existing.id} -> {existing.uri}")

    # Send a test delivery to confirm your endpoint accepts and verifies webhook requests.
    client.webhooks.ping(id=wh.id)
    print(f"Sent ping event to {wh.id}")

    # 2. Dynamic per-request webhook: attach a destination URL to a single background interaction.
    # Static webhooks sign deliveries with Standard Webhooks HMAC-SHA256 (`v1,...`),
    # whereas dynamic webhooks sign deliveries with Ed25519 JWKS (`v1a,...`).
    interaction = client.interactions.create(
        model="gemini-helium",
        input="Write a concise release checklist for a Python package.",
        background=True,
        webhook_config={
            "uris": ["https://my-api.example.com/gemini-dynamic"],
            "user_metadata": {"job_group": "release-prep"},
        },
    )
    print(f"Started background interaction: {interaction.id}")

    # 3. Demonstrate static webhook HMAC-SHA256 verification locally with a sample payload.
    if signing_secret:
        sample_body = b'{"type":"interaction.completed","id":"int_123"}'
        sample_id = "msg_01HZY9W7EXAMPLE"
        sample_ts = str(int(time.time()))
        key = base64.b64decode(signing_secret.removeprefix("whsec_"))
        digest = hmac.new(
            key,
            f"{sample_id}.{sample_ts}.".encode() + sample_body,
            hashlib.sha256,
        ).digest()
        sig_header = f"v1,{base64.b64encode(digest).decode()}"
        is_valid = verify_static_webhook(
            sample_body, sample_id, sample_ts, sig_header, signing_secret
        )
        print(f"Sample static webhook signature valid: {is_valid}")
finally:
    # Clean up the demo static webhook so it does not linger on your project.
    client.webhooks.delete(id=wh.id)
    print(f"Deleted static webhook: {wh.id}")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the webhooks example
$ uv run webhooks.py
Created static webhook: webhooks/wh_01J9EXAMPLE8A2B (secret received: True)
Registered webhook: webhooks/wh_01J9EXAMPLE8A2B -> https://my-api.example.com/gemini-webhook
Sent ping event to webhooks/wh_01J9EXAMPLE8A2B
Started background interaction: interactions/int_01J9EXAMPLE4C5D
Sample static webhook signature valid: True
Deleted static webhook: webhooks/wh_01J9EXAMPLE8A2B
```

## Further Information

- [Gemini API Docs: Webhooks](https://aistudio.google.com/docs/webhooks)
