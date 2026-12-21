# Repository Instructions — `tuan-github-pages`

Central static portfolio generator for **Tuan Nguyen (`m4tice`)**, deployed to `https://m4tice.github.io/tuan-github-pages/` via `.github/workflows/deploy.yml`.

## Architecture & Invariants

- **Four-layer separation**:
  - `content/` (`profile.yml`, `projects.yml`, `skills.yml`, `experience.yml`, `case-studies/`) — curated portfolio data and narrative.
  - External `m4tice/*` GitHub repos — authoritative source for project READMEs, images, and static demos, shallow-cloned into `.cache/repos/` at build time.
  - `templates/` (`base.html`, `index.html`, `project.html`) and `static/` (`css/style.css`, `js/main.js`) — site layout, theme, and client-side filtering.
  - `generator/` (`config.py`, `fetcher.py`, `markdown_renderer.py`, `builder.py`, `cli.py`) — compiles `content/` + pulled repos into `_site/`.
- **Cross-file slug invariant**: Every slug in `content/skills.yml` (`proof_projects`) must match a `slug` in `content/projects.yml`; unmatched slugs are silently omitted when rendering.
- **Base URL setting**: `base_url` in `content/profile.yml` prefixes every generated route and asset URL (`/tuan-github-pages` for repository Pages; `""` for root/custom domain).
- **Cache boundary**: `.cache/repos/` is reset to `FETCH_HEAD` on every build. Treat `.cache/repos/` as read-only; upstream documentation or demo edits belong in each source repository.
- **Static demo subpath rule**: When `demo_dir` is set on a project in `content/projects.yml`, that folder is copied verbatim to `_site/demos/<slug>/`. Demo assets and data fetches must use relative paths (`./...`) so they resolve under `/tuan-github-pages/demos/<slug>/` and standalone Pages alike.

## Validation Commands

Run from the repository root (Windows PowerShell):

```powershell
# Run generator unit and end-to-end tests
.\.venv\Scripts\pytest.exe -v

# Full build pulling live GitHub repos and metadata
.\.venv\Scripts\python.exe -m generator.cli build --output _site

# Fast local rebuild (reuses .cache/repos/ without network)
.\.venv\Scripts\python.exe -m generator.cli build --no-fetch --no-metadata --output _site
```

## Repo Skills & Agent

- Register or update a public GitHub repository or static demo: `.github/skills/register-project/SKILL.md`
- Audit portfolio quality against live `m4tice` repos for recruiter/founder impact: `.github/skills/portfolio-audit/SKILL.md`
- Add or refine achievements, roles, milestones, or private case studies: `.github/skills/career-narrative/SKILL.md`
- Full portfolio operations and recruiter/founder consulting persona: `.github/agents/portfolio-manager.agent.md`
