> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [039-combining-tools-structured-output/](https://geminibyexample.com/039-combining-tools-structured-output/)

# Combining Tools & Structured Output

Combine built-in tools like Google Search and URL Context with Pydantic structured output, or mix Google Search with custom function calls.

## Code

```python
import json

from google import genai
from pydantic import BaseModel


# Define the Pydantic schema the model must follow after gathering web context.
class ReleaseSummary(BaseModel):
    product: str
    headline: str
    key_changes: list[str]


# Initialize the default `v1` client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Pattern 1: Combine built-in Google Search and URL Context with structured output
# on `gemini-4-neon` (paid tier; swap to `gemini-helium` on the free tier).
grounded = client.interactions.create(
    model="gemini-4-neon",
    input=(
        "Summarize the latest Python release notes from https://docs.python.org/3/whatsnew/ "
        "and confirm the release date with Google Search."
    ),
    tools=[{"type": "google_search"}, {"type": "url_context"}],
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": ReleaseSummary.model_json_schema(),
    },
)

# Parse and validate the grounded JSON response into a typed Pydantic object.
summary = ReleaseSummary.model_validate_json(grounded.output_text)
print(f"Product: {summary.product}")
print(f"Headline: {summary.headline}")
for change in summary.key_changes:
    print(f"- {change}")


# Define a local function to mix with Google Search in Pattern 2.
def get_local_inventory(sku: str) -> dict[str, object]:
    """Return local warehouse stock for a product SKU."""
    stock = {
        "GPU-RTX-5090": {"in_stock": True, "units": 4, "warehouse": "Rotterdam"},
        "HEADSET-PRO-2": {"in_stock": True, "units": 19, "warehouse": "Delft"},
    }
    return stock.get(sku, {"in_stock": False, "units": 0, "warehouse": "Rotterdam"})


inventory_tool = {
    "type": "function",
    "name": "get_local_inventory",
    "description": "Check local warehouse stock for a product SKU.",
    "parameters": {
        "type": "object",
        "properties": {
            "sku": {"type": "string", "description": "The product SKU, e.g. 'HEADSET-PRO-2'."}
        },
        "required": ["sku"],
    },
}

# Pattern 2: Mix built-in Google Search with a custom function declaration.
mixed = client.interactions.create(
    model="gemini-4-neon",
    input=(
        "Look up current market reviews for noise-cancelling studio headsets "
        "and check our local warehouse stock for SKU HEADSET-PRO-2."
    ),
    tools=[{"type": "google_search"}, inventory_tool],
)

# Inspect returned steps for custom `function_call` requests and send results back.
tool_results = []
for step in mixed.steps or []:
    if step.type == "function_call":
        args = step.arguments or {}
        print(f"\nFunction call: {step.name}({args})")
        result = get_local_inventory(**args)
        tool_results.append(
            {
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": [{"type": "text", "text": json.dumps(result)}],
            }
        )

if tool_results:
    final = client.interactions.create(
        model="gemini-4-neon",
        previous_interaction_id=mixed.id,
        input=tool_results,
        tools=[{"type": "google_search"}, inventory_tool],
    )
    print("\nCombined answer:\n", final.output_text)
else:
    print("\nCombined answer:\n", mixed.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK and Pydantic
$ uv pip install google-genai pydantic

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run combining-tools-structured-output.py
Product: Python 3.14
Headline: Python 3.14 introduces deferred annotation evaluation, template strings, and faster free-threaded execution.
- Deferred evaluation of annotations by default (PEP 649)
- Template string literals (t-strings) for safe custom string processing
- Improved free-threaded CPython performance and incremental garbage collection

Function call: get_local_inventory({'sku': 'HEADSET-PRO-2'})

Combined answer:
 Recent studio headset reviews highlight active noise cancellation accuracy and low-latency wireless monitoring as top buyer priorities. In our Delft warehouse, SKU HEADSET-PRO-2 is currently in stock with 19 units available.
```

## Further Information

- [Gemini API Docs: Tool Combination](https://aistudio.google.com/docs/tool-combination)
- [Gemini API Docs: Structured Output](https://aistudio.google.com/docs/structured-output)
