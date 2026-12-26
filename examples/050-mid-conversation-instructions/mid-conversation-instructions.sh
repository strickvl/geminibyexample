# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run mid-conversation-instructions.py
Turn 1: Yes! If an item arrives damaged, share your order ID and I can look up your order or process a refund for you.

Turn 2 tool call: create_escalation_ticket({'order_id': 'ORD-4281', 'summary': 'Customer requested a refund for order ORD-4281 while account is under billing review.'})
