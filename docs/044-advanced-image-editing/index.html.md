> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [044-advanced-image-editing/](https://geminibyexample.com/044-advanced-image-editing/)

# Advanced image editing with Nano Banana 3

Generate layered editable SVGs and apply hard mask-based image edits using Nano Banana 3.

## Code

```python
# Import standard library helpers, Pillow for creating a lossless mask, and the Google GenAI SDK.
import base64
import io
from pathlib import Path

from google import genai
from PIL import Image, ImageDraw

# SVG layering and mask annotations require `v1beta`; allow a 300s timeout for 2K generation.
# Do not set `max_output_tokens` when requesting image outputs from `gemini-nano-banana-3`.
client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})

# 1. Layered editable SVG generation: request both an editable vector SVG and a 2K raster preview.
svg_interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=(
        "Design a minimalist mid-century astronomy exhibition poster titled "
        "'ECLIPSE 2026' with clean geometric planets and bold typography."
    ),
    response_modalities=["text", "image"],
    response_format={"type": "image", "aspect_ratio": "3:4", "image_size": "2K"},
    generation_config={
        "image_config": {"task": "svg_layering"},
        "thinking_level": "medium",
    },
)

# Iterate `model_output` steps to save both the layered SVG file and the PNG preview.
preview_path = Path("poster_preview.png")
for step in svg_interaction.steps or []:
    if step.type != "model_output":
        continue
    for item in step.content or []:
        mime = str(getattr(item, "mime_type", None) or "")
        data = getattr(item, "data", None)
        if not data:
            continue
        if "svg" in mime:
            svg_bytes = base64.b64decode(data)
            Path("poster.svg").write_bytes(svg_bytes)
            print(f"Saved poster.svg ({len(svg_bytes):,} bytes)")
        elif mime.startswith("image/"):
            preview_bytes = base64.b64decode(data)
            preview_path.write_bytes(preview_bytes)
            print(f"Saved {preview_path} ({len(preview_bytes):,} bytes)")

# 2. Hard mask-based editing: build a lossless PNG mask matching the base image dimensions.
# Pixels with luminance >127 (white) are edited; pixels <=127 (black) are preserved unchanged.
base_bytes = preview_path.read_bytes()
with Image.open(io.BytesIO(base_bytes)) as base_img:
    width, height = base_img.size

mask_img = Image.new("L", (width, height), color=0)
draw = ImageDraw.Draw(mask_img)
draw.rectangle(
    [int(width * 0.25), int(height * 0.20), int(width * 0.75), int(height * 0.55)],
    fill=255,
)
mask_buf = io.BytesIO()
mask_img.save(mask_buf, format="PNG")
mask_bytes = mask_buf.getvalue()

# Tag each input image with an `image_metadata` annotation identifying `base_image` and `mask`.
mask_interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=[
        {
            "type": "image",
            "data": base64.b64encode(base_bytes).decode("utf-8"),
            "mime_type": "image/png",
            "annotations": [
                {"type": "image_metadata", "reference_type": "base_image"}
            ],
        },
        {
            "type": "image",
            "data": base64.b64encode(mask_bytes).decode("utf-8"),
            "mime_type": "image/png",
            "annotations": [
                {"type": "image_metadata", "reference_type": "mask"}
            ],
        },
        {
            "type": "text",
            "text": "Replace the masked area with a glowing ringed planet in warm gold.",
        },
    ],
    response_format={"type": "image", "mime_type": "image/png"},
)

# Decode and save the hard-masked edit output.
edited_bytes = base64.b64decode(mask_interaction.output_image.data)
Path("edited.png").write_bytes(edited_bytes)
print(f"Saved edited.png ({len(edited_bytes):,} bytes)")
```

## Running the Example

```shell
# Install the Google GenAI SDK and Pillow
$ uv pip install google-genai pillow

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the layered SVG and hard-mask editing example
$ uv run advanced-image-editing.py
Saved poster.svg (48,912 bytes)
Saved poster_preview.png (1,426,804 bytes)
Saved edited.png (1,489,310 bytes)
```

## Further Information

- [Gemini API Docs: Image Generation](https://aistudio.google.com/docs/image-generation)
