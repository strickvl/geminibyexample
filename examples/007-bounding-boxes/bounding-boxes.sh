# Install the Google GenAI SDK, `httpx`, `Pillow`, and Pydantic
$ uv pip install google-genai httpx pillow pydantic

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run bounding-boxes.py
cat: normalized=[124, 185, 912, 810] -> pixels=(148, 74, 648, 547)
cushion: normalized=[640, 42, 988, 955] -> pixels=(34, 384, 764, 593)
