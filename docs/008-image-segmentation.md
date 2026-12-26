> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [008-image-segmentation/](https://geminibyexample.com/008-image-segmentation/)

# Image segmentation

Extract a subject onto a transparent RGBA PNG cutout using Nano Banana 3 native background removal.

## Code

```python
# Import standard library helpers, `httpx`, and the Google GenAI SDK.
import base64
from pathlib import Path

import httpx
from google import genai

# Transparent cutout segmentation uses the `v1beta` API version.
client = genai.Client(http_options={"api_version": "v1beta"})

# Download a sample cat image and base64-encode its bytes.
resp = httpx.get("https://cataas.com/cat", follow_redirects=True)
resp.raise_for_status()
mime_type = resp.headers.get("content-type", "image/jpeg").split(";")[0]
image_b64 = base64.b64encode(resp.content).decode("utf-8")

# Ask Nano Banana 3 to segment the cat directly onto a transparent RGBA PNG.
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=[
        {"type": "image", "data": image_b64, "mime_type": mime_type},
        {
            "type": "text",
            "text": "Segment the cat cleanly and remove the entire background.",
        },
    ],
    response_format={
        "type": "image",
        "background": "transparent",
        "mime_type": "image/png",
        "image_size": "2K",
    },
)

# Decode and save the transparent RGBA cutout.
cutout_bytes = base64.b64decode(interaction.output_image.data)
output_path = Path("cat-cutout.png")
output_path.write_bytes(cutout_bytes)
print(f"Saved transparent cutout to {output_path} ({len(cutout_bytes):,} bytes)")
```

## Running the Example

```shell
# Install the Google GenAI SDK and `httpx`
$ uv pip install google-genai httpx

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run image-segmentation.py
Saved transparent cutout to cat-cutout.png (842,190 bytes)
```

## Further Information

- [Gemini API Docs: Image Generation](https://aistudio.google.com/docs/image-generation)
- [Gemini API Docs: Image Understanding](https://aistudio.google.com/docs/image-understanding)
