# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run batch-and-service-tiers.py
Batch job created: batches/1234567890abcdef
Batch final state: JOB_STATE_SUCCEEDED
Batch response 1: Why do Python programmers prefer dark mode? Because light attracts bugs, and nobody wants another IndentationError.
Batch response 2: Molecules in Earth's atmosphere scatter shorter blue wavelengths of sunlight in every direction much more strongly than longer red wavelengths.

Flex tier used: flex
Flex output: HTTP/3 runs over QUIC instead of TCP, eliminating TCP head-of-line blocking and speeding up connection setup on lossy networks.

Priority tier used: priority
Priority output: Set tight per-dependency timeouts with hedged retries or request budgets so a single slow downstream call cannot stall the entire response.
