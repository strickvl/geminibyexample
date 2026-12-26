> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [043-video-generation-editing/](https://geminibyexample.com/043-video-generation-editing/)

# Video generation and editing

Generate video with synchronized native audio and refine it across turns using Gemini Omni.

## Code

```python
# Import standard library helpers and the Google GenAI SDK.
import base64
from pathlib import Path

from google import genai

# Initialize the default `v1` client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Turn 1: generate a 10-second 720p video with synchronized native audio.
# `gemini-omni-1.2-flash` replaces Veo on the Gemini Developer API and generates up to 15s clips.
# For >720p (1080p or 4k) videos larger than 4 MB, pass `"delivery": "uri"` in `response_format`
# and download the file via `client.files.download`.
res1 = client.interactions.create(
    model="gemini-omni-1.2-flash",
    input=(
        "A woman playing violin outdoors in warm golden-hour sunlight, "
        "smooth cinematic tracking shot."
    ),
    response_format={
        "type": "video",
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": "10s",
    },
)

# Decode the base64 MP4 payload and write the initial clip to disk.
clip1_bytes = base64.b64decode(res1.output_video.data)
Path("violin.mp4").write_bytes(clip1_bytes)
print(f"Saved violin.mp4 ({len(clip1_bytes):,} bytes)")

# Turn 2: edit the generated video conversationally by passing `previous_interaction_id`.
res2 = client.interactions.create(
    model="gemini-omni-1.2-flash",
    previous_interaction_id=res1.id,
    input=(
        "Change the setting from sunset to a snowy winter forest "
        "while keeping the violinist and melody."
    ),
)

# Save the edited video clip to disk.
clip2_bytes = base64.b64decode(res2.output_video.data)
Path("violin_winter.mp4").write_bytes(clip2_bytes)
print(f"Saved violin_winter.mp4 ({len(clip2_bytes):,} bytes)")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the video generation and conversational editing example
$ uv run video-generation-editing.py
Saved violin.mp4 (2,847,192 bytes)
Saved violin_winter.mp4 (3,012,488 bytes)
```

## Further Information

- [Gemini API Docs: Omni](https://aistudio.google.com/docs/omni)
