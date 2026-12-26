> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [047-managed-agents-antigravity/](https://geminibyexample.com/047-managed-agents-antigravity/)

# Managed Agents & Antigravity Agent

Run an autonomous coding agent inside a remote Ubuntu Linux sandbox, continue work across turns, inspect and download generated files, and clean up the environment.

## Code

```python
from google import genai

# Managed agents and remote sandboxes require the `v1beta` endpoint.
client = genai.Client(http_options={"api_version": "v1beta"})

AGENT = "antigravity-preview-09-2026"
AGENT_CONFIG = {
    "type": "antigravity",
    "model": "gemini-4-neon",
    "max_total_tokens": 50000,
}

env_id: str | None = None

try:
    # Turn 1: Passing `environment="remote"` provisions a fresh Ubuntu Linux sandbox
    # with Python and Node pre-installed for the agent to execute code.
    interaction = client.interactions.create(
        agent=AGENT,
        environment="remote",
        agent_config=AGENT_CONFIG,
        input=(
            "Write a Python script that computes the first 20 Fibonacci numbers, "
            "save the results one per line to fibonacci.txt, and verify the output."
        ),
    )

    env_id = interaction.environment_id
    print(f"Interaction ID: {interaction.id}")
    print(f"Environment ID: {env_id}")
    print(f"\nTurn 1 output:\n{interaction.output_text}")

    # Turn 2: Continue in the same sandbox by passing both `previous_interaction_id`
    # and the existing environment ID so files and state stay intact.
    followup = client.interactions.create(
        agent=AGENT,
        previous_interaction_id=interaction.id,
        environment=env_id,
        agent_config=AGENT_CONFIG,
        input="Add a short summary header at the top of fibonacci.txt with the total count and sum.",
    )
    print(f"\nTurn 2 output:\n{followup.output_text}")

    # Inspect the files the agent created inside the remote sandbox workspace.
    if env_id:
        files_resp = client.environments.files.list(
            environment=env_id,
            path="workspace",
        )
        print("\nWorkspace files:")
        for entry in files_resp.files or []:
            print(f"- {entry.name} ({entry.path}, {entry.size_bytes} bytes)")

        # Download a generated artifact directly from the sandbox as bytes.
        data = client.environments.files.download(
            environment=env_id,
            path="workspace/fibonacci.txt",
        )
        print("\nDownloaded workspace/fibonacci.txt:")
        print(data.decode("utf-8"))
finally:
    # Always delete remote sandboxes when done to avoid lingering compute charges.
    if env_id:
        client.environments.delete(id=env_id)
        print(f"Deleted environment: {env_id}")
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run managed-agents-antigravity.py
Interaction ID: int_01j9abc234def56789
Environment ID: env_01j9xyz890uvw12345

Turn 1 output:
I created `generate_fibonacci.py`, ran it to write the first 20 Fibonacci numbers to `fibonacci.txt`, and verified that all 20 lines match the sequence from 0 to 4181.

Turn 2 output:
Updated `fibonacci.txt` with a summary header showing 20 numbers and a total sum of 10945.

Workspace files:
- fibonacci.txt (workspace/fibonacci.txt, 148 bytes)
- generate_fibonacci.py (workspace/generate_fibonacci.py, 286 bytes)

Downloaded workspace/fibonacci.txt:
# First 20 Fibonacci numbers (count=20, sum=10945)
0
1
1
2
3
5
8
13
21
34
55
89
144
233
377
610
987
1597
2584
4181

Deleted environment: env_01j9xyz890uvw12345
```

## Further Information

- [Gemini API Docs: Managed Agents Quickstart](https://aistudio.google.com/docs/managed-agents-quickstart)
- [Gemini API Docs: Antigravity Agent](https://aistudio.google.com/docs/antigravity-agent)
- [Gemini API Docs: Agent Environment](https://aistudio.google.com/docs/agent-environment)
