from pathlib import Path
import subprocess

from generator.builder import SiteBuilder


def _git(args: list[str], cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


def test_site_builder_end_to_end_with_remote_repo_demo_and_local_case_study(tmp_path: Path):
    # Create a local git repo with README, image, and static demo folder
    remote_repo = tmp_path / "remote_demo_repo"
    (remote_repo / "demo").mkdir(parents=True)
    (remote_repo / "img").mkdir()
    _git(["init", "-b", "main"], remote_repo)
    _git(["config", "user.email", "test@example.com"], remote_repo)
    _git(["config", "user.name", "Test User"], remote_repo)
    (remote_repo / "img" / "shot.png").write_bytes(b"png")
    (remote_repo / "demo" / "index.html").write_text("<h1>Interactive Demo</h1>", encoding="utf-8")
    (remote_repo / "README.md").write_text(
        "# Pulled Repo\n\nAwesome pulled project.\n\n![Shot](img/shot.png)\n",
        encoding="utf-8",
    )
    _git(["add", "."], remote_repo)
    _git(["commit", "-m", "initial"], remote_repo)

    # Create minimal content directory
    content_dir = tmp_path / "content"
    (content_dir / "case-studies").mkdir(parents=True)
    (content_dir / "case-studies" / "private.md").write_text(
        "# Enterprise System\n\nProprietary architecture summary.\n",
        encoding="utf-8",
    )
    (content_dir / "profile.yml").write_text(
        "name: Tuan Nguyen\nheadline: Software Engineer\ntagline: Building systems\nbase_url: /portfolio\n",
        encoding="utf-8",
    )
    (content_dir / "experience.yml").write_text("experience: []\n", encoding="utf-8")
    (content_dir / "skills.yml").write_text(
        "skills:\n  - domain: Backend\n    description: APIs\n    skills: [Python]\n    proof_projects: [pulled-app]\n",
        encoding="utf-8",
    )
    (content_dir / "projects.yml").write_text(
        f"""projects:
  - slug: pulled-app
    title: Pulled App
    category: AI & Agents
    featured: true
    git_url: {remote_repo.as_uri()}
    demo_dir: demo
    skills: [Python]
  - slug: enterprise-case
    title: Enterprise Case
    category: Backend
    featured: false
    local_doc: case-studies/private.md
""",
        encoding="utf-8",
    )

    repo_root = Path(__file__).resolve().parent.parent
    out_dir = tmp_path / "_site"
    builder = SiteBuilder(
        root_dir=repo_root,
        content_dir=content_dir,
        templates_dir=repo_root / "templates",
        static_dir=repo_root / "static",
        output_dir=out_dir,
        cache_dir=tmp_path / "cache",
        allow_fetch=True,
        fetch_metadata=False,
    )
    builder.build()

    assert (out_dir / ".nojekyll").exists()
    assert (out_dir / "assets" / "css" / "style.css").exists()

    index_html = (out_dir / "index.html").read_text(encoding="utf-8")
    assert "Pulled App" in index_html
    assert "Enterprise Case" in index_html
    assert "/portfolio/projects/pulled-app/" in index_html
    assert "/portfolio/demos/pulled-app/index.html" in index_html

    proj_html = (out_dir / "projects" / "pulled-app" / "index.html").read_text(encoding="utf-8")
    assert "Awesome pulled project." in proj_html
    assert "/portfolio/projects/pulled-app/assets/img/shot.png" in proj_html
    assert (out_dir / "projects" / "pulled-app" / "assets" / "img" / "shot.png").exists()
    assert (out_dir / "demos" / "pulled-app" / "index.html").read_text(encoding="utf-8") == "<h1>Interactive Demo</h1>"

    case_html = (out_dir / "projects" / "enterprise-case" / "index.html").read_text(encoding="utf-8")
    assert "Proprietary architecture summary." in case_html
