> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [023-mcp-model-context-protocol/](https://geminibyexample.com/023-mcp-model-context-protocol/)

# Model Context Protocol (MCP)

Connect Gemini to remote MCP servers via the Interactions API and local stdio MCP servers with native `ClientSession` support.

## Code

```python
import asyncio

from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Part 1: Remote MCP server in the Interactions API.
# Pass the server URL directly—Gemini discovers and invokes its tools automatically.
remote_interaction = client.interactions.create(
    model="gemini-helium",
    input="What is the weather forecast for Delft today?",
    tools=[
        {
            "type": "mcp_server",
            "name": "weather",
            "url": "https://gemini-api-demos.uc.r.appspot.com/mcp",
        }
    ],
)
print("Remote MCP:\n", remote_interaction.output_text)

# Part 2: Local stdio MCP server with native `ClientSession` support.
# No manual JSON Schema conversion is needed—pass the MCP session directly in `tools=[session]`.
server_params = StdioServerParameters(
    command="npx",
    args=["-y", "@philschmid/weather-mcp"],
)


async def run_local_mcp() -> None:
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            response = await client.aio.models.generate_content(
                model="gemini-helium",
                contents="What is the current weather in Delft?",
                config=types.GenerateContentConfig(tools=[session]),
            )
            print("\nLocal MCP:\n", response.text)


asyncio.run(run_local_mcp())
```

## Running the Example

```shell
# Install the Google GenAI SDK and the MCP Python client
# Note: Part 2 launches a local stdio MCP server via Node.js (`npx` must be on your `PATH`)
$ uv pip install google-genai mcp

# Run the script
$ uv run mcp-model-context-protocol.py
Remote MCP:
 Today in Delft it is cool and breezy with highs near 15°C and scattered clouds through the afternoon.

Local MCP:
 Current conditions in Delft are 14°C with light southwest winds and partly cloudy skies.
```

## Further Information

- [Gemini API Docs: Function Calling](https://aistudio.google.com/docs/function-calling)
