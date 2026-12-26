> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [050-mid-conversation-instructions/](https://geminibyexample.com/050-mid-conversation-instructions/)

# Mid-Conversation Instructions & Dynamic Tools

Inject updated developer instructions and add or remove tools mid-conversation with `system_input` without invalidating the prompt cache.

## Code

```python
from google import genai

# Mid-conversation `system_input` steps require the `v1beta` endpoint.
# `gemini-4-neon` requires a paid tier; swap in `gemini-helium` on the free tier.
client = genai.Client(http_options={"api_version": "v1beta"})
MODEL = "gemini-4-neon"

# Define the initial support tools available at the start of the session.
get_order_status_tool = {
    "type": "function",
    "name": "get_order_status",
    "description": "Look up the current shipping and billing status of an order.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "Order identifier, e.g. ORD-4281."},
        },
        "required": ["order_id"],
    },
}

issue_refund_tool = {
    "type": "function",
    "name": "issue_refund",
    "description": "Issue a direct refund to the customer's original payment method.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "Order identifier to refund."},
            "reason": {"type": "string", "description": "Reason for the refund."},
        },
        "required": ["order_id"],
    },
}

# Define a replacement escalation tool that will be added mid-conversation.
create_escalation_ticket_tool = {
    "type": "function",
    "name": "create_escalation_ticket",
    "description": "Escalate a billing or refund request to the billing review team.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "Order identifier under review."},
            "summary": {"type": "string", "description": "Summary of the customer's request."},
        },
        "required": ["order_id", "summary"],
    },
}

original_tools = [get_order_status_tool, issue_refund_tool]
base_system_instruction = (
    "You are a helpful customer support agent. Answer general policy questions "
    "directly and call tools only when the customer asks you to act on an order."
)

# Turn 1: Start a customer support conversation with the original toolset.
first = client.interactions.create(
    model=MODEL,
    system_instruction=base_system_instruction,
    tools=original_tools,
    input="Hi! If an item from my order arrives damaged, can you process a refund for me?",
)
print("Turn 1:", first.output_text)

# Turn 2: Inject a `system_input` step right before `user_input` to update policy and swap tools.
# CRITICAL: Keep the exact same top-level `system_instruction` and `tools` list (`original_tools`)
# so the cached prompt prefix stays valid; apply tool changes via `removed_tools` and `added_tools`.
second = client.interactions.create(
    model=MODEL,
    previous_interaction_id=first.id,
    system_instruction=base_system_instruction,
    tools=original_tools,
    input=[
        {
            "type": "system_input",
            "removed_tools": [{"type": "function", "name": "issue_refund"}],
            "added_tools": [create_escalation_ticket_tool],
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Account is under billing review. Refunds are paused; "
                        "escalate refund requests instead."
                    ),
                }
            ],
        },
        {
            "type": "user_input",
            "content": [{"type": "text", "text": "Please refund order ORD-4281."}],
        },
    ],
)

# Inspect the model's decision: it should call `create_escalation_ticket` instead of `issue_refund`.
function_calls = [step for step in (second.steps or []) if step.type == "function_call"]
if function_calls:
    for call in function_calls:
        print(f"\nTurn 2 tool call: {call.name}({call.arguments})")
else:
    print("\nTurn 2 output:", second.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run mid-conversation-instructions.py
Turn 1: Yes! If an item arrives damaged, share your order ID and I can look up your order or process a refund for you.

Turn 2 tool call: create_escalation_ticket({'order_id': 'ORD-4281', 'summary': 'Customer requested a refund for order ORD-4281 while account is under billing review.'})
```

## Further Information

- [Gemini API Docs: Mid Conversation Instructions](https://aistudio.google.com/docs/mid-conversation-instructions)
