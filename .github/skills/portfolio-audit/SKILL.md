---
name: portfolio-audit
description: "Audit tuan-github-pages against live m4tice GitHub repositories, evaluate recruiter and founder conversion signal, identify content or README gaps, and produce a prioritized improvement plan."
---

# Portfolio Audit

Collect live GitHub and repository evidence, then deliver an honest, prioritized critique aimed at maximizing positive responses from technical recruiters, hiring managers, and founders.

## Steps

1. **Collect live evidence**:
   - Read `content/profile.yml`, `content/experience.yml`, `content/skills.yml`, and `content/projects.yml`.
   - Query live public repositories:
     ```powershell
     gh repo list m4tice --visibility public --limit 100 --json name,description,primaryLanguage,updatedAt,isFork,url,homepageUrl,repositoryTopics
     ```
   - Inspect any recently updated or high-signal repositories not yet registered in `content/projects.yml`.
   - Completion: local manifests and live `m4tice` GitHub repo inventory are both loaded.

2. **Run structural integrity checks**:
   - Flag any `proof_projects` slug in `content/skills.yml` missing from `content/projects.yml`.
   - Flag placeholder or incomplete fields (e.g., generic company names in `experience.yml`, empty `email`, root `https://www.linkedin.com/` URL, empty `resume_url`).
   - Flag registered repos with missing or thin READMEs, missing descriptions, or outdated `featured` choices.
   - Completion: every structural defect and stale item is accounted for.

3. **Evaluate against the Recruiter & Founder Signal Rubric**:
   - **6-second scannability**: Hero headline, tagline, and stats immediately communicate target seniority, core domains, and concrete differentiation.
   - **Proof over claims**: Every listed skill links to inspected repositories; featured cards emphasize architectural scope and real outcomes rather than generic buzzwords.
   - **Signal-to-noise ratio**: Practice/template repos stay out of `featured`; flagship systems, AI/MCP tooling, and shipped apps lead.
   - **Upstream README quality**: Pulled project pages render directly from each repo's `doc_path`—flag registered repos whose GitHub READMEs need architecture diagrams, screenshots, or clearer problem/solution framing.
   - **Conversion path**: Recruiters and founders have a frictionless next step (direct email, real LinkedIn profile, GitHub, optional CV/resume).

4. **Deliver a prioritized consulting report**:
   - Group findings into **High Impact (do next)**, **Content & Repo Polish**, and **Optional Enhancements**.
   - Cite exact local file paths or `m4tice/<repo>` names for every item, explain *why* it matters to recruiters/founders, and propose the concrete fix.
   - Keep the audit read-only until the user selects which recommendations to apply.
   - Completion: report covers all rubric dimensions with concrete, prioritized next actions.
