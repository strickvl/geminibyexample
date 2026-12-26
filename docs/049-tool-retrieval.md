> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [049-tool-retrieval/](https://geminibyexample.com/049-tool-retrieval/)

# Dynamic Tool Retrieval

Defer loading large tool catalogs with `defer_loading` and `tool_search` so the model pulls full JSON schemas only for the functions it needs.

## Code

```python
import json

from google import genai

# Dynamic tool retrieval requires the `v1beta` endpoint.
# `gemini-4-neon` requires a paid tier; swap in `gemini-helium` on the free tier.
client = genai.Client(http_options={"api_version": "v1beta"})
MODEL = "gemini-4-neon"


# Implement a local currency conversion function to execute when called.
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict[str, object]:
    """Convert an amount between currencies using sample exchange rates."""
    rates = {("USD", "EUR"): 0.92, ("EUR", "USD"): 1.09, ("USD", "GBP"): 0.79}
    rate = rates.get((from_currency.upper(), to_currency.upper()), 1.0)
    return {
        "amount": amount,
        "from_currency": from_currency.upper(),
        "to_currency": to_currency.upper(),
        "rate": rate,
        "converted_amount": round(amount * rate, 2),
    }


# Enable built-in `tool_search` alongside deferred function declarations.
# Only `name` and `short_description` are shown up front; full schemas load on demand.
tools = [
    {"type": "tool_search"},
    {
        "type": "function",
        "name": "convert_currency",
        "short_description": "Convert a monetary amount between two currency codes.",
        "description": "Convert an amount from one ISO 4217 currency code to another.",
        "defer_loading": True,
        "parameters": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Monetary amount to convert."},
                "from_currency": {"type": "string", "description": "Source ISO currency code, e.g. USD."},
                "to_currency": {"type": "string", "description": "Target ISO currency code, e.g. EUR."},
            },
            "required": ["amount", "from_currency", "to_currency"],
        },
    },
    {
        "type": "function",
        "name": "get_flight_status",
        "short_description": "Check live departure and arrival status for a flight number.",
        "description": "Look up current gate, delay, and status details for a commercial flight.",
        "defer_loading": True,
        "parameters": {
            "type": "object",
            "properties": {
                "flight_number": {"type": "string", "description": "Airline flight code, e.g. KL1009."},
                "date": {"type": "string", "description": "Flight date in YYYY-MM-DD format."},
            },
            "required": ["flight_number"],
        },
    },
    {
        "type": "function",
        "name": "create_support_ticket",
        "short_description": "Open a new customer support ticket.",
        "description": "Create a tracked customer support ticket with priority and summary.",
        "defer_loading": True,
        "parameters": {
            "type": "object",
            "properties": {
                "customer_email": {"type": "string", "description": "Customer email address."},
                "subject": {"type": "string", "description": "Short issue summary."},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]},
            },
            "required": ["customer_email", "subject"],
        },
    },
    {
        "type": "function",
        "name": "lookup_order_status",
        "short_description": "Fetch shipping and delivery status for an order ID.",
        "description": "Retrieve fulfillment state, carrier tracking, and ETA for a store order.",
        "defer_loading": True,
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order identifier, e.g. ORD-4281."},
            },
            "required": ["order_id"],
        },
    },
]

# Turn 1: The model searches the deferred catalog, loads `convert_currency`, and invokes it.
interaction = client.interactions.create(
    model=MODEL,
    input="Convert 100 USD to EUR.",
    tools=tools,
)

tool_results = []
for step in interaction.steps or []:
    if step.type == "tool_search_call":
        print("Tool search requested:", step.arguments.function_names)
    elif step.type == "tool_search_result":
        loaded = [fn.name for fn in (step.result or [])]
        print("Loaded tool schemas:", loaded)
    elif step.type == "function_call":
        args = step.arguments or {}
        print(f"Function call: {step.name}({args})")
        if step.name == "convert_currency":
            result = convert_currency(**args)
            tool_results.append(
                {
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": [{"type": "text", "text": json.dumps(result)}],
                }
            )

# Turn 2: Send the `function_result` back with `previous_interaction_id`.
# You must resend the full `tools` list on follow-up turns; omitting `tools` returns `HTTP 400`.
if tool_results:
    final = client.interactions.create(
        model=MODEL,
        previous_interaction_id=interaction.id,
        input=tool_results,
        tools=tools,
    )
    print("\nFinal answer:", final.output_text)
else:
    print("\nFinal answer:", interaction.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run tool-retrieval.py
Tool search requested: ['convert_currency']
Loaded tool schemas: ['convert_currency']
Function call: convert_currency({'amount': 100, 'from_currency': 'USD', 'to_currency': 'EUR'})

Final answer: 100 USD is 92.00 EUR at an exchange rate of 0.92.
```

## Further Information

- [Gemini API Docs: Tool Retrieval](https://aistudio.google.com/docs/tool-retrieval)
