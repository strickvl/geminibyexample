# Combining Tools & Structured Output
# Combine built-in tools like Google Search and URL Context with Pydantic structured output, or mix Google Search with custom function calls.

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
