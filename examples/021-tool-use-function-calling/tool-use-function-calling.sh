# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the script
$ uv run tool-use-function-calling.py
Tool call: get_current_weather({'location': 'Delft'})
Tool result: {'location': 'Delft', 'temperature_c': 14, 'condition': 'Partly cloudy'}

Final response: It is currently 14°C and partly cloudy in Delft.
