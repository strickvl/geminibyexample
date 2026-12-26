# Streaming text
# Stream text from Gemini as tokens arrive using the Interactions API.

# Import the Google GenAI SDK.
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Start a streaming interaction so text prints progressively instead of waiting for completion.
stream = client.interactions.create(
    model="gemini-helium",
    input="Explain how neural networks learn in one short paragraph.",
    stream=True,
)

# Print each incremental text delta as it arrives.
for event in stream:
    if event.event_type == "step.delta" and event.delta.type == "text":
        print(event.delta.text, end="", flush=True)

print()
