> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [045-live-api-realtime/](https://geminibyexample.com/045-live-api-realtime/)

# Real-time voice and ephemeral tokens (Live API)

Mint a short-lived ephemeral token for client apps and stream live audio with transcripts over WebSockets.

## Code

```python
# Import standard library helpers and the Google GenAI SDK.
import asyncio
import wave
from datetime import datetime, timedelta, timezone

from google import genai

# Live API sessions and ephemeral token minting require `api_version="v1beta"`.
# Use `gemini-live-1` for WebSocket voice sessions, or `gemini-live-duplex-1` for full-duplex WebRTC.
client = genai.Client(http_options={"api_version": "v1beta"})

# 1. Mint a short-lived ephemeral token on your backend so browser or mobile clients
# can connect directly to the Live API without exposing your long-lived `GEMINI_API_KEY`.
interaction = client.interactions.create(
    model="gemini-live-1",
    store=False,
    system_instruction="You are a concise voice assistant.",
    generation_config={
        "thinking_level": "low",
        "speech_config": [{"voice": "Fola", "language": "en-US"}],
    },
    api_version="v1beta",
)
tok = client.interactions.auth_tokens.create(
    interaction.id,
    expire_time=datetime.now(timezone.utc) + timedelta(hours=1),
    api_version="v1beta",
)
print(f"Ephemeral token prefix: {tok.auth_token[:16]} (expires {tok.expires_at})")


# 2. Connect directly from Python over an async WebSocket Live session.
async def run_live_session() -> None:
    async with client.aio.live.connect(
        model="gemini-live-1",
        config={
            "response_modalities": ["AUDIO"],
            "output_audio_transcription": {},
        },
    ) as session:
        # Send text input in real time (to stream microphone audio instead, pass
        # `types.Blob(data=pcm_chunk, mime_type="audio/pcm;rate=16000")` to `send_realtime_input`).
        await session.send_realtime_input(
            text="In two short sentences, explain what makes a solar eclipse total."
        )

        # Collect 24 kHz mono 16-bit PCM audio chunks and live transcript fragments until `turn_complete`.
        pcm_chunks: list[bytes] = []
        transcript_parts: list[str] = []

        async for response in session.receive():
            sc = response.server_content
            if not sc:
                continue
            if sc.output_transcription and sc.output_transcription.text:
                transcript_parts.append(sc.output_transcription.text)
            if sc.model_turn:
                for part in sc.model_turn.parts:
                    if part.inline_data and part.inline_data.data:
                        pcm_chunks.append(part.inline_data.data)
            if sc.turn_complete:
                break

    # Save the raw 24 kHz mono 16-bit PCM audio stream into a playable WAV file.
    audio_bytes = b"".join(pcm_chunks)
    with wave.open("reply.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(audio_bytes)

    print("Transcript:", "".join(transcript_parts).strip())
    print(f"Saved reply.wav ({len(audio_bytes):,} PCM bytes)")


if __name__ == "__main__":
    asyncio.run(run_live_session())
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the Live API ephemeral token and WebSocket voice example
$ uv run live-api-realtime.py
Ephemeral token prefix: auth_tokens/9f2a (expires 2026-12-26 10:20:48+00:00)
Transcript: A solar eclipse is total when the Moon passes directly between Earth and the Sun and completely covers the Sun's bright disk. That alignment briefly reveals the Sun's glowing outer atmosphere, known as the corona.
Saved reply.wav (316,800 PCM bytes)
```

## Further Information

- [Gemini API Docs: Live Api](https://aistudio.google.com/docs/live-api)
- [Gemini API Docs: Live Interactions](https://aistudio.google.com/docs/live-api/live-interactions)
- [Gemini API Docs: Ephemeral Tokens](https://aistudio.google.com/docs/live-api/ephemeral-tokens)
