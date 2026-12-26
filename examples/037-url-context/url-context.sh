# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the URL context comparison example
$ uv run url-context.py
Requested URLs: ['https://aistudio.google.com/docs/interactions-overview', 'https://aistudio.google.com/docs/file-search']

Retrieval results:
- https://aistudio.google.com/docs/interactions-overview -> success
- https://aistudio.google.com/docs/file-search -> success

Comparison:
The Interactions API provides a unified interface for stateful and stateless multi-turn conversations, built-in tools, and background execution. File Search builds on top of it as a managed RAG tool that handles chunking, multimodal embeddings, metadata filtering, and inline file citations.

Citations:
- Interactions API Overview: https://aistudio.google.com/docs/interactions-overview
- File Search: https://aistudio.google.com/docs/file-search
