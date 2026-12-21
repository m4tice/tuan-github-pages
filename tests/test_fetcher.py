from pathlib import Path
import subprocess

from generator.fetcher import sync_git_repo


def _git(args: list[str], cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


def test_sync_git_repo_clones_and_updates_from_local_remote(tmp_path: Path):
    origin = tmp_path / "origin"
    origin.mkdir()
    _git(["init", "-b", "main"], origin)
    _git(["config", "user.email", "test@example.com"], origin)
    _git(["config", "user.name", "Test User"], origin)
    (origin / "README.md").write_text("# V1\n", encoding="utf-8")
    _git(["add", "README.md"], origin)
    _git(["commit", "-m", "init"], origin)

    dest = tmp_path / "cache" / "sample"
    path, branch, err = sync_git_repo(origin.as_uri(), dest)
    assert err == ""
    assert path == dest
    assert branch == "main"
    assert (dest / "README.md").read_text(encoding="utf-8").strip() == "# V1"

    # Push a second commit to origin and verify sync updates the cached clone
    (origin / "README.md").write_text("# V2\n", encoding="utf-8")
    _git(["add", "README.md"], origin)
    _git(["commit", "-m", "update"], origin)

    path2, _, err2 = sync_git_repo(origin.as_uri(), dest)
    assert err2 == ""
    assert path2 == dest
    assert (dest / "README.md").read_text(encoding="utf-8").strip() == "# V2"
