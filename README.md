# Job Hunt Skills

An AI-assisted job search you run yourself, with any LLM: Claude, ChatGPT, Gemini,
Codex, Antigravity, Cursor, or anything that can read Markdown.

> **Not a coder?** Start with the [Beginner's Guide](docs/beginners-guide.md): every click,
> from downloading this repo to your first application, using only ChatGPT, Gemini, or Claude.

It walks you from nothing to applications in a repeatable loop:

1. **Professional Bible**: an interview that turns your career into a verified,
   detailed record of every role, project, number, and boundary. Every CV and answer
   is built from it, and nothing outside it may be claimed.
2. **Motivation and Search Brief**: why you are switching, what you want, what you will
   not accept, and the interview-safe story.
3. **Positioning**: one CV variant per kind of role you target, with keyword banks.
4. **Search setup**: a config for the job scraper and ranker, calibrated on real
   postings, plus an answer bank for application forms.
5. **Scrape and rank**: fresh postings from job boards and company career pages, scored
   by transparent rules.
6. **Evaluate**: a deep, honest 1 to 5 fit score per job, with requirement-by-requirement
   evidence. Below 4.0, it tells you to skip.
7. **Tailor**: a one-page, ATS-friendly CV per job, following a tested CV playbook
   ([cv-building-rules.md](skills/cv-tailor/references/cv-building-rules.md)), checked for
   keyword coverage, banned words, and any number that is not in your Bible.
8. **Apply**: form answers, recruiter email drafts (as unsent `.eml` files), LinkedIn
   hiring-post replies, cover notes, referral asks.
   **The AI prepares; you submit.**
9. **Track and follow up**: tracker, follow-up drafts, and a weekly review that tunes
   the whole system.
10. **Interview prep**: story bank, likely questions, salary answers, mock interviews.

Plus: a **LinkedIn profile** rewrite, and **auto-prep**, an unattended run you can schedule 1 to
3 times a day that leaves CVs, email drafts, and application kits ready for you to review.

## Why it works

- **One source of truth.** Generic AI CVs fail because the model fills gaps with
  plausible fiction. Here every claim traces to a Bible you verified, including a
  "never claim" list and a "what this role is NOT" note for every job.
- **Fewer, better applications.** Rule-based ranking removes the noise; deep evaluation
  says "skip" often. Your time goes to roles you can win.
- **Human in the loop where it counts.** The AI never submits, sends, signs in, or
  solves a CAPTCHA. You stay in control of everything that leaves your machine.
- **It learns.** Weekly reviews feed replies and rejections back into the config and
  positioning.

## Quick start

### Claude Code, Codex, or Antigravity (agents that work in your folder)

```bash
git clone https://github.com/AvinKakkar/Job-Hunt-Simplified
cd Job-Hunt-Simplified
pip install -r requirements.txt      # optional: job boards and PDF rendering
python scripts/install_skills.py --workspace
```

| Tool | Start it | Then say |
|---|---|---|
| Claude Code | `claude` | `/job-hunt` |
| Codex | `codex` | "start my job hunt" |
| Antigravity CLI | `agy` | `/job-hunt` |
| Gemini CLI, Cursor, others | open the folder | "start my job hunt" |

The skills are already in each tool's native folder (`.claude/skills`, `.agents/skills`,
`.antigravitycli/skills`), so nothing else needs installing. Details, plugin installs,
and headless commands: [docs/supported-tools.md](docs/supported-tools.md).

Prefer a Claude Code plugin? `/plugin install job-hunt-skills --marketplace AvinKakkar/Job-Hunt-Simplified`
(your data then lives in `~/job-hunt-workspace/`).

### ChatGPT, Gemini, or Claude.ai (no installs)

1. Download this repo (Code > Download ZIP). The ready-made files are in `dist/`.
2. Create a Custom GPT, a Gemini Gem, or a Claude Project. Paste
   `dist/job-hunt-instructions.md` as the instructions and upload
   `dist/job-hunt-bundle.md` as knowledge.
3. Say "start my job hunt". Save the files it gives you into `workspace/`.

Every click, explained for non-coders: [docs/beginners-guide.md](docs/beginners-guide.md).

## What is in here

```
RULES.md                 ground rules every skill follows (truth, consent, security, privacy)
AGENTS.md                instructions for every agent (CLAUDE.md, CODEX.md, GEMINI.md point here)
skills/                  the skills (source), one folder each with a SKILL.md
  job-hunt/              the orchestrator: start here
  career-intake/         builds the Professional Bible (with a question bank)
  switch-motivation/     builds the Search Brief
  positioning/           CV variants and keyword banks
  search-setup/          finder config, calibration, answer bank
  job-scrape/            find and shortlist jobs (scripts, browser, or by hand)
  job-evaluate/          liveness, triage, deep 1 to 5 evaluation and report
  cv-tailor/             one-page ATS CV per job (+ the CV building playbook)
  apply-assist/          form answers, email drafts, LinkedIn hiring posts; never submits
  tracker-followup/      tracker, follow-ups, weekly review
  interview-prep/        story bank, questions, mock interviews
  linkedin-profile/      LinkedIn and job-board profile rewrite
  auto-prep/             the unattended, scheduled run
.claude/ .agents/ .antigravitycli/   identical skill mirrors for each tool (scripts/sync_skills.py)
.claude-plugin/ .codex-plugin/       plugin manifests
templates/               blank Bible, brief, positioning, config, answer bank, report, CV
scripts/finder/          hunt.py (find), sources.py (boards), rank.py (score), dashboard.py
scripts/cv/              build_cv.py (HTML/PDF) and check_cv.py (keywords, bans, numbers)
scripts/email_draft.py   unsent .eml drafts with the CV attached (never sends)
scripts/tracker.py       tracker CSV helper
scripts/workspace_dir.py where your data folder is (shared by every script)
dist/                    single-file bundle for chat apps
examples/sample-persona/ a fictional, finished Bible to learn from
docs/                    beginner's guide, supported tools, config reference, scheduling, safety
workspace/               YOUR data (git-ignored)
tests/                   ranker, sources, CV, email, docs, and mirror checks
.github/workflows/       runs the tests on Windows, macOS and Linux for every push
```

Check everything still works after a change: `python tests/test_repo.py` (no network
needed; it also runs `tests/test_rank.py`). GitHub runs the same checks on every push.

## Job sources

| Source | How | Notes |
|---|---|---|
| LinkedIn, Indeed, Glassdoor, Google Jobs, ZipRecruiter, Naukri | [JobSpy](https://pypi.org/project/python-jobspy/) | Optional install. |
| Foundit, IIMJobs, Hirist (India) | Their public search APIs | No install. |
| Greenhouse, Lever, Ashby career pages | Public job-board feeds | No install. Add company tokens to the config. |
| Workday career sites | Opt-in slow rotation | A few sites a day, one at a time; a refusal pauses Workday for 48 hours. |
| Anything else | Deep hunt (web search), or paste into the chat | Job-alert emails are the cheapest feed. |

Every source pauses itself for 24 hours on a rate limit. Seen jobs and tracked roles are
never shown twice. `python scripts/finder/dashboard.py` opens everything found in a
filterable page.
## Safety and ethics

Read [RULES.md](RULES.md) and [docs/safety.md](docs/safety.md). In short: no fabricated
experience, no auto-submitting, no credential handling, no CAPTCHA solving or rate-limit
evasion, and your personal data never leaves `workspace/` unless you send it. Respect
each site's terms of use; you are responsible for how you use the scraper.

## Credits

Big thanks to [career-ops](https://github.com/career-ops-hq/career-ops) by Santiago
Fernández de Valderrama and contributors (MIT). I ran my own search on it, and this repo
adapts its multi-block job evaluation, 1 to 5 scoring and apply thresholds, posting
legitimacy check, archetype-based positioning, never-auto-submit rule, ATS keyword
check, tracker statuses, follow-up cadence, and interview story bank. No career-ops code
is copied; the skills are rewritten to be LLM-agnostic and built around the Professional
Bible. [CREDITS.md](CREDITS.md) maps each borrowed idea to its career-ops source.

Board scraping uses [JobSpy](https://pypi.org/project/python-jobspy/) (MIT).

## License

MIT. See [LICENSE](LICENSE).
