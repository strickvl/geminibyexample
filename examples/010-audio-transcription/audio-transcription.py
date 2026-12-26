# Audio Transcription
# Transcribe speech with speaker diarization, word-level timestamps, and custom vocabulary using the dedicated `gemini-transcribe-1` model.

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
