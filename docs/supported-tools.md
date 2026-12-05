# Supported tools

The skills are plain Markdown files following the open Agent Skills format (`SKILL.md`
with a `name` and `description`). They work in any tool that can read files; the tools
below also discover them natively.

| Tool | Reads | Skills folder | Start with | Headless / scheduled |
|---|---|---|---|---|
| **Claude Code** (terminal, desktop app, IDE) | `CLAUDE.md` -> `AGENTS.md` | `.claude/skills/` | `/job-hunt` or "start my job hunt" | `claude -p "auto prep"` |
| **Codex** (CLI, IDE, app) | `AGENTS.md` | `.agents/skills/` | "start my job hunt" (no slash commands) | `codex exec "auto prep"` |
| **Antigravity CLI** | `AGENTS.md` | `.antigravitycli/skills/` | `/job-hunt` or "start my job hunt" | `agy -p "auto prep"` |
| **Antigravity editor** | `AGENTS.md` | the same folders | open the folder, ask the agent "start my job hunt" | use the CLI for schedules |
| **Gemini CLI** (legacy) | `GEMINI.md` -> `AGENTS.md` | `skills/` (read on demand) | "start my job hunt" | `gemini -p "auto prep"` |
| **Cursor, OpenCode, Copilot, Qwen, others** | `AGENTS.md` | `skills/` or `.agents/skills/` | "start my job hunt" | their own headless command |
| **ChatGPT, Gemini app, Claude.ai** | `dist/job-hunt-instructions.md` + `dist/job-hunt-bundle.md` | in the bundle | "start my job hunt" | not available |

`skills/` is the source. The three hidden folders are identical copies made by
`python scripts/sync_skills.py`; a test fails if they drift.

## Claude Code
```bash
cd Job-Hunt-Simplified
claude
> /job-hunt
```
Every skill is also a slash command: `/career-intake`, `/job-evaluate`, `/cv-tailor`,
`/auto-prep`, and so on. To use the skills in other projects too, install them for your
user: `python scripts/install_skills.py --claude --global`.

As a plugin from GitHub, in one step:
`/plugin install job-hunt-skills --marketplace AvinKakkar/Job-Hunt-Simplified`
(older versions: `/plugin marketplace add AvinKakkar/Job-Hunt-Simplified`, then
`/plugin install job-hunt-skills`). Plugin skills are named `job-hunt-skills:job-hunt`
and so on. A plugin install keeps your data in `~/job-hunt-workspace/`, not in the
plugin folder, because plugin folders are replaced on every update. Set
`JOB_HUNT_WORKSPACE` to keep it somewhere else.

## Codex
```bash
cd Job-Hunt-Simplified
codex
> start my job hunt
```
Codex reads `AGENTS.md` and finds the skills in `.agents/skills/`. It does not register
slash commands, so ask in plain words ("use the cv-tailor skill for this job"). The
`.codex-plugin/plugin.json` manifest lists the skills for Codex plugin installs; as with
Claude Code, a plugin install keeps your data in `~/job-hunt-workspace/`.

## Antigravity
```bash
cd Job-Hunt-Simplified
agy
> /job-hunt
```
Antigravity reads `AGENTS.md` and the skills in `.antigravitycli/skills/`. `GEMINI.md`
is kept short on purpose so the instructions are not loaded twice. In the Antigravity
editor, open the folder and ask the agent to start your job hunt.

## Permissions
Agents ask before running commands. The ones this repo uses are `python` (or `python3`)
on files in `scripts/`, writing inside `workspace/`, and, for `job-evaluate` and deep
hunts, web fetch or search. Approve those; nothing else is needed. Never approve
anything that sends email, submits a form, or enters a password.
