# Install the Google GenAI SDK and the MCP Python client
# Note: Part 2 launches a local stdio MCP server via Node.js (`npx` must be on your `PATH`)
$ uv pip install google-genai mcp

# Run the script
$ uv run mcp-model-context-protocol.py
Remote MCP:
 Today in Delft it is cool and breezy with highs near 15°C and scattered clouds through the afternoon.

Local MCP:
 Current conditions in Delft are 14°C with light southwest winds and partly cloudy skies.
