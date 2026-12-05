"""
Rule-based job ranking against workspace/search-config.json. Standard library only.

Two stages:
  1. GATES: binary in/out (excluded title, seniority band, location, recency, salary floor).
     Gates never add score; otherwise every job in the right city looks like a good job.
  2. FIT: 0-100 from title, skills, sector, recency and salary for whatever survives,
     with soft demotions for bad-fit words in the description.

Usage:
  python scripts/finder/rank.py --explain workspace/jobs/inbox.jsonl
  python scripts/finder/rank.py --config my.json --top 30 jobs.jsonl
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console, workspace  # noqa: E402

DEFAULT_CONFIG = workspace() / "search-config.json"


def load_config(path=None):
    p = Path(path) if path else DEFAULT_CONFIG
    if not p.exists():
        p = ROOT / "templates" / "search-config.example.json"
        print(f"[rank] no workspace config, using {p.name}", file=sys.stderr)
    return json.loads(p.read_text(encoding="utf-8-sig"))  # -sig: Notepad adds a BOM


def normalize(text):
    """Lowercase, drop punctuation, collapse whitespace ("KA, IN" -> "ka in")."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s&/+]", " ", str(text or "").lower())).strip()


_RE_CACHE = {}


def contains(term, haystack):
    """Whole-phrase match with word boundaries, so "ai" does not match "chair"."""
    if term not in _RE_CACHE:
        _RE_CACHE[term] = re.compile(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])")
    return bool(_RE_CACHE[term].search(haystack))


_EXP_RANGE = re.compile(r"(\d{1,2})\s*(?:-|to)\s*(\d{1,2})\s*\+?\s*(?:years|year|yrs|yr)")
_EXP_FLOOR = re.compile(r"(\d{1,2})\s*\+\s*(?:years|year|yrs|yr)")


def text_experience(text):
    """(min, max) years written in a title or description, or (None, None)."""
    t = str(text or "").lower().replace("\u2013", "-")
    m = _EXP_RANGE.search(t)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = _EXP_FLOOR.search(t)
    if m:
        return float(m.group(1)), None
    return None, None


def days_old(job):
    ts = job.get("posted_ts")
    if not ts:
        return None
    return max(0.0, (datetime.now(timezone.utc).timestamp() - float(ts)) / 86400.0)


class Ranker:
    def __init__(self, config):
        self.c = config
        g = config["gates"]
        self.city_terms = [normalize(a) for loc in g.get("locations", [])
                           for a in [loc["name"]] + loc.get("aliases", [])]
        # State or region names ("Karnataka", "KA, IN") count only when the posting names
        # no city, i.e. they are the first part of the location. Otherwise
        # "Pune, Maharashtra" would pass because Mumbai is in Maharashtra.
        self.state_terms = {normalize(a) for loc in g.get("locations", [])
                            for a in loc.get("state_aliases", [])}
        self.broad = [normalize(t) for t in g.get("broad_location_terms", [])]
        self.remote = [normalize(t) for t in g.get("remote_terms", ["remote"])]
        s = config.get("seniority", {})
        self.levels = {normalize(k): v for k, v in s.get("levels", {}).items()}
        self.generic = set(normalize(w) for w in s.get("generic_title_words", []))
        self.weak = set(normalize(w) for w in s.get("weak_title_words", []))

    # ---------------- gates ----------------

    def location_ok(self, location):
        loc = normalize(location)
        if not loc:
            return True  # missing data is not a reason to reject
        if any(contains(t, loc) for t in self.city_terms):
            return True
        if normalize(str(location).split(",")[0]) in self.state_terms:
            return True  # "Karnataka, India", "KA, IN"
        if self.c["gates"].get("allow_remote", True) and any(contains(t, loc) for t in self.remote):
            return True
        # "Multiple locations", "Pan India": accepted wherever they appear.
        if any(contains(t, loc) for t in self.broad if len(t.split()) > 1):
            return True
        # A bare country ("India", "India, IN") with no city named: accepted.
        # "Pune, Maharashtra, India" names another city, so it is not.
        single = {t for t in self.broad if len(t.split()) == 1}
        return all(w in single for w in loc.split())

    def gates(self, job):
        g = self.c["gates"]
        title = normalize(job.get("title"))
        for bad in g.get("exclude_titles", []):
            if contains(normalize(bad), title):
                return False, f"Excluded title: '{bad}'"

        lo, hi = job.get("exp_min"), job.get("exp_max")
        if lo is None and hi is None:
            lo, hi = text_experience(job.get("title"))
        if lo is not None and float(lo) > g.get("exp_max", 99):
            return False, f"Too senior: asks {lo:g}+ yrs"
        if hi is not None and float(hi) < g.get("exp_min", 0):
            return False, f"Too junior: up to {hi:g} yrs"

        loc = normalize(job.get("location"))
        for bad in g.get("exclude_locations", []):
            if contains(normalize(bad), loc):
                return False, f"Excluded location: '{bad}'"
        if not self.location_ok(job.get("location")):
            return False, f"Outside target locations: {job.get('location')}"

        age = days_old(job)
        if age is not None and age > g.get("recency_days", 30):
            return False, f"Stale: posted {int(age)} days ago"

        sal = job.get("salary_max")
        floor = g.get("salary_floor")
        if sal and floor and float(sal) < float(floor):
            return False, f"Below salary floor: {sal:,.0f}"
        return True, "Passed gates"

    # ---------------- fit ----------------

    def score_title(self, title):
        t = normalize(title)
        if not t:
            return 0.0, "No title"
        best, matched = 0.0, ""
        for pattern in self.c["fit"].get("title_patterns", []):
            p = normalize(pattern)
            words = p.split()
            if not words:
                continue
            hits = [w for w in words if contains(w, t)]
            if not hits:
                continue
            # Matches made only of generic words ("senior", "analyst") do not count,
            # unless the whole pattern is present as a phrase ("chief of staff").
            if all(w in self.generic for w in hits) and not contains(p, t):
                continue
            coverage = len(hits) / len(words) * 100.0
            strong = [w for w in hits if w not in self.generic and w not in self.weak]
            if coverage < 100 and not strong and (len(hits) < 2 or not contains(" ".join(hits), t)):
                continue
            if coverage == 100 and len(words) > 1 and not contains(p, t):
                coverage = 80.0  # every word present but scattered
            if coverage > best:
                best, matched = coverage, pattern
        if not matched:
            return 0.0, "No target title matched"

        score, note = best, f"Title matches '{matched}'"
        found = [lvl for word, lvl in self.levels.items()
                 if contains(word, t) and not (word == "chief" and contains("chief of staff", t))]
        if found:
            level = min(found) if 0 in found else max(found)
            gap = level - self.c["profile"].get("my_seniority", 2)
            if gap >= 2:
                score, note = score * 0.5, note + " (title well above your level)"
            elif gap == 1:
                score, note = score * 0.9, note + " (a step up)"
            elif gap <= -2:
                score, note = score * 0.6, note + " (a step down)"
        return min(score, 100.0), note

    def score_skills(self, job):
        f = self.c["fit"]
        blob = " ".join(normalize(job.get(k)) for k in ("skills", "description", "title"))
        if not blob.strip():
            return 30.0, "No description"
        generic = set(normalize(s) for s in f.get("generic_skills", []))
        matched = sorted({normalize(s) for s in f.get("skills", []) if contains(normalize(s), blob)})
        if not matched:
            return 0.0, "No profile skills found"
        points = sum(0.5 if s in generic else 1.0 for s in matched)
        needed = 9.0 if len(str(job.get("description") or "")) > 800 else 6.0
        specific = [s for s in matched if s not in generic] or matched
        return min(points / needed * 100.0, 100.0), f"{len(matched)} skills: {', '.join(specific[:5])}"

    def score_sector(self, job):
        blob = " ".join(normalize(job.get(k)) for k in ("company", "description", "skills"))
        hits = [s for s in self.c["fit"].get("preferred_sectors", []) if contains(normalize(s), blob)]
        if not hits:
            return 40.0, "No preferred sector signal"
        return min(60.0 + 20.0 * len(hits), 100.0), f"Sectors: {', '.join(hits[:3])}"

    def score_recency(self, job):
        age = days_old(job)
        if age is None:
            return 50.0, "No posting date"
        window = self.c["gates"].get("recency_days", 30)
        return max(0.0, 100.0 * (1 - age / window)), f"Posted {int(age)} days ago"

    def score_salary(self, job):
        sal = job.get("salary_max")
        if not sal:
            return 50.0, "Salary not shown"
        sal = float(sal)
        target = float(self.c["fit"].get("salary_target") or 0)
        floor = float(self.c["gates"].get("salary_floor") or 0)
        if target and sal >= target * 1.4:
            return 100.0, "Well above target pay"
        if target and sal >= target:
            return 85.0, "At or above target pay"
        if sal >= floor:
            return 55.0, "Between floor and target pay"
        return 20.0, "Low pay"

    # ---------------- entry point ----------------

    def score(self, job):
        ok, reason = self.gates(job)
        if not ok:
            return {"score": 0, "rejected": True, "reason": reason}
        factors = {
            "title": self.score_title(job.get("title")),
            "skills": self.score_skills(job),
            "sector": self.score_sector(job),
            "recency": self.score_recency(job),
            "salary": self.score_salary(job),
        }
        weights = self.c["fit"]["weights"]
        total = sum(v * weights.get(k, 0) for k, (v, _) in factors.items())
        notes = [factors[k][1] for k in ("title", "skills", "sector")]

        blob = " ".join(normalize(job.get(k)) for k in ("title", "description", "skills"))
        demoted = [d for d in self.c["fit"].get("demote_terms", []) if contains(normalize(d), blob)]
        if demoted:
            total *= max(0.5, 1 - 0.15 * len(demoted))
            notes.append("demoted: " + ", ".join(demoted))

        lo = job.get("exp_min")
        if lo is None:
            lo, _ = text_experience(job.get("description"))
        if lo is not None:
            gap = float(lo) - self.c["profile"].get("experience_years", 0)
            if gap >= 2:
                total *= 0.8
                notes.append(f"asks {lo:g}+ yrs, well above yours")
            elif gap >= 1:
                total *= 0.9
                notes.append(f"asks {lo:g}+ yrs, a stretch")
        return {"score": round(total, 1), "rejected": False, "reason": " | ".join(notes),
                "factors": {k: round(v, 1) for k, (v, _) in factors.items()}}


def read_jobs(path):
    jobs = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            jobs.append(json.loads(line))
    return jobs


def main():
    safe_console()
    ap = argparse.ArgumentParser(description="Score jobs (JSON lines) against your search config.")
    ap.add_argument("jobs", help="JSON-lines file of jobs (see scripts/finder/hunt.py for the shape)")
    ap.add_argument("--config", help="path to search-config.json")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--explain", action="store_true", help="also show 10 rejects with reasons")
    a = ap.parse_args()

    ranker = Ranker(load_config(a.config))
    scored = [(ranker.score(j), j) for j in read_jobs(a.jobs)]
    kept = sorted([x for x in scored if not x[0]["rejected"]], key=lambda x: -x[0]["score"])
    rejected = [x for x in scored if x[0]["rejected"]]
    print(f"{len(scored)} jobs: {len(kept)} passed gates, {len(rejected)} rejected\n")
    for r, j in kept[:a.top]:
        print(f"{r['score']:5.1f}  {j.get('title')} | {j.get('company')} | {j.get('location')}")
        print(f"       {r['reason']}")
    if a.explain and rejected:
        print("\nSample rejects:")
        for r, j in rejected[:10]:
            print(f"  -   {j.get('title')} | {j.get('company')}: {r['reason']}")


if __name__ == "__main__":
    main()
