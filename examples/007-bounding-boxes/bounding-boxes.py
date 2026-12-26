# Bounding boxes
# Detect objects in an image with structured JSON output and convert normalized coordinates to pixel coordinates.

# Import standard library utilities, `httpx`, `Pillow`, Pydantic, and the Google GenAI SDK.
import base64
from io import BytesIO

import httpx
from google import genai
from PIL import Image
from pydantic import BaseModel


# Define Pydantic models for each `[ymin, xmin, ymax, xmax]` bounding box and the full list.
class BoundingBox(BaseModel):
    box_2d: list[int]
    label: str


class BoundingBoxes(BaseModel):
    objects: list[BoundingBox]


# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Download a sample cat image, base64-encode it, and read its actual pixel dimensions.
resp = httpx.get("https://cataas.com/cat", follow_redirects=True)
resp.raise_for_status()
mime_type = resp.headers.get("content-type", "image/jpeg").split(";")[0]
image_b64 = base64.b64encode(resp.content).decode("utf-8")

with Image.open(BytesIO(resp.content)) as img:
    width, height = img.size

# Request schema-constrained bounding boxes scaled from 0 to 1000.
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "image",
            "data": image_b64,
            "mime_type": mime_type,
            "resolution": "high",
        },
        {
            "type": "text",
            "text": (
                "Detect the cat and any prominent objects in this image. "
                "Return each box_2d as [ymin, xmin, ymax, xmax] normalized to 0-1000."
            ),
        },
    ],
    generation_config={"thinking_level": "medium"},
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": BoundingBoxes.model_json_schema(),
    },
)

# Parse the JSON response and convert each normalized box into absolute pixel coordinates.
detections = BoundingBoxes.model_validate_json(interaction.output_text)

for item in detections.objects:
    ymin, xmin, ymax, xmax = item.box_2d
    x1 = round((xmin / 1000) * width)
    y1 = round((ymin / 1000) * height)
    x2 = round((xmax / 1000) * width)
    y2 = round((ymax / 1000) * height)
    print(f"{item.label}: normalized={item.box_2d} -> pixels=({x1}, {y1}, {x2}, {y2})")
