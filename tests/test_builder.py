"""Unit tests for build_examples.py and build_static_site.py."""

import ast
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build_examples"))

import build_examples  # noqa: E402
import build_static_site  # noqa: E402


def test_raw_python_preserves_indentation_with_nested_comments(tmp_path: Path) -> None:
    src = tmp_path / "sample.py"
    src.write_text(
        "# Title\n"
        "# Description line.\n"
        "\n"
        "def run(items):\n"
        "    # Loop over items\n"
        "    for item in items:\n"
        "        # Print item\n"
        "        print(item)\n",
        encoding="utf-8",
    )
    raw = build_examples.extract_raw_python_code(src)
    ast.parse(raw)
    assert "        print(item)" in raw
    assert "# Title" not in raw


def test_shell_parser_preserves_multiline_comments_and_hash_in_output(
    tmp_path: Path,
) -> None:
    sh = tmp_path / "sample.sh"
    sh.write_text(
        "# First install line\n"
        "# Second install line\n"
        "$ uv pip install google-genai\n"
        "\n"
        "# Run the script\n"
        "$ uv run sample.py\n"
        "# Markdown heading inside model output\n"
        "Result body\n",
        encoding="utf-8",
    )
    segments = build_examples.extract_shell_segments(sh)
    assert len(segments) == 2
    assert segments[0]["explanation"] == "First install line\nSecond install line"
    assert segments[0]["command"] == "uv pip install google-genai"
    assert segments[1]["explanation"] == "Run the script"
    assert segments[1]["command"] == "uv run sample.py"
    assert "# Markdown heading inside model output" in segments[1]["output"]
    assert "Result body" in segments[1]["output"]


def test_leading_code_before_first_comment_is_not_dropped() -> None:
    segments = [
        {"is_comment": False, "annotation": "", "display_code": "import os\nfrom google import genai\n"},
        {"is_comment": True, "annotation": "Create a client", "display_code": ""},
        {"is_comment": False, "annotation": "", "display_code": "client = genai.Client()\n"},
    ]
    rows = build_static_site._pair_segments_for_rendering(segments)
    assert len(rows) == 2
    assert "import os" in rows[0]["code"]
    assert rows[1]["annotation"] == "Create a client"
    assert "genai.Client()" in rows[1]["code"]


def test_prev_next_follows_section_order_without_skips() -> None:
    examples = [
        {"id": "001-a", "order": 1, "section_id": "s1"},
        {"id": "019-b", "order": 19, "section_id": "s1"},
        {"id": "004-c", "order": 4, "section_id": "s2"},
        {"id": "021-d", "order": 21, "section_id": "s3"},
    ]
    visited = []
    cur = examples[0]
    while cur is not None:
        visited.append(cur["id"])
        cur = build_static_site.find_next_example(examples, cur)
    assert visited == ["001-a", "019-b", "004-c", "021-d"]

    rev = []
    cur = examples[-1]
    while cur is not None:
        rev.append(cur["id"])
        cur = build_static_site.find_prev_example(examples, cur)
    assert rev == ["021-d", "004-c", "019-b", "001-a"]


def test_html_escaping_and_clean_llms_txt(tmp_path: Path) -> None:
    ex_dir = tmp_path / "examples" / "001-escape-test"
    ex_dir.mkdir(parents=True)
    (ex_dir / "escape-test.py").write_text(
        "# Test <Title> & More\n"
        "# Checks <=384 pixels.\n"
        "\n"
        "# Use <script>safely</script>\n"
        "x = 1\n",
        encoding="utf-8",
    )
    (ex_dir / "escape-test.sh").write_text(
        "# Run it\n$ uv run escape-test.py\n1 < 2\n",
        encoding="utf-8",
    )
    (ex_dir / "escape-test_links.txt").write_text(
        "https://aistudio.google.com/docs/interactions-overview\n",
        encoding="utf-8",
    )
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "sections.json").write_text(
        '{"sections": [{"id": "s1", "title": "A & B", "description": "", "order": 1, "examples": ["001-escape-test"]}]}',
        encoding="utf-8",
    )

    build_examples.build_data(
        examples_dir=tmp_path / "examples",
        output_file=data_dir / "examples.json",
        project_root=tmp_path,
    )
    build_static_site.generate_static_site(
        project_root=tmp_path,
        output_dir=tmp_path / "docs",
        data_file=data_dir / "examples.json",
    )

    page_html = (tmp_path / "docs" / "001-escape-test" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "<script>safely</script>" not in page_html
    assert "&lt;script&gt;safely&lt;/script&gt;" in page_html
    assert "&lt;=384" in page_html
    assert "Gemini API Docs: Interactions Overview" in page_html
    assert 'aria-label="Copy command"' in page_html
    assert 'rel="noopener noreferrer"' in page_html

    copy_match = re.search(
        r'<pre id="all-python-code"[^>]*>(.*?)</pre>', page_html, re.DOTALL
    )
    assert copy_match is not None
    ast.parse(html.unescape(copy_match.group(1)))

    llms_txt = (tmp_path / "docs" / "llms.txt").read_text(encoding="utf-8")
    assert ".." not in llms_txt
    assert "https://geminibyexample.com/001-escape-test.md" in llms_txt
    assert (tmp_path / "docs" / "001-escape-test.md").exists()
    assert (tmp_path / "docs" / "001-escape-test" / "index.html.md").exists()
    assert (tmp_path / "docs" / "index.html.md").exists()
    assert (tmp_path / "docs" / "llms-full.txt").exists()
    assert (tmp_path / "docs" / "robots.txt").exists()
    assert (tmp_path / "docs" / "sitemap.xml").exists()
    assert '<link rel="alternate" type="text/markdown" href="../001-escape-test.md">' in page_html
    assert '<link rel="describedby" href="../llms.txt">' in page_html

    index_html = (tmp_path / "docs" / "index.html").read_text(encoding="utf-8")
    assert '<link rel="alternate" type="text/markdown" href="./index.html.md">' in index_html
    assert '<link rel="describedby" href="./llms.txt">' in index_html

    md_page = (tmp_path / "docs" / "001-escape-test.md").read_text(encoding="utf-8")
    assert "# Run it\n$ uv run escape-test.py" in md_page


def test_clean_docs_removes_stale_markdown_but_preserves_pages_config(
    tmp_path: Path,
) -> None:
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "CNAME").write_text("geminibyexample.com\n", encoding="utf-8")
    (docs_dir / ".nojekyll").write_text("", encoding="utf-8")
    (docs_dir / "999-stale-example.md").write_text("stale", encoding="utf-8")
    stale_dir = docs_dir / "999-stale-example"
    stale_dir.mkdir()
    (stale_dir / "index.html").write_text("stale", encoding="utf-8")

    build_static_site.clean_docs_directory(docs_dir)

    assert (docs_dir / "CNAME").exists()
    assert (docs_dir / ".nojekyll").exists()
    assert not (docs_dir / "999-stale-example.md").exists()
    assert not stale_dir.exists()


def test_inline_backticks_render_as_escaped_code_tags() -> None:
    rendered = build_static_site.format_inline_text(
        "Use `genai.Client()` with `GEMINI_API_KEY` and `<tag>`.\nNext line `v1beta`."
    )
    assert "<code>genai.Client()</code>" in rendered
    assert "<code>GEMINI_API_KEY</code>" in rendered
    assert "<code>&lt;tag&gt;</code>" in rendered
    assert "<br>Next line <code>v1beta</code>." in rendered
    assert "<tag>" not in rendered
