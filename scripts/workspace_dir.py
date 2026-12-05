"""
Where the user's personal data lives. Every script uses this, so they all agree.

  1. JOB_HUNT_WORKSPACE, if set
  2. ~/job-hunt-workspace, when the repo was installed as a plugin (it then sits in a
     tool's plugin folder such as ~/.claude/plugins/..., which is replaced on update)
  3. <repo root>/workspace, the normal case for a cloned or downloaded repo

  python scripts/workspace_dir.py      # print the folder
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def in_plugin_folder(root=ROOT):
    parts = [p.lower() for p in root.parts]
    return any(a.startswith(".") and b == "plugins" for a, b in zip(parts, parts[1:]))


def workspace(root=ROOT):
    env = os.environ.get("JOB_HUNT_WORKSPACE", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    if in_plugin_folder(root):
        return Path.home() / "job-hunt-workspace"
    return root / "workspace"


def safe_console():
    """Never crash on text the console cannot show. On Windows, output captured by an
    agent or a scheduled task is not UTF-8, and one job title with an emoji or a rupee
    sign would otherwise stop the whole run. Unprintable characters become '?'."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


if __name__ == "__main__":
    safe_console()
    print(workspace())
