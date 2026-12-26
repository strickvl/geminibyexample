# Structured output
# Constrain Gemini to return valid JSON matching a Pydantic schema using `response_format`.

# Import the Google GenAI SDK and Pydantic.
from google import genai
from pydantic import BaseModel


# Define the Pydantic schema for each cat and the top-level list wrapper.
class Cat(BaseModel):
    name: str
    colour: str
    special_ability: str


class CatList(BaseModel):
    cats: list[Cat]


# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Pass the JSON schema in `response_format` so the model outputs schema-valid JSON.
interaction = client.interactions.create(
    model="gemini-helium",
    input="Generate data for 3 fictional cats with a name, colour, and special ability.",
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": CatList.model_json_schema(),
    },
)

# Parse and validate the JSON response back into typed Pydantic objects.
result = CatList.model_validate_json(interaction.output_text)

for cat in result.cats:
    print(f"Name: {cat.name}, Colour: {cat.colour}, Special Ability: {cat.special_ability}")
