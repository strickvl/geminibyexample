> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [031-embeddings/](https://geminibyexample.com/031-embeddings/)

# Multimodal and text embeddings

Generate normalized text and multimodal embeddings in a shared vector space using `gemini-embedding-2`.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the script (requires `GEMINI_API_KEY` and a local `cat.jpg` file)
$ uv run embeddings.py
Text embedding (768d): title: Siamese cat | text: Sleek, voca...
  First 4 values: [-0.0312, 0.0184, -0.0095, 0.0421]
Text embedding (768d): title: Persian cat | text: Long-haired...
  First 4 values: [-0.0287, 0.0249, 0.0041, 0.0396]
Text embedding (768d): title: Cat nutrition | text: Balanced ...
  First 4 values: [-0.0143, -0.0112, 0.0278, 0.0194]

Multimodal embedding (768d) generated.

Cosine similarity against text documents:
  0.8142  title: Siamese cat
  0.6735  title: Persian cat
  0.4219  title: Cat nutrition
```

## Further Information

- [Gemini API Docs: Embeddings](https://aistudio.google.com/docs/embeddings)
