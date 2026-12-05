"""
Application tracker on a plain CSV (workspace/tracker.csv). Standard library only.
Open the CSV in Excel or Google Sheets any time; this script just keeps it consistent.

  python scripts/tracker.py add --company "Acme" --role "Strategy Analyst" --score 4.2 \
        --status Evaluated --url https://... --report reports/012-acme-strategy-analyst.md
  python scripts/tracker.py update 12 --status Applied --channel portal --date today
  python scripts/tracker.py list [--status Applied]
  python scripts/tracker.py due               # follow-ups due today or overdue
  python scripts/tracker.py stats             # funnel and reply rates
"""

import argparse
import csv
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console, workspace  # noqa: E402

CSV = workspace() / "tracker.csv"
COLS = ["id", "date", "company", "role", "score", "status", "url", "report", "cv",
        "channel", "applied_date", "followup_date", "notes"]
STATUSES = ["Evaluated", "Applied", "Responded", "Interview", "Offer", "Accepted",
            "Rejected", "Ghosted", "Withdrawn", "Skip", "Closed"]
FOLLOWUP_DAYS = {"email": 7, "referral": 7, "linkedin": 7, "portal": 10, "board": 10}


def read():
    if not CSV.exists():
        return []
    with open(CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(rows):
    CSV.parent.mkdir(parents=True, exist_ok=True)
    tmp = CSV.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS})
    tmp.replace(CSV)


def norm_status(s):
    for st in STATUSES:
        if st.lower() == str(s).lower():
            return st
    sys.exit(f"Unknown status '{s}'. Use one of: {', '.join(STATUSES)}")


def parse_date(s):
    return date.today().isoformat() if s in (None, "", "today") else s


def cmd_add(a):
    rows = read()
    dup = [r for r in rows if r["company"].lower() == a.company.lower() and r["role"].lower() == a.role.lower()]
    if dup and not a.force:
        sys.exit(f"Already tracked as #{dup[0]['id']} ({dup[0]['status']}). Use update, or --force.")
    new_id = max([int(r["id"]) for r in rows] or [0]) + 1
    rows.append({"id": new_id, "date": date.today().isoformat(), "company": a.company, "role": a.role,
                 "score": a.score or "", "status": norm_status(a.status), "url": a.url or "",
                 "report": a.report or "", "cv": a.cv or "", "channel": a.channel or "",
                 "notes": a.notes or ""})
    write(rows)
    print(f"Added #{new_id}: {a.company}, {a.role} ({a.status})")


def cmd_update(a):
    rows = read()
    row = next((r for r in rows if r["id"] == str(a.id)), None)
    if not row:
        sys.exit(f"No row #{a.id}")
    if a.status:
        row["status"] = norm_status(a.status)
        if row["status"] == "Applied":
            row["applied_date"] = parse_date(a.date)
            days = FOLLOWUP_DAYS.get((a.channel or row.get("channel") or "portal").lower(), 10)
            row["followup_date"] = (date.fromisoformat(row["applied_date"]) + timedelta(days=days)).isoformat()
    for field in ("channel", "cv", "report", "url", "score"):
        if getattr(a, field, None):
            row[field] = getattr(a, field)
    if a.followup:
        row["followup_date"] = parse_date(a.followup)
    if a.notes:
        row["notes"] = (row.get("notes", "") + f" [{date.today()}] {a.notes}").strip()
    write(rows)
    print(f"#{row['id']} {row['company']}: {row['status']}"
          + (f", follow up {row['followup_date']}" if row.get("followup_date") else ""))


def show(rows):
    if not rows:
        print("No applications tracked yet." if not CSV.exists() else "No matching rows.")
    for r in rows:
        print(f"#{r['id']:>3} {r['status']:<10} {r['score']:>4} {r['company'][:28]:<28} {r['role'][:40]}"
              + (f"  follow-up {r['followup_date']}" if r.get("followup_date") else ""))


def cmd_list(a):
    rows = read()
    if a.status:
        rows = [r for r in rows if r["status"].lower() == a.status.lower()]
    show(rows)


def cmd_due(a):
    today = date.today().isoformat()
    due = [r for r in read() if r["status"] in ("Applied", "Responded")
           and r.get("followup_date") and r["followup_date"] <= today]
    print(f"{len(due)} follow-up(s) due")
    show(due)


def cmd_stats(a):
    rows = read()
    c = Counter(r["status"] for r in rows)
    applied = sum(c[s] for s in ("Applied", "Responded", "Interview", "Offer", "Accepted",
                                 "Rejected", "Ghosted", "Withdrawn"))
    replied = sum(c[s] for s in ("Responded", "Interview", "Offer", "Accepted", "Rejected"))
    print(f"Tracked: {len(rows)}   Applied: {applied}   Replies: {replied}"
          + (f" ({100 * replied // applied}%)" if applied else ""))
    print(f"Interviews+: {c['Interview'] + c['Offer'] + c['Accepted']}   Offers: {c['Offer'] + c['Accepted']}")
    for s in STATUSES:
        if c[s]:
            print(f"  {s:<10} {c[s]}")
    by_channel = Counter(r["channel"] or "?" for r in rows if r["status"] not in ("Evaluated", "Skip", "Closed"))
    if by_channel:
        print("By channel: " + ", ".join(f"{k} {v}" for k, v in by_channel.most_common()))


def main():
    safe_console()
    ap = argparse.ArgumentParser(description="Application tracker")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--company", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--status", default="Evaluated")
    for f in ("score", "url", "report", "cv", "channel", "notes"):
        p.add_argument(f"--{f}")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_add)
    p = sub.add_parser("update")
    p.add_argument("id", type=int)
    for f in ("status", "date", "channel", "cv", "report", "url", "score", "followup", "notes"):
        p.add_argument(f"--{f}")
    p.set_defaults(fn=cmd_update)
    p = sub.add_parser("list")
    p.add_argument("--status")
    p.set_defaults(fn=cmd_list)
    sub.add_parser("due").set_defaults(fn=cmd_due)
    sub.add_parser("stats").set_defaults(fn=cmd_stats)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
