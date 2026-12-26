> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [022-code-execution/](https://geminibyexample.com/022-code-execution/)

# Code Execution & Agentic Vision

Run sandboxed Python inside Gemini to compute exact results, save generated charts, and zoom into image details.

## Code

```python
import base64
from pathlib import Path

from google import genai
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax

# Initialize Rich for formatted terminal output and the GenAI client
console = Console()
client = genai.Client()

# Part 1: Sandboxed code execution for exact computation on `gemini-4-neon`
# (paid tier; swap to `gemini-helium` on the free tier).
# Gemini writes Python, runs it in its sandbox, and incorporates the output.
interaction = client.interactions.create(
    model="gemini-4-neon",
    input=(
        "What is the sum of the first 50 prime numbers? "
        "Write and run Python code to verify the answer."
    ),
    tools=[{"type": "code_execution"}],
)

# Inspect each execution step: generated code, sandbox output, and final answer
image_index = 0
for step in interaction.steps or []:
    if step.type == "code_execution_call":
        code = (step.arguments.code or "").strip() if step.arguments else ""
        console.print(
            Panel(
                Syntax(code, "python", theme="monokai", line_numbers=True),
                title="Code",
                border_style="blue",
            )
        )
    elif step.type == "code_execution_result":
        if isinstance(step.result, str):
            console.print(Panel(step.result.strip(), title="Output", border_style="green"))
        else:
            for item in step.result or []:
                if item.type == "text" and item.text:
                    console.print(Panel(item.text.strip(), title="Output", border_style="green"))
                elif item.type == "image" and item.data:
                    image_index += 1
                    out_path = Path(f"execution_output_{image_index}.png")
                    out_path.write_bytes(base64.b64decode(item.data))
                    console.print(f"[green]Saved generated image to {out_path}[/green]")
    elif step.type == "model_output":
        for block in step.content or []:
            if block.type == "text" and block.text:
                console.print(Markdown(block.text))
            elif block.type == "image" and block.data:
                image_index += 1
                out_path = Path(f"model_output_{image_index}.png")
                out_path.write_bytes(base64.b64decode(block.data))
                console.print(f"[green]Saved generated image to {out_path}[/green]")

# Part 2: Agentic Vision — combine an image input with `code_execution`.
# Gemini writes Python to crop, zoom, and inspect fine details before answering.
image_file = client.files.upload(file="circuit_board.jpg")

vision_interaction = client.interactions.create(
    model="gemini-4-neon",
    input=[
        {"type": "image", "uri": image_file.uri, "mime_type": image_file.mime_type},
        {
            "type": "text",
            "text": "Zoom in on the small serial number label and transcribe it accurately.",
        },
    ],
    tools=[{"type": "code_execution"}],
)
console.print(Panel(Markdown(vision_interaction.output_text or ""), title="Agentic Vision"))
```

## Running the Example

```shell
# Install the Google GenAI SDK and Rich for terminal formatting
$ uv pip install google-genai rich

# Run the script (requires a local `circuit_board.jpg` for Part 2)
$ uv run code-execution.py
╭────────────────────────────── Code ──────────────────────────────╮
│  1 def is_prime(n: int) -> bool:                                 │
│  2     if n < 2:                                                 │
│  3         return False                                          │
│  4     return all(n % i != 0 for i in range(2, int(n**0.5) + 1)) │
│  5                                                               │
│  6 primes = []                                                   │
│  7 candidate = 2                                                 │
│  8 while len(primes) < 50:                                       │
│  9     if is_prime(candidate):                                   │
│ 10         primes.append(candidate)                              │
│ 11     candidate += 1                                            │
│ 12                                                               │
│ 13 print(f"count={len(primes)}, sum={sum(primes)}")              │
╰──────────────────────────────────────────────────────────────────╯
╭───────────────────────────── Output ─────────────────────────────╮
│ count=50, sum=5117                                               │
╰──────────────────────────────────────────────────────────────────╯
The sum of the first 50 prime numbers is **5,117**.
╭───────────────────────── Agentic Vision ─────────────────────────╮
│ After cropping and enlarging the bottom-right label, the serial  │
│ number reads **SN-4829-REV3**.                                   │
╰──────────────────────────────────────────────────────────────────╯
```

*This example includes illustration images visible on the [web page](https://geminibyexample.com/022-code-execution/).*

## Further Information

- [Gemini API Docs: Code Execution](https://aistudio.google.com/docs/code-execution)
