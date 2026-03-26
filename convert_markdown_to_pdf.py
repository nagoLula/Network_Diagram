"""Convert Markdown with Mermaid diagrams into a styled PDF using Pyppeteer."""

from __future__ import annotations

import argparse
import asyncio
import os
import pathlib
import re
from typing import Final, Optional

import markdown  # type: ignore
from pyppeteer import launch  # type: ignore

MERMAID_SCRIPT_URL: Final = "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.mjs"
CSS_STYLES: Final = """
    :root {
        color-scheme: light;
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
        line-height: 1.5;
    }
    body {
        margin: 0;
        padding: 2rem 2.5rem;
        background: #f6f8fb;
        color: #0f172a;
    }
    h1, h2, h3 {
        color: #0b3d91;
    }
    pre {
        background: #0f172a;
        color: #f8fafc;
        padding: 0.75rem;
        border-radius: 0.45rem;
        overflow-x: auto;
    }
    code {
        font-family: 'JetBrains Mono', 'Cascadia Code', monospace;
    }
    .mermaid {
        margin: 1.5rem auto;
        background: #ffffff;
        border-radius: 0.75rem;
        padding: 1rem;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.12);
    }
"""

HTML_TEMPLATE: Final = """<!DOCTYPE html>
<html lang=\"en\">
<head>
    <meta charset=\"utf-8\" />
    <title>{title}</title>
    <style>{styles}</style>
</head>
<body>
{content}
<script type=\"module\">
    import mermaid from '{mermaid_url}';
    window.mermaidReady = false;
    async function initMermaid() {{
        try {{
            mermaid.initialize({{ startOnLoad: false, theme: 'default', securityLevel: 'loose' }});
            await mermaid.run({{ querySelector: '.mermaid' }});
        }} catch (err) {{
            console.error('Mermaid rendering failed', err);
        }} finally {{
            window.mermaidReady = true;
        }}
    }}
    document.addEventListener('DOMContentLoaded', initMermaid);
</script>
</body>
</html>
"""

MERMAID_BLOCK_PATTERN: Final = re.compile(r"```mermaid\s+([\s\S]*?)```", re.IGNORECASE)


def _find_system_browser() -> Optional[pathlib.Path]:
    """Return the first available Chromium-based browser executable."""
    candidate_envs = [
        os.environ.get("PROGRAMFILES"),
        os.environ.get("PROGRAMFILES(X86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    candidate_paths = [
        pathlib.Path(env) / "Google/Chrome/Application/chrome.exe"
        for env in candidate_envs
        if env
    ] + [
        pathlib.Path(env) / "Microsoft/Edge/Application/msedge.exe"
        for env in candidate_envs
        if env
    ]

    for path in candidate_paths:
        if path.is_file():
            return path
    return None


def _extract_title(markdown_text: str) -> str:
    for line in markdown_text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "Markdown Export"


def _preprocess_mermaid_blocks(markdown_text: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        diagram = match.group(1).strip()
        return f"<div class=\"mermaid\">\n{diagram}\n</div>"

    return MERMAID_BLOCK_PATTERN.sub(_replace, markdown_text)


def build_html(markdown_text: str) -> str:
    processed = _preprocess_mermaid_blocks(markdown_text)
    body_html = markdown.markdown(processed, extensions=["extra", "smarty", "toc"])
    title = _extract_title(markdown_text)
    return HTML_TEMPLATE.format(title=title, styles=CSS_STYLES, content=body_html, mermaid_url=MERMAID_SCRIPT_URL)


async def html_to_pdf(html: str, output_path: pathlib.Path) -> None:
    browser_args: dict = {"headless": True, "args": ["--no-sandbox"]}
    executable_path = _find_system_browser()
    if executable_path:
        os.environ.setdefault("PYPPETEER_BROWSER_DOWNLOAD_SKIP", "1")
        browser_args["executablePath"] = str(executable_path)

    browser = await launch(**browser_args)
    page = await browser.newPage()
    await page.setContent(html)
    await page.waitForFunction("window.mermaidReady === true", timeout=60000)
    await page.pdf(
        path=str(output_path),
        format="A4",
        margin={"top": "0.6in", "bottom": "0.6in", "left": "0.7in", "right": "0.7in"},
        printBackground=True,
    )
    await browser.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render Mermaid-friendly Markdown to PDF.")
    parser.add_argument("input", nargs="?", type=pathlib.Path, help="Path to the Markdown file")
    parser.add_argument(
        "-o",
        "--output",
        type=pathlib.Path,
        help="Destination PDF path (defaults to input name with .pdf)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.input is None:
        fallback = pathlib.Path("network-diagram.md")
        if fallback.is_file():
            input_path = fallback
            print(f"No input provided. Using default {input_path}.")
        else:
            raise SystemExit("Please provide an input Markdown file or place network-diagram.md in this directory.")
    else:
        input_path = args.input
    output_path: pathlib.Path = args.output or input_path.with_suffix(".pdf")

    if not input_path.is_file():
        raise FileNotFoundError(f"Cannot find input Markdown: {input_path}")

    markdown_text = input_path.read_text(encoding="utf-8")
    html = build_html(markdown_text)
    asyncio.run(html_to_pdf(html, output_path))
    print(f"PDF written to {output_path}")


if __name__ == "__main__":
    main()
