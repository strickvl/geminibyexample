#!/usr/bin/env python3
"""Build script for Gemini by Example.

Processes example directories containing Python code, shell commands, images,
and documentation links, and compiles them into data/examples.json.
"""

import argparse
import json
import logging
import os
import re
from pathlib import Path
from typing import Any

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def strip_comment_prefix(line: str) -> str:
    """Remove leading whitespace, a single '#', and at most one space."""
    return re.sub(r"^\s*# ?", "", line.rstrip())


def scan_examples_directory(examples_dir: Path) -> list[Path]:
    """Scan the examples directory for numbered example folders."""
    example_dirs = []
    for item in os.listdir(examples_dir):
        item_path = examples_dir / item
        if item_path.is_dir() and re.match(r"^\d+-", item):
            example_dirs.append(item_path)

    example_dirs.sort(key=lambda p: (int(p.name.split("-")[0]), p.name))
    return example_dirs


def extract_python_segments(file_path: Path) -> list[dict[str, Any]]:
    """Extract alternating comment and code segments from a Python file."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    segments: list[dict[str, Any]] = []
    current_segment: dict[str, Any] | None = None

    for line_number, line in enumerate(lines, start=1):
        stripped = line.rstrip()
        is_comment = stripped.lstrip().startswith("#")

        if current_segment is None or current_segment["is_comment"] != is_comment:
            if current_segment is not None:
                current_segment["line_range"] = (
                    current_segment["start_line"],
                    line_number - 1,
                )
                segments.append(current_segment)

            current_segment = {
                "code": line,
                "display_code": "" if is_comment else line,
                "annotation": strip_comment_prefix(line) if is_comment else "",
                "is_comment": is_comment,
                "start_line": line_number,
            }
        else:
            current_segment["code"] += line
            if not is_comment:
                current_segment["display_code"] += line
            else:
                if current_segment["annotation"] or strip_comment_prefix(line):
                    if current_segment["annotation"]:
                        current_segment["annotation"] += "\n"
                    current_segment["annotation"] += strip_comment_prefix(line)

    if current_segment is not None:
        current_segment["line_range"] = (
            current_segment["start_line"],
            len(lines),
        )
        segments.append(current_segment)

    map_comments_to_code(segments)
    return segments


def extract_raw_python_code(file_path: Path) -> str:
    """Return the exact runnable Python source after stripping the top header comment."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    idx = 0
    while idx < len(lines) and lines[idx].lstrip().startswith("#"):
        idx += 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1

    return "".join(lines[idx:]).rstrip() + "\n" if idx < len(lines) else ""


def map_comments_to_code(segments: list[dict[str, Any]]) -> None:
    """Determine which code block each comment aligns with."""
    for i, segment in enumerate(segments):
        if segment["is_comment"]:
            next_code_index = next(
                (j for j in range(i + 1, len(segments)) if not segments[j]["is_comment"]),
                None,
            )
            if next_code_index is not None:
                segment["target_line_range"] = segments[next_code_index]["line_range"]
            elif i > 0 and not segments[i - 1]["is_comment"]:
                segment["target_line_range"] = segments[i - 1]["line_range"]
            else:
                segment["target_line_range"] = segment["line_range"]


def _next_non_comment_is_command(lines: list[str], start_idx: int) -> bool:
    """Return True if the next non-blank, non-comment line starts with '$ '."""
    for line in lines[start_idx:]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        return line.startswith("$ ")
    return False


def extract_shell_segments(file_path: Path) -> list[dict[str, str]]:
    """Extract command, explanation, and output segments from a shell file.

    Preserves multi-line '#' explanations before commands and allows '#' lines
    inside command output when they do not introduce a new '$ ' command.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    segments: list[dict[str, str]] = []
    pending_comments: list[str] = []
    current: dict[str, Any] | None = None

    def flush_current() -> None:
        nonlocal current
        if current is None:
            return
        out_lines: list[str] = current["output_lines"]
        while out_lines and not out_lines[0].strip():
            out_lines.pop(0)
        while out_lines and not out_lines[-1].strip():
            out_lines.pop()
        segments.append(
            {
                "explanation": current["explanation"],
                "command": current["command"],
                "output": "\n".join(out_lines),
            }
        )
        current = None

    for idx, line in enumerate(lines):
        if line.startswith("$ "):
            flush_current()
            current = {
                "explanation": "\n".join(pending_comments).strip(),
                "command": line[2:].strip(),
                "output_lines": [],
            }
            pending_comments = []
        elif line.startswith("#") and (
            current is None or _next_non_comment_is_command(lines, idx + 1)
        ):
            if current is not None:
                flush_current()
            pending_comments.append(strip_comment_prefix(line))
        elif current is not None:
            current["output_lines"].append(line)

    flush_current()
    return segments


def extract_title_and_description(segments: list[dict[str, Any]]) -> tuple[str, str]:
    """Extract title and description from the first comment segment."""
    if segments and segments[0]["is_comment"]:
        lines = segments[0]["annotation"].split("\n")
        title = lines[0].strip()
        description = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
        segments.pop(0)
        return title, description

    return "Untitled Example", ""


def format_image_caption(stem: str) -> str:
    """Turn an image filename stem into a readable caption."""
    cleaned = re.sub(r"^\d+[-_]", "", stem)
    cleaned = cleaned.replace("-", " ").replace("_", " ").strip()
    return cleaned.capitalize() if cleaned else stem


def process_example_directory(example_dir: Path) -> dict[str, Any] | None:
    """Process a single example directory and compile its data."""
    example_id = example_dir.name
    order = int(example_id.split("-")[0])

    python_files = sorted(
        f for f in example_dir.glob("*.py") if not f.name.endswith("_requests.py")
    )
    shell_files = sorted(example_dir.glob("*.sh"))
    image_files = sorted(
        list(example_dir.glob("*.png"))
        + list(example_dir.glob("*.jpg"))
        + list(example_dir.glob("*.jpeg"))
        + list(example_dir.glob("*.gif")),
        key=lambda p: p.name,
    )

    example_name = example_id.split("-", 1)[1]
    links_file = example_dir / f"{example_name}_links.txt"
    documentation_links: list[str] = []
    if links_file.exists():
        with open(links_file, "r", encoding="utf-8") as f:
            documentation_links = [line.strip() for line in f if line.strip()]
        logger.info(
            "Found %d documentation links for %s", len(documentation_links), example_id
        )

    if not python_files:
        logger.warning("No Python files found in %s", example_dir)
        return None

    main_python_file = python_files[0]
    code_segments = extract_python_segments(main_python_file)
    raw_python_code = extract_raw_python_code(main_python_file)
    title, description = extract_title_and_description(code_segments)

    shell_segments = extract_shell_segments(shell_files[0]) if shell_files else []

    image_data = [
        {
            "path": str(image_file.relative_to(example_dir.parent.parent)),
            "filename": image_file.name,
            "caption": format_image_caption(image_file.stem),
        }
        for image_file in image_files
    ]

    return {
        "id": example_id,
        "title": title,
        "description": description,
        "order": order,
        "python_filename": main_python_file.name,
        "raw_python_code": raw_python_code,
        "code_segments": code_segments,
        "shell_segments": shell_segments,
        "image_data": image_data,
        "documentation_links": documentation_links,
    }


def load_sections(project_root: Path) -> dict[str, Any]:
    """Load section definitions from data/sections.json."""
    sections_file = project_root / "data" / "sections.json"
    if not sections_file.exists():
        logger.warning(
            "No sections.json file found at %s. Using flat structure.", sections_file
        )
        return {"sections": []}

    try:
        with open(sections_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error("Error loading sections.json: %s. Using flat structure.", e)
        return {"sections": []}


def process_examples(example_dirs: list[Path], project_root: Path) -> dict[str, Any]:
    """Process all example directories and organize them according to sections.json."""
    examples: list[dict[str, Any]] = []
    examples_by_id: dict[str, dict[str, Any]] = {}

    for example_dir in example_dirs:
        logger.info("Processing example: %s", example_dir.name)
        example_data = process_example_directory(example_dir)
        if example_data:
            examples.append(example_data)
            examples_by_id[example_data["id"]] = example_data

    examples.sort(key=lambda e: e["order"])

    sections_data = load_sections(project_root)
    sections: list[dict[str, Any]] = sections_data.get("sections", [])

    if not sections:
        return {"examples": examples, "sections": []}

    section_order_map: dict[str, int] = {}
    position_in_section: dict[str, int] = {}

    for section in sorted(sections, key=lambda s: s["order"]):
        section_id = section["id"]
        section_order_map[section_id] = section["order"]
        for pos, example_id in enumerate(section.get("examples", [])):
            if example_id in examples_by_id:
                ex = examples_by_id[example_id]
                ex["section_id"] = section_id
                ex["section_title"] = section["title"]
                position_in_section[example_id] = pos

    uncategorized = [e for e in examples if "section_id" not in e]
    if uncategorized:
        default_section = {
            "id": "999-misc",
            "title": "Miscellaneous Examples",
            "description": "Additional examples that don't fit into other categories",
            "order": 999,
            "examples": [e["id"] for e in uncategorized],
        }
        section_order_map[default_section["id"]] = default_section["order"]
        for pos, ex in enumerate(uncategorized):
            ex["section_id"] = default_section["id"]
            ex["section_title"] = default_section["title"]
            position_in_section[ex["id"]] = pos
        sections = [*sections, default_section]

    sorted_examples = sorted(
        examples,
        key=lambda e: (
            section_order_map.get(e.get("section_id", "999-misc"), 999),
            position_in_section.get(e["id"], 999),
            e["order"],
        ),
    )

    return {
        "examples": sorted_examples,
        "sections": sorted(sections, key=lambda s: s["order"]),
    }


def build_data(
    examples_dir: Path | None = None,
    output_file: Path | None = None,
    project_root: Path | None = None,
) -> dict[str, Any]:
    """Compile all examples into JSON and write data/examples.json."""
    root = project_root or Path(__file__).parent.parent
    src_dir = examples_dir or root / "examples"
    out_path = output_file or root / "data" / "examples.json"

    logger.info("Scanning examples directory: %s", src_dir)
    example_dirs = scan_examples_directory(src_dir)
    logger.info("Found %d example directories", len(example_dirs))

    data = process_examples(example_dirs, root)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Wrote compiled examples data to %s", out_path)
    return data


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Build Gemini by Example website data")
    parser.add_argument("--examples-dir", type=str, help="Path to examples directory")
    parser.add_argument("--output", type=str, help="Path to output JSON file")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    return parser.parse_args()


def main() -> None:
    """CLI entry point for the build script."""
    args = parse_args()
    if args.verbose:
        logger.setLevel(logging.DEBUG)

    build_data(
        examples_dir=Path(args.examples_dir) if args.examples_dir else None,
        output_file=Path(args.output) if args.output else None,
    )


if __name__ == "__main__":
    main()
