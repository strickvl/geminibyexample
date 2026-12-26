> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [001-basic-generation/](https://geminibyexample.com/001-basic-generation/)

# Basic text generation

Send a simple prompt to Gemini using the Interactions API and print the response.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run basic-generation.py
Quantum computing uses quantum bits (qubits) that can exist in superpositions of 0 and 1, allowing a quantum processor to explore many possibilities at once. By leveraging interference and entanglement, quantum computers can solve specialized problems like molecular simulation and factoring much faster than classical machines.
```

## Further Information

- [Gemini API Docs: Interactions Overview](https://aistudio.google.com/docs/interactions-overview)
- [Gemini API Docs: Text Generation](https://aistudio.google.com/docs/text-generation)
