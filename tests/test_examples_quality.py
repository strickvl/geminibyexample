"""Repository-wide quality and contract tests for all examples and built docs."""

import ast
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = ROOT / "examples"
SECTIONS_FILE = ROOT / "data" / "sections.json"
DOCS_DIR = ROOT / "docs"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build_examples"))

import build_examples  # noqa: E402
import build_static_site  # noqa: E402

RETIRED_MODEL_PATTERNS = [
    r"gemini-1\.5-",
    r"gemini-2\.0-",
    r"gemini-2\.5-pro\b",
    r"gemini-2\.5-flash\b(?!-lite)",
    r"gemini-2\.5-.*-exp-",
    r"gemini-2\.5-.*-preview-",
    r"imagen-",
    r"veo-",
    r"text-embedding-004",
    r"gemini-embedding-exp",
    r"lyria-realtime-exp",
    r"gemini-4-argon",
]

IMPORT_TO_PIP_PACKAGE = {
    "google": "google-genai",
    "httpx": "httpx",
    "requests": "requests",
    "PIL": "pillow",
    "pydantic": "pydantic",
    "rich": "rich",
    "mcp": "mcp",
    "litellm": "litellm",
    "tenacity": "tenacity",
    "openai": "openai",
    "playwright": "playwright",
}


def get_example_dirs() -> list[Path]:
    return build_examples.scan_examples_directory(EXAMPLES_DIR)


@pytest.mark.parametrize("example_dir", get_example_dirs(), ids=lambda p: p.name)
def test_example_files_and_python_quality(example_dir: Path) -> None:
    assert not list(example_dir.glob("*_requests.py")), (
        f"Orphaned *_requests.py found in {example_dir.name}"
    )

    py_files = sorted(example_dir.glob("*.py"))
    sh_files = sorted(example_dir.glob("*.sh"))
    links_files = sorted(example_dir.glob("*_links.txt"))

    assert len(py_files) == 1, f"Expected 1 .py file in {example_dir.name}, found {py_files}"
    assert len(sh_files) == 1, f"Expected 1 .sh file in {example_dir.name}, found {sh_files}"
    assert len(links_files) == 1, (
        f"Expected 1 *_links.txt file in {example_dir.name}, found {links_files}"
    )

    py_file = py_files[0]
    sh_file = sh_files[0]
    links_file = links_files[0]

    py_source = py_file.read_text(encoding="utf-8")
    tree = ast.parse(py_source, filename=str(py_file))

    # Top header must have both title and description (no blank line splitting them)
    segments = build_examples.extract_python_segments(py_file)
    title, description = build_examples.extract_title_and_description(segments)
    assert title and title != "Untitled Example", f"Missing title in {py_file.name}"
    assert description, f"Missing description in {py_file.name} (check for blank line after title)"

    # No retired models, legacy SDK, or hardcoded placeholder key
    for pattern in RETIRED_MODEL_PATTERNS:
        assert not re.search(pattern, py_source), (
            f"Retired/deprecated model matching {pattern!r} found in {py_file.name}"
        )
    assert "google.generativeai" not in py_source, (
        f"Legacy google.generativeai import in {py_file.name}"
    )
    assert "YOUR_API_KEY" not in py_source, (
        f"Hardcoded YOUR_API_KEY found in {py_file.name}; use genai.Client() + GEMINI_API_KEY"
    )

    # Check top-level imports: no self-shadowing and matching .sh installs
    imported_roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_roots.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_roots.add(node.module.split(".")[0])

    assert py_file.stem not in imported_roots, (
        f"{py_file.name} shadows imported module {py_file.stem!r}"
    )

    sh_source = sh_file.read_text(encoding="utf-8")
    assert "google-generative-ai" not in sh_source, f"Invalid package name in {sh_file.name}"
    assert "google-generativeai" not in sh_source, f"Legacy package name in {sh_file.name}"
    assert py_file.name in sh_source, (
        f"{sh_file.name} does not reference actual Python filename {py_file.name}"
    )

    sh_segments = build_examples.extract_shell_segments(sh_file)
    assert sh_segments, f"No runnable '$ ' commands parsed in {sh_file.name}"

    install_cmds = " ".join(
        seg["command"].lower()
        for seg in sh_segments
        if "pip install" in seg["command"].lower()
    )
    for mod in imported_roots:
        pkg = IMPORT_TO_PIP_PACKAGE.get(mod)
        if pkg:
            assert pkg in install_cmds, (
                f"{py_file.name} imports {mod!r} but {sh_file.name} does not install {pkg!r}"
            )

    # Links file must have clean, single URLs per line
    links = [line.strip() for line in links_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert links, f"Empty links file {links_file.name}"
    for link in links:
        assert link.count("http://") + link.count("https://") == 1, (
            f"Mangled URL in {links_file.name}: {link!r}"
        )
        parsed = urlparse(link)
        assert parsed.scheme == "https" and parsed.netloc, (
            f"Invalid URL in {links_file.name}: {link!r}"
        )
        assert "ai.google.dev" not in parsed.netloc, (
            f"Legacy ai.google.dev URL in {links_file.name}; migrate to aistudio.google.com/docs"
        )


def test_sections_json_matches_examples_exactly() -> None:
    sections_data = json.loads(SECTIONS_FILE.read_text(encoding="utf-8"))
    listed: list[str] = []
    for section in sections_data["sections"]:
        listed.extend(section.get("examples", []))

    actual = [p.name for p in get_example_dirs()]
    assert len(listed) == len(set(listed)), "Duplicate example IDs in data/sections.json"
    assert set(listed) == set(actual), (
        f"Mismatch between sections.json and examples/: "
        f"missing={set(actual) - set(listed)}, extra={set(listed) - set(actual)}"
    )


def test_generated_site_integrity(tmp_path: Path) -> None:
    data_out = tmp_path / "examples.json"
    docs_out = tmp_path / "docs"
    data = build_examples.build_data(
        examples_dir=EXAMPLES_DIR,
        output_file=data_out,
        project_root=ROOT,
    )
    build_static_site.generate_static_site(
        project_root=ROOT,
        output_dir=docs_out,
        data_file=data_out,
    )

    examples = data["examples"]
    assert examples

    # Prev/Next chain visits every example once
    visited = []
    cur = examples[0]
    while cur is not None:
        visited.append(cur["id"])
        cur = build_static_site.find_next_example(examples, cur)
    assert visited == [e["id"] for e in examples]

    # Homepage advertises index.html.md (text/markdown) and llms.txt (describedby)
    index_html = (docs_out / "index.html").read_text(encoding="utf-8")
    assert '<link rel="alternate" type="text/markdown" href="./index.html.md">' in index_html
    assert '<link rel="describedby" href="./llms.txt">' in index_html

    # Every built page has syntactically valid Copy-All Python, existing images,
    # HTML discovery links, and per-page Markdown mirrors (.md and index.html.md).
    for ex in examples:
        page = (docs_out / ex["id"] / "index.html").read_text(encoding="utf-8")
        copy_match = re.search(
            r'<pre id="all-python-code"[^>]*>(.*?)</pre>', page, re.DOTALL
        )
        assert copy_match is not None, f"Missing #all-python-code in {ex['id']}"
        ast.parse(html.unescape(copy_match.group(1)), filename=f"{ex['id']}:copy-all")

        assert f'<link rel="alternate" type="text/markdown" href="../{ex["id"]}.md">' in page
        assert '<link rel="describedby" href="../llms.txt">' in page

        for img_src in re.findall(r'<img src="(images/[^"]+)"', page):
            assert (docs_out / ex["id"] / img_src).exists(), (
                f"Broken image {img_src} on page {ex['id']}"
            )

        top_md = docs_out / f"{ex['id']}.md"
        nested_md = docs_out / ex["id"] / "index.html.md"
        assert top_md.exists(), f"Missing {top_md.name}"
        assert nested_md.exists(), f"Missing {ex['id']}/index.html.md"
        md_text = top_md.read_text(encoding="utf-8")
        assert md_text == nested_md.read_text(encoding="utf-8")
        assert "https://geminibyexample.com/llms.txt" in md_text
        md_py_blocks = re.findall(r"```python\n(.*?)\n```", md_text, re.DOTALL)
        assert len(md_py_blocks) == 1
        ast.parse(md_py_blocks[0], filename=f"{ex['id']}.md")

    # llms-full.txt and llms-ctx.txt Python blocks must match and parse cleanly
    llms_full = (docs_out / "llms-full.txt").read_text(encoding="utf-8")
    llms_ctx = (docs_out / "llms-ctx.txt").read_text(encoding="utf-8")
    assert llms_full == llms_ctx
    py_blocks = re.findall(r"```python\n(.*?)\n```", llms_full, re.DOTALL)
    assert len(py_blocks) == len(examples)
    for idx, block in enumerate(py_blocks):
        ast.parse(block, filename=f"llms-full.txt:block-{idx}")

    # llms.txt (and index.html.md) has no double periods and every .md link exists
    llms_txt = (docs_out / "llms.txt").read_text(encoding="utf-8")
    assert ".." not in llms_txt
    assert llms_txt == (docs_out / "index.html.md").read_text(encoding="utf-8")
    for ex in examples:
        assert f"https://geminibyexample.com/{ex['id']}.md" in llms_txt

    # robots.txt and sitemap.xml must be valid and cover every example
    robots = (docs_out / "robots.txt").read_text(encoding="utf-8")
    assert "Sitemap: https://geminibyexample.com/sitemap.xml" in robots
    sitemap_root = ET.fromstring((docs_out / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text for el in sitemap_root.findall("sm:url/sm:loc", ns)}
    assert "https://geminibyexample.com/" in locs
    for ex in examples:
        assert f"https://geminibyexample.com/{ex['id']}/" in locs
