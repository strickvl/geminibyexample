> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [035-background-execution-long-decode/](https://geminibyexample.com/035-background-execution-long-decode/)

# Background execution & long decode

Run long-output generation asynchronously with `background=True` and poll until multi-hop Long Decode completes.

## Code

```python
import time

from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# The default output cap is 64K (65,536) tokens.
# Setting `max_output_tokens` above 64K triggers multi-hop Long Decode (up to the 1M unified context window).
# Foreground calls use `automatic_continuation=True` by default in the SDK; `background=True` returns immediately
# so you can poll without holding an open HTTP connection.
# Uses `gemini-4-neon` (paid tier; use `gemini-4-carbon` for the hardest math/science
# proofs, or `gemini-helium` on the free tier).
interaction = client.interactions.create(
    model="gemini-4-neon",
    input=(
        "Write a comprehensive architectural design document for a multi-region "
        "event-driven order fulfillment system, including data models, failure modes, "
        "idempotency guarantees, and operational runbooks."
    ),
    background=True,
    generation_config={
        "max_output_tokens": 131072,
        "thinking_level": "high",
    },
)
print(f"Started background interaction: {interaction.id} (status: {interaction.status})")

# Poll until the interaction finishes, cancelling if it exceeds a local timeout budget.
deadline = time.monotonic() + 600
while interaction.status in ("in_progress", "queued"):
    if time.monotonic() > deadline:
        client.interactions.cancel(id=interaction.id)
        print(f"Cancelled timed-out interaction: {interaction.id}")
        break
    time.sleep(5)
    interaction = client.interactions.get(id=interaction.id)
    print(f"Status: {interaction.status}")

# Each Long Decode hop appends its own `model_output` step, so join text across all of them.
if interaction.status == "completed":
    text_blocks = [
        block.text
        for step in interaction.steps or []
        if step.type == "model_output"
        for block in step.content or []
        if block.type == "text" and block.text
    ]
    full_document = "".join(text_blocks)
    print(f"\nCompleted: {len(full_document):,} characters across {len(text_blocks)} output blocks.")
    print(full_document[:400] + "...")
elif interaction.status == "failed":
    # Failed interactions report structured details in the `.errors` list.
    print("Interaction failed:", interaction.errors)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the background long-decode job
$ uv run background-execution-long-decode.py
Started background interaction: int_01j9x7k2p4m8q6r3 (status: in_progress)
Status: in_progress
Status: in_progress
Status: completed

Completed: 84,320 characters across 2 output blocks.
# Multi-Region Event-Driven Order Fulfillment Architecture

## 1. Executive Summary
This design specifies a globally distributed order fulfillment platform engineered for active-active regional availability, strict idempotency on payment and inventory transitions, and deterministic replay from an append-only event log...
```

## Further Information

- [Gemini API Docs: Background Execution](https://aistudio.google.com/docs/background-execution)
- [Gemini API Docs: Long Decode](https://aistudio.google.com/docs/long-decode)
