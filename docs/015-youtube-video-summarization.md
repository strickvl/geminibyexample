> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [015-youtube-video-summarization/](https://geminibyexample.com/015-youtube-video-summarization/)

# YouTube Video Summarization

Summarize a public YouTube video directly from its URL using the Interactions API.

## Code

```python
from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Pass the YouTube URL directly as a video content block
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {"type": "text", "text": "Summarize this video in 3 bullet points with timestamps."},
        {"type": "video", "uri": "https://www.youtube.com/watch?v=9hE5-98ZeCg"},
    ],
)

print(interaction.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the script
$ uv run youtube-video-summarization.py
- **00:00 – 00:35:** Introduces Gemini's native video understanding and how a single prompt can process both audio and visual tracks.
- **00:36 – 01:40:** Walks through practical multimodal examples, highlighting scene recognition and on-screen text reading.
- **01:41 – 02:30:** Wraps up with developer tips for combining video inputs with structured prompts in the Gemini API.
```

## Further Information

- [Gemini API Docs: Video Understanding](https://aistudio.google.com/docs/video-understanding)
