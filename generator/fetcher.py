"""Git repository fetcher and optional GitHub API metadata enricher."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import subprocess
import urllib.error
import urllib.request

from .config import ProjectSpec


@dataclass
class RepoMetadata:
    description: str = ""
    language: str = ""
    topics: list[str] = field(default_factory=list)
    stars: int = 0
    default_branch: str = "main"
    pushed_at: str = ""
    homepage_url: str = ""


@dataclass
class FetchedRepo:
    local_path: Path | None
    branch: str
    metadata: RepoMetadata
    error: str = ""


def _run_git(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        check=True,
        capture_output=True,
        text=True,
    )


def detect_git_branch(repo_dir: Path) -> str:
    """Return the checked-out branch name or 'main' as fallback."""
    try:
        res = _run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_dir)
        branch = res.stdout.strip()
        if branch and branch != "HEAD":
            return branch
    except subprocess.CalledProcessError:
        pass
    return "main"


def sync_git_repo(
    clone_url: str,
    dest_dir: Path,
    branch: str = "",
    *,
    allow_fetch: bool = True,
) -> tuple[Path | None, str, str]:
    """Shallow-clone or fast-forward update a git repository into dest_dir.

    Returns (repo_path_or_none, resolved_branch, error_message).
    """
    if not allow_fetch:
        if (dest_dir / ".git").exists():
            return dest_dir, branch or detect_git_branch(dest_dir), ""
        return None, branch or "main", "Fetch disabled and repository is not cached locally."

    dest_dir.parent.mkdir(parents=True, exist_ok=True)

    try:
        if (dest_dir / ".git").exists():
            fetch_args = ["fetch", "--depth", "1", "origin"]
            if branch:
                fetch_args.append(branch)
            _run_git(fetch_args, cwd=dest_dir)
            _run_git(["reset", "--hard", "FETCH_HEAD"], cwd=dest_dir)
            resolved = branch or detect_git_branch(dest_dir)
            return dest_dir, resolved, ""

        clone_args = ["clone", "--depth", "1", "--single-branch"]
        if branch:
            clone_args.extend(["--branch", branch])
        clone_args.extend([clone_url, str(dest_dir)])
        _run_git(clone_args)
        resolved = branch or detect_git_branch(dest_dir)
        return dest_dir, resolved, ""
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        stderr = getattr(exc, "stderr", "") or str(exc)
        if (dest_dir / ".git").exists():
            return dest_dir, branch or detect_git_branch(dest_dir), f"Using cached copy (sync failed: {stderr.strip()})"
        return None, branch or "main", f"Git sync failed: {stderr.strip()}"


def fetch_github_metadata(repo_full_name: str, *, timeout: float = 8.0) -> RepoMetadata:
    """Fetch public repository metadata from the GitHub REST API (best-effort)."""
    if not repo_full_name:
        return RepoMetadata()

    url = f"https://api.github.com/repos/{repo_full_name}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "tuan-github-pages-generator",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return RepoMetadata()

    pushed_raw = str(payload.get("pushed_at") or "")
    pushed_date = pushed_raw[:10] if len(pushed_raw) >= 10 else pushed_raw
    return RepoMetadata(
        description=str(payload.get("description") or ""),
        language=str(payload.get("language") or ""),
        topics=[str(t) for t in (payload.get("topics") or [])],
        stars=int(payload.get("stargazers_count") or 0),
        default_branch=str(payload.get("default_branch") or "main"),
        pushed_at=pushed_date,
        homepage_url=str(payload.get("homepage") or ""),
    )


def fetch_project_repo(
    project: ProjectSpec,
    cache_dir: Path,
    *,
    allow_fetch: bool = True,
    fetch_metadata: bool = True,
) -> FetchedRepo:
    """Pull a project's git repository and optionally enrich with GitHub API metadata."""
    if not project.is_remote_repo:
        return FetchedRepo(local_path=None, branch="", metadata=RepoMetadata())

    metadata = (
        fetch_github_metadata(project.repo_full_name)
        if (allow_fetch and fetch_metadata and project.repo_full_name)
        else RepoMetadata()
    )
    target_branch = project.branch or metadata.default_branch or ""
    dest_dir = cache_dir / project.slug
    local_path, resolved_branch, error = sync_git_repo(
        project.clone_url,
        dest_dir,
        branch=target_branch,
        allow_fetch=allow_fetch,
    )
    return FetchedRepo(
        local_path=local_path,
        branch=resolved_branch,
        metadata=metadata,
        error=error,
    )
