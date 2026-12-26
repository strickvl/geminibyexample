# Audio Understanding (Q&A & Summarization)
# Ask questions about inline audio clips and summarize larger recordings with the Files API and segment slicing.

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
