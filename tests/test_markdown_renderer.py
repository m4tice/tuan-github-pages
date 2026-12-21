from pathlib import Path

from generator.markdown_renderer import extract_first_paragraph, render_markdown_file


def test_extract_first_paragraph_skips_headings_and_badges():
    md = """# Title
[![CI](https://example.com/badge.svg)](https://example.com)

This is the **real** summary with a [link](https://example.com).

Second paragraph.
"""
    assert extract_first_paragraph(md) == "This is the real summary with a link."


def test_render_markdown_rewrites_images_and_repo_links(tmp_path: Path):
    repo_root = tmp_path / "repo"
    (repo_root / "docs").mkdir(parents=True)
    (repo_root / "src").mkdir()
    img = repo_root / "docs" / "arch.png"
    img.write_bytes(b"fake-png-bytes")
    (repo_root / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")

    readme = repo_root / "README.md"
    readme.write_text(
        "# Demo\n\n![Arch](docs/arch.png)\n\nSee [code](src/app.py) and [ext](https://example.com).\n",
        encoding="utf-8",
    )

    assets_out = tmp_path / "out" / "assets"
    html, _ = render_markdown_file(
        readme,
        repo_root=repo_root,
        assets_out_dir=assets_out,
        assets_url_prefix="/tuan-github-pages/projects/demo/assets",
        github_url="https://github.com/m4tice/demo",
        branch="main",
    )

    assert (assets_out / "docs" / "arch.png").read_bytes() == b"fake-png-bytes"
    assert 'src="/tuan-github-pages/projects/demo/assets/docs/arch.png"' in html
    assert 'href="https://github.com/m4tice/demo/blob/main/src/app.py"' in html
    assert 'href="https://example.com"' in html
