#!/usr/bin/env python3
"""Static Site Generator for Gemini by Example.

Builds data/examples.json from examples/ and generates the static HTML site,
llms.txt, and llms-ctx.txt into docs/.
"""

import json
import logging
import re
import shutil
import subprocess
import sys
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

SITE_TITLE = "Gemini by Example"
SITE_DESCRIPTION = "Learn the Google Gemini API through annotated Python examples"
SITE_BASE_URL = "https://geminibyexample.com"
OFFICIAL_DOCS_URL = "https://aistudio.google.com/docs"


def get_last_updated_datetime(project_root: Path | None = None) -> datetime:
    """Return a datetime for the latest git commit (or today when tree is dirty)."""
    root = project_root or Path(__file__).parent
    try:
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        if status.stdout.strip():
            return datetime.now()
        result = subprocess.run(
            ["git", "log", "-1", "--format=%cs"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return datetime.strptime(result.stdout.strip(), "%Y-%m-%d")
    except Exception:
        return datetime.now()


def get_last_updated_date(project_root: Path | None = None) -> str:
    """Return a cross-platform formatted date (git HEAD date when clean, else today)."""
    dt = get_last_updated_datetime(project_root)
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


def load_examples_data(data_file: Path | None = None) -> dict[str, Any]:
    """Load examples and sections from data/examples.json."""
    target = data_file or Path(__file__).parent / "data" / "examples.json"
    try:
        logger.info("Loading examples from %s", target)
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        examples = data.get("examples", [])
        sections = data.get("sections", [])
        logger.info("Loaded %d examples and %d sections", len(examples), len(sections))
        return {"examples": examples, "sections": sections}
    except Exception as e:
        logger.error("Error loading examples: %s", e)
        return {"examples": [], "sections": []}


def load_examples() -> list[dict[str, Any]]:
    """Load examples list from data/examples.json."""
    return load_examples_data().get("examples", [])


def find_next_example(
    examples: list[dict[str, Any]], current_example: dict[str, Any]
) -> dict[str, Any] | None:
    """Return the next example in the section-ordered reading sequence."""
    current_id = current_example["id"]
    for idx, ex in enumerate(examples):
        if ex["id"] == current_id:
            return examples[idx + 1] if idx + 1 < len(examples) else None
    return None


def find_prev_example(
    examples: list[dict[str, Any]], current_example: dict[str, Any]
) -> dict[str, Any] | None:
    """Return the previous example in the section-ordered reading sequence."""
    current_id = current_example["id"]
    for idx, ex in enumerate(examples):
        if ex["id"] == current_id:
            return examples[idx - 1] if idx > 0 else None
    return None


def format_inline_text(text: str, *, multiline: bool = True) -> str:
    """Escape HTML and render inline `backtick` spans as <code> elements."""
    escaped = escape(text)
    formatted = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", escaped)
    return formatted.replace("\n", "<br>") if multiline else formatted


def format_doc_link_label(url: str) -> str:
    """Turn a documentation URL into a human-readable link label."""
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    slug = parsed.path.rstrip("/").split("/")[-1] if parsed.path.strip("/") else ""
    slug = re.sub(r"\.md$", "", slug)
    readable_slug = slug.replace("-", " ").replace("_", " ").strip().title()

    if "aistudio.google.com" in host or "ai.google.dev" in host:
        return f"Gemini API Docs: {readable_slug}" if readable_slug else "Gemini API Docs"
    if "litellm" in host:
        return f"LiteLLM Docs: {readable_slug}" if readable_slug else "LiteLLM Docs"
    if "github.com" in host:
        path = parsed.path.strip("/")
        return f"GitHub: {path}" if path else "GitHub"
    return f"{host}: {readable_slug}" if readable_slug else url


def generate_html_head(
    title: str,
    include_main_css: bool = True,
    base_url: str = ".",
    markdown_href: str | None = None,
    llms_href: str | None = None,
) -> str:
    """Generate HTML head and site header."""
    discovery_links = ""
    if markdown_href:
        discovery_links += (
            f'    <link rel="alternate" type="text/markdown" href="{escape(markdown_href)}">\n'
        )
    if llms_href:
        discovery_links += f'    <link rel="describedby" href="{escape(llms_href)}">\n'

    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <meta name="description" content="{escape(SITE_DESCRIPTION)}">
{discovery_links}    <script defer data-domain="geminibyexample.com"
    src="https://plausible.io/js/script.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/default.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/firacode@6.2.0/distr/fira_code.css">
    <style>
        code, pre code, .hljs {{
            font-family: 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-feature-settings: "liga" 1;
        }}

        @supports (font-variation-settings: normal) {{
            code, pre code, .hljs {{
                font-family: 'Fira Code VF', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            }}
        }}
    </style>
    <script>
        document.addEventListener('DOMContentLoaded', () => {{
            hljs.highlightAll();
        }});
    </script>
"""
    if include_main_css:
        head += """    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            line-height: 1.5;
            color: #222;
            margin: 0;
            padding: 0;
        }
        .container {
            max-width: 1100px;
            margin: 0 auto;
            padding: 0 20px;
        }
        header {
            border-bottom: 1px solid #eee;
            padding: 15px 0;
            margin-bottom: 20px;
        }
        .site-title {
            text-decoration: none;
            color: #375EAB;
            font-weight: 500;
            font-size: 20px;
        }
        main {
            padding-bottom: 40px;
        }
        footer {
            border-top: 1px solid #eee;
            padding: 15px 0;
            margin-top: 20px;
            color: #595959;
            font-size: 0.9em;
        }
        .example-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 20px;
        }
        h1 {
            font-size: 36px;
            font-weight: 500;
            margin: 0 0 25px 0;
            color: #333;
        }
        p {
            margin: 20px 0;
            color: #444;
            line-height: 1.6;
        }
        a {
            color: #375EAB;
            text-decoration: none;
        }
        a:hover {
            text-decoration: underline;
        }
        .example-link {
            margin: 4px 0;
            line-height: 1.3;
        }
        .row {
            display: flex;
            width: 100%;
            margin-bottom: 30px;
            gap: 40px;
        }
        .docs {
            flex: 0.75;
            min-width: 0;
            color: #444;
            line-height: 1.6;
            font-size: 1em;
        }
        .code {
            flex: 2.25;
            min-width: 0;
            position: relative;
        }
        pre {
            margin: 0;
            padding: 20px;
            background-color: #f8f8f8;
            border-radius: 5px;
            overflow-x: auto;
            line-height: 1.5;
        }
        pre code.hljs, pre code {
            background-color: transparent;
            padding: 0;
            margin: 0;
            border: none;
        }
        :not(pre) > code {
            background-color: #f3f4f6;
            color: #1f2937;
            padding: 0.12em 0.35em;
            border-radius: 4px;
            font-size: 0.88em;
        }
        hr {
            border: none;
            border-top: 1px solid #eee;
            margin: 20px 0;
        }
        .buttons {
            position: absolute;
            top: 6px;
            right: 6px;
            z-index: 10;
        }
        .copy-btn {
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            opacity: 0.7;
            color: #555;
            background-color: #f8f8f8;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 4px;
        }
        .copy-btn:hover, .copy-btn:focus-visible {
            opacity: 1;
            color: #375EAB;
            border-color: #375EAB;
        }
        .tooltip {
            position: absolute;
            background: #333;
            color: white;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            top: -28px;
            right: 0;
            white-space: nowrap;
        }
        .command-prompt {
            color: #666;
            user-select: none;
        }
        .command-text {
            font-weight: bold;
        }
        .navigation {
            margin-top: 30px;
            padding-top: 15px;
            border-top: 1px solid #eee;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
        }
        .prev, .next {
            margin: 5px 0;
            font-weight: 500;
        }
        .prev {
            margin-right: auto;
        }
        .next {
            margin-left: auto;
        }
        .prev span, .next span {
            color: #595959;
            font-weight: normal;
        }
        @media (max-width: 900px) {
            .row {
                flex-direction: column;
                gap: 16px;
            }
            .docs, .code {
                width: 100%;
            }
        }
    </style>
"""
    head += f"""</head>
<body>
    <div class="container">
        <header>
            <a href="{escape(base_url)}/" class="site-title">Gemini by Example</a>
        </header>
        <main>
"""
    return head


def generate_html_footer(
    last_updated: str,
    base_url: str = ".",
    markdown_href: str | None = None,
) -> str:
    """Generate HTML footer and client-side scripts."""
    agent_links = []
    if markdown_href:
        agent_links.append(f'<a href="{escape(markdown_href)}">Markdown</a>')
    agent_links.append(f'<a href="{escape(base_url)}/llms.txt">llms.txt</a>')
    if not markdown_href:
        agent_links.append(f'<a href="{escape(base_url)}/llms-full.txt">llms-full.txt</a>')
    agent_links_html = " | ".join(agent_links)

    return (
        """        </main>
        <footer>
            <p>by <a href="https://linkedin.com/in/strickvl">Alex Strick van Linschoten</a> | <a href="https://mlops.systems">Blog</a> | <a href="https://github.com/strickvl/geminibyexample">Source</a> | """
        + agent_links_html
        + """ | <span style="color: #595959; font-size: 0.9em;">Last updated: """
        + escape(last_updated)
        + """</span></p>
        </footer>
    </div>
    <script>
        function copyCommand(button) {
            const codeContainer = button.closest('.code');
            const cmdEl = codeContainer.querySelector('.command-text');
            const text = cmdEl ? cmdEl.textContent : codeContainer.querySelector('pre').textContent;
            copyToClipboard(text, button);
        }

        document.addEventListener('DOMContentLoaded', function() {
            const copyAllButton = document.getElementById('copy-all-python');
            if (copyAllButton) {
                copyAllButton.addEventListener('click', function() {
                    const allCodeElement = document.getElementById('all-python-code');
                    copyToClipboard(allCodeElement.textContent, copyAllButton);
                });
            }
        });

        function copyToClipboard(text, element) {
            if (!navigator.clipboard) {
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                try {
                    document.execCommand('copy');
                    showTooltip(element, 'Copied!');
                } catch (err) {
                    console.error('Failed to copy text: ', err);
                    showTooltip(element, 'Error!');
                }
                document.body.removeChild(textArea);
                return;
            }

            navigator.clipboard.writeText(text).then(() => {
                showTooltip(element, 'Copied!');
            }).catch(err => {
                console.error('Failed to copy text: ', err);
                showTooltip(element, 'Error!');
            });
        }

        function showTooltip(element, message) {
            const parent = element.parentElement;
            let tooltip = parent.querySelector('.tooltip');
            if (tooltip) {
                tooltip.textContent = message;
            } else {
                tooltip = document.createElement('span');
                tooltip.textContent = message;
                tooltip.className = 'tooltip';
                if (getComputedStyle(parent).position === 'static') {
                    parent.style.position = 'relative';
                }
                parent.appendChild(tooltip);
            }
            setTimeout(() => tooltip.remove(), 1500);
        }

        document.addEventListener('keydown', function(e) {
            if (e.ctrlKey || e.altKey || e.shiftKey || e.metaKey) {
                return;
            }
            const active = document.activeElement;
            if (active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA' || active.isContentEditable)) {
                return;
            }

            if (e.key === 'ArrowRight') {
                const nextLink = document.querySelector('.next a');
                if (nextLink) {
                    window.location.href = nextLink.getAttribute('href');
                }
            }

            if (e.key === 'ArrowLeft') {
                const prevLink = document.querySelector('.prev a');
                if (prevLink) {
                    window.location.href = prevLink.getAttribute('href');
                }
            }
        });
    </script>
</body>
</html>
"""
    )


def _group_examples_by_section(
    examples: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Preserve the already section-ordered list while grouping by section_id."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for example in examples:
        section_id = example.get("section_id", "999-misc")
        grouped.setdefault(section_id, []).append(example)
    return grouped


def generate_index_html(
    examples: list[dict[str, Any]],
    sections: list[dict[str, Any]],
    output_dir: Path,
    last_updated: str,
) -> None:
    """Generate index.html grouped by section."""
    logger.info(
        "Generating index page with %d examples and %d sections",
        len(examples),
        len(sections),
    )

    output_file = output_dir / "index.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(
            generate_html_head(
                SITE_TITLE,
                base_url=".",
                markdown_href="./index.html.md",
                llms_href="./llms.txt",
            )
        )

        f.write(f"""
            <p style="margin: 20px 0; color: #444; line-height: 1.6;">
                Gemini by Example is a hands-on introduction to the Google Gemini API in Python using annotated example programs, inspired by <a href="https://gobyexample.com" target="_blank" rel="noopener noreferrer">gobyexample.com</a>. Visit the <a href="{OFFICIAL_DOCS_URL}" target="_blank" rel="noopener noreferrer">official docs</a> to learn more.
            </p>
            <p style="margin: 20px 0; color: #444; line-height: 1.6;">
                New to Gemini? Start with <a href="{escape(examples[0]["id"])}/">{escape(examples[0]["title"])}</a> or browse the sections below. Use the left and right arrow keys to move between examples.
            </p>
            <div style="margin-top: 20px;">
""")

        if sections:
            examples_by_section = _group_examples_by_section(examples)
            for section in sorted(sections, key=lambda s: s["order"]):
                section_examples = examples_by_section.get(section["id"], [])
                if not section_examples:
                    continue

                f.write(
                    f"""                <h3 style="margin-top: 25px; margin-bottom: 10px; color: #333; font-size: 1.3em;">{escape(section["title"])}</h3>\n"""
                )
                description = section.get("description", "")
                if description:
                    f.write(
                        f"""                <p style="margin: 0 0 10px 0; color: #555; font-size: 0.9em;">{format_inline_text(description, multiline=False)}</p>\n"""
                    )

                for example in section_examples:
                    f.write(
                        f"""                <div class="example-link">
                        <a href="{escape(example["id"])}/">{escape(example["title"])}</a>
                    </div>\n"""
                    )
        else:
            for example in examples:
                f.write(
                    f"""                <div class="example-link">
                        <a href="{escape(example["id"])}/">{escape(example["title"])}</a>
                    </div>\n"""
                )

        f.write("            </div>\n")
        f.write(generate_html_footer(last_updated, base_url="."))

    logger.info("Generated index page at %s", output_file)


def copy_example_images(
    example: dict[str, Any], project_root: Path, output_dir: Path
) -> None:
    """Copy images from an example folder into its generated page folder."""
    image_data = example.get("image_data", [])
    if not image_data:
        return

    images_dir = output_dir / "images"
    images_dir.mkdir(exist_ok=True, parents=True)

    for image in image_data:
        src_path = project_root / image["path"]
        dst_path = images_dir / image["filename"]
        if src_path.exists():
            shutil.copy2(src_path, dst_path)
            logger.info("Copied image %s to %s", src_path, dst_path)
        else:
            logger.warning("Image file not found: %s", src_path)


def _pair_segments_for_rendering(
    code_segments: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Pair annotations with their following code blocks without dropping leading code or comments."""
    rows: list[dict[str, str]] = []
    pending_annotations: list[str] = []

    for segment in code_segments:
        annotation = segment.get("annotation", "").strip()
        raw_code = segment.get("display_code", "")
        trimmed_code = raw_code.strip("\n")

        if not annotation and not trimmed_code.strip():
            continue

        if segment.get("is_comment") and annotation:
            pending_annotations.append(annotation)
        elif trimmed_code.strip():
            rows.append(
                {
                    "annotation": "\n\n".join(pending_annotations),
                    "code": trimmed_code,
                }
            )
            pending_annotations = []

    if pending_annotations:
        rows.append({"annotation": "\n\n".join(pending_annotations), "code": ""})

    return rows


def extract_code_from_example(example: dict[str, Any]) -> str:
    """Return full runnable Python code with original indentation preserved."""
    if example.get("raw_python_code"):
        return example["raw_python_code"].rstrip()

    parts: list[str] = []
    for segment in example.get("code_segments", []):
        raw_code = segment.get("display_code", "")
        if raw_code.strip():
            parts.append(raw_code.rstrip("\n"))
    return "\n".join(parts).strip()


def extract_shell_from_example(example: dict[str, Any]) -> str:
    """Extract shell explanations, commands, and outputs from an example."""
    chunks: list[str] = []
    for segment in example.get("shell_segments", []):
        explanation = segment.get("explanation", "").strip()
        cmd = segment.get("command", "").strip()
        out = segment.get("output", "").strip()
        if cmd:
            lines: list[str] = []
            if explanation:
                for exp_line in explanation.splitlines():
                    lines.append(f"# {exp_line}" if exp_line.strip() else "#")
            lines.append(f"$ {cmd}")
            if out:
                lines.append(out)
            chunks.append("\n".join(lines))
    return "\n\n".join(chunks).strip()


def generate_example_html(
    example: dict[str, Any],
    examples: list[dict[str, Any]],
    output_dir: Path,
    last_updated: str,
    project_root: Path | None = None,
) -> None:
    """Generate an individual example HTML page."""
    logger.info("Generating page for example: %s - %s", example["id"], example["title"])

    root = project_root or Path(__file__).parent
    example_dir = output_dir / example["id"]
    example_dir.mkdir(exist_ok=True, parents=True)

    copy_example_images(example, root, example_dir)

    output_file = example_dir / "index.html"
    next_example = find_next_example(examples, example)
    prev_example = find_prev_example(examples, example)
    all_python_code = extract_code_from_example(example)
    section_title = example.get("section_title", "")

    markdown_href = f"../{example['id']}.md"

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(
            generate_html_head(
                f"{example['title']} - {SITE_TITLE}",
                base_url="..",
                markdown_href=markdown_href,
                llms_href="../llms.txt",
            )
        )

        f.write("""            <div class="example-header">
                <div>
""")
        if section_title:
            f.write(
                f"""                    <div style="margin-bottom: 10px; color: #595959; font-size: 0.9em;">
                        <a href="../" style="text-decoration: none; color: #595959;">{escape(section_title)}</a>
                    </div>
                    <h1 style="margin: 0; margin-bottom: 10px;">{escape(example["title"])}</h1>
"""
            )
        else:
            f.write(
                f"""                    <h1 style="margin: 0; margin-bottom: 10px;">{escape(example["title"])}</h1>
"""
            )
        f.write("""                </div>
""")

        if all_python_code:
            f.write(
                """                <div style="position: relative; margin-top: 10px;">
                    <button id="copy-all-python" type="button" style="background-color: #f1f8ff; border: 1px solid #c8e1ff; border-radius: 6px; padding: 6px 12px; font-size: 14px; color: #0366d6; cursor: pointer; display: flex; align-items: center; gap: 6px;">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
                            <path d="M16 1H4C2.9 1 2 1.9 2 3V17H4V3H16V1ZM19 5H8C6.9 5 6 5.9 6 7V21C6 22.1 6.9 23 8 23H19C20.1 23 21 22.1 21 21V7C21 5.9 20.1 5 19 5ZM19 21H8V7H19V21Z" fill="currentColor"/>
                        </svg>
                        Copy All Python
                    </button>"""
                + f"""
                    <pre id="all-python-code" style="display: none;">{escape(all_python_code)}</pre>
                </div>
"""
            )

        f.write("""            </div>
""")

        if example.get("description"):
            desc_html = format_inline_text(example["description"])
            f.write(
                f"""            <p style="margin: 20px 0 40px 0; color: #444; line-height: 1.6; font-size: 1.1em;">
                {desc_html}
            </p>
"""
            )

        rows = _pair_segments_for_rendering(example.get("code_segments", []))
        for idx, row in enumerate(rows):
            if idx > 0:
                f.write("            <hr>\n")
            f.write('            <div class="row">\n')
            annotation_html = (
                format_inline_text(row["annotation"]) if row["annotation"] else ""
            )
            f.write(
                f"""                <div class="docs">
                    <div style="font-size: 0.9em; color: #555;">{annotation_html}</div>
                </div>
"""
            )
            if row["code"]:
                f.write(
                    f"""                <div class="code">
                    <pre><code class="language-python">{escape(row["code"])}</code></pre>
                </div>
"""
                )
            f.write("            </div>\n")

        shell_segments = example.get("shell_segments", [])
        if shell_segments:
            f.write("""            <hr>
            <h2>Running the Example</h2>
""")
            for segment in shell_segments:
                explanation = segment.get("explanation", "")
                command = segment.get("command", "")
                output = segment.get("output", "")

                f.write('            <div class="row">\n')
                exp_html = (
                    format_inline_text(explanation) if explanation else ""
                )
                f.write(
                    f"""                <div class="docs" style="font-size: 0.9em; color: #555;">
                    {exp_html}
                </div>
"""
                )
                output_suffix = f"\n{escape(output)}" if output else ""
                f.write(
                    f"""                <div class="code">
                    <div class="buttons">
                        <button type="button" class="copy-btn" aria-label="Copy command" title="Copy command" onclick="copyCommand(this)">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
                                <path d="M16 1H4C2.9 1 2 1.9 2 3V17H4V3H16V1ZM19 5H8C6.9 5 6 5.9 6 7V21C6 22.1 6.9 23 8 23H19C20.1 23 21 22.1 21 21V7C21 5.9 20.1 5 19 5ZM19 21H8V7H19V21Z" fill="currentColor"/>
                            </svg>
                        </button>
                    </div>
                    <pre><code class="language-shell"><span><span class="command-prompt">$ </span><span class="command-text">{escape(command)}</span></span>{output_suffix}</code></pre>
                </div>
"""
                )
                f.write("            </div>\n")

        image_data = example.get("image_data", [])
        if image_data:
            f.write("            <hr>\n")
            for image in image_data:
                filename = image.get("filename", "")
                caption = image.get("caption", "") or "Example output image"
                f.write(
                    f"""            <div style="margin: 30px 0; text-align: center;">
                <figure>
                    <img src="images/{escape(filename)}" alt="{escape(caption)}" style="max-width: 100%; border: 1px solid #eee; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <figcaption style="margin-top: 10px; color: #595959; font-style: italic;">{escape(caption)}</figcaption>
                </figure>
            </div>
"""
                )

        documentation_links = example.get("documentation_links", [])
        if documentation_links:
            f.write("""            <hr>
            <h4>Further Information</h4>
            <ul style="font-size: 0.9em;">
""")
            for link in documentation_links:
                label = format_doc_link_label(link)
                f.write(
                    f"""                <li><a href="{escape(link)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a></li>\n"""
                )
            f.write("            </ul>\n")

        f.write('            <div class="navigation">\n')
        if prev_example:
            f.write(
                f"""                <p class="prev">
                    <span>← Previous:</span> <a href="../{escape(prev_example["id"])}/">{escape(prev_example["title"])}</a>
                </p>
"""
            )
        if next_example:
            f.write(
                f"""                <p class="next">
                    <span>Next:</span> <a href="../{escape(next_example["id"])}/">{escape(next_example["title"])}</a> →
                </p>
"""
            )
        f.write("            </div>\n")
        f.write(
            generate_html_footer(
                last_updated, base_url="..", markdown_href=markdown_href
            )
        )

    logger.info("Generated example page at %s", output_file)


def render_example_markdown(example: dict[str, Any]) -> str:
    """Render a standalone, agent-friendly Markdown document for one example."""
    example_id = example["id"]
    lines = [
        f"> Part of [Gemini by Example]({SITE_BASE_URL}/).",
        f"> Index: [llms.txt]({SITE_BASE_URL}/llms.txt) · "
        f"Full context: [llms-full.txt]({SITE_BASE_URL}/llms-full.txt) · "
        f"Web page: [{example_id}/]({SITE_BASE_URL}/{example_id}/)",
        "",
        f"# {example['title']}",
        "",
    ]

    if example.get("description"):
        lines.extend([example["description"], ""])

    python_code = extract_code_from_example(example)
    if python_code:
        lines.extend(["## Code", "", "```python", python_code, "```", ""])

    shell_code = extract_shell_from_example(example)
    if shell_code:
        lines.extend(["## Running the Example", "", "```shell", shell_code, "```", ""])

    if example.get("image_data"):
        lines.extend(
            [
                f"*This example includes illustration images visible on the [web page]({SITE_BASE_URL}/{example_id}/).*",
                "",
            ]
        )

    documentation_links = example.get("documentation_links", [])
    if documentation_links:
        lines.extend(["## Further Information", ""])
        for link in documentation_links:
            lines.append(f"- [{format_doc_link_label(link)}]({link})")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate_example_markdown(example: dict[str, Any], output_dir: Path) -> None:
    """Write both docs/<id>.md and docs/<id>/index.html.md for agent consumption."""
    content = render_example_markdown(example)
    example_id = example["id"]

    top_level_md = output_dir / f"{example_id}.md"
    top_level_md.write_text(content, encoding="utf-8")

    nested_dir = output_dir / example_id
    nested_dir.mkdir(exist_ok=True, parents=True)
    (nested_dir / "index.html.md").write_text(content, encoding="utf-8")


def generate_llms_full_txt(
    examples: list[dict[str, Any]],
    sections: list[dict[str, Any]],
    output_dir: Path,
) -> None:
    """Generate llms-full.txt (and backward-compatible llms-ctx.txt) with full code."""
    logger.info("Generating llms-full.txt and llms-ctx.txt")
    examples_by_section = _group_examples_by_section(examples)

    lines: list[str] = [
        "# Gemini by Example",
        "",
        f"This file contains all examples from the Gemini by Example site ({SITE_BASE_URL}/).",
        "It is organized by sections, with each example's complete Python code and terminal commands included.",
        f"For a lightweight directory with per-page `.md` links, see {SITE_BASE_URL}/llms.txt.",
        "",
        "## Table of Contents",
        "",
    ]

    for section in sorted(sections, key=lambda s: s["order"]):
        section_examples = examples_by_section.get(section["id"], [])
        if not section_examples:
            continue
        lines.append(f"* {section['title']}")
        for example in section_examples:
            lines.append(
                f"  * [{example['title']}]({SITE_BASE_URL}/{example['id']}.md)"
            )
    lines.append("")

    for section in sorted(sections, key=lambda s: s["order"]):
        section_examples = examples_by_section.get(section["id"], [])
        if not section_examples:
            continue

        lines.extend([f"## {section['title']}", ""])
        if section.get("description"):
            lines.extend([section["description"], ""])

        for example in section_examples:
            lines.extend(
                [
                    f"### {example['title']}",
                    "",
                    f"Source page: {SITE_BASE_URL}/{example['id']}.md",
                    "",
                ]
            )
            if example.get("description"):
                lines.extend([example["description"], ""])

            python_code = extract_code_from_example(example)
            if python_code:
                lines.extend(["```python", python_code, "```", ""])

            shell_code = extract_shell_from_example(example)
            if shell_code:
                lines.extend(["```shell", shell_code, "```", ""])

            if example.get("image_data"):
                lines.extend(
                    [
                        f"*This example includes images which can be viewed at {SITE_BASE_URL}/{example['id']}/.*",
                        "",
                    ]
                )

            documentation_links = example.get("documentation_links", [])
            if documentation_links:
                lines.append("For more information, see the official documentation:")
                for link in documentation_links:
                    lines.append(f"- {link}")
                lines.append("")

    content = "\n".join(lines).rstrip() + "\n"
    (output_dir / "llms-full.txt").write_text(content, encoding="utf-8")
    (output_dir / "llms-ctx.txt").write_text(content, encoding="utf-8")
    logger.info("Generated llms-full.txt and llms-ctx.txt in %s", output_dir)


def generate_llms_ctx_txt(
    examples: list[dict[str, Any]],
    sections: list[dict[str, Any]],
    output_dir: Path,
) -> None:
    """Backward-compatible wrapper that emits llms-full.txt and llms-ctx.txt."""
    generate_llms_full_txt(examples, sections, output_dir)


def generate_llms_txt(
    examples: list[dict[str, Any]],
    sections: list[dict[str, Any]],
    output_dir: Path,
    last_updated: str,
) -> None:
    """Generate llms.txt (and index.html.md) with links to per-page .md files."""
    logger.info("Generating simplified llms.txt and index.html.md")
    examples_by_section = _group_examples_by_section(examples)

    lines: list[str] = [
        "# Gemini by Example",
        "",
        "> Gemini is Google's family of multimodal AI models for text, reasoning, code, images, audio, video, and agents. "
        f"Visit the [official documentation]({OFFICIAL_DOCS_URL}) to learn more.",
        "",
        "Gemini by Example is a hands-on introduction to the Google Gemini API in Python using annotated code examples, "
        "inspired by [gobyexample.com](https://gobyexample.com).",
        "",
        "Examples assume Python `>=3.11`, the latest [`google-genai`](https://pypi.org/project/google-genai/) SDK (`>=3.12.0`), "
        "and a `GEMINI_API_KEY` environment variable. Introductory examples use `gemini-helium` (free and paid tiers), "
        "flagship reasoning/tool/caching examples use `gemini-4-neon` (paid tier), and budget high-throughput examples use `gemini-3.5-flash-lite`.",
        "",
        "Every example page below is available directly as clean Markdown (`.md`). "
        f"For a single-file dump of all examples suitable for coding agents and IDEs, see "
        f"[llms-full.txt]({SITE_BASE_URL}/llms-full.txt) (also mirrored at [llms-ctx.txt]({SITE_BASE_URL}/llms-ctx.txt)).",
        "",
    ]

    for section in sorted(sections, key=lambda s: s["order"]):
        section_examples = examples_by_section.get(section["id"], [])
        if not section_examples:
            continue

        lines.extend([f"## {section['title']}", ""])
        for example in section_examples:
            entry = f"- [{example['title']}]({SITE_BASE_URL}/{example['id']}.md)"
            if example.get("description"):
                clean_desc = re.sub(r"\s+", " ", example["description"]).strip()
                first_sentence = clean_desc.split(". ")[0].rstrip(".") + "."
                entry += f": {first_sentence}"
            lines.append(entry)
        lines.append("")

    lines.extend(
        [
            "## Resources",
            "",
            f"- [Full Single-File Context (llms-full.txt)]({SITE_BASE_URL}/llms-full.txt)",
            f"- [Official Gemini API Documentation]({OFFICIAL_DOCS_URL})",
            "- [Source Code](https://github.com/strickvl/geminibyexample)",
            "- [Author's Blog](https://mlops.systems)",
            "- [Author's LinkedIn](https://linkedin.com/in/strickvl)",
            "",
            f"Last updated: {last_updated}",
            "",
        ]
    )

    content = "\n".join(lines)
    (output_dir / "llms.txt").write_text(content, encoding="utf-8")
    (output_dir / "index.html.md").write_text(content, encoding="utf-8")
    logger.info("Generated llms.txt and index.html.md in %s", output_dir)


def generate_robots_and_sitemap(
    examples: list[dict[str, Any]],
    output_dir: Path,
) -> None:
    """Generate robots.txt and sitemap.xml for crawler and agent discovery."""
    robots_content = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "",
            "# Agent-readable Markdown index and full context:",
            f"# {SITE_BASE_URL}/llms.txt",
            f"# {SITE_BASE_URL}/llms-full.txt",
            "",
            f"Sitemap: {SITE_BASE_URL}/sitemap.xml",
            "",
        ]
    )
    (output_dir / "robots.txt").write_text(robots_content, encoding="utf-8")

    url_entries = [f"  <url>\n    <loc>{SITE_BASE_URL}/</loc>\n  </url>"]
    for example in examples:
        url_entries.append(
            f"  <url>\n    <loc>{SITE_BASE_URL}/{escape(example['id'])}/</loc>\n  </url>"
        )

    sitemap_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (output_dir / "sitemap.xml").write_text(sitemap_content, encoding="utf-8")
    logger.info("Generated robots.txt and sitemap.xml in %s", output_dir)


def clean_docs_directory(output_dir: Path) -> None:
    """Clean generated pages in docs/ while preserving GitHub Pages config files."""
    logger.info("Cleaning generated files in %s", output_dir)
    for filename in (
        "index.html",
        "index.html.md",
        "llms.txt",
        "llms-full.txt",
        "llms-ctx.txt",
        "robots.txt",
        "sitemap.xml",
    ):
        target = output_dir / filename
        if target.exists():
            target.unlink()

    for item in output_dir.iterdir():
        if item.is_dir() and re.match(r"^\d{3}-", item.name):
            shutil.rmtree(item)
        elif item.is_file() and re.match(r"^\d{3}-.*\.md$", item.name):
            item.unlink()


def generate_static_site(
    project_root: Path | None = None,
    output_dir: Path | None = None,
    data_file: Path | None = None,
) -> None:
    """Generate the complete static site into docs/."""
    root = project_root or Path(__file__).parent
    data = load_examples_data(data_file or root / "data" / "examples.json")
    examples = data.get("examples", [])
    sections = data.get("sections", [])

    if not examples:
        logger.error("No examples found. Exiting.")
        return

    out_dir = output_dir or root / "docs"
    out_dir.mkdir(exist_ok=True, parents=True)
    last_updated = get_last_updated_date(root)

    clean_docs_directory(out_dir)

    root_cname = root / "CNAME"
    if root_cname.exists():
        shutil.copy2(root_cname, out_dir / "CNAME")

    nojekyll = out_dir / ".nojekyll"
    if not nojekyll.exists():
        nojekyll.touch()

    generate_llms_full_txt(examples, sections, out_dir)
    generate_llms_txt(examples, sections, out_dir, last_updated)
    generate_robots_and_sitemap(examples, out_dir)
    generate_index_html(examples, sections, out_dir, last_updated)

    for example in examples:
        generate_example_html(example, examples, out_dir, last_updated, project_root=root)
        generate_example_markdown(example, out_dir)

    logger.info("Static site generation complete! Available at %s", out_dir)


def main() -> None:
    """Build examples data and generate the static site."""
    root = Path(__file__).parent
    build_examples_dir = root / "build_examples"
    if str(build_examples_dir) not in sys.path:
        sys.path.insert(0, str(build_examples_dir))

    from build_examples import build_data

    logger.info("Building examples data...")
    build_data(project_root=root)

    logger.info("Generating static site...")
    generate_static_site(project_root=root)


if __name__ == "__main__":
    main()
