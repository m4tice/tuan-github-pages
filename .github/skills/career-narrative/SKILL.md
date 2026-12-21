---
name: career-narrative
description: "Add or polish achievements, work experience, career milestones, profile positioning, or private case studies under content/ for recruiter and founder impact."
---

# Career Narrative

Turn raw engineering updates, achievements, roles, or proprietary projects into crisp, high-signal portfolio content without inventing facts.

## Steps

1. **Read current narrative context**:
   - Read `content/profile.yml`, `content/experience.yml`, `content/skills.yml`, and `content/projects.yml`.
   - Identify any missing concrete facts needed for strong framing (company/role, timeframe, problem context, technical scope, measurable outcome or user impact). Ask the user for real facts rather than fabricating metrics or dates.
   - Completion: existing tone/structure is loaded and all factual inputs are confirmed by the user.

2. **Draft outcome-focused copy**:
   - Frame bullets as **Action → Engineering Scope → Impact** (concise, scannable, concrete).
   - Keep `profile.yml` positioning consistent with `experience.yml` highlights and `skills.yml` domains so recruiters and founders see a coherent story.
   - Completion: draft copy is grounded solely in verified facts and aligned across sections.

3. **Apply changes to `content/`**:
   - **Positioning / contact / stats**: update `content/profile.yml`.
   - **Roles, milestones, achievements**: update `content/experience.yml`.
   - **New capabilities**: update `content/skills.yml` and link relevant `proof_projects` slugs from `content/projects.yml`.
   - **Proprietary / non-public projects**: create `content/case-studies/<slug>.md` (problem, architecture, trade-offs, impact—omitting confidential data) and register it in `content/projects.yml` with `local_doc: case-studies/<slug>.md`.
   - Completion: all relevant content files are updated cleanly.

4. **Validate**:
   - Run `.\.venv\Scripts\pytest.exe -v`.
   - Run `.\.venv\Scripts\python.exe -m generator.cli build --no-fetch --no-metadata --output _site`.
   - Completion: tests pass and the rebuilt site renders the updated sections cleanly.
