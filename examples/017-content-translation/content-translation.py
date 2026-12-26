# Content translation
# Translate multi-paragraph text into another language with Gemini 3.5 Flash-Lite for fast, high-throughput localization.

# Import the Google GenAI SDK.
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Prepare a multi-paragraph English snippet to translate.
source_text = """
Gemini models can process text, images, audio, and video through a single API.
Because the Interactions API manages state and response formats uniformly, you can
swap models without rewriting your application code.

For high-volume tasks like translating release notes or product descriptions,
Gemini 3.5 Flash-Lite delivers low latency and strong multilingual accuracy at a
fraction of the cost of larger models.
""".strip()

# Translate the content using Gemini 3.5 Flash-Lite.
interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    system_instruction=(
        "Translate the provided English text into natural Simplified Chinese. "
        "Preserve paragraph breaks and return only the translation."
    ),
    input=source_text,
    generation_config={"max_output_tokens": 500},
)

# Print the translated text.
print(interaction.output_text)
