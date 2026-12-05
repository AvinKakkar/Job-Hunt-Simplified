# Search config reference

`workspace/search-config.json` drives `scripts/finder/hunt.py` and `scripts/finder/rank.py`.
Start from `templates/search-config.example.json`. If you rank jobs by hand in a chat
app, apply the same rules below.

## How a job is scored

**Stage 1: gates (in or out, no points).** A job is rejected if any of these hold:
1. Its title contains a term in `gates.exclude_titles` (whole words).
2. Its location contains a term in `gates.exclude_locations` (for example "remote in the us" when you can only work in India).
3. Its stated experience floor is above `gates.exp_max`, or its ceiling below
   `gates.exp_min` (from the board's field, or "3-5 years" written in the title).
4. Its location names none of `gates.locations` (name or aliases), is not remote (when
   `allow_remote` is true), and is not a bare country or "multiple locations" from
   `broad_location_terms`.
5. It was posted more than `gates.recency_days` ago.
6. It shows a salary below `gates.salary_floor` (annual, in `gates.currency`). Hidden
   salaries pass.

**Stage 2: fit (0 to 100)**, weighted by `fit.weights`:

| Factor | Default weight | How |
|---|---|---|
| title | 0.40 | Best coverage of any `fit.title_patterns` entry. Matches made only of `generic_title_words` do not count unless the whole phrase is present. A partial match made only of `weak_title_words` must appear as a phrase. Scaled by seniority gap: 2+ levels above you x0.5, 1 above x0.9, 2+ below x0.6. |
| skills | 0.25 | Distinct `fit.skills` found in title, description, and tags. `generic_skills` count half. 6 points is full marks (9 when the description is long). |
| sector | 0.15 | 40 with no `preferred_sectors` hit; 60 + 20 per hit, max 100. |
| recency | 0.10 | 100 when posted today, falling to 0 at `recency_days`. No date: 50. |
| salary | 0.10 | Hidden 50; below floor 20; floor to target 55; at target 85; 1.4x target 100. |

Then: each `fit.demote_terms` hit multiplies the total by 0.85 (floor 0.5). An
experience ask 1 year above `profile.experience_years` multiplies by 0.9; 2+ years
above, by 0.8.

**Shortlist:** new jobs with score at or above `shortlist.min_score`, at most
`shortlist.per_company` per company, at most `shortlist.max_items` in total. Order:
highest 5-point score band first and, within a band, the newest posting first (apply
early). Jobs whose company and role are already in your tracker are never queued again.

**Pipeline expiry:** pending lines in `workspace/jobs/pipeline.md` found more than
`shortlist.expire_days` days ago are marked expired on the next run, unless the line
contains the word `priority`. `0` turns expiry off.

## Fields

| Field | Meaning |
|---|---|
| `profile.experience_years` | Your years of experience, as you state them on forms. |
| `profile.my_seniority` | Your level on the `seniority.levels` ladder (0 junior ... 6 C-level). |
| `search.queries` | Job-title searches, as recruiters write titles. 8 to 25. |
| `search.locations` | Locations passed to the boards. |
| `search.country` | Indeed / Glassdoor country (for example `india`, `usa`, `uk`). |
| `search.boards` | JobSpy boards (need `pip install -r requirements.txt`, Python 3.10+): `linkedin`, `indeed`, `glassdoor`, `google`, `zip_recruiter`, `naukri`. India boards that need no installs: `foundit`, `iimjobs`, `hirist`. |
| `search.foundit_locations` | Foundit city slugs (`bangalore`, `gurgaon`, `mumbai`, `delhi`, `hyderabad`, `noida`). Default: the names in `gates.locations`, lowercased. |
| `search.hours_old` | Default freshness window per run. `--hours` overrides it. |
| `search.results_per_query` | Per query, per location, per board. Keep it modest. |
| `search.pause_seconds` | Pause between board requests. Raise it if you see 429s. |
| `search.ats_companies` | `{"greenhouse": [tokens], "lever": [...], "ashby": [...]}`. The token is the company's name in its careers URL (`boards.greenhouse.io/<token>`, `jobs.lever.co/<token>`, `jobs.ashbyhq.com/<token>`). |
| `search.workday.enabled` | `false` by default. Workday career sites are scanned only when this is `true` (or with `--workday`). |
| `search.workday.sites` | Each: `company`, `tenant`, `wd`, `site`, read from the careers URL `https://<tenant>.<wd>.myworkdayjobs.com/<site>`. |
| `search.workday.per_run` | Sites scanned per run (default 5). Each site at most once a day, never-scanned sites first. |
| `search.workday.pause_seconds` | Wait between sites (default 60). One site at a time. |
| `search.workday.max_pages` | Pages of 20 postings per site (default 5), newest first; stops at postings older than 7 days. A rate limit or "verify you are human" page pauses all Workday scanning for 48 hours. |
| `search.manual_check` | Career pages to check by hand. |
| `gates.locations` | Each: `name`, `aliases` (city spellings, matched anywhere), `state_aliases` (state or region names and codes, matched only as the first part of the location, so "Pune, Maharashtra" does not pass for Mumbai). |
| `gates.allow_remote`, `gates.remote_terms` | Whether remote jobs pass the location gate, and the words that mark a posting as remote ("remote", "work from home"). `exclude_locations` still applies, so "Remote in the US" can be kept out. |
| `gates.broad_location_terms` | Location text that passes as "anywhere in my country" ("india", "pan india", "multiple locations"). |
| `gates.*` | See stage 1. |
| `fit.*` | See stage 2. `salary_target` is your expected annual pay. |
| `seniority.levels` | Title word to level. The highest level word in a title wins; a junior word (level 0) overrides. |
| `seniority.generic_title_words` | Words that carry no signal alone ("senior", "analyst"). |
| `seniority.weak_title_words` | Signal only as part of a phrase ("business", "growth"). |
| `shortlist.min_score`, `per_company`, `max_items`, `expire_days` | See Shortlist and Pipeline expiry above. |

## Tuning tips
- Good jobs rejected as "outside target locations": add the board's spelling to
  `aliases` (Indeed uses "KA, IN" style codes).
- Wrong job family scoring high: add its title words to `exclude_titles`, or remove the
  pattern that let it in.
- Right title, wrong work (for example "strategy" roles that are really staffing maths):
  add the giveaway description words to `demote_terms`.
- Everything scores about the same: your `skills` list is too generic. Use the specific
  phrases from postings you would apply to.
