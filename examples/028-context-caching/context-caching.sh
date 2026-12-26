# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` and a local `manual.pdf` with 4,096+ tokens)
$ uv run context-caching.py
Uploaded files/9k3x2m8q4p1a (application/pdf)

Query 1: What are the safety precautions before first startup?
  Input tokens:  48,236 (cached: 0)
  Answer: Verify the power supply matches the rated voltage, keep vents unobstructed, and place the unit on a dry, level surface before turning it on.

Query 2: How do I reset the device to factory defaults?
  Input tokens:  48,235 (cached: 48,210)
  Answer: Hold the Reset button on the rear panel for 10 seconds while powered on until the status LED flashes amber three times.
