# URL context tool
# Let Gemini fetch and read specific web pages directly, then inspect retrieval statuses and inline URL citations.

from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Enable the built-in `url_context` tool so Gemini can retrieve pages referenced in the prompt.
# Limits: up to 20 public URLs per request (34 MB max per URL).
# You can combine `{"type": "url_context"}` with `{"type": "google_search"}` in the same `tools` list.
interaction = client.interactions.create(
    model="gemini-helium",
    input=(
        "Compare the key features described at "
        "https://aistudio.google.com/docs/interactions-overview and "
        "https://aistudio.google.com/docs/file-search"
    ),
    tools=[{"type": "url_context"}],
)

# Inspect each step: which URLs were requested, each retrieval status, and the grounded answer with citations.
citations: list[tuple[str, str]] = []

for step in interaction.steps or []:
    if step.type == "url_context_call":
        print("Requested URLs:", step.arguments.urls)
    elif step.type == "url_context_result":
        print("\nRetrieval results:")
        # Status is one of: `success`, `error`, `paywall`, or `unsafe`.
        for result in step.result or []:
            print(f"- {result.url} -> {result.status}")
    elif step.type == "model_output":
        print("\nComparison:")
        for block in step.content or []:
            if block.type == "text" and block.text:
                print(block.text)
            for ann in getattr(block, "annotations", None) or []:
                if ann.type == "url_citation" and ann.url:
                    citations.append((ann.title or ann.url, ann.url))

if citations:
    print("\nCitations:")
    for title, url in citations:
        print(f"- {title}: {url}")
