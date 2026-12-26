# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run decisions-api.py
is_defect: 0.994 (confidence=0.988)
department: technical (confidence=0.971)
  probabilities: {'billing': 0.019, 'technical': 0.971, 'shipping': 0.006, 'other': 0.004}
churn_risk: 2.98 -> Threatens to cancel (confidence=0.988)
  probabilities: {'0': 0.001, '1': 0.004, '2': 0.007, '3': 0.988}

Output tokens generated: 0
