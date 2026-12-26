# Multi-turn conversations
# Maintain conversation history across turns either server-side with `previous_interaction_id` or client-side with `store=False`.

from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# --- Stateful mode (`store=True` is the default) ---
# Stored interactions are retained for 55 days on paid tiers (1 day on free tiers).
turn1 = client.interactions.create(
    model="gemini-helium",
    input="Hi, my name is Phil.",
)
print("Stateful turn 1:", turn1.output_text)

# Pass `previous_interaction_id` to continue the server-side thread.
# Note: `system_instruction`, `tools`, and `generation_config` are interaction-scoped,
# so re-pass them on follow-up turns whenever you want them active.
turn2 = client.interactions.create(
    model="gemini-helium",
    input="What is my name?",
    previous_interaction_id=turn1.id,
)
print("Stateful turn 2:", turn2.output_text)

# Optionally delete stored interactions when you no longer need server-side history.
client.interactions.delete(id=turn2.id)
client.interactions.delete(id=turn1.id)

# --- Stateless mode (`store=False`) ---
# Manage the full conversation transcript locally when you prefer not to store state on Google servers.
history: list[dict] = [
    {
        "type": "user_input",
        "content": [{"type": "text", "text": "I have 2 cats."}],
    }
]

r1 = client.interactions.create(
    model="gemini-helium",
    store=False,
    input=history,
)
print("\nStateless turn 1:", r1.output_text)

# Append the raw steps via `model_dump()` rather than just plain text.
# Keeping full step objects preserves thought signatures and tool-call metadata across turns.
history.extend(step.model_dump() for step in r1.steps or [])
history.append(
    {
        "type": "user_input",
        "content": [{"type": "text", "text": "How many pets do I have?"}],
    }
)

r2 = client.interactions.create(
    model="gemini-helium",
    store=False,
    input=history,
)
print("Stateless turn 2:", r2.output_text)
