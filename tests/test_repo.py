"""
Repo-wide checks. Run: python tests/test_repo.py   (no network, no installs)
"""

import ast
import email
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "finder"))
import hunt  # noqa: E402
import sources  # noqa: E402

PY = sys.executable
results = []
# Child scripts write UTF-8 so the checks read the same bytes on every OS and locale.
UTF8_ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


def run(*args, env=None):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env or UTF8_ENV)


def parses_as_39(path):
    try:
        ast.parse(path.read_text(encoding="utf-8"), feature_version=(3, 9))
        return True
    except SyntaxError:
        return False


# ---------------------------------------------------------------- skills
skills = sorted(d for d in (ROOT / "skills").iterdir() if (d / "SKILL.md").exists())
check("13 skills present", len(skills) == 13, str(len(skills)))
for d in skills:
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    ok = bool(m)
    if ok:
        fm = m.group(1)
        name = re.search(r"^name:\s*(.+)$", fm, re.M)
        desc = re.search(r"^description:\s*(.+)$", fm, re.M)
        ok = (name and name.group(1).strip() == d.name and desc
              and 20 < len(desc.group(1)) <= 1024 and re.fullmatch(r"[a-z0-9-]{1,64}", d.name))
    check(f"skill frontmatter valid: {d.name}", bool(ok))
    refs = set(re.findall(r"`((?:templates|scripts|docs|skills|examples)/[^`\s]+\.(?:md|py|json))`", text))
    missing = [r for r in refs if not (ROOT / r).exists() and "{" not in r]
    check(f"files referenced by {d.name} exist", not missing, ", ".join(missing))

check("skill mirrors in sync", run("scripts/sync_skills.py", "--check").returncode == 0)
for f in ["AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md", "RULES.md", "CREDITS.md", "LICENSE",
          "licenses/career-ops-LICENSE.txt", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
          ".codex-plugin/plugin.json", "dist/job-hunt-bundle.md", "dist/job-hunt-instructions.md"]:
    check(f"exists: {f}", (ROOT / f).exists())
for f in [".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".codex-plugin/plugin.json",
          "templates/search-config.example.json", "templates/cv-payload.example.json"]:
    try:
        json.loads((ROOT / f).read_text(encoding="utf-8"))
        check(f"valid JSON: {f}", True)
    except ValueError as e:
        check(f"valid JSON: {f}", False, str(e))
codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
check("codex manifest lists every skill", sorted(codex["skills"]) == sorted(f"./skills/{d.name}" for d in skills))
check("chat bundle in dist/ is up to date", run("scripts/build_bundle.py", "--check").returncode == 0)
bundle = (ROOT / "dist/job-hunt-bundle.md").read_text(encoding="utf-8")
check("chat bundle has every skill", all(f"## SKILL: {d.name}" in bundle for d in skills))
agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
check("AGENTS.md routes every skill", all(f"`{d.name}`" in agents for d in skills))

old_py = [str(p.relative_to(ROOT)) for p in list((ROOT / "scripts").rglob("*.py")) + list((ROOT / "tests").rglob("*.py"))
          if not parses_as_39(p)]
check("every script is Python 3.9 syntax", not old_py, ", ".join(old_py))
NEWER_APIS = [r"write_text\([^)]*newline=", r"read_text\([^)]*newline=", r"\bpairwise\b", r"\.bit_count\(",
              r"\bbatched\(", r"onexc=", r"ignore_cleanup_errors", r"kw_only=", r"slots=True", r"\bStrEnum\b",
              r"file_digest", r"contextlib\.chdir", r"\bTaskGroup\b", r"zip\([^)]*strict=", r"datetime\.UTC\b",
              r"import tomllib", r"\bfrom typing import [^\n]*\bSelf\b"]
newer = [f"{p.relative_to(ROOT)}: {pat}" for p in (ROOT / "scripts").rglob("*.py")
         for pat in NEWER_APIS if re.search(pat, p.read_text(encoding="utf-8"))]
check("no script uses a Python 3.10+ library call", not newer, "; ".join(newer))
unsafe = [str(p.relative_to(ROOT)) for p in (ROOT / "scripts").rglob("*.py")
          if "def main(" in p.read_text(encoding="utf-8") and "safe_console()" not in p.read_text(encoding="utf-8")]
check("every script entry point survives unprintable text", not unsafe, ", ".join(unsafe))
code = [p for p in list((ROOT / "scripts").rglob("*.py")) + list((ROOT / "tests").rglob("*.py"))]
not_ascii = [str(p.relative_to(ROOT)) for p in code if any(ord(c) > 127 for c in p.read_text(encoding="utf-8"))]
check("scripts are plain ASCII (special characters written as escapes)", not not_ascii, ", ".join(not_ascii))
EM_DASH = chr(0x2014)
texts = [p for ext in ("*.md", "*.py", "*.json", "*.yml", "*.txt") for p in ROOT.rglob(ext)
         if not {"workspace", ".git"} & set(p.relative_to(ROOT).parts)]
dashes = [str(p.relative_to(ROOT)) for p in texts if EM_DASH in p.read_text(encoding="utf-8")]
check("no em-dash anywhere in the repo", not dashes, ", ".join(dashes))

sys.path.insert(0, str(ROOT / "scripts"))
import workspace_dir  # noqa: E402

plugin_root = Path.home() / ".claude" / "plugins" / "cache" / "m" / "job-hunt-skills" / "1.0.0"
check("plugin installs keep data outside the plugin folder",
      workspace_dir.workspace(plugin_root) == Path.home() / "job-hunt-workspace"
      and workspace_dir.workspace(Path("/code/plugins/job-hunt-skills")) == Path("/code/plugins/job-hunt-skills/workspace"))
os.environ["JOB_HUNT_WORKSPACE"] = str(ROOT / "x-ws")
check("JOB_HUNT_WORKSPACE overrides the data folder", workspace_dir.workspace() == (ROOT / "x-ws").resolve())
del os.environ["JOB_HUNT_WORKSPACE"]
hard = [str(p.relative_to(ROOT)) for p in (ROOT / "scripts").rglob("*.py")
        if p.name != "workspace_dir.py" and '/ "workspace"' in p.read_text(encoding="utf-8")]
check("no script hard-codes the data folder", not hard, ", ".join(hard))

with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "tracker.csv").write_text(
        "id,date,company,role,score,status,url,report,cv,channel,applied_date,followup_date,notes\n"
        "1,2026-01-01,\U0001F680 Acme \u20b9,Analyst,4.2,Evaluated,,,,,,,\n", encoding="utf-8")
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "JOB_HUNT_WORKSPACE": tmp}
    r = subprocess.run([PY, "scripts/tracker.py", "list"], cwd=ROOT, capture_output=True, env=env)
    check("an emoji or rupee sign on a non-UTF-8 console does not crash a script",
          r.returncode == 0 and "Acme" in r.stdout.decode("cp1252", errors="replace"),
          r.stderr.decode("utf-8", errors="replace")[-200:])

# Every `python scripts/...` command written in the docs, skills and script help must
# name a real script and real flags.
helps, wrong = {}, []
doc_files = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "RULES.md",
             *(ROOT / "docs").glob("*.md"), *(ROOT / "skills").rglob("*.md"), *(ROOT / "scripts").rglob("*.py")]
for doc in doc_files:
    for line in doc.read_text(encoding="utf-8").splitlines():
        for m in re.finditer(r"python3?\s+(scripts[/\\][\w/\\.-]+\.py)([^`|#\n]*)", line):
            rel = m.group(1).replace("\\", "/")
            if not (ROOT / rel).exists():
                wrong.append(f"{doc.name}: no {rel}")
                continue
            src = (ROOT / rel).read_text(encoding="utf-8")
            sub = re.match(r"\s+(add|update|list|due|stats)\b", m.group(2)) if rel.endswith("tracker.py") else None
            key = (rel, sub.group(1) if sub else None)
            if "argparse" in src:
                if key not in helps:
                    helps[key] = run(rel, *([key[1]] if key[1] else []), "--help").stdout
                known = helps[key]
            else:
                known = src
            wrong += [f"{doc.name}: {rel} {flag}" for flag in re.findall(r"(?<![\w-])(--[a-z][a-z-]*)", m.group(2))
                      if flag not in known]
check(f"documented commands use real scripts and flags ({len(helps)} checked)", not wrong,
      "; ".join(sorted(set(wrong))[:8]))

# ---------------------------------------------------------------- sources
j = sources.make_job(title="Strategy Analyst (3-5 years)", company="Acme", url="https://x.com/1")
check("make_job reads experience from title", (j["exp_min"], j["exp_max"]) == (3.0, 5.0))
check("confidential postings do not collide",
      sources.job_id("Analyst", "Confidential", "https://a/1") != sources.job_id("Analyst", "Confidential", "https://a/2"))
check("usable rejects placeholder hosts", not sources.usable({"title": "x", "url": "https://www.example.com/job"}))
check("usable rejects relative links", not sources.usable({"title": "x", "url": "/jobs/1"}))
check("lakhs to annual", sources.lakh_to_annual(18) == 1800000 and sources.lakh_to_annual(1800000) == 1800000)
check("relative dates", abs(sources.rel_ts("Posted 3 Days Ago") - (time.time() - 3 * 86400)) < 5)
ref = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc).timestamp()
check("ISO dates with odd fractions and Z parse",
      all(abs((sources.iso_ts(v) or 0) - ref) < 1 for v in
          ["2026-01-02T03:04:05Z", "2026-01-02T03:04:05.5Z", "2026-01-02T03:04:05.1234567+00:00",
           "2026-01-02T03:04:05"]) and sources.iso_ts("not a date") is None)

sites = [{"company": c, "tenant": c, "wd": "wd1", "site": "x"} for c in "ABCDEFG"]
now = datetime.now(timezone.utc)
state = {"last_scanned": {"A": now.isoformat(), "B": (now - timedelta(hours=30)).isoformat()}}
picks = [s["company"] for s in sources.workday_due(sites, state, 3, now)]
check("workday rotation: never-scanned first, skips today's, batch size", picks == ["C", "D", "E"], str(picks))
picks = [s["company"] for s in sources.workday_due(sites, state, 10, now)]
check("workday rotation: stale site included, fresh one excluded", "B" in picks and "A" not in picks, str(picks))

with tempfile.TemporaryDirectory() as tmp:
    hunt.JOBS = Path(tmp)
    old = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")
    new = datetime.now().strftime("%Y-%m-%d")
    (Path(tmp) / "pipeline.md").write_text(
        f"# Pipeline\n\n- [ ] https://a | A | Role | 80 | posted {old} | found {old}\n"
        f"- [ ] https://b | B | Role | 80 | posted {old} | found {old} | priority\n"
        f"- [ ] https://c | C | Role | 80 | posted {new} | found {new}\n", encoding="utf-8")
    n = hunt.expire_pipeline(7)
    lines = (Path(tmp) / "pipeline.md").read_text(encoding="utf-8")
    check("pipeline expiry: old expired, priority and new kept",
          n == 1 and "- [x] https://a" in lines and "- [ ] https://b" in lines and "- [ ] https://c" in lines)

with tempfile.TemporaryDirectory() as tmp:
    try:
        hunt.config_path(None, Path(tmp) / "search-config.json")
        refused = False
    except SystemExit:
        refused = True
    check("finder refuses to run on the example config", refused)

    hunt.JOBS, hunt.STATUS, hunt.WD_STATE = Path(tmp), Path(tmp) / "s.json", Path(tmp) / "w.json"
    argv, sys.argv = sys.argv, ["hunt.py", "--config", str(ROOT / "templates/search-config.example.json"),
                                "--no-boards", "--no-ats", "--dry-run"]
    hunt.main()
    sys.argv = argv
    check("dry run writes no database, shortlist or queue",
          not any((Path(tmp) / f).exists() for f in ("jobs.db", "shortlist.md", "pipeline.md", "inbox.jsonl")))

import dashboard  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    hunt.JOBS = dashboard.JOBS = Path(tmp)
    db = hunt.open_db()
    db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               ("x1", "Strategy </script> Analyst", "Acme", "Bengaluru", "https://a/1", "indeed",
                time.time(), "2026-01-01", 82, 0, "", "{}"))
    db.commit()
    db.close()
    argv, sys.argv = sys.argv, ["dashboard.py", "--no-open"]
    dashboard.main()
    sys.argv = argv
    html = (Path(tmp) / "dashboard.html").read_text(encoding="utf-8")
    check("dashboard builds and escapes job data", "Acme" in html and "Strategy <\\/script>" in html)

# ---------------------------------------------------------------- CV, email, tracker
r = run("scripts/cv/check_cv.py", "templates/cv-payload.example.json",
        "--bible", "examples/sample-persona/professional-bible.md")
check("CV check passes on the sample", r.returncode == 0, r.stdout[-200:])
with tempfile.TemporaryDirectory() as tmp:
    bad = json.loads((ROOT / "templates/cv-payload.example.json").read_text(encoding="utf-8"))
    bad["summary"] += " Expert in SQL \u2014 delivered 97% growth."
    p = Path(tmp) / "bad.json"
    p.write_text(json.dumps(bad), encoding="utf-8")
    r = run("scripts/cv/check_cv.py", str(p), "--bible", "examples/sample-persona/professional-bible.md")
    check("CV check catches banned skill, em-dash, invented number",
          r.returncode == 1 and "SQL" in r.stdout and "97" in r.stdout and "em-dash" in r.stdout,
          r.stdout[-300:])
    r = run("scripts/cv/check_cv.py", str(p), "--ban", "smart quotes")
    check("CV check reads banned characters written by name", r.returncode == 0)
    bad["summary"] += " \u201cquoted\u201d"
    p.write_text(json.dumps(bad), encoding="utf-8")
    r = run("scripts/cv/check_cv.py", str(p), "--ban", "smart quotes")
    check("CV check catches smart quotes banned by name", r.returncode == 1 and "smart" in r.stdout, r.stdout[-200:])

    body = Path(tmp) / "body.txt"
    body.write_text("Hello,\nPlease find my CV attached.\n", encoding="utf-8")
    cv = Path(tmp) / "Jane Doe_Analyst_Acme.pdf"
    cv.write_bytes(b"%PDF-1.4 test")
    out = Path(tmp) / "d.eml"
    r = run("scripts/email_draft.py", "--to", "hr@acme.com", "--subject", "Application: Analyst",
            "--body-file", str(body), "--attach", str(cv), "--out", str(out))
    msg = email.message_from_bytes(out.read_bytes()) if out.exists() else None
    check("email draft is an unsent .eml with the CV",
          r.returncode == 0 and msg and msg["X-Unsent"] == "1"
          and any(part.get_filename() == cv.name for part in msg.walk()), r.stderr[-200:])
    r = run("scripts/email_draft.py", "--to", "not-an-email", "--subject", "x", "--body-file", str(body),
            "--attach", str(cv), "--out", str(out))
    check("email draft refuses an invalid address", r.returncode != 0)

r = run("tests/test_rank.py")
check("ranker tests", r.returncode == 0, r.stdout[-300:])

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
