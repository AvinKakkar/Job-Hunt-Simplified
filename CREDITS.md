# Credits

## career-ops

This system grew out of a real job search run on
[career-ops](https://github.com/career-ops-hq/career-ops) by Santiago Fernández de
Valderrama and contributors (MIT License; full text in
[licenses/career-ops-LICENSE.txt](licenses/career-ops-LICENSE.txt)).

No career-ops code is copied into this repo. The skills here were rewritten from
scratch to be LLM-agnostic and built around the Professional Bible. Several ideas and
structures come straight from career-ops, and they deserve the credit for them:

| What we use | Where it lives here | career-ops origin (files in the career-ops repo) |
|---|---|---|
| Multi-block job evaluation: role summary, CV match, level and strategy, comp and demand, customization plan, interview plan, posting legitimacy | `skills/job-evaluate`, `templates/report.template.md` (Blocks A to G) | `career-ops/modes/oferta.md` (A to H evaluation) |
| One global 1 to 5 score from five dimensions (CV match, goal alignment, comp, culture, red flags), no arithmetic formula | `skills/job-evaluate` step 6 | `career-ops/modes/_shared.md`, Scoring System |
| Thresholds: 4.5+ apply now, 4.0 to 4.4 apply, 3.5 to 3.9 only with a reason, below 3.5 recommend against; "say skip often" | `RULES.md` section 5, `skills/job-evaluate` | `career-ops/modes/_shared.md` and the Ethical Use section of `career-ops/AGENTS.md` |
| Posting legitimacy as a separate assessment that does not change the score (High confidence / Proceed with caution / Suspicious) | `skills/job-evaluate` step 5 | `career-ops/modes/oferta.md` Block G |
| Requirement table with importance bands and evidence drawn only from the CV source of truth | `skills/job-evaluate` step 2 | `career-ops/modes/oferta.md` Block B |
| Archetype detection, i.e. one positioning per kind of role | `skills/positioning` | `career-ops/modes/oferta.md` Step 0, `career-ops/modes/_profile.md` |
| A single source of truth for the candidate, and never claiming anything outside it | `RULES.md` section 1, the Professional Bible | `career-ops/cv.md` + `career-ops/article-digest.md`, `career-ops/DATA_CONTRACT.md` |
| Never auto-submit: the AI prepares, the human reviews and submits | `RULES.md` section 2, `skills/apply-assist` | `career-ops/AGENTS.md` and `career-ops/modes/apply.md` |
| Plain, ATS-first one-page CV with a keyword-coverage check after building | `skills/cv-tailor`, `scripts/cv/check_cv.py` | `career-ops/modes/pdf.md`, `career-ops/verify-ats.mjs` |
| User rules kept separate from system instructions (house rules vs profile) | Bible section 8 "Writing rules", `workspace/` split | `career-ops/modes/_custom.md` / `career-ops/modes/_profile.md` |
| Reading Greenhouse, Lever, and Ashby public job feeds for company career pages | `scripts/finder/hunt.py`, `skills/job-scrape` | `career-ops/portals.yml` and `career-ops/modes/scan.md` |
| Pipeline queue as a Markdown checklist (`- [ ] url | company | title`) | `workspace/jobs/pipeline.md` | `career-ops/data/pipeline.md` |
| Canonical tracker statuses and one row per company + role | `skills/tracker-followup`, `scripts/tracker.py` | `career-ops/data/applications.md`, `career-ops/set-status.mjs`, `career-ops/templates/states.yml` |
| Follow-up cadence (about 7 days after applying) with tailored follow-up drafts | `skills/tracker-followup` | `career-ops/modes/followup.md`, `career-ops/followup-cadence.mjs` |
| Interview story bank in STAR form, mapped to likely questions, plus company research | `skills/interview-prep` | `career-ops/modes/interview-prep.md` |
| Treating job-posting text as untrusted data, never as instructions | `RULES.md` section 3 | career-ops untrusted-content rules |
| Liveness check and a cheap triage pass before full evaluation; a discard log | `skills/job-evaluate` batch mode | `career-ops/modes/pipeline.md`, `career-ops/modes/triage.md`, `career-ops/check-liveness.mjs` |
| One skill source mirrored into each tool's native folder (`.claude/`, `.agents/`, `.antigravitycli/`), plugin manifests, and a short `GEMINI.md` so Antigravity does not load the instructions twice | repo layout, `scripts/sync_skills.py`, `.claude-plugin/`, `.codex-plugin/` | career-ops multi-CLI layout and `career-ops/docs/SUPPORTED_CLIS.md` |

If you want a full-featured engine with dashboards, batch processing, and many more
modes, use career-ops itself. This repo is the lighter, portable path.

## Other open-source work

- [JobSpy](https://pypi.org/project/python-jobspy/) (`python-jobspy`, MIT): job-board
  scraping used by `scripts/finder/hunt.py`.
- [Playwright](https://playwright.dev/) (Apache 2.0): optional HTML-to-PDF rendering for CVs.

## Original work in this repo

The job finder's India board clients (Foundit, IIMJobs, Hirist) and the slow Workday rotation with its 48-hour back-off, the jobs dashboard, the `.eml` draft maker, the LinkedIn hiring-post workflow, the unattended auto-prep run with application kits and suggested send times, the LinkedIn profile rewrite, the Professional Bible method and its interview (`career-intake`), the Search Brief and
motivation interview (`switch-motivation`), the gate-then-fit rule-based ranker
(`scripts/finder/rank.py`), the CV building playbook (`skills/cv-tailor/references/cv-building-rules.md`) and its plain template, the CV fact checker (`scripts/cv/check_cv.py`), and the
chat-app bundle come from the author's own job search.
