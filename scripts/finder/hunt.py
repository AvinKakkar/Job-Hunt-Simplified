"""
Find fresh jobs, rank them, and write a shortlist. One command, a few minutes.

Sources (see sources.py): JobSpy boards (LinkedIn, Indeed, Glassdoor, Google, ZipRecruiter,
Naukri), IIMJobs, Hirist, Foundit, Greenhouse / Lever / Ashby company feeds, and an
opt-in slow rotation over Workday career sites.

Outputs (workspace/jobs/):
  jobs.db              every job seen, so nothing is shown twice
  inbox.jsonl          the jobs new in this run, with scores
  shortlist.md         the best new ones, newest first within a score band
  pipeline.md          running queue for job-evaluate: "- [ ] url | company | title | score | posted | found"
  source-status.json   per-source pause after a rate limit
  workday-rotation.json

Usage:
  python scripts/finder/hunt.py                  # last search.hours_old hours (default 72)
  python scripts/finder/hunt.py --hours 24       # daily run
  python scripts/finder/hunt.py --hours 720      # weekly deep sweep (30 days)
  python scripts/finder/hunt.py --boards linkedin foundit --no-ats
  python scripts/finder/hunt.py --dry-run        # show what would be queued; no shortlist, queue or database
  python scripts/finder/hunt.py --open           # open the shortlist in a text editor when done

For one person's own search, 1 to 3 runs a day. On a rate limit (429) or a bot-check
page, that source is paused for 24 hours (Workday: 48). Never add proxies or solvers.
"""

import argparse
import csv
import json
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sources  # noqa: E402
from rank import Ranker, load_config, normalize  # noqa: E402
from workspace_dir import safe_console, workspace  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WS = workspace()
JOBS = WS / "jobs"
STATUS = JOBS / "source-status.json"
WD_STATE = JOBS / "workday-rotation.json"


def config_path(given, default=None):
    """The user's own search config. Never fall back to the example: it would search for
    someone else's roles and fill the queue with them."""
    default = default or (WS / "search-config.json")
    if given:
        if not Path(given).exists():
            raise SystemExit(f"Config not found: {given}")
        return given
    if default.exists():
        return str(default)
    raise SystemExit(f"No search settings yet ({default}). Ask your AI assistant to run the "
                     "search-setup skill first, or pass --config FILE.")


def load_json(p, default):
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else default


def now_utc():
    return datetime.now(timezone.utc)


def paused(status, key):
    nb = status.get(key, {}).get("not_before")
    return bool(nb) and datetime.fromisoformat(nb) > now_utc()


def pause(status, key, why, hours=24):
    until = now_utc() + timedelta(hours=hours)
    status[key] = {"not_before": until.isoformat(), "why": str(why)[:200]}
    print(f"  ! {key}: {why}. Paused until {until.astimezone():%Y-%m-%d %H:%M}. Not retrying around it.")


def explain(e):
    """A short, actionable error line."""
    text = str(e)
    if "CERTIFICATE_VERIFY_FAILED" in text:
        return ("secure connection failed. On a Mac with Python from python.org, open "
                "Applications > Python 3.x and double-click 'Install Certificates.command' once")
    return text[:150]


def open_file(path):
    """Show the shortlist in a plain text editor."""
    try:
        if sys.platform.startswith("win"):
            subprocess.Popen(["notepad", str(path)])
        elif sys.platform == "darwin":
            subprocess.run(["open", "-e", str(path)], check=False)
        else:
            subprocess.run(["xdg-open", str(path)], check=False)
    except OSError as e:
        print(f"Could not open {path}: {e}")


# ---------------------------------------------------------------- collect

def run_boards(cfg, boards, hours, status):
    s = cfg["search"]
    out = []
    have_jobspy = True
    try:
        import jobspy  # noqa: F401
    except ImportError:
        have_jobspy = False
    foundit_locs = s.get("foundit_locations") or [l["name"].lower() for l in cfg["gates"].get("locations", [])]

    for board in boards:
        if paused(status, board):
            print(f"  {board}: paused, skipped")
            continue
        if board in sources.JOBSPY_BOARDS and not have_jobspy:
            print(f"  {board}: needs JobSpy (Python 3.10+, then pip install -r requirements.txt); skipped")
            continue
        if board not in sources.JOBSPY_BOARDS | sources.DIRECT_BOARDS:
            print(f"  {board}: unknown board name; skipped")
            continue
        n = 0
        try:
            for query in s["queries"]:
                if board in ("iimjobs", "hirist"):
                    batch = [sources.fetch_gladiator(board, query, hours)]
                elif board == "foundit":
                    batch = [sources.fetch_foundit(query, loc, hours) for loc in foundit_locs]
                else:
                    batch = [sources.fetch_jobspy(board, query, loc, cfg, hours) for loc in s["locations"]]
                for jobs in batch:
                    good = [j for j in jobs if sources.usable(j)]
                    out += good
                    n += len(good)
                time.sleep(s.get("pause_seconds", 4))
        except sources.RateLimited as e:
            pause(status, board, e)
        except Exception as e:  # one board failing never stops the run
            print(f"  {board}: error {explain(e)}")
        print(f"  {board}: {n} jobs")
    return out


def run_ats(cfg, hours, status):
    cutoff = time.time() - hours * 3600
    out = []
    for kind, tokens in cfg["search"].get("ats_companies", {}).items():
        for token in tokens:
            key = f"{kind}:{token}"
            if paused(status, key):
                continue
            try:
                jobs = [j for j in sources.ATS_FETCHERS[kind](token) if sources.usable(j)]
                fresh = [j for j in jobs if not j["posted_ts"] or j["posted_ts"] >= cutoff]
                out += fresh
                print(f"  {key}: {len(jobs)} open, {len(fresh)} in window")
            except sources.RateLimited as e:
                pause(status, key, e)
            except Exception as e:
                msg = "board not found (check the token)" if "404" in str(e) else explain(e)
                print(f"  {key}: {msg}")
            time.sleep(1)
    return out


def run_workday(cfg, status, force=False):
    wd = cfg["search"].get("workday") or {}
    sites = wd.get("sites") or []
    if not sites or not (wd.get("enabled") or force):
        return []
    if paused(status, "workday"):
        print("  workday: paused after a rate limit, skipped")
        return []
    state = load_json(WD_STATE, {})
    picks = sources.workday_due(sites, state, wd.get("per_run", 5))
    if not picks:
        print("  workday: every site already scanned in the last 24 hours")
        return []
    out = []
    for i, site in enumerate(picks):
        try:
            jobs = [j for j in sources.fetch_workday(site, max_pages=wd.get("max_pages", 5)) if sources.usable(j)]
            out += jobs
            state.setdefault("last_scanned", {})[site["company"]] = now_utc().isoformat()
            print(f"  workday:{site['company']}: {len(jobs)} recent postings")
        except sources.RateLimited as e:
            pause(status, "workday", e, hours=48)
            break
        except Exception as e:
            print(f"  workday:{site['company']}: error {explain(e)}")
        if i < len(picks) - 1:
            time.sleep(wd.get("pause_seconds", 60))  # one site at a time, slowly
    WD_STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return out


# ---------------------------------------------------------------- tracker / pipeline

def tracked_keys():
    """Company+role pairs already in the tracker: never re-queued."""
    p = WS / "tracker.csv"
    if not p.exists():
        return set()
    with open(p, newline="", encoding="utf-8-sig") as f:
        return {(normalize(r.get("company")), normalize(r.get("role"))) for r in csv.DictReader(f)}


def expire_pipeline(days):
    """Move pending lines found more than `days` ago to done, unless marked 'priority'."""
    pipe = JOBS / "pipeline.md"
    if not pipe.exists() or not days:
        return 0
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    lines, n = pipe.read_text(encoding="utf-8").splitlines(), 0
    for i, line in enumerate(lines):
        if not line.startswith("- [ ] ") or "priority" in line.lower():
            continue
        found = line.rsplit("found ", 1)[-1].strip() if "found " in line else ""
        if found and found < cutoff:
            lines[i] = "- [x] " + line[6:] + " | expired"
            n += 1
    pipe.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return n


def open_db():
    JOBS.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(JOBS / "jobs.db")
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY, title TEXT, company TEXT, location TEXT, url TEXT, source TEXT,
        posted_ts REAL, first_seen TEXT, score REAL, rejected INTEGER, reason TEXT, data TEXT)""")
    return db


def day(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d") if ts else "?"


# ---------------------------------------------------------------- main

def main():
    safe_console()
    ap = argparse.ArgumentParser(description="Scrape, rank, and shortlist fresh jobs.")
    ap.add_argument("--config")
    ap.add_argument("--hours", type=int, help="only jobs posted in the last N hours")
    ap.add_argument("--boards", nargs="*", help="override search.boards")
    ap.add_argument("--no-boards", action="store_true", help="skip job boards")
    ap.add_argument("--no-ats", action="store_true", help="skip Greenhouse/Lever/Ashby")
    ap.add_argument("--workday", action="store_true", help="run the Workday rotation even if not enabled")
    ap.add_argument("--min-score", type=float)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--open", action="store_true", help="open the shortlist when done")
    a = ap.parse_args()

    cfg = load_config(config_path(a.config))
    hours = a.hours or cfg["search"].get("hours_old", 72)
    JOBS.mkdir(parents=True, exist_ok=True)
    status = load_json(STATUS, {})
    started = datetime.now()

    print(f"Searching jobs posted in the last {hours} hours")
    found = []
    if not a.no_boards:
        found += run_boards(cfg, a.boards or cfg["search"].get("boards", []), hours, status)
    if not a.no_ats:
        found += run_ats(cfg, hours, status)
    found += run_workday(cfg, status, force=a.workday)
    # Saved even on a dry run: a pause after a rate limit must hold for the next run too.
    STATUS.write_text(json.dumps(status, indent=2), encoding="utf-8")

    unique = {}
    for j in found:  # same title + company from several boards collapses to one
        unique.setdefault(j["id"], j)

    if a.dry_run and not (JOBS / "jobs.db").exists():
        db, seen = None, set()
    else:
        db = open_db()
        seen = {r[0] for r in db.execute("SELECT id FROM jobs")}
    tracked = tracked_keys()
    ranker = Ranker(cfg)
    new = [j for j in unique.values() if j["id"] not in seen]
    for j in new:
        j["rank"] = ranker.score(j)
        if (normalize(j["company"]), normalize(j["title"])) in tracked:
            j["rank"].update(rejected=True, reason="Already in your tracker")
    print(f"\n{len(found)} fetched, {len(unique)} unique, {len(new)} new")

    sl = cfg.get("shortlist", {})
    min_score = a.min_score if a.min_score is not None else sl.get("min_score", 65)
    picks, per_company = [], {}
    # Highest score first; within the same 5-point band, newest posting first (apply early).
    order = sorted(new, key=lambda x: (-(x["rank"]["score"] // 5), -(x.get("posted_ts") or 0)))
    for j in order:
        if j["rank"]["rejected"] or j["rank"]["score"] < min_score:
            continue
        c = normalize(j["company"])
        if c != "confidential" and per_company.get(c, 0) >= sl.get("per_company", 2):
            continue
        per_company[c] = per_company.get(c, 0) + 1
        picks.append(j)
        if len(picks) >= sl.get("max_items", 25):
            break

    for j in picks:
        print(f"{j['rank']['score']:5.1f}  {j['title']} | {j['company']} | {j['location']} | posted {day(j['posted_ts'])}")
    if a.dry_run:
        print("\nDry run: shortlist, pipeline and database not written.")
        if db:
            db.close()
        return

    stamp = started.strftime("%Y-%m-%d %H:%M")
    for j in new:
        r = j["rank"]
        db.execute("INSERT OR IGNORE INTO jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                   (j["id"], j["title"], j["company"], j["location"], j["url"], j["source"],
                    j["posted_ts"], stamp, r["score"], int(r["rejected"]), r["reason"], json.dumps(j)))
    db.commit()
    db.close()

    with open(JOBS / "inbox.jsonl", "w", encoding="utf-8") as f:
        for j in new:
            f.write(json.dumps(j, ensure_ascii=False) + "\n")

    by_source = {}
    for j in new:
        by_source[j["source"]] = by_source.get(j["source"], 0) + 1
    lines = [f"# Shortlist", "", f"Run: {stamp} (last {hours} hours)",
             f"Fetched {len(found)}, new {len(new)}, shortlisted {len(picks)} (score {min_score:g}+).",
             "New by source: " + (", ".join(f"{k} {v}" for k, v in sorted(by_source.items())) or "none"),
             "Next: run the job-evaluate skill on these.", "",
             "| Score | Posted | Title | Company | Location | Source | Why | Link |",
             "|---|---|---|---|---|---|---|---|"]
    for j in picks:
        why = j["rank"]["reason"].replace("|", ";")
        lines.append(f"| {j['rank']['score']:.0f} | {day(j['posted_ts'])} | {j['title']} | {j['company']} "
                     f"| {j['location']} | {j['source']} | {why} | {j['url']} |")
    (JOBS / "shortlist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    pipe = JOBS / "pipeline.md"
    if not pipe.exists():
        pipe.write_text("# Pipeline\n\nJobs waiting for evaluation. `- [ ]` pending, `- [x]` done. "
                        "Add `priority` to a line to evaluate it first.\n\n", encoding="utf-8")
    expired = expire_pipeline(sl.get("expire_days", 7))
    today = started.strftime("%Y-%m-%d")
    with open(pipe, "a", encoding="utf-8") as f:
        for j in picks:
            f.write(f"- [ ] {j['url']} | {j['company']} | {j['title']} | {j['rank']['score']:.0f} "
                    f"| posted {day(j['posted_ts'])} | found {today}\n")
    print(f"\nWrote {JOBS / 'shortlist.md'}; queued {len(picks)} in pipeline.md"
          + (f"; expired {expired} older than {sl.get('expire_days', 7)} days" if expired else ""))
    if a.open:
        open_file(JOBS / "shortlist.md")


if __name__ == "__main__":
    main()
