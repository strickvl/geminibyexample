> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [030-async-requests/](https://geminibyexample.com/030-async-requests/)

# Async concurrent requests

Send multiple requests to the Gemini Interactions API concurrently using `asyncio` and the SDK's native async client.

## Code

```python
import asyncio

from google import genai


async def main() -> None:
    # Prompts we want to process in parallel instead of waiting for each one sequentially.
    prompts = [
        "Tell me one surprising fact about cats in a single sentence.",
        "Write a two-sentence adventure story about a house cat.",
        "Explain why cats knead blankets in one sentence.",
    ]

    # Open the async client context manager so underlying HTTP connections are
    # reused across requests and closed cleanly when the block exits.
    async with genai.Client().aio as aclient:
        tasks = [
            aclient.interactions.create(model="gemini-helium", input=prompt)
            for prompt in prompts
        ]
        # Run all API calls concurrently and wait for every response to finish.
        interactions = await asyncio.gather(*tasks)

    for prompt, interaction in zip(prompts, interactions):
        print(f"Prompt: {prompt}")
        print(f"Answer: {interaction.output_text}\n")


if __name__ == "__main__":
    asyncio.run(main())
```

## Running the Example

```shell
# Install the Google Gen AI SDK
$ uv pip install google-genai

# Run the async script (requires `GEMINI_API_KEY` in your environment)
$ uv run async-requests.py
Prompt: Tell me one surprising fact about cats in a single sentence.
Answer: Cats cannot taste sweetness because they lack a functional receptor gene for sweet flavors.

Prompt: Write a two-sentence adventure story about a house cat.
Answer: Whiskers slipped through the back door at dusk to claim the moonlit garden as her kingdom. After boldly stalking a rustling leaf and winning decisively, she returned indoors for dinner.

Prompt: Explain why cats knead blankets in one sentence.
Answer: Adult cats knead soft surfaces as a comforting leftover behavior from kittenhood and to mark territory with scent glands in their paws.
```

## Further Information

- [Gemini API Docs: Interactions Overview](https://aistudio.google.com/docs/interactions-overview)
