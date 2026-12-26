# YouTube Video Summarization
# Summarize a public YouTube video directly from its URL using the Interactions API.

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
