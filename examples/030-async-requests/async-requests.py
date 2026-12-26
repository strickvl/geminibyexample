# Async concurrent requests
# Send multiple requests to the Gemini Interactions API concurrently using `asyncio` and the SDK's native async client.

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
