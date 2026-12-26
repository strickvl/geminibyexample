> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [038-google-maps-grounding/](https://geminibyexample.com/038-google-maps-grounding/)

# Grounding with Google Maps

Ground location-aware responses in live Google Maps data using latitude/longitude coordinates and place citations.

## Code

```python
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Pass flat `latitude` and `longitude` keys inside the `google_maps` tool definition.
# These coordinates center the search in Delft, Netherlands.
interaction = client.interactions.create(
    model="gemini-helium",
    input="What are the best coffee shops within a 10-minute walk?",
    tools=[
        {
            "type": "google_maps",
            "latitude": 52.0116,
            "longitude": 4.3571,
        }
    ],
)

# Inspect the Maps queries, returned places, grounded answer, and inline place citations.
place_citations: list[tuple[str | None, str | None, str | None]] = []

for step in interaction.steps or []:
    if step.type == "google_maps_call":
        print("Maps queries:", step.arguments.queries)
    elif step.type == "google_maps_result":
        print("\nPlaces found:")
        for result in step.result or []:
            for place in result.places or []:
                print(f"- {place.name}: {place.url}")
    elif step.type == "model_output":
        print("\nRecommendations:")
        for block in step.content or []:
            if block.type == "text" and block.text:
                print(block.text)
            for ann in getattr(block, "annotations", None) or []:
                if ann.type == "place_citation":
                    place_citations.append((ann.name, ann.url, ann.place_id))

if place_citations:
    print("\nPlace citations:")
    for name, url, place_id in place_citations:
        print(f"- {name} ({place_id}): {url}")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Run the Google Maps grounding example
$ uv run google-maps-grounding.py
Maps queries: ['best coffee shops near 52.0116, 4.3571']

Places found:
- Kek Delft: https://maps.google.com/?cid=1024839104827162541
- Miss Morrison Coffee Roasters: https://maps.google.com/?cid=4829104728194028172
- Coffee & Zo: https://maps.google.com/?cid=9182736451029384756

Recommendations:
Within a 10-minute walk of central Delft, top spots include Kek Delft on Voldersgracht for specialty espresso and pastries, Miss Morrison Coffee Roasters for house-roasted beans, and Coffee & Zo for a relaxed canal-side stop.

Place citations:
- Kek Delft (ChIJ_example_place_id_1): https://maps.google.com/?cid=1024839104827162541
- Miss Morrison Coffee Roasters (ChIJ_example_place_id_2): https://maps.google.com/?cid=4829104728194028172
- Coffee & Zo (ChIJ_example_place_id_3): https://maps.google.com/?cid=9182736451029384756
```

## Further Information

- [Gemini API Docs: Maps Grounding](https://aistudio.google.com/docs/maps-grounding)
