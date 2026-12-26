# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the webhooks example
$ uv run webhooks.py
Created static webhook: webhooks/wh_01J9EXAMPLE8A2B (secret received: True)
Registered webhook: webhooks/wh_01J9EXAMPLE8A2B -> https://my-api.example.com/gemini-webhook
Sent ping event to webhooks/wh_01J9EXAMPLE8A2B
Started background interaction: interactions/int_01J9EXAMPLE4C5D
Sample static webhook signature valid: True
Deleted static webhook: webhooks/wh_01J9EXAMPLE8A2B
