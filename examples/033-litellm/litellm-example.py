# Using Gemini with LiteLLM
# Call Gemini models through LiteLLM's unified interface, including structured outputs backed by Pydantic.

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
