"""
Job sources for hunt.py. Each fetcher returns a list of jobs in one shape (see make_job).
Standard library only, except JobSpy, which is optional.

  Job boards via JobSpy:     linkedin, indeed, glassdoor, google, zip_recruiter, naukri
  India boards, direct:      iimjobs, hirist (same backend), foundit
  Company career feeds:      greenhouse, lever, ashby (public job-board APIs)
  Workday career sites:      opt-in slow rotation (see fetch_workday_rotation)

Plain HTTP only: no browser impersonation, no proxies, no CAPTCHA handling. If a source
starts refusing, it is paused (see hunt.py) rather than worked around.
"""

import hashlib
import html
import json
import math
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from rank import normalize, text_experience

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
ANNUAL = {"yearly": 1, "monthly": 12, "weekly": 52, "daily": 260, "hourly": 2080}
JOBSPY_BOARDS = {"linkedin", "indeed", "glassdoor", "google", "zip_recruiter", "naukri"}
DIRECT_BOARDS = {"iimjobs", "hirist", "foundit"}


class RateLimited(Exception):
    """The source said slow down (HTTP 429, or a bot-check page). Pause it; never retry around it."""


# ---------------------------------------------------------------- helpers

def job_id(title, company, url=""):
    c = normalize(company)
    key = f"{normalize(title)}|{c}"
    if c in ("", "confidential", "company confidential"):
        key += "|" + str(url)[-40:]  # confidential postings would otherwise collide
    return hashlib.sha1(key.encode()).hexdigest()[:16]


def strip_html(text):
    text = html.unescape(str(text or ""))
    text = re.sub(r"<(br|p|li|div)[^>]*>", "\n", text, flags=re.I)
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def iso_ts(value):
    if not value:
        return None
    try:
        if isinstance(value, (int, float)):
            return float(value) / (1000 if value > 1e11 else 1)
        s = str(value).strip().replace("Z", "+00:00")
        # Python 3.9/3.10 accept only 3 or 6 fractional digits ("12:00:00.5" fails there)
        s = re.sub(r"(T\d\d:\d\d:\d\d)\.(\d+)", lambda m: f"{m.group(1)}.{(m.group(2) + '000000')[:6]}", s)
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError):
        return None


def rel_ts(text):
    """'Posted 3 Days Ago', '30+ days ago', 'Today' -> epoch seconds, or None."""
    t = str(text or "").lower()
    now = time.time()
    if "today" in t or "just now" in t or "hour" in t:
        return now
    if "yesterday" in t:
        return now - 86400
    m = re.search(r"(\d+)\+?\s*(day|week|month)", t)
    if not m:
        return None
    return now - int(m.group(1)) * {"day": 1, "week": 7, "month": 30}[m.group(2)] * 86400


def http_json(url, headers=None, data=None):
    body = json.dumps(data).encode() if data is not None else None
    h = {"User-Agent": UA, "Accept": "application/json"}
    if body is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (429, 403):
            raise RateLimited(f"HTTP {e.code}")
        raise
    if raw.lstrip().startswith("<"):  # an HTML challenge page instead of JSON
        raise RateLimited("got a web page instead of data (likely a bot check)")
    return json.loads(raw)


def make_job(**kw):
    job = {"title": "", "company": "", "location": "", "url": "", "source": "",
           "posted_ts": None, "description": "", "salary_min": None, "salary_max": None,
           "currency": None, "exp_min": None, "exp_max": None, "skills": ""}
    job.update({k: v for k, v in kw.items() if v is not None})
    for k in ("title", "company", "location"):
        job[k] = re.sub(r"\s+", " ", str(job[k] or "")).strip()
    if job["exp_min"] is None and job["exp_max"] is None:
        job["exp_min"], job["exp_max"] = text_experience(job["title"])
    job["id"] = job_id(job["title"], job["company"], job["url"])
    return job


def usable(job):
    url = str(job.get("url") or "")
    host = urllib.parse.urlparse(url).netloc.lower()
    return (bool(job.get("title")) and url.startswith("http") and host
            and "example." not in host and not re.search(r"\{\d+\}", url))


def lakh_to_annual(value):
    """Indian boards give salary as lakhs (18) or rupees (1800000). Return rupees a year."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    return v * 100000 if v < 10000 else v


# ---------------------------------------------------------------- JobSpy boards

def fetch_jobspy(board, query, location, cfg, hours):
    from jobspy import scrape_jobs  # optional dependency; caller checks it is installed
    s, currency = cfg["search"], cfg["gates"].get("currency")
    try:
        df = scrape_jobs(site_name=[board], search_term=query, location=location,
                         results_wanted=s.get("results_per_query", 25), hours_old=hours,
                         country_indeed=s.get("country", "usa"),
                         linkedin_fetch_description=False, verbose=0)
    except Exception as e:
        if "429" in str(e) or "Too Many Requests" in str(e):
            raise RateLimited("HTTP 429")
        raise
    out = []
    for r in df.to_dict("records"):
        mult = ANNUAL.get(str(r.get("interval") or "").lower())
        same = (r.get("currency") or currency) == currency
        lo, hi = r.get("min_amount"), r.get("max_amount")
        ok = lambda v: v is not None and v == v and v > 0  # noqa: E731 (NaN check)
        posted = r.get("date_posted")
        out.append(make_job(
            title=r.get("title"), company=r.get("company"), location=r.get("location"),
            url=r.get("job_url"), source=board,
            posted_ts=iso_ts(str(posted)) if posted is not None and posted == posted else None,
            description=str(r.get("description") or "") if r.get("description") == r.get("description") else "",
            salary_min=float(lo) * mult if mult and same and ok(lo) else None,
            salary_max=float(hi) * mult if mult and same and ok(hi) else None,
            currency=currency))
    return out


# ---------------------------------------------------------------- India boards

GLADIATOR = {"iimjobs": ("https://gladiator.iimjobs.com", "https://www.iimjobs.com"),
             "hirist": ("https://gladiator.hirist.tech", "https://www.hirist.tech")}


def fetch_gladiator(site, query, hours):
    """IIMJobs / Hirist. One page of results; `posting` = posted in the last N days."""
    api, web = GLADIATOR[site]
    days = max(1, math.ceil(hours / 24))
    q = urllib.parse.urlencode({"query": query, "page": 0, "posting": days, "industry": ""})
    data = http_json(f"{api}/job/search?{q}", {"origin": web, "referer": web + "/"})
    out = []
    for j in data.get("data", []):
        company = (j.get("companyData") or {}).get("companyName")
        if j.get("confidential") or not company:
            company = "Confidential"
        out.append(make_job(
            title=j.get("title"), company=company, source=site,
            location=", ".join(str(l.get("name")) for l in j.get("locations") or []),
            skills=", ".join(str(t.get("name")) for t in j.get("tags") or []),
            url=j.get("jobDetailUrl"), posted_ts=iso_ts(j.get("createdTime")),
            exp_min=j.get("min"), exp_max=j.get("max"),
            salary_max=None if j.get("hideSal") else lakh_to_annual(j.get("maxSal")),
            currency="INR"))
    return out


def fetch_foundit(query, location, hours):
    q = urllib.parse.urlencode({"query": query, "locations": location, "start": 0, "limit": 25})
    data = http_json(f"https://www.foundit.in/middleware/jobsearch?{q}",
                     {"referer": "https://www.foundit.in/"})
    out = []
    for j in ((data.get("jobSearchResponse") or {}).get("data") or []):
        url = str(j.get("seoJdUrl") or j.get("jdUrl") or "")
        if url.startswith("/"):
            url = "https://www.foundit.in" + url
        out.append(make_job(
            title=j.get("title"), company=j.get("companyName") or "Confidential",
            location=j.get("locations"), skills=j.get("skills"), url=url, source="foundit",
            posted_ts=iso_ts(j.get("createdAt")) or rel_ts(j.get("postedBy")),
            # Foundit reports 0-0 when experience is not given; treat that as unknown.
            exp_min=j.get("minimumExperienceFilter") or None,
            exp_max=j.get("maximumExperienceFilter") or None,
            salary_max=None if j.get("hideSalary") else lakh_to_annual(j.get("maximumSalaryINRFilter")),
            currency="INR"))
    cutoff = time.time() - hours * 3600
    return [j for j in out if not j["posted_ts"] or j["posted_ts"] >= cutoff]


# ---------------------------------------------------------------- company feeds

def fetch_greenhouse(token):
    data = http_json(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true")
    return [make_job(title=j.get("title"), company=j.get("company_name") or token,
                     location=(j.get("location") or {}).get("name"), url=j.get("absolute_url"),
                     source="greenhouse", posted_ts=iso_ts(j.get("first_published") or j.get("updated_at")),
                     description=strip_html(j.get("content")))
            for j in data.get("jobs", [])]


def fetch_lever(token):
    data = http_json(f"https://api.lever.co/v0/postings/{token}?mode=json")
    return [make_job(title=j.get("text"), company=token,
                     location=(j.get("categories") or {}).get("location"), url=j.get("hostedUrl"),
                     source="lever", posted_ts=iso_ts(j.get("createdAt")),
                     description=j.get("descriptionPlain") or strip_html(j.get("description")))
            for j in data]


def fetch_ashby(token):
    data = http_json(f"https://api.ashbyhq.com/posting-api/job-board/{token}?includeCompensation=true")
    out = []
    for j in data.get("jobs", []):
        loc = j.get("location") or ""
        if j.get("isRemote") and "remote" not in loc.lower():
            loc = f"{loc}, Remote".strip(", ")
        out.append(make_job(title=j.get("title"), company=token, location=loc, url=j.get("jobUrl"),
                            source="ashby", posted_ts=iso_ts(j.get("publishedAt")),
                            description=j.get("descriptionPlain") or strip_html(j.get("descriptionHtml"))))
    return out


ATS_FETCHERS = {"greenhouse": fetch_greenhouse, "lever": fetch_lever, "ashby": fetch_ashby}


# ---------------------------------------------------------------- Workday (slow rotation)

def fetch_workday(site, query="", max_pages=5, since_days=7):
    """
    One Workday career site via its public search endpoint, newest first.
    site = {"company": "Example Corp", "tenant": "examplecorp", "wd": "wd1", "site": "External_Careers"}
    (all four are visible in the careers URL: https://{tenant}.{wd}.myworkdayjobs.com/{site})
    """
    base = f"https://{site['tenant']}.{site['wd']}.myworkdayjobs.com"
    out = []
    for page in range(max_pages):
        data = http_json(f"{base}/wday/cxs/{site['tenant']}/{site['site']}/jobs",
                         data={"appliedFacets": {}, "limit": 20, "offset": page * 20, "searchText": query})
        posts = data.get("jobPostings") or []
        for p in posts:
            out.append(make_job(title=p.get("title"), company=site["company"],
                                location=p.get("locationsText"),
                                url=f"{base}/en-US/{site['site']}{p.get('externalPath') or ''}",
                                source="workday", posted_ts=rel_ts(p.get("postedOn")),
                                skills=", ".join(str(b) for b in p.get("bulletFields") or [])))
        oldest = min([j["posted_ts"] for j in out[-len(posts):] if j["posted_ts"]] or [time.time()])
        if len(posts) < 20 or oldest < time.time() - since_days * 86400:
            break
        time.sleep(5)
    return out


def workday_due(sites, state, batch, now=None):
    """Pick the next `batch` sites: never scanned first, then least recently scanned, max once a day."""
    now = now or datetime.now(timezone.utc)
    last = state.get("last_scanned", {})
    due = [s for s in sites
           if not last.get(s["company"]) or datetime.fromisoformat(last[s["company"]]) < now - timedelta(hours=24)]
    due.sort(key=lambda s: last.get(s["company"], ""))
    return due[:batch]
