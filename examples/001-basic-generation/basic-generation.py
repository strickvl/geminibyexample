# Basic text generation
# Send a simple prompt to Gemini using the Interactions API and print the response.

# Import the Google GenAI SDK.
from google import genai

# Initialize the client. It automatically reads `GEMINI_API_KEY` from your environment.
client = genai.Client()

# Create an interaction with Gemini Helium and cap the response length.
interaction = client.interactions.create(
    model="gemini-helium",
    input="Explain quantum computing in two sentences.",
    generation_config={"max_output_tokens": 300},
)

# Print the model's generated text.
print(interaction.output_text)
