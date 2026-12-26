# Install the Google GenAI SDK and Playwright
$ uv pip install google-genai playwright

# Install the Chromium browser binary for Playwright
$ uv run playwright install chromium

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run computer-use.py
Turn 1 action: click({'x': 312, 'y': 268, 'intent': "Click the 'More information...' link"}) - Click the 'More information...' link

Final answer (turn 2):
The link leads to IANA's Example Domains page (https://www.iana.org/help/example-domains), which explains that domains like example.com, example.net, and example.org are reserved under RFC 2606 and RFC 6761 for documentation and testing without requiring prior coordination.
