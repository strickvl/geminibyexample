# Multimodal and text embeddings
# Generate normalized text and multimodal embeddings in a shared vector space using `gemini-embedding-2`.

from pathlib import Path

from google import genai
from google.genai import types

# Initialize the client (reads `GEMINI_API_KEY` from the environment automatically).
client = genai.Client()
model = "gemini-embedding-2"

# `gemini-embedding-2` does not accept `task_type` in `EmbedContentConfig`. Instead, encode
# the retrieval task directly in the prompt prefix. Setting `output_dimensionality=768`
# returns compact, auto-normalized unit vectors.
documents = [
    "title: Siamese cat | text: Sleek, vocal cats known for striking blue eyes.",
    "title: Persian cat | text: Long-haired, calm indoor cats with round faces.",
    "title: Cat nutrition | text: Balanced wet and dry food for healthy felines.",
]

# Wrap each document in its own `types.Content` so `gemini-embedding-2` returns one vector
# per document (passing a flat list of strings aggregates them into a single embedding).
text_result = client.models.embed_content(
    model=model,
    contents=[types.Content(parts=[types.Part.from_text(text=doc)]) for doc in documents],
    config=types.EmbedContentConfig(output_dimensionality=768),
)

for doc, emb in zip(documents, text_result.embeddings):
    print(f"Text embedding ({len(emb.values)}d): {doc[:38]}...")
    print(f"  First 4 values: {[round(v, 4) for v in emb.values[:4]]}")

# Embed multimodal content (text + image bytes) into the exact same 768-d vector space.
image_bytes = Path("cat.jpg").read_bytes()
multimodal_result = client.models.embed_content(
    model=model,
    contents=[
        "task: search result | query: find matching cat breed description",
        types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
    ],
    config=types.EmbedContentConfig(output_dimensionality=768),
)
query_vec = multimodal_result.embeddings[0].values
print(f"\nMultimodal embedding ({len(query_vec)}d) generated.")

# Because 768-d vectors from `gemini-embedding-2` are auto-normalized, the dot product
# equals cosine similarity directly.
print("\nCosine similarity against text documents:")
for doc, emb in zip(documents, text_result.embeddings):
    similarity = sum(a * b for a, b in zip(query_vec, emb.values))
    print(f"  {similarity:.4f}  {doc.split('|')[0].strip()}")
