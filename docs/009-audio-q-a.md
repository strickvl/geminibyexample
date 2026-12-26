> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [009-audio-q-a/](https://geminibyexample.com/009-audio-q-a/)

# Audio Understanding (Q&A & Summarization)

Ask questions about inline audio clips and summarize larger recordings with the Files API and segment slicing.

## Code

```python
import base64
from pathlib import Path

import httpx
from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Download a sample audio clip with a descriptive `User-Agent` (required by Wikimedia)
audio_url = (
    "https://upload.wikimedia.org/wikipedia/commons/1/1f/"
    "%22DayBreak%22_with_Jay_Young_on_the_USA_Radio_Network.ogg"
)
response = httpx.get(
    audio_url,
    headers={"User-Agent": "GeminiByExample/1.0 (https://geminibyexample.com)"},
)
response.raise_for_status()

# Part 1: Inline audio Q&A for smaller clips (under ~20 MB)
audio_b64 = base64.b64encode(response.content).decode("utf-8")

qa_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {"type": "text", "text": "What is the main topic of this clip, and who is the guest?"},
        {"type": "audio", "data": audio_b64, "mime_type": "audio/ogg"},
    ],
)
print("Q&A:", qa_interaction.output_text)

# Part 2: Files API + segment slicing for larger recordings.
# Save the clip locally and upload it once, then inspect only the first 30 seconds.
audio_path = Path("daybreak.ogg")
audio_path.write_bytes(response.content)
audio_file = client.files.upload(file=audio_path)

summary_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {"type": "text", "text": "Summarize the opening 30 seconds of this broadcast."},
        {
            "type": "audio",
            "uri": audio_file.uri,
            "mime_type": audio_file.mime_type,
            "processing": {"type": "static", "start_offset": "0s", "end_offset": "30s"},
        },
    ],
)
print("\n30s Summary:", summary_interaction.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK and `httpx` for downloading the sample clip
$ uv pip install google-genai httpx

# Run the script
$ uv run audio-q-a.py
Q&A: This radio broadcast covers vacation safety and what travelers should do if a disaster or civil unrest breaks out abroad. The guest is travel expert and author Pete Trabucco.

30s Summary: The host of Daybreak USA welcomes back travel expert Pete Trabucco, author of America's Top Roller Coasters and Amusement Parks. He asks what travelers should do first if a crisis or civil unrest occurs during an international vacation, and Trabucco begins by stressing the need for caution when traveling.
```

## Further Information

- [Gemini API Docs: Audio](https://aistudio.google.com/docs/audio)
