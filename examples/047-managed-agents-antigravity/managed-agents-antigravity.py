# Managed Agents & Antigravity Agent
# Run an autonomous coding agent inside a remote Ubuntu Linux sandbox, continue work across turns, inspect and download generated files, and clean up the environment.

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
