# Music generation and stem editing with Lyria 4
# Generate full 48 kHz stereo songs and edit individual instrument stems across turns using Lyria 4.

import base64
from pathlib import Path

from google import genai
from google.genai import types

# Lyria 4 requires `api_version="v1beta"` and can take over a minute to compose a full track,
# so set a 5-minute client timeout (`timeout` is specified in milliseconds).
# Lyria 4 is available on the paid tier ($0.10 per turn) and replaces the retired Lyria RealTime model.
client = genai.Client(
    http_options=types.HttpOptions(api_version="v1beta", timeout=300_000)
)

# Turn 1: generate a 48 kHz stereo song with Lyria 4.
# Guide track length in the prompt text — there is no separate `duration` parameter.
# By default Lyria 4 returns MP3 audio; pass `response_format={"type": "audio", "mime_type": "audio/wav"}`
# if you want uncompressed WAV instead.
turn1 = client.interactions.create(
    model="lyria-4",
    input=(
        "Compose a 75-second upbeat indie synth-pop track at 118 BPM in D major. "
        "Start with punchy acoustic drums and a warm bassline, build into a bright "
        "synth lead hook around 0:40, and end with a clean fade-out."
    ),
)

# Decode the base64 audio payload and save the generated song to disk.
song_bytes = base64.b64decode(turn1.output_audio.data)
Path("song.mp3").write_bytes(song_bytes)
print(f"Saved song.mp3 ({len(song_bytes):,} bytes)")

# Lyria 4 can also return lyrics or arrangement notes in `output_text`.
if turn1.output_text:
    print(f"Arrangement notes:\n{turn1.output_text}")

# Turn 2: edit individual instrument stems across turns by passing `previous_interaction_id`.
turn2 = client.interactions.create(
    model="lyria-4",
    previous_interaction_id=turn1.id,
    input=(
        "Remove the drums throughout the track and replace the synth lead between "
        "0:40 and 0:55 with a warm electric guitar solo while keeping the bassline intact."
    ),
)

# Decode and save the stem-edited song to disk.
edited_bytes = base64.b64decode(turn2.output_audio.data)
Path("song_edited.mp3").write_bytes(edited_bytes)
print(f"Saved song_edited.mp3 ({len(edited_bytes):,} bytes)")
