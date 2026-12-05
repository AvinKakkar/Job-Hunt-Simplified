# Gemini / Antigravity context

All project instructions live in AGENTS.md.

- **Antigravity** reads AGENTS.md itself; nothing more to do here. Its skills are in
  .antigravitycli/skills/ (try /job-hunt).
- **Gemini CLI** reads this file by default: if AGENTS.md is not already in your context,
  read AGENTS.md now and follow it exactly, then read RULES.md.

This file stays short on purpose, so tools that read both files do not load the
instructions twice.
