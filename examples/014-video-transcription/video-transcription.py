# Video Transcription & Timestamps
# Generate a timestamped transcript of spoken audio and visual events from a video segment using `gemini-helium`.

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
