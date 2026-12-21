"""Markdown rendering with relative image copying and GitHub link rewriting."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse

import markdown


_EXTERNAL_SCHEMES = ("http://", "https://", "mailto:", "tel:", "data:", "#")


def _is_external_or_anchor(url: str) -> bool:
    stripped = url.strip()
    return not stripped or stripped.startswith(_EXTERNAL_SCHEMES) or stripped.startswith("//")


def extract_first_paragraph(md_text: str) -> str:
    """Extract a short plain-text summary from the first non-heading Markdown paragraph."""
    lines: list[str] = []
    in_code_block = False
    for raw_line in md_text.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if not line:
            if lines:
                break
            continue
        if line.startswith(("#", "![", "[![", "<img", "<div", "<p", "<h", "---", "***", ">")):
            continue
        lines.append(line)

    paragraph = " ".join(lines)
    # Strip basic inline markdown formatting
    paragraph = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", paragraph)
    paragraph = re.sub(r"[`*_~]+", "", paragraph)
    paragraph = re.sub(r"\s+", " ", paragraph).strip()
    if len(paragraph) > 220:
        paragraph = paragraph[:217].rsplit(" ", 1)[0] + "..."
    return paragraph


class _AssetAndLinkRewriter(HTMLParser):
    """Rewrite relative <img> src (copying assets) and relative <a> href (pointing to GitHub)."""

    def __init__(
        self,
        *,
        doc_dir: Path,
        repo_root: Path | None,
        assets_out_dir: Path,
        assets_url_prefix: str,
        github_url: str,
        branch: str,
    ) -> None:
        super().__init__(convert_charrefs=False)
        self.doc_dir = doc_dir
        self.repo_root = repo_root
        self.assets_out_dir = assets_out_dir
        self.assets_url_prefix = assets_url_prefix.rstrip("/")
        self.github_url = github_url.rstrip("/")
        self.branch = branch or "main"
        self.parts: list[str] = []

    def _resolve_local_file(self, raw_url: str) -> tuple[Path | None, str]:
        parsed = urlparse(raw_url.strip())
        rel = parsed.path
        if not rel:
            return None, ""
        base = self.repo_root if (rel.startswith("/") and self.repo_root) else self.doc_dir
        candidate = (base / rel.lstrip("/")).resolve()
        if self.repo_root:
            try:
                candidate.relative_to(self.repo_root.resolve())
            except ValueError:
                return None, ""
        return candidate, parsed.fragment

    def _rewrite_img_src(self, raw_src: str) -> str:
        if _is_external_or_anchor(raw_src):
            return raw_src
        candidate, _ = self._resolve_local_file(raw_src)
        if candidate and candidate.is_file():
            if self.repo_root:
                rel_path = candidate.relative_to(self.repo_root.resolve())
            else:
                rel_path = Path(candidate.name)
            dest = self.assets_out_dir / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(candidate, dest)
            posix_rel = rel_path.as_posix()
            return f"{self.assets_url_prefix}/{posix_rel}"
        return raw_src

    def _rewrite_link_href(self, raw_href: str) -> str:
        if _is_external_or_anchor(raw_href) or not self.github_url:
            return raw_href
        candidate, fragment = self._resolve_local_file(raw_href)
        if candidate and self.repo_root:
            try:
                rel_path = candidate.relative_to(self.repo_root.resolve()).as_posix()
            except ValueError:
                return raw_href
            kind = "tree" if candidate.is_dir() else "blob"
            target = f"{self.github_url}/{kind}/{self.branch}/{rel_path}"
            if fragment:
                target = f"{target}#{fragment}"
            return target
        return raw_href

    def _format_attrs(self, tag: str, attrs: list[tuple[str, str | None]]) -> str:
        rendered: list[str] = []
        for name, value in attrs:
            if value is None:
                rendered.append(name)
                continue
            if tag == "img" and name == "src":
                value = self._rewrite_img_src(value)
            elif tag == "a" and name == "href":
                value = self._rewrite_link_href(value)
            escaped = value.replace('"', "&quot;")
            rendered.append(f'{name}="{escaped}"')
        return (" " + " ".join(rendered)) if rendered else ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.parts.append(f"<{tag}{self._format_attrs(tag, attrs)}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.parts.append(f"<{tag}{self._format_attrs(tag, attrs)} />")

    def handle_endtag(self, tag: str) -> None:
        self.parts.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        self.parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.parts.append(f"&#{name};")

    def handle_comment(self, data: str) -> None:
        self.parts.append(f"<!--{data}-->")


def render_markdown_file(
    doc_file: Path,
    *,
    repo_root: Path | None,
    assets_out_dir: Path,
    assets_url_prefix: str,
    github_url: str = "",
    branch: str = "main",
) -> tuple[str, str]:
    """Render a Markdown file to HTML and return (html, extracted_summary)."""
    md_text = doc_file.read_text(encoding="utf-8", errors="replace")
    summary = extract_first_paragraph(md_text)

    md = markdown.Markdown(
        extensions=[
            "fenced_code",
            "tables",
            "toc",
            "codehilite",
            "sane_lists",
            "smarty",
        ],
        extension_configs={
            "codehilite": {
                "css_class": "highlight",
                "guess_lang": False,
            }
        },
    )
    raw_html = md.convert(md_text)

    rewriter = _AssetAndLinkRewriter(
        doc_dir=doc_file.parent,
        repo_root=repo_root,
        assets_out_dir=assets_out_dir,
        assets_url_prefix=assets_url_prefix,
        github_url=github_url,
        branch=branch,
    )
    rewriter.feed(raw_html)
    rewriter.close()
    return "".join(rewriter.parts), summary
