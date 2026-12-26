> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [002-streaming-text/](https://geminibyexample.com/002-streaming-text/)

# Streaming text

Stream text from Gemini as tokens arrive using the Interactions API.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run streaming-text.py
Neural networks learn by passing training examples through layers of weighted connections to make a prediction, then measuring how far that prediction is from the target answer using a loss function. During backpropagation, the network calculates how each weight contributed to the error and nudges those weights slightly in the direction that lowers the loss, repeating the process thousands of times until it generalizes well to new inputs.
```

## Further Information

- [Gemini API Docs: Streaming](https://aistudio.google.com/docs/streaming)
