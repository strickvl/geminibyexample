> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [024-grounded-responses/](https://geminibyexample.com/024-grounded-responses/)

# Grounding with Google Search

Ground Gemini responses in live Google Search results and inspect returned sources and URL citations.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the script
$ uv run grounded-responses.py
Answer:
 This week's space exploration headlines include new orbital test milestones for commercial heavy-lift rockets, updated deep-space telescope observations of exoplanet atmospheres, and crew preparations for the next International Space Station rotation.

Search results:
- NASA News & Events: https://www.nasa.gov/news/
- ESA Space Exploration Updates: https://www.esa.int/Science_Exploration

Citations:
- NASA News & Events: https://www.nasa.gov/news/
- ESA Space Exploration Updates: https://www.esa.int/Science_Exploration
```

*This example includes illustration images visible on the [web page](https://geminibyexample.com/024-grounded-responses/).*

## Further Information

- [Gemini API Docs: Google Search](https://aistudio.google.com/docs/google-search)
