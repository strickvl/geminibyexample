> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [020-structured-output/](https://geminibyexample.com/020-structured-output/)

# Structured output

Constrain Gemini to return valid JSON matching a Pydantic schema using `response_format`.

## Code

```python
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
```

## Running the Example

```shell
# Install the Google GenAI SDK and Pydantic
$ uv pip install google-genai pydantic

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run structured-output.py
Name: Aria, Colour: tortoiseshell, Special Ability: Can teleport short distances
Name: Blupus, Colour: ginger, Special Ability: Understands human speech
Name: Moonshine, Colour: black and white, Special Ability: Invisible at night
```

## Further Information

- [Gemini API Docs: Structured Output](https://aistudio.google.com/docs/structured-output)
