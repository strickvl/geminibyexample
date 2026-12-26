> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [012-video-q-a/](https://geminibyexample.com/012-video-q-a/)

# Video Understanding (Q&A & Summarization)

Upload a video with the Files API, wait for processing, and run both summarization and visual Q&A with `gemini-helium`.

## Code

```python
import time

from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Upload a local video file with the Files API
video_file = client.files.upload(file="demo.mp4")

# Poll until Gemini finishes indexing the video frames and audio track
while video_file.state.name == "PROCESSING":
    time.sleep(2)
    video_file = client.files.get(name=video_file.name)

if video_file.state.name != "ACTIVE":
    raise RuntimeError(f"Video processing failed with state: {video_file.state.name}")

# Video processing modes control how frames are sampled:
# - `"auto"`: lets Gemini pick the best strategy for the prompt.
# - `"agentic"`: inspects the video iteratively to read small text or fast details.
# - `"static"` (or `{"type": "static", "start_offset": ..., "end_offset": ..., "fps": ...}`):
#   extracts a fixed slice at a fixed frame rate upfront.
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "video",
            "uri": video_file.uri,
            "mime_type": video_file.mime_type,
            "processing": "auto",
        },
        {
            "type": "text",
            "text": (
                "First, summarize what happens in this video in two sentences. "
                "Then answer: what object is visible on the table near the end?"
            ),
        },
    ],
)

print(interaction.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the script (requires a local `demo.mp4` video file)
$ uv run video-q-a.py
**Summary:** A presenter walks through setting up a compact hardware prototype on a workbench, connecting a microcontroller and running a live sensor check. After powering on the board, the display confirms live temperature readings.

**Visual Q&A:** Near the end of the clip, a yellow digital multimeter sits on the right side of the workbench next to a coiled USB-C cable.
```

## Further Information

- [Gemini API Docs: Video Understanding](https://aistudio.google.com/docs/video-understanding)
