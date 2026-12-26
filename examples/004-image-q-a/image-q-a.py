# Image question answering
# Analyze images with Gemini by sending inline base64 data or a remote image URL with media resolution control.

# Import the standard library, HTTP client, and Google GenAI SDK.
import base64

import httpx
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Download a sample cat image and base64-encode its bytes once.
resp = httpx.get("https://cataas.com/cat", follow_redirects=True)
resp.raise_for_status()
mime_type = resp.headers.get("content-type", "image/jpeg").split(";")[0]
image_b64 = base64.b64encode(resp.content).decode("utf-8")

# Send the inline base64 image with high media resolution for detailed inspection.
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "image",
            "data": image_b64,
            "mime_type": mime_type,
            "resolution": "high",
        },
        {"type": "text", "text": "Describe what is in this image."},
    ],
)

print("Inline base64 image:\n", interaction.output_text)

# You can also pass a remote image URL directly via `uri` without downloading it first.
url_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "image",
            "uri": "https://cataas.com/cat",
            "mime_type": "image/jpeg",
            "resolution": "medium",
        },
        {"type": "text", "text": "What colour is this cat's fur?"},
    ],
)

print("\nRemote URL image:\n", url_interaction.output_text)
