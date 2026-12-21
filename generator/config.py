"""Configuration models and YAML loaders for portfolio content."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import re
import yaml


def normalize_base_url(base_url: str | None) -> str:
    """Normalize a site base URL to '' (root) or '/segment' (no trailing slash)."""
    if not base_url:
        return ""
    cleaned = base_url.strip()
    if cleaned in ("/", ""):
        return ""
    if not cleaned.startswith("/"):
        cleaned = "/" + cleaned
    return cleaned.rstrip("/")


def slugify(value: str) -> str:
    """Create a URL-safe slug from a name or repository string."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "project"


@dataclass
class LinkItem:
    label: str
    url: str
    kind: str = "external"


@dataclass
class StatItem:
    value: str
    label: str


@dataclass
class ProfileConfig:
    name: str
    headline: str
    tagline: str
    bio: str
    location: str = ""
    availability: str = ""
    github_username: str = ""
    site_title: str = ""
    site_description: str = ""
    base_url: str = ""
    email: str = ""
    resume_url: str = ""
    links: list[LinkItem] = field(default_factory=list)
    stats: list[StatItem] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProfileConfig:
        links = [
            LinkItem(
                label=str(item["label"]),
                url=str(item["url"]),
                kind=str(item.get("kind", "external")),
            )
            for item in data.get("links", [])
        ]
        stats = [
            StatItem(value=str(item["value"]), label=str(item["label"]))
            for item in data.get("stats", [])
        ]
        name = str(data["name"])
        return cls(
            name=name,
            headline=str(data["headline"]),
            tagline=str(data.get("tagline", "")),
            bio=str(data.get("bio", "")),
            location=str(data.get("location", "")),
            availability=str(data.get("availability", "")),
            github_username=str(data.get("github_username", "")),
            site_title=str(data.get("site_title", f"{name} — Portfolio")),
            site_description=str(data.get("site_description", data.get("tagline", ""))),
            base_url=normalize_base_url(data.get("base_url", "")),
            email=str(data.get("email", "")),
            resume_url=str(data.get("resume_url", "")),
            links=links,
            stats=stats,
        )


@dataclass
class ExperienceItem:
    role: str
    company: str
    period: str
    location: str = ""
    summary: str = ""
    highlights: list[str] = field(default_factory=list)
    technologies: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ExperienceItem:
        return cls(
            role=str(data["role"]),
            company=str(data["company"]),
            period=str(data["period"]),
            location=str(data.get("location", "")),
            summary=str(data.get("summary", "")),
            highlights=[str(h) for h in data.get("highlights", [])],
            technologies=[str(t) for t in data.get("technologies", [])],
        )


@dataclass
class SkillGroup:
    domain: str
    description: str
    skills: list[str] = field(default_factory=list)
    proof_projects: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SkillGroup:
        return cls(
            domain=str(data["domain"]),
            description=str(data.get("description", "")),
            skills=[str(s) for s in data.get("skills", [])],
            proof_projects=[str(p) for p in data.get("proof_projects", [])],
        )


@dataclass
class ProjectSpec:
    slug: str
    title: str
    category: str = "Engineering"
    featured: bool = False
    repo: str = ""
    git_url: str = ""
    branch: str = ""
    doc_path: str = "README.md"
    local_doc: str = ""
    demo_dir: str = ""
    demo_entry: str = "index.html"
    external_demo_url: str = ""
    tagline: str = ""
    summary: str = ""
    highlights: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    language: str = ""
    status: str = ""

    @property
    def is_remote_repo(self) -> bool:
        return bool(self.repo or self.git_url)

    @property
    def repo_full_name(self) -> str:
        """Return 'owner/repo' if repo is a GitHub shorthand or URL, else ''."""
        if self.repo and "/" in self.repo and "://" not in self.repo:
            return self.repo.strip("/")
        return ""

    @property
    def clone_url(self) -> str:
        if self.git_url:
            return self.git_url
        if self.repo:
            if "://" in self.repo or self.repo.startswith("git@"):
                return self.repo
            return f"https://github.com/{self.repo.strip('/')}.git"
        return ""

    @property
    def github_url(self) -> str:
        if self.repo_full_name:
            return f"https://github.com/{self.repo_full_name}"
        if self.git_url.startswith("https://github.com/"):
            return self.git_url.removesuffix(".git")
        return ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProjectSpec:
        repo = str(data.get("repo", "")).strip()
        raw_slug = str(data.get("slug", "")).strip()
        if not raw_slug:
            if repo:
                raw_slug = repo.rstrip("/").split("/")[-1].removesuffix(".git")
            else:
                raw_slug = str(data.get("title", "project"))
        slug = slugify(raw_slug)
        title = str(data.get("title") or slug.replace("-", " ").title())
        return cls(
            slug=slug,
            title=title,
            category=str(data.get("category", "Engineering")),
            featured=bool(data.get("featured", False)),
            repo=repo,
            git_url=str(data.get("git_url", "")).strip(),
            branch=str(data.get("branch", "")).strip(),
            doc_path=str(data.get("doc_path", "README.md")).strip(),
            local_doc=str(data.get("local_doc", "")).strip(),
            demo_dir=str(data.get("demo_dir", "")).strip(),
            demo_entry=str(data.get("demo_entry", "index.html")).strip(),
            external_demo_url=str(data.get("external_demo_url", "")).strip(),
            tagline=str(data.get("tagline", "")).strip(),
            summary=str(data.get("summary", "")).strip(),
            highlights=[str(h) for h in data.get("highlights", [])],
            skills=[str(s) for s in data.get("skills", [])],
            language=str(data.get("language", "")).strip(),
            status=str(data.get("status", "")).strip(),
        )


@dataclass
class PortfolioContent:
    profile: ProfileConfig
    experience: list[ExperienceItem]
    skills: list[SkillGroup]
    projects: list[ProjectSpec]


def _load_yaml(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"Required content file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_content(content_dir: Path) -> PortfolioContent:
    """Load all structured YAML files from the content directory."""
    profile_data = _load_yaml(content_dir / "profile.yml")
    exp_data = _load_yaml(content_dir / "experience.yml")
    skills_data = _load_yaml(content_dir / "skills.yml")
    projects_data = _load_yaml(content_dir / "projects.yml")

    profile = ProfileConfig.from_dict(profile_data)
    experience = [
        ExperienceItem.from_dict(item)
        for item in (exp_data.get("experience", []) if isinstance(exp_data, dict) else exp_data)
    ]
    skills = [
        SkillGroup.from_dict(item)
        for item in (skills_data.get("skills", []) if isinstance(skills_data, dict) else skills_data)
    ]
    raw_projects = (
        projects_data.get("projects", [])
        if isinstance(projects_data, dict)
        else projects_data
    )
    projects = [ProjectSpec.from_dict(item) for item in raw_projects]

    seen_slugs: set[str] = set()
    for project in projects:
        if project.slug in seen_slugs:
            raise ValueError(f"Duplicate project slug detected: '{project.slug}'")
        seen_slugs.add(project.slug)

    return PortfolioContent(
        profile=profile,
        experience=experience,
        skills=skills,
        projects=projects,
    )
