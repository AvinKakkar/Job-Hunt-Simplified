"""Self-checks for the ranker against the example config. Run: python tests/test_rank.py"""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "finder"))
from rank import Ranker  # noqa: E402

CFG = json.loads((ROOT / "templates" / "search-config.example.json").read_text(encoding="utf-8"))
R = Ranker(CFG)
NOW = time.time()


def job(**kw):
    base = {"title": "", "company": "Acme", "location": "Bengaluru, Karnataka, India",
            "posted_ts": NOW - 86400, "description": ""}
    base.update(kw)
    return base


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    return cond


def main():
    ok = True
    good = R.score(job(title="Product Marketing Manager",
                       description="Own go-to-market, positioning and messaging; A/B testing, "
                                   "customer segmentation, market research. D2C consumer brand."))
    ok &= check("strong match scores 70+", not good["rejected"] and good["score"] >= 70)
    ok &= check("excluded title rejected", R.score(job(title="Software Engineer"))["rejected"])
    ok &= check("other city rejected", R.score(job(title="Growth Analyst", location="Pune, Maharashtra, India"))["rejected"])
    ok &= check("bare country accepted", not R.score(job(title="Growth Analyst", location="India"))["rejected"])
    ok &= check("remote accepted", not R.score(job(title="Growth Analyst", location="Remote"))["rejected"])
    ok &= check("alias accepted", not R.score(job(title="Growth Analyst", location="KA, IN"))["rejected"])
    ok &= check("stale rejected", R.score(job(title="Growth Analyst", posted_ts=NOW - 60 * 86400))["rejected"])
    ok &= check("too senior rejected", R.score(job(title="Growth Analyst (10-15 years)"))["rejected"])
    ok &= check("below salary floor rejected", R.score(job(title="Growth Analyst", salary_max=600000))["rejected"])
    generic = R.score(job(title="Senior Analyst"))
    ok &= check("generic-only title gets no title credit", "No target title" in generic["reason"])
    demoted = R.score(job(title="Growth Analyst", description="cold calling and field sales"))
    plain = R.score(job(title="Growth Analyst"))
    ok &= check("demote terms lower the score", demoted["score"] < plain["score"])
    director = R.score(job(title="Director, Product Marketing"))
    manager = R.score(job(title="Product Marketing Manager"))
    ok &= check("title far above level scores lower", director["score"] < manager["score"])
    print("\nall passed" if ok else "\nSOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
