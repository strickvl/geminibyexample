# Grounding with Google Maps
# Ground location-aware responses in live Google Maps data using latitude/longitude coordinates and place citations.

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
