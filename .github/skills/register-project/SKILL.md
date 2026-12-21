---
name: register-project
description: "Register or update a m4tice GitHub repository in content/projects.yml, audit static demo_dir subpath compatibility, link proof_projects in content/skills.yml, and verify the generated site."
---

# Register Project

Onboard a public GitHub repository (or update an existing entry) so `tuan-github-pages` pulls its documentation and optional static demo cleanly.

## Steps

1. **Inspect the target GitHub repository** via `gh`:
   - Fetch repo metadata (`description`, `homepageUrl`, `primaryLanguage`, `defaultBranchRef`, `repositoryTopics`) and root contents (`gh api repos/<owner>/<repo>/contents --jq '.[].name'`).
   - Confirm whether `README.md` exists at the root. If not, locate the best Markdown overview file for `doc_path` (e.g., `docs/design.md`).
   - Completion: you have verified the exact `repo` (`owner/repo`), `doc_path`, primary language, and whether a static web demo folder or external Pages URL exists.

2. **Audit static demo compatibility** (only when `demo_dir` is requested or a static web folder is present):
   - Verify the entry file (`demo_entry`, default `index.html`) exists inside `demo_dir`.
   - Inspect HTML/JS/CSS inside `demo_dir` for root-absolute paths (`/assets/...`, `/specs.json`, `/app.js`) that break under `/tuan-github-pages/demos/<slug>/`, and confirm every runtime data file (e.g., `specs.json`, `.glb` models) lives inside `demo_dir`.
   - If upstream fixes are needed in the source repo, report the exact file paths and required relative-path changes (`./...`) before setting `demo_dir` (or use `external_demo_url` if hosted solely on the source repo's own Pages).
   - Completion: either `demo_dir` passes subpath checks, `external_demo_url` is chosen, or concrete upstream blockers are listed for the user.

3. **Update portfolio manifests**:
   - Add or update the entry in `content/projects.yml` with a unique `slug`, recruiter-facing `title`, `category`, `featured` decision, `repo`, optional `doc_path`/`demo_dir`/`demo_entry`/`external_demo_url`, concise outcome-focused `tagline`, 1–3 `highlights` (for featured projects), and `skills`.
   - Add the new `slug` to matching `proof_projects` lists in `content/skills.yml` so capability cards link to the new project page.
   - Completion: `content/projects.yml` and `content/skills.yml` are updated with valid, matching slugs.

4. **Verify end-to-end**:
   - Run `.\.venv\Scripts\pytest.exe -v`.
   - Run `.\.venv\Scripts\python.exe -m generator.cli build --output _site`.
   - Confirm `_site/projects/<slug>/index.html` exists and contains rendered Markdown (no `notice-box` fallback), and when `demo_dir` is set, confirm `_site/demos/<slug>/<demo_entry>` exists.
   - Completion: tests pass, build succeeds, and every generated artifact for `<slug>` is verified.
