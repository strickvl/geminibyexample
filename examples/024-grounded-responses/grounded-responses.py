# Grounding with Google Search
# Ground Gemini responses in live Google Search results and inspect returned sources and URL citations.

from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Ask a time-sensitive question and enable Google Search as a tool
interaction = client.interactions.create(
    model="gemini-helium",
    input="What are the latest headlines in space exploration this week?",
    tools=[{"type": "google_search"}],
)

# Print the grounded answer
print("Answer:\n", interaction.output_text)

# Safely collect search results and inline URL citations when Search was triggered
sources: list[tuple[str, str]] = []
citations: list[tuple[str, str]] = []

for step in interaction.steps or []:
    if step.type == "google_search_result":
        for item in step.result or []:
            title = getattr(item, "title", None)
            url = getattr(item, "url", None)
            if url:
                sources.append((title or url, url))
    elif step.type == "model_output":
        for block in step.content or []:
            for ann in getattr(block, "annotations", None) or []:
                if ann.type == "url_citation" and ann.url:
                    citations.append((ann.title or ann.url, ann.url))

if sources:
    print("\nSearch results:")
    for title, url in sources:
        print(f"- {title}: {url}")

if citations:
    print("\nCitations:")
    for title, url in citations:
        print(f"- {title}: {url}")
