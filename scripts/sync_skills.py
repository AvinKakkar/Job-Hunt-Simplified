"""
Mirror skills/ (the single source) into each AI tool's native skills folder, so a fresh
clone works in every tool with no install step.

  python scripts/sync_skills.py          # copy skills/ to every mirror
  python scripts/sync_skills.py --check  # exit 1 if any mirror is out of date (used by tests)

Mirrors:
  .claude/skills/          Claude Code (project skills, also /slash commands)
  .agents/skills/          Codex and other tools following the open Agent Skills standard
  .antigravitycli/skills/  Antigravity CLI

Edit skills in skills/ only, then run this. Never edit a mirror by hand.
"""

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console  # noqa: E402
SRC = ROOT / "skills"
MIRRORS = [ROOT / ".claude" / "skills", ROOT / ".agents" / "skills", ROOT / ".antigravitycli" / "skills"]


def skill_dirs():
    return sorted(d for d in SRC.iterdir() if (d / "SKILL.md").exists())


def differs(a, b):
    if not b.exists():
        return True
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return True
    _, mismatch, errors = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    return bool(mismatch or errors) or any(differs(a / d, b / d) for d in cmp.common_dirs)


def main():
    safe_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    stale = []
    for mirror in MIRRORS:
        names = {d.name for d in skill_dirs()}
        extra = [d for d in mirror.glob("*") if d.is_dir() and d.name not in names] if mirror.exists() else []
        for d in skill_dirs():
            target = mirror / d.name
            if differs(d, target):
                stale.append(target)
                if not a.check:
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.copytree(d, target)
        for d in extra:
            stale.append(d)
            if not a.check:
                shutil.rmtree(d)
    rel = lambda p: p.relative_to(ROOT).as_posix()  # noqa: E731
    if a.check:
        if stale:
            print("Out of date (run python scripts/sync_skills.py):\n  " + "\n  ".join(rel(p) for p in stale))
            return 1
        print(f"All {len(MIRRORS)} mirrors match skills/ ({len(skill_dirs())} skills)")
        return 0
    print(f"Synced {len(skill_dirs())} skills to {', '.join(rel(m) for m in MIRRORS)}"
          + (f" ({len(stale)} updated)" if stale else " (already up to date)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
