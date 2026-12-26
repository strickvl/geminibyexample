> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [036-file-search-rag/](https://geminibyexample.com/036-file-search-rag/)

# Managed RAG with File Search

Index documents into a managed File Search store, query them with metadata filters, and inspect inline citations.

## Code

```python
import time

from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Create a multimodal File Search store backed by Gemini Embedding 2.
# Storage and query-time embeddings are free; you pay only for indexing embeddings and model tokens.
store = client.file_search_stores.create(
    config={
        "display_name": "product-docs",
        "embedding_model": "models/gemini-embedding-2",
    }
)
print("Created store:", store.name)

try:
    # Upload a document with custom metadata for filtered retrieval (optional `chunking_config` is also supported).
    op = client.file_search_stores.upload_to_file_search_store(
        file="handbook.pdf",
        file_search_store_name=store.name,
        config={
            "display_name": "handbook",
            "custom_metadata": [{"key": "category", "string_value": "policy"}],
        },
    )

    # Wait until Google finishes chunking and indexing the uploaded file.
    while not op.done:
        time.sleep(5)
        op = client.operations.get(op)
    print("Indexing complete.")

    # Query the File Search store through the Interactions API with a metadata filter.
    interaction = client.interactions.create(
        model="gemini-helium",
        input="What is the remote work equipment stipend policy?",
        tools=[
            {
                "type": "file_search",
                "file_search_store_names": [store.name],
                "metadata_filter": 'category="policy"',
            }
        ],
    )

    print("\nAnswer:\n", interaction.output_text)

    # Extract `file_citation` annotations attached to the model's output text blocks.
    citations: list[tuple[str | None, int | None, str | None]] = []
    for step in interaction.steps or []:
        if step.type == "model_output":
            for block in step.content or []:
                for ann in getattr(block, "annotations", None) or []:
                    if ann.type == "file_citation":
                        citations.append((ann.file_name, ann.page_number, ann.source))

    if citations:
        print("\nCitations:")
        for file_name, page_number, source in citations:
            page_label = f" (page {page_number})" if page_number is not None else ""
            print(f"- {file_name}{page_label}: {source}")
finally:
    # Clean up the store and all indexed documents when finished.
    client.file_search_stores.delete(name=store.name, config={"force": True})
    print("\nDeleted store:", store.name)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the File Search RAG example (with `handbook.pdf` in the current directory)
$ uv run file-search-rag.py
Created store: fileSearchStores/product-docs-9f3a2c
Indexing complete.

Answer:
 New full-time employees receive a $1,500 remote work equipment stipend upon onboarding, with an additional $500 refresh allowance every 24 months for ergonomic accessories or monitors.

Citations:
- handbook (page 12): Full-time remote employees are eligible for a $1,500 home office equipment stipend...

Deleted store: fileSearchStores/product-docs-9f3a2c
```

## Further Information

- [Gemini API Docs: File Search](https://aistudio.google.com/docs/file-search)
