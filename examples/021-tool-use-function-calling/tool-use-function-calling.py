# Tool Use & Function Calling
# Declare a Python function as a tool, execute the model's function call, and return the result in a stateful Interactions API loop.

import json

from google import genai


# Define the Python function Gemini can request to call
def get_current_weather(location: str) -> dict[str, object]:
    """Return sample weather data for a city."""
    sample_weather = {
        "Delft": {"temperature_c": 14, "condition": "Partly cloudy"},
        "London": {"temperature_c": 16, "condition": "Light rain"},
        "Tokyo": {"temperature_c": 22, "condition": "Clear"},
    }
    weather = sample_weather.get(location, {"temperature_c": 19, "condition": "Sunny"})
    return {"location": location, **weather}


# Declare the function schema for the Interactions API
weather_tool = {
    "type": "function",
    "name": "get_current_weather",
    "description": "Get the current temperature and weather condition for a city.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "The city name, for example 'Delft'.",
            }
        },
        "required": ["location"],
    },
}

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Turn 1: Send the user prompt along with the available tool declarations.
# Uses `gemini-4-neon` (paid tier; swap to `gemini-helium` on the free tier).
interaction = client.interactions.create(
    model="gemini-4-neon",
    input="What is the weather in Delft?",
    tools=[weather_tool],
)

# Inspect the returned steps for any `function_call` requests
function_calls = [
    step for step in (interaction.steps or []) if step.type == "function_call"
]

tool_results = []
for fc in function_calls:
    args = fc.arguments or {}
    print(f"Tool call: {fc.name}({args})")

    if fc.name == "get_current_weather":
        result = get_current_weather(**args)
    else:
        result = {"error": f"Unknown function: {fc.name}"}

    print(f"Tool result: {result}")
    tool_results.append(
        {
            "type": "function_result",
            "name": fc.name,
            "call_id": fc.id,
            "result": [{"type": "text", "text": json.dumps(result)}],
        }
    )

# Turn 2: Return tool results using `previous_interaction_id`.
# Passing `previous_interaction_id` preserves thought signatures automatically.
if tool_results:
    final = client.interactions.create(
        model="gemini-4-neon",
        previous_interaction_id=interaction.id,
        input=tool_results,
        tools=[weather_tool],
    )
    print("\nFinal response:", final.output_text)
else:
    print(interaction.output_text)
