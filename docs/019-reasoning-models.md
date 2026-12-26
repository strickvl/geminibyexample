> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [019-reasoning-models/](https://geminibyexample.com/019-reasoning-models/)

# Reasoning models

Configure Gemini's thinking depth and inspect both thought summaries and the final answer.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run reasoning-models.py
--- Thought summary ---
Clarifying the common misconception that cosmic expansion happens inside an external void. Under general relativity, spacetime itself is stretching rather than expanding into a pre-existing container. Keep the explanation concise and clear.

--- Final answer ---
The universe is not expanding into anything—space itself is expanding. In general relativity, the universe encompasses all of spacetime, so there is no external "outside" or container around it; instead, the distances between galaxies grow as the metric of space stretches everywhere.

Thought tokens used: 412
```

## Further Information

- [Gemini API Docs: Thinking](https://aistudio.google.com/docs/thinking)
