"""
Set up your workspace, and optionally install the skills for use OUTSIDE this repo.

Inside this repo nothing needs installing: the skills are already mirrored into
.claude/skills (Claude Code), .agents/skills (Codex), and .antigravitycli/skills
(Antigravity). See docs/supported-tools.md.

  python scripts/install_skills.py --workspace          # create workspace/ from templates
  python scripts/install_skills.py --claude --global    # ~/.claude/skills (all your projects)
  python scripts/install_skills.py --dest PATH          # any other skills folder

Skills installed outside the repo still need the repo for templates and scripts; each
copy gets RULES.md beside it and a note with the repo path.
"""

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console, workspace  # noqa: E402

STARTERS = {
    "professional-bible.template.md": "professional-bible.md",
    "search-brief.template.md": "search-brief.md",
    "positioning.template.md": "positioning.md",
    "answer-bank.template.md": "answer-bank.md",
}


def setup_workspace():
    ws = workspace()
    for sub in ("jobs", "reports", "cvs/to-send", "drafts", "interview", "notes", "apply-reports"):
        (ws / sub).mkdir(parents=True, exist_ok=True)
    for src, dst in STARTERS.items():
        target = ws / dst
        if not target.exists():
            shutil.copyfile(ROOT / "templates" / src, target)
            print(f"created {target}")
    print(f"Workspace ready: {ws}" + (" (git-ignored)" if ROOT in ws.parents else ""))


def install(dest):
    dest.mkdir(parents=True, exist_ok=True)
    for skill in sorted((ROOT / "skills").iterdir()):
        if not (skill / "SKILL.md").exists():
            continue
        target = dest / skill.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(skill, target)
        shutil.copyfile(ROOT / "RULES.md", target / "RULES.md")
        (target / "REPO.md").write_text(
            f"Templates, scripts and the workspace for this skill are in: {ROOT}\n"
            "Resolve repo-relative paths in SKILL.md against that folder.\n", encoding="utf-8")
        print(f"installed {skill.name} -> {target}")


def main():
    safe_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", action="store_true", help="only set up workspace/")
    ap.add_argument("--claude", action="store_true", help="install to ~/.claude/skills (needs --global)")
    ap.add_argument("--global", dest="glob", action="store_true")
    ap.add_argument("--dest", help="install to this skills folder")
    a = ap.parse_args()

    setup_workspace()
    if a.workspace:
        return
    if a.dest:
        install(Path(a.dest).expanduser())
    elif a.claude and a.glob:
        install(Path.home() / ".claude" / "skills")
    elif a.claude:
        print("Inside this repo Claude Code already sees .claude/skills. Use --claude --global "
              "to install for all projects.")
    else:
        print("Workspace ready. Skills are already set up for Claude Code, Codex, and Antigravity "
              "inside this repo (docs/supported-tools.md).")


if __name__ == "__main__":
    main()
