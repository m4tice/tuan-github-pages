from pathlib import Path
import pytest

from generator.config import ProjectSpec, load_content, normalize_base_url


def test_normalize_base_url():
    assert normalize_base_url("") == ""
    assert normalize_base_url("/") == ""
    assert normalize_base_url("tuan-github-pages") == "/tuan-github-pages"
    assert normalize_base_url("/tuan-github-pages/") == "/tuan-github-pages"


def test_project_spec_derives_urls_and_slug():
    spec = ProjectSpec.from_dict({"repo": "m4tice/service-ops-workspace"})
    assert spec.slug == "service-ops-workspace"
    assert spec.repo_full_name == "m4tice/service-ops-workspace"
    assert spec.clone_url == "https://github.com/m4tice/service-ops-workspace.git"
    assert spec.github_url == "https://github.com/m4tice/service-ops-workspace"


def test_load_content_rejects_duplicate_slugs(tmp_path: Path):
    (tmp_path / "profile.yml").write_text("name: Test\nheadline: Dev\n", encoding="utf-8")
    (tmp_path / "experience.yml").write_text("experience: []\n", encoding="utf-8")
    (tmp_path / "skills.yml").write_text("skills: []\n", encoding="utf-8")
    (tmp_path / "projects.yml").write_text(
        "projects:\n  - slug: dup\n    title: A\n  - slug: dup\n    title: B\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Duplicate project slug"):
        load_content(tmp_path)
