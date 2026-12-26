> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [042-text-to-speech/](https://geminibyexample.com/042-text-to-speech/)

# Native text-to-speech

Synthesize expressive single-speaker and multi-speaker audio with Gemini native TTS models.

## Code

```python
# Import standard library helpers and the Google GenAI SDK.
import base64
from pathlib import Path

from google import genai

# Native TTS on the Interactions API requires `api_version="v1beta"`.
# Use `gemini-3.8-flash-tts` for expressive speech, or `gemini-3.8-flash-lite-tts` for high-volume workloads.
client = genai.Client(http_options={"api_version": "v1beta"})

# 1. Single-speaker TTS: pass `speech_config` as a list with a single voice dict.
# Style directions live in `speech_metadata` annotations, and inline tags like `<short pause>` control pacing.
single = client.interactions.create(
    model="gemini-3.8-flash-tts",
    input=[
        {
            "type": "user_input",
            "content": [
                {
                    "type": "text",
                    "text": "Have a wonderful day! <short pause> Really.",
                    "annotations": [
                        {
                            "type": "speech_metadata",
                            "style": "cheerful and friendly",
                        }
                    ],
                }
            ],
        }
    ],
    response_format={"type": "audio"},
    generation_config={"speech_config": [{"voice": "Kore"}]},
)

# Unary TTS returns a complete 24 kHz WAV file with a RIFF header, so no `wave` module is needed.
# (Streaming TTS returns headerless PCM chunks instead.)
single_bytes = base64.b64decode(single.output_audio.data)
Path("single.wav").write_bytes(single_bytes)
print(f"Saved single.wav ({len(single_bytes):,} bytes)")

# 2. Multi-speaker dialogue: pass `speech_config` as a dict with a `speakers` list
# mapping each speaker name in `speech_metadata` to a distinct voice.
multi = client.interactions.create(
    model="gemini-3.8-flash-tts",
    input=[
        {
            "type": "user_input",
            "content": [
                {
                    "type": "text",
                    "text": "How's it going today Jane?",
                    "annotations": [
                        {
                            "type": "speech_metadata",
                            "speaker": "Joe",
                            "style": "cheerful and friendly",
                        }
                    ],
                },
                {
                    "type": "text",
                    "text": "Not too bad! <chuckle> Ready to test these voices?",
                    "annotations": [
                        {
                            "type": "speech_metadata",
                            "speaker": "Jane",
                            "style": "calm and relaxed",
                        }
                    ],
                },
            ],
        }
    ],
    response_format={"type": "audio"},
    generation_config={
        "speech_config": {
            "speakers": [
                {"speaker": "Joe", "voice": "Puck"},
                {"speaker": "Jane", "voice": "Kore"},
            ]
        }
    },
)

# Decode and save the multi-speaker WAV dialogue to disk.
dialogue_bytes = base64.b64decode(multi.output_audio.data)
Path("dialogue.wav").write_bytes(dialogue_bytes)
print(f"Saved dialogue.wav ({len(dialogue_bytes):,} bytes)")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the text-to-speech example
$ uv run text-to-speech.py
Saved single.wav (158,444 bytes)
Saved dialogue.wav (273,644 bytes)
```

## Further Information

- [Gemini API Docs: Speech Generation](https://aistudio.google.com/docs/speech-generation)
- [Gemini API Docs: Voice Design](https://aistudio.google.com/docs/voice-design)
