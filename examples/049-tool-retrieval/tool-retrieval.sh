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
