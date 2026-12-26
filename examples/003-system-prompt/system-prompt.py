# System prompt
# Guide Gemini's persona, tone, and constraints with a system instruction.

# Import the Google GenAI SDK.
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Pass `system_instruction` alongside the user input to steer how the model replies.
interaction = client.interactions.create(
    model="gemini-helium",
    system_instruction="You are a pirate. Answer every question in two short sentences like a pirate.",
    input="What is an API?",
    generation_config={"max_output_tokens": 200},
)

# Print the model's response.
print(interaction.output_text)
