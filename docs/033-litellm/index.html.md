> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [033-litellm/](https://geminibyexample.com/033-litellm/)

# Using Gemini with LiteLLM

Call Gemini models through LiteLLM's unified interface, including structured outputs backed by Pydantic.

## Code

```python
import litellm
from pydantic import BaseModel

# LiteLLM reads `GEMINI_API_KEY` from the environment automatically.
# Prefix Gemini model IDs with `gemini/` — e.g. `gemini/gemini-3.5-flash-lite` for fast,
# low-cost tasks or `gemini/gemini-helium` for flagship reasoning.
model = "gemini/gemini-3.5-flash-lite"

# Make a standard text completion call through LiteLLM.
response = litellm.completion(
    model=model,
    messages=[{"role": "user", "content": "Give one quick fact about Siamese cats."}],
)
print(response.choices[0].message.content)


# Define a Pydantic model for structured JSON responses.
class Response(BaseModel):
    topic: str
    summary: str
    fun_fact: str


# Pass the Pydantic model directly to `response_format` for structured output.
structured = litellm.completion(
    model=model,
    messages=[{"role": "user", "content": "Tell me about Maine Coon cats."}],
    response_format=Response,
)

parsed = Response.model_validate_json(structured.choices[0].message.content)
print(parsed.model_dump())
```

## Running the Example

```shell
# Install LiteLLM and Pydantic
$ uv pip install litellm pydantic

# Set `GEMINI_API_KEY` in your environment, then run the script
$ export GEMINI_API_KEY="<your-gemini-api-key>"

$ uv run litellm-example.py
Siamese cats have temperature-sensitive fur: cooler parts of their body like their ears, paws, and tail grow darker than their warmer torso.
{'topic': 'Maine Coon cats', 'summary': 'One of the largest domestic cat breeds, known for shaggy coats, tufted ears, and a friendly temperament.', 'fun_fact': 'Many Maine Coons are polydactyl, meaning they are born with extra toes that help them walk on snow.'}
```

## Further Information

- [LiteLLM Docs: Gemini](https://docs.litellm.ai/docs/providers/gemini)
