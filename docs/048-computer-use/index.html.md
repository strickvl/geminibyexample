> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [048-computer-use/](https://geminibyexample.com/048-computer-use/)

# Computer Use Agent

Drive a real Chromium browser with Playwright by pairing screenshots with the built-in `computer_use` tool and a bounded action loop.

## Code

```python
import base64
import json

from google import genai
from playwright.sync_api import Page, sync_playwright

VIEWPORT_WIDTH = 1440
VIEWPORT_HEIGHT = 900
MAX_TURNS = 5

# Computer Use works on the default `v1` Interactions endpoint.
# `gemini-4-neon` requires a paid tier; swap in `gemini-helium` on the free tier.
client = genai.Client()
MODEL = "gemini-4-neon"

# Declare the built-in browser `computer_use` tool with prompt injection detection enabled,
# excluding low-level pointer/key-hold actions this demo does not wire up.
tools = [
    {
        "type": "computer_use",
        "environment": "browser",
        "enable_prompt_injection_detection": True,
        "excluded_predefined_functions": [
            "double_click",
            "triple_click",
            "middle_click",
            "right_click",
            "mouse_down",
            "mouse_up",
            "move",
            "drag_and_drop",
            "key_down",
            "key_up",
        ],
    }
]


def denormalize(x: int, y: int) -> tuple[int, int]:
    """Convert normalized 0-999 coordinates into viewport pixels."""
    return int(x / 1000 * VIEWPORT_WIDTH), int(y / 1000 * VIEWPORT_HEIGHT)


def execute_browser_action(page: Page, name: str, args: dict[str, object]) -> str | None:
    """Execute a Computer Use function_call; return an error message if unsupported."""
    if name == "navigate":
        page.goto(str(args["url"]), wait_until="domcontentloaded")
    elif name == "click":
        px, py = denormalize(int(args["x"]), int(args["y"]))
        page.mouse.click(px, py)
    elif name == "type":
        if "x" in args and "y" in args:
            px, py = denormalize(int(args["x"]), int(args["y"]))
            page.mouse.click(px, py)
        page.keyboard.type(str(args.get("text", "")))
        if args.get("press_enter"):
            page.keyboard.press("Enter")
    elif name == "scroll":
        if "x" in args and "y" in args:
            px, py = denormalize(int(args["x"]), int(args["y"]))
            page.mouse.move(px, py)
        mag = int(args.get("magnitude_in_pixels", 400))
        direction = str(args.get("direction", "down"))
        dx = -mag if direction == "left" else mag if direction == "right" else 0
        dy = -mag if direction == "up" else mag if direction == "down" else 0
        page.mouse.wheel(dx, dy)
    elif name == "go_back":
        page.go_back(wait_until="domcontentloaded")
    elif name == "go_forward":
        page.go_forward(wait_until="domcontentloaded")
    elif name == "press_key":
        page.keyboard.press(str(args["key"]))
    elif name == "hotkey":
        keys = [str(k) for k in args.get("keys", [])]
        if keys:
            page.keyboard.press("+".join(keys))
    elif name == "wait":
        seconds = float(args.get("seconds", 1))
        page.wait_for_timeout(int(seconds * 1000))
    elif name == "take_screenshot":
        return None
    else:
        return f"Unsupported browser action: {name}"
    return None


def capture_screenshot_b64(page: Page) -> str:
    """Return the current page screenshot as a base64-encoded PNG string."""
    return base64.b64encode(page.screenshot(type="png")).decode("ascii")


# Launch a headless Chromium browser and run a bounded agent loop.
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT})
    page.goto("https://example.com", wait_until="domcontentloaded")

    # Send the initial screenshot alongside the user's goal.
    interaction = client.interactions.create(
        model=MODEL,
        tools=tools,
        input=[
            {
                "type": "text",
                "text": "Open the 'More information...' link on this page and summarize the destination.",
            },
            {
                "type": "image",
                "data": capture_screenshot_b64(page),
                "mime_type": "image/png",
            },
        ],
    )

    for turn in range(1, MAX_TURNS + 1):
        # Computer Use actions arrive as standard `function_call` steps.
        function_calls = [
            step for step in (interaction.steps or []) if step.type == "function_call"
        ]
        if not function_calls:
            print(f"\nFinal answer (turn {turn}):\n{interaction.output_text}")
            break

        tool_results = []
        for step in function_calls:
            args = step.arguments or {}
            intent = args.get("intent", "")
            print(f"Turn {turn} action: {step.name}({args}) {f'- {intent}' if intent else ''}")

            # Handle safety confirmations before executing sensitive browser actions.
            extra: dict[str, object] = {}
            safety = args.get("safety_decision")
            if isinstance(safety, dict) and safety.get("decision") == "require_confirmation":
                explanation = safety.get("explanation", "Sensitive action requested.")
                confirm = input(f"Safety check: {explanation}\nAllow action? [y/N]: ").strip().lower()
                if confirm != "y":
                    extra["error"] = "Action denied by user."
                    tool_results.append(
                        {
                            "type": "function_result",
                            "name": step.name,
                            "call_id": step.id,
                            "result": [{"type": "text", "text": json.dumps({"url": page.url, **extra})}],
                        }
                    )
                    continue
                extra["safety_acknowledgement"] = True

            action_error = execute_browser_action(page, step.name, args)
            if action_error:
                extra["error"] = action_error
            else:
                page.wait_for_timeout(500)

            # Return the updated URL and fresh screenshot as a `function_result`.
            tool_results.append(
                {
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": [
                        {"type": "text", "text": json.dumps({"url": page.url, **extra})},
                        {
                            "type": "image",
                            "data": capture_screenshot_b64(page),
                            "mime_type": "image/png",
                        },
                    ],
                }
            )

        # Pass `previous_interaction_id` and re-pass `tools` on every follow-up turn.
        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=tools,
            input=tool_results,
        )
    else:
        print(f"\nReached max turns ({MAX_TURNS}). Last output:\n{interaction.output_text}")

    browser.close()
```

## Running the Example

```shell
# Install the Google GenAI SDK and Playwright
$ uv pip install google-genai playwright

# Install the Chromium browser binary for Playwright
$ uv run playwright install chromium

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run computer-use.py
Turn 1 action: click({'x': 312, 'y': 268, 'intent': "Click the 'More information...' link"}) - Click the 'More information...' link

Final answer (turn 2):
The link leads to IANA's Example Domains page (https://www.iana.org/help/example-domains), which explains that domains like example.com, example.net, and example.org are reserved under RFC 2606 and RFC 6761 for documentation and testing without requiring prior coordination.
```

## Further Information

- [Gemini API Docs: Computer Use](https://aistudio.google.com/docs/computer-use)
