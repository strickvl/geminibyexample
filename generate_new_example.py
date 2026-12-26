#!/usr/bin/env python3
"""Interactive helper to draft a new Gemini by Example entry from official docs."""

import re
from pathlib import Path

import httpx
from google import genai
from pydantic import BaseModel, Field
from rich import print as rprint
from rich.prompt import Prompt

REPO_ROOT = Path(__file__).resolve().parent
GEMINI_MODEL = "gemini-helium"


class GeminiExample(BaseModel):
    """Structured output for a new Gemini by Example entry."""

    python_code: str = Field(
        description="Complete runnable Python example following CONTRIBUTING.md."
    )
    shell_code: str = Field(
        description="Shell commands to install dependencies and run the exact Python filename, with sample output."
    )
    requires_image: bool = Field(
        description="Whether this example needs a generated/illustrated image in its directory."
    )


def fetch_docs_content(url: str) -> str:
    """Fetch official Gemini API docs (prefers clean .md pages on aistudio.google.com)."""
    fetch_url = url
    if "aistudio.google.com/docs/" in url and not url.endswith(".md"):
        fetch_url = url.rstrip("/") + ".md"

    try:
        response = httpx.get(
            fetch_url,
            follow_redirects=True,
            timeout=20.0,
            headers={"User-Agent": "GeminiByExample/1.0 (https://geminibyexample.com)"},
        )
        response.raise_for_status()
        return response.text
    except httpx.HTTPError as e:
        rprint(f"[bold red]Error fetching {fetch_url}: {e}[/bold red]")
        return ""


def get_next_example_number() -> int:
    """Determine the next available 3-digit example number."""
    examples_dir = REPO_ROOT / "examples"
    if not examples_dir.exists():
        return 1

    numbers = [
        int(match.group(1))
        for d in examples_dir.iterdir()
        if d.is_dir() and (match := re.match(r"^(\d{3})-", d.name))
    ]
    return max(numbers, default=0) + 1


def generate_example(prompt: str) -> GeminiExample:
    """Draft a structured GeminiExample using the Interactions API."""
    client = genai.Client()
    interaction = client.interactions.create(
        model=GEMINI_MODEL,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": GeminiExample.model_json_schema(),
        },
    )
    return GeminiExample.model_validate_json(interaction.output_text)


def main() -> None:
    rprint("[bold blue]Gemini by Example Generator[/bold blue]")

    next_number = get_next_example_number()
    example_name = Prompt.ask(
        "[yellow]Enter the example slug[/yellow] (e.g., file-search)"
    )
    while not re.match(r"^[a-z0-9-]+$", example_name):
        rprint("[bold red]Use lowercase letters, numbers, and hyphens only.[/bold red]")
        example_name = Prompt.ask(
            "[yellow]Enter the example slug[/yellow] (e.g., file-search)"
        )

    folder_name = f"{next_number:03d}-{example_name}"
    rprint(f"[green]Target directory: examples/{folder_name}[/green]")

    focus = Prompt.ask("[yellow]What feature should this example demonstrate?[/yellow]")
    theme = Prompt.ask(
        "[yellow]Optional theme (e.g., cats, cooking; blank for none)[/yellow]",
        default="",
    )

    urls: list[str] = []
    rprint("[yellow]Enter official docs URLs (press Enter on empty line to finish):[/yellow]")
    while True:
        url = Prompt.ask("URL", default="").strip()
        if not url:
            break
        urls.append(url)

    if not urls:
        rprint("[bold red]At least one documentation URL is required.[/bold red]")
        return

    rprint("\n[blue]Fetching official documentation...[/blue]")
    docs_chunks = []
    for url in urls:
        content = fetch_docs_content(url)
        if content:
            docs_chunks.append(f"--- Content from {url} ---\n\n{content}")

    contributing_md = (REPO_ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    ref_py = (
        REPO_ROOT / "examples" / "002-streaming-text" / "streaming-text.py"
    ).read_text(encoding="utf-8")
    ref_sh = (
        REPO_ROOT / "examples" / "002-streaming-text" / "streaming-text.sh"
    ).read_text(encoding="utf-8")

    docs_text = "\n\n".join(docs_chunks)
    theme_line = f"Incorporate this theme naturally: {theme}." if theme else ""
    prompt = f"""Write a concise, runnable Python example for Gemini by Example.

Focus: {focus}
Filename to use in shell commands: {example_name}.py
{theme_line}

## Repository Guidelines (CONTRIBUTING.md)
{contributing_md}

## Reference Example (.py)
```python
{ref_py}
```

## Reference Shell Script (.sh)
```bash
{ref_sh}
```

## Official Documentation
{docs_text}
"""

    rprint("\n[blue]Generating example with Gemini...[/blue]")
    result = generate_example(prompt)

    example_dir = REPO_ROOT / "examples" / folder_name
    example_dir.mkdir(parents=True, exist_ok=True)
    (example_dir / f"{example_name}.py").write_text(result.python_code, encoding="utf-8")
    (example_dir / f"{example_name}.sh").write_text(result.shell_code, encoding="utf-8")
    (example_dir / f"{example_name}_links.txt").write_text(
        "\n".join(urls) + "\n", encoding="utf-8"
    )

    rprint(f"[bold green]Created examples/{folder_name}[/bold green]")
    rprint(
        f"[yellow]Next steps:[/yellow] add '{folder_name}' to data/sections.json, "
        "verify with `uv run pytest`, and rebuild with `uv run python build_static_site.py`."
    )
    if result.requires_image:
        rprint(
            f"[yellow]Note:[/yellow] add a PNG image (e.g., 01-{example_name}.png) to examples/{folder_name}/."
        )


if __name__ == "__main__":
    main()
