# Batch API & Service Tiers (Flex / Priority)
# Trade off cost and latency using the asynchronous Batch API (50% off), synchronous Flex inference (50% off), and low-latency Priority inference.

import time

from google import genai

# Initialize the default `v1` client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# 1. Batch API (50% discount, asynchronous 24-hour SLA via `client.batches`).
inline_requests = [
    {"contents": [{"parts": [{"text": "Tell me a one-sentence joke about Python."}], "role": "user"}]},
    {"contents": [{"parts": [{"text": "Why is the sky blue in one sentence?"}], "role": "user"}]},
]

job = client.batches.create(
    model="gemini-helium",
    src=inline_requests,
    config={"display_name": "demo-batch"},
)
print(f"Batch job created: {job.name}")

# Poll until the batch job reaches a terminal state.
terminal_states = {
    "JOB_STATE_SUCCEEDED",
    "JOB_STATE_FAILED",
    "JOB_STATE_CANCELLED",
    "JOB_STATE_EXPIRED",
}
batch_job = client.batches.get(name=job.name)
while batch_job.state.name not in terminal_states:
    time.sleep(10)
    batch_job = client.batches.get(name=job.name)

print(f"Batch final state: {batch_job.state.name}")
if batch_job.state.name == "JOB_STATE_SUCCEEDED" and batch_job.dest and batch_job.dest.inlined_responses:
    for idx, item in enumerate(batch_job.dest.inlined_responses, start=1):
        if item.response:
            print(f"Batch response {idx}: {item.response.text}")

# 2. Flex inference (50% discount, synchronous Interactions call with relaxed latency).
# Use a 15-minute timeout (900,000 ms) so slower flex requests do not time out client-side.
flex_client = genai.Client(http_options={"timeout": 900_000})
flex_res = flex_client.interactions.create(
    model="gemini-helium",
    input="Summarize the main benefit of HTTP/3 over HTTP/2 in one sentence.",
    service_tier="flex",
)
print(f"\nFlex tier used: {flex_res.service_tier}")
print(f"Flex output: {flex_res.output_text}")

# 3. Priority inference (low-latency non-sheddable compute, falls back gracefully to `standard`).
prio_res = client.interactions.create(
    model="gemini-helium",
    input="Give one practical tip for cutting p99 API tail latency.",
    service_tier="priority",
)
print(f"\nPriority tier used: {prio_res.service_tier}")
print(f"Priority output: {prio_res.output_text}")
