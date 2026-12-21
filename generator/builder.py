"""Static site builder orchestrating repo sync, rendering, demos, and templates."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
import shutil

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .config import PortfolioContent, ProjectSpec, load_content, normalize_base_url
from .fetcher import fetch_project_repo
from .markdown_renderer import render_markdown_file


@dataclass
class BuiltProject:
    spec: ProjectSpec
    summary: str
    language: str
    topics: list[str] = field(default_factory=list)
    stars: int = 0
    pushed_at: str = ""
    github_url: str = ""
    page_url: str = ""
    demo_url: str = ""
    body_html: str = ""
    source_note: str = ""


class SiteBuilder:
    def __init__(
        self,
        *,
        root_dir: Path,
        content_dir: Path | None = None,
        templates_dir: Path | None = None,
        static_dir: Path | None = None,
        output_dir: Path | None = None,
        cache_dir: Path | None = None,
        base_url: str | None = None,
        allow_fetch: bool = True,
        fetch_metadata: bool = True,
    ) -> None:
        self.root_dir = root_dir.resolve()
        self.content_dir = (content_dir or self.root_dir / "content").resolve()
        self.templates_dir = (templates_dir or self.root_dir / "templates").resolve()
        self.static_dir = (static_dir or self.root_dir / "static").resolve()
        self.output_dir = (output_dir or self.root_dir / "_site").resolve()
        self.cache_dir = (cache_dir or self.root_dir / ".cache" / "repos").resolve()
        self.base_url_override = base_url
        self.allow_fetch = allow_fetch
        self.fetch_metadata = fetch_metadata

    def _url(self, base_url: str, path: str) -> str:
        clean = "/" + path.lstrip("/")
        if clean == "/":
            return f"{base_url}/" if base_url else "/"
        return f"{base_url}{clean}"

    def _build_project(
        self,
        spec: ProjectSpec,
        base_url: str,
    ) -> BuiltProject:
        page_url = self._url(base_url, f"/projects/{spec.slug}/")
        assets_out_dir = self.output_dir / "projects" / spec.slug / "assets"
        assets_url_prefix = self._url(base_url, f"/projects/{spec.slug}/assets")

        body_html = ""
        extracted_summary = ""
        demo_url = spec.external_demo_url
        source_note = ""
        language = spec.language
        topics: list[str] = []
        stars = 0
        pushed_at = ""
        github_url = spec.github_url

        if spec.is_remote_repo:
            fetched = fetch_project_repo(
                spec,
                self.cache_dir,
                allow_fetch=self.allow_fetch,
                fetch_metadata=self.fetch_metadata,
            )
            meta = fetched.metadata
            language = language or meta.language
            topics = list(meta.topics)
            stars = meta.stars
            pushed_at = meta.pushed_at
            if not demo_url and meta.homepage_url and meta.homepage_url != github_url:
                demo_url = meta.homepage_url

            if fetched.local_path:
                doc_file = fetched.local_path / spec.doc_path
                if doc_file.is_file():
                    body_html, extracted_summary = render_markdown_file(
                        doc_file,
                        repo_root=fetched.local_path,
                        assets_out_dir=assets_out_dir,
                        assets_url_prefix=assets_url_prefix,
                        github_url=github_url,
                        branch=fetched.branch,
                    )
                else:
                    source_note = f"Document '{spec.doc_path}' was not found in repository."

                # Hybrid static demo passthrough
                if spec.demo_dir:
                    src_demo = (fetched.local_path / spec.demo_dir).resolve()
                    try:
                        src_demo.relative_to(fetched.local_path.resolve())
                        if src_demo.is_dir():
                            dest_demo = self.output_dir / "demos" / spec.slug
                            shutil.copytree(src_demo, dest_demo, dirs_exist_ok=True)
                            entry = spec.demo_entry.lstrip("/")
                            demo_url = self._url(base_url, f"/demos/{spec.slug}/{entry}")
                    except ValueError:
                        pass
            else:
                source_note = fetched.error or "Repository content unavailable during build."

            summary = spec.summary or meta.description or extracted_summary or spec.tagline
        elif spec.local_doc:
            doc_file = (self.content_dir / spec.local_doc).resolve()
            if doc_file.is_file():
                body_html, extracted_summary = render_markdown_file(
                    doc_file,
                    repo_root=doc_file.parent,
                    assets_out_dir=assets_out_dir,
                    assets_url_prefix=assets_url_prefix,
                )
            else:
                source_note = f"Local case study '{spec.local_doc}' was not found."
            summary = spec.summary or extracted_summary or spec.tagline
        else:
            summary = spec.summary or spec.tagline

        return BuiltProject(
            spec=spec,
            summary=summary,
            language=language,
            topics=topics,
            stars=stars,
            pushed_at=pushed_at,
            github_url=github_url,
            page_url=page_url,
            demo_url=demo_url,
            body_html=body_html,
            source_note=source_note,
        )

    def build(self) -> Path:
        content: PortfolioContent = load_content(self.content_dir)
        base_url = (
            normalize_base_url(self.base_url_override)
            if self.base_url_override is not None
            else content.profile.base_url
        )

        # Clean output directory
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Prevent GitHub Pages from running Jekyll over generated output
        (self.output_dir / ".nojekyll").write_text("", encoding="utf-8")

        # Copy static assets
        if self.static_dir.is_dir():
            shutil.copytree(self.static_dir, self.output_dir / "assets", dirs_exist_ok=True)

        # Build each project
        built_projects: list[BuiltProject] = [
            self._build_project(spec, base_url) for spec in content.projects
        ]
        projects_by_slug = {p.spec.slug: p for p in built_projects}
        featured_projects = [p for p in built_projects if p.spec.featured]
        categories = sorted({p.spec.category for p in built_projects})

        env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
        )
        env.globals["url_for"] = lambda path: self._url(base_url, path)
        env.globals["build_timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        # Render landing page
        index_tpl = env.get_template("index.html")
        index_html = index_tpl.render(
            profile=content.profile,
            experience=content.experience,
            skills=content.skills,
            projects=built_projects,
            featured_projects=featured_projects,
            projects_by_slug=projects_by_slug,
            categories=categories,
            base_url=base_url,
        )
        (self.output_dir / "index.html").write_text(index_html, encoding="utf-8")

        # Render individual project pages
        project_tpl = env.get_template("project.html")
        for project in built_projects:
            proj_dir = self.output_dir / "projects" / project.spec.slug
            proj_dir.mkdir(parents=True, exist_ok=True)
            proj_html = project_tpl.render(
                profile=content.profile,
                project=project,
                all_projects=built_projects,
                base_url=base_url,
            )
            (proj_dir / "index.html").write_text(proj_html, encoding="utf-8")

        return self.output_dir
