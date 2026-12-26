> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [006-editing-images/](https://geminibyexample.com/006-editing-images/)

# Editing images

Edit an existing image and apply multi-turn follow-up refinements with Nano Banana 3.

## Code

```python
# Import standard library helpers, `httpx`, and the Google GenAI SDK.
import base64
from pathlib import Path

import httpx
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Download a cat image to edit and base64-encode its bytes.
resp = httpx.get("https://cataas.com/cat", follow_redirects=True)
resp.raise_for_status()
mime_type = resp.headers.get("content-type", "image/jpeg").split(";")[0]
image_b64 = base64.b64encode(resp.content).decode("utf-8")

# Edit the uploaded image directly by pairing the image block with an editing instruction.
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=[
        {"type": "image", "data": image_b64, "mime_type": mime_type},
        {"type": "text", "text": "Add a small red wizard hat on the cat."},
    ],
    response_format={"type": "image", "mime_type": "image/png"},
)

# Save the first edited image.
first_edit = Path("cat_with_hat.png")
first_edit.write_bytes(base64.b64decode(interaction.output_image.data))
print(f"Saved first edit to {first_edit}")

# Refine the edited image in a second turn by chaining `previous_interaction_id`.
follow_up = client.interactions.create(
    model="gemini-nano-banana-3",
    previous_interaction_id=interaction.id,
    input="Now add a cozy starry night background behind the cat.",
    response_format={"type": "image", "mime_type": "image/png"},
)

# Save the multi-turn refined image.
final_edit = Path("cat_with_hat_night.png")
final_edit.write_bytes(base64.b64decode(follow_up.output_image.data))
print(f"Saved follow-up edit to {final_edit}")
```

## Running the Example

```shell
# Install the Google GenAI SDK and `httpx`
$ uv pip install google-genai httpx

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run editing-images.py
Saved first edit to cat_with_hat.png
Saved follow-up edit to cat_with_hat_night.png
```

*This example includes illustration images visible on the [web page](https://geminibyexample.com/006-editing-images/).*

## Further Information

- [Gemini API Docs: Image Generation](https://aistudio.google.com/docs/image-generation)
