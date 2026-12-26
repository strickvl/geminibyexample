# Deep Research Agent
# Run an asynchronous multi-step web research workflow with collaborative planning using the `v1beta` Deep Research agent.

import time

from google import genai

# Deep Research runs on the `v1beta` Interactions API endpoint.
client = genai.Client(http_options={"api_version": "v1beta"})

# Use `deep-research-preview-04-2026` for standard runs, or swap in
# `deep-research-max-preview-04-2026` when you need maximum research depth.
AGENT = "deep-research-preview-04-2026"

# Turn 1: Ask the agent to draft a research plan first (`collaborative_planning=True`).
plan = client.interactions.create(
    agent=AGENT,
    input="Research the evolution of Google TPUs and their impact on AI training.",
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "collaborative_planning": True,
        "visualization": "auto",
    },
    background=True,
)
print(f"Planning started: {plan.id}")

# Poll until the proposed research plan is ready.
while (plan_res := client.interactions.get(id=plan.id)).status in ("in_progress", "queued"):
    time.sleep(5)

if plan_res.status == "failed":
    print("Planning failed:", plan_res.errors)
    raise SystemExit(1)

print("\nProposed research plan:\n", plan_res.output_text)

# Turn 2: Approve the plan and run the full research job via `previous_interaction_id`.
run = client.interactions.create(
    agent=AGENT,
    input="Looks good, proceed with the research.",
    previous_interaction_id=plan.id,
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "collaborative_planning": False,
    },
    background=True,
)
print(f"\nResearch started: {run.id}")

# Poll every 10 seconds until the background research job reaches a terminal state.
while (run_res := client.interactions.get(id=run.id)).status in ("in_progress", "queued"):
    time.sleep(10)

if run_res.status == "completed":
    print("\nResearch report:\n", run_res.output_text)
elif run_res.status == "failed":
    print("\nResearch failed:", run_res.errors)
else:
    print(f"\nEnded with status: {run_res.status}")
