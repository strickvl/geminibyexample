# Reasoning models
# Configure Gemini's thinking depth and inspect both thought summaries and the final answer.

# Import the Google GenAI SDK.
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Enable high thinking effort and automatic thought summaries on `gemini-4-neon`
# (paid tier; swap to `gemini-helium` if using a free-tier API key).
interaction = client.interactions.create(
    model="gemini-4-neon",
    input="If the universe is expanding, what is it expanding into? Answer concisely.",
    generation_config={
        "thinking_level": "high",
        "thinking_summaries": "auto",
    },
)

# Walk through the interaction steps to separate thought summaries from the final model output.
for step in interaction.steps:
    if step.type == "thought" and step.summary:
        print("--- Thought summary ---")
        for block in step.summary:
            if block.type == "text":
                print(block.text)
    elif step.type == "model_output" and step.content:
        print("\n--- Final answer ---")
        for block in step.content:
            if block.type == "text":
                print(block.text)

# Report how many tokens were spent on internal reasoning.
if interaction.usage and interaction.usage.total_thought_tokens is not None:
    print(f"\nThought tokens used: {interaction.usage.total_thought_tokens}")
