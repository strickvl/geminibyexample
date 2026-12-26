> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [025-model-context-windows/](https://geminibyexample.com/025-model-context-windows/)

# Model context windows

Query the input and output token limits of Gemini models dynamically using the Models API.

## Code

```python
from google import genai

# Initialize the client (reads `GEMINI_API_KEY` from the environment automatically).
client = genai.Client()

# Inspect live token limits for current Gemini models rather than hardcoding them,
# since context windows and output limits can change across model generations.
models = [
    "gemini-4-neon",
    "gemini-helium",
    "gemini-4-carbon",
    "gemini-3.5-flash-lite",
]

for model_name in models:
    model_info = client.models.get(model=model_name)
    print(f"{model_name}:")
    print(f"  Input token limit:  {model_info.input_token_limit:,}")
    print(f"  Output token limit: {model_info.output_token_limit:,}")

# You can also discover every model available to your API key with `client.models.list()`.
available_models = [model.name for model in client.models.list()]
print(f"\nAvailable models ({len(available_models)} total), first 3:")
for name in available_models[:3]:
    print(f"  {name}")
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` in your environment)
$ uv run model-context-windows.py
gemini-4-neon:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-helium:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-4-carbon:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-3.5-flash-lite:
  Input token limit:  1,048,576
  Output token limit: 65,536

Available models (18 total), first 3:
  models/gemini-4-neon
  models/gemini-helium
  models/gemini-4-carbon
```

## Further Information

- [Gemini API Docs: Models](https://aistudio.google.com/docs/models)
