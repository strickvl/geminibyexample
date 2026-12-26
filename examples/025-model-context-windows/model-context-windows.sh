# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` in your environment)
$ uv run model-context-windows.py
gemini-4-neon:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-helium:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-4-carbon:
  Input token limit:  1,048,576
  Output token limit: 65,536
gemini-3.5-flash-lite:
  Input token limit:  1,048,576
  Output token limit: 65,536

Available models (18 total), first 3:
  models/gemini-4-neon
  models/gemini-helium
  models/gemini-4-carbon
