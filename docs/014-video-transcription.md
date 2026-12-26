> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [014-video-transcription/](https://geminibyexample.com/014-video-transcription/)

# Video Transcription & Timestamps

Generate a timestamped transcript of spoken audio and visual events from a video segment using `gemini-helium`.

## Code

```python
from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Public YouTube URLs work directly in Interactions API inputs.
# For local videos, upload with `client.files.upload(file="talk.mp4")` and pass `video_file.uri`.
video_url = "https://www.youtube.com/watch?v=9hE5-98ZeCg"

# Use `static` processing with `start_offset`/`end_offset` to transcribe only the first minute
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "video",
            "uri": video_url,
            "processing": {
                "type": "static",
                "start_offset": "0s",
                "end_offset": "60s",
            },
        },
        {
            "type": "text",
            "text": (
                "Transcribe the spoken audio with MM:SS timestamps, and include "
                "brief visual notes in brackets whenever the scene changes."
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

# Run the script
$ uv run video-transcription.py
[00:00] [Visual: Title card introduces Gemini multimodal capabilities over a clean studio backdrop.]
[00:04] Speaker: "Welcome back. Today we're looking at how Gemini understands audio and video together."
[00:18] [Visual: Screen cuts to a live code editor showing a short Python API request.]
[00:22] Speaker: "Instead of splitting speech and frames into separate pipelines, you can pass the video directly and ask for timestamps."
[00:45] [Visual: Output terminal prints a structured timeline matching both narration and on-screen slides.]
```

## Further Information

- [Gemini API Docs: Video Understanding](https://aistudio.google.com/docs/video-understanding)
