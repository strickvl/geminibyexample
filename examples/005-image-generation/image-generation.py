# Image generation
# Generate high-resolution images with Nano Banana 3, Gemini's native image model that replaces Imagen.

# Import standard library helpers and the Google GenAI SDK.
import base64
from pathlib import Path

from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Generate a 2K 16:9 PNG with Nano Banana 3 (the successor to Imagen).
# Omit `max_output_tokens` when requesting image outputs.
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=(
        "A 3D-rendered cat wearing a starry wizard hat, casting a glowing spell "
        "in an enchanted forest, warm cinematic lighting."
    ),
    response_format={
        "type": "image",
        "mime_type": "image/png",
        "aspect_ratio": "16:9",
        "image_size": "2K",
    },
)

# Decode the base64 image payload and save it to disk.
image_bytes = base64.b64decode(interaction.output_image.data)
output_path = Path("cat-wizard.png")
output_path.write_bytes(image_bytes)
print(f"Saved {output_path} ({len(image_bytes):,} bytes)")
