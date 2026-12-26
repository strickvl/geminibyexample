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
