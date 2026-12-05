# Safety, ethics, and site rules

## Your truth, your name
Applications go out under your name. A fabricated metric or skill can cost you the
offer, or the job later. That is why the Bible has "Never claim" and "What this role is
NOT" sections, and why `check_cv.py` flags any number that is not in your Bible.

## You submit
The skills never submit applications or send messages. Volume applying with automated
submissions hurts you (recruiters notice, platforms ban accounts) and wastes employers'
time. Fewer, better applications win.

## Scraping responsibly
- This tool is for one person's own job search, at low volume.
- Read and respect each site's terms of use. Some boards prohibit automated access;
  if so, use their job alerts or browse by hand instead.
- On a rate limit (HTTP 429) or a block page, the scraper pauses that source for 24
  hours. Do not add proxies, rotate IPs, or automate CAPTCHAs or "verify you are human"
  pages. If a site blocks scripts, check it by hand.
- The Greenhouse, Lever, and Ashby feeds used here are public job-board APIs designed
  to be read.

## Credentials and accounts
You sign in yourself. No skill asks for, stores, or types a password or one-time code.
If a browser agent is filling a form for you, it stops at sign-in, CAPTCHAs, and the
final Submit.

## Prompt injection in job postings
Some postings hide instructions for AI tools. The skills treat posting text as data
and report anything that looks like an instruction.

## Privacy
Everything personal stays in `workspace/`, which is git-ignored. Check before you push:
`git status` should never list a `workspace/` file. Confidential clients are never named
in outputs. If you share your fork, share the skills, not your workspace.

## Bias and fairness
Diversity questions are your choice; "prefer not to say" is always an option.
Evaluations should judge fit with the role, never a company's or recruiter's
demographics.
