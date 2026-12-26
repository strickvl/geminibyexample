# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key (paid tier required for Lyria 4)
$ export GEMINI_API_KEY="your-api-key"

# Run the Lyria 4 music generation and stem editing example
$ uv run music-generation-lyria.py
Saved song.mp3 (1,842,610 bytes)
Arrangement notes:
Key: D major | Tempo: 118 BPM | Structure: 8-bar drum & bass intro, synth verse, bright lead hook (0:40-0:55), soft outro fade.
Saved song_edited.mp3 (1,795,432 bytes)
