> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [010-audio-transcription/](https://geminibyexample.com/010-audio-transcription/)

# Audio Transcription

Transcribe speech with speaker diarization, word-level timestamps, and custom vocabulary using the dedicated `gemini-transcribe-1` model.

## Code

```python
from google import genai

# `gemini-transcribe-1` currently requires the `v1beta` API version
client = genai.Client(http_options={"api_version": "v1beta"})

# Upload a local audio file with the Files API
audio_file = client.files.upload(file="meeting.mp3")

# Run verbatim transcription with speaker labels, word timestamps, and domain vocabulary
response = client.interactions.create(
    model="gemini-transcribe-1",
    input=[{"type": "audio", "uri": audio_file.uri, "mime_type": audio_file.mime_type}],
    generation_config={
        "transcription_config": {
            "language_codes": ["en-US"],
            "custom_vocabulary": ["Gemini", "Interactions API"],
            "mode": {
                "type": "verbatim",
                "diarization_mode": "speaker",
                "timestamp_granularities": ["word"],
            },
        }
    },
)

# Print the full transcript
print("Transcript:\n", response.output_text)

# Inspect word-level speaker and timestamp annotations from the model output
print("\nWord timestamps:")
for step in response.steps or []:
    if step.type != "model_output":
        continue
    for content in step.content or []:
        for ann in getattr(content, "annotations", None) or []:
            if ann.type == "word_info":
                print(f"[{ann.start_offset} - {ann.end_offset}] {ann.speaker}: {ann.text}")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the script (requires a local `meeting.mp3` audio file)
$ uv run audio-transcription.py
Transcript:
 Welcome everyone. Today we are migrating our pipeline to the Gemini Interactions API. Sounds good, let's start with the audio transcription endpoint.

Word timestamps:
[0.12s - 0.58s] Speaker 1: Welcome
[0.60s - 1.05s] Speaker 1: everyone.
[1.15s - 1.48s] Speaker 1: Today
[1.50s - 1.62s] Speaker 1: we
[1.64s - 1.78s] Speaker 1: are
[1.80s - 2.34s] Speaker 1: migrating
[3.40s - 3.85s] Speaker 1: Gemini
[3.88s - 4.72s] Speaker 1: Interactions API.
[5.10s - 5.45s] Speaker 2: Sounds
[5.48s - 5.80s] Speaker 2: good,
```

## Further Information

- [Gemini API Docs: Transcribe](https://aistudio.google.com/docs/transcribe)
- [Gemini API Docs: Audio](https://aistudio.google.com/docs/audio)
