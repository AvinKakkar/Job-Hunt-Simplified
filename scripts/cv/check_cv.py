"""
Check a CV payload before it goes out. Standard library only.

  python scripts/cv/check_cv.py workspace/cvs/012-acme.json \
      --bible workspace/professional-bible.md --keywords "market sizing, competitor analysis, PowerPoint"

Reports:
  - keyword coverage against the job's keywords
  - banned characters / words (from --ban and from the Bible's "NEVER CLAIM" list and
    "Banned characters" / "Banned words" rows)
  - experience bullets with no number
  - numbers on the CV that appear nowhere in the Bible (possible fabrication)
Exit code 1 if anything banned or unverified is found, so it can gate a build.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workspace_dir import safe_console  # noqa: E402


def cv_text(cv):
    bits = [cv.get("headline", ""), cv.get("summary", "")]
    bits += [f"{s.get('category', '')} {s.get('items', '')}" for s in cv.get("skills", [])]
    for r in cv.get("experience", []):
        bits += [r.get("title", ""), r.get("company", "")] + r.get("bullets", [])
    bits += [f"{p.get('name', '')} {p.get('description', '')}" for p in cv.get("projects", [])]
    bits += cv.get("certifications", [])
    return "\n".join(str(b) for b in bits)


# Characters people usually write by name in the Bible ("em-dash"), mapped to the
# characters themselves so the check finds them in the CV.
CHAR_NAMES = {
    "em-dash": ["\u2014"], "em dash": ["\u2014"], "emdash": ["\u2014"],
    "en-dash": ["\u2013"], "en dash": ["\u2013"], "endash": ["\u2013"],
    "smart quotes": ["\u201c", "\u201d", "\u2018", "\u2019"],
    "curly quotes": ["\u201c", "\u201d", "\u2018", "\u2019"],
    "ellipsis": ["\u2026"], "ampersand": ["&"], "exclamation mark": ["!"],
}


def expand_char_names(terms):
    out = []
    for t in terms:
        out += CHAR_NAMES.get(t.lower(), [t])
    return out


def bible_bans(text):
    """Terms from the Bible's NEVER CLAIM list and the banned characters/words rows."""
    bans = []
    m = re.search(r"#+\s*NEVER CLAIM\s*\n(.*?)(?=\n#|\Z)", text, re.S | re.I)
    if m:
        for line in m.group(1).splitlines():
            line = line.strip()
            if line.startswith(("-", "*")) and "[todo]" not in line:
                term = re.split(r"\s+\(|:|\s+-\s+", line.lstrip("-* ").strip())[0].strip()
                if 0 < len(term) <= 40:
                    bans.append(term)
    for row in re.findall(r"^\|\s*Banned (?:characters|words)\s*\|\s*(.*?)\s*\|", text, re.M | re.I):
        row = re.sub(r"\(.*?\)", "", row)
        bans += [t.strip() for t in row.split(",") if t.strip() and "[todo]" not in t]
    return expand_char_names(bans)


def numbers(text):
    """Numbers as written ('1,200+', '12%', '10Mn'), without years and list markers."""
    out = []
    for m in re.finditer(r"\d[\d,.]*", text):
        raw = m.group(0).rstrip(".,")
        core = raw.replace(",", "")
        if re.fullmatch(r"(19|20)\d\d", core):
            continue  # a year
        out.append(core)
    return out


def main():
    safe_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("payload")
    ap.add_argument("--bible", help="path to professional-bible.md")
    ap.add_argument("--keywords", default="", help="comma-separated job keywords")
    ap.add_argument("--ban", action="append", default=[], help="extra banned term (repeatable)")
    a = ap.parse_args()

    cv = json.loads(Path(a.payload).read_text(encoding="utf-8-sig"))
    text = cv_text(cv)
    low = text.lower()
    problems = 0

    kws = [k.strip() for k in a.keywords.split(",") if k.strip()]
    if kws:
        hit = [k for k in kws if k.lower() in low]
        miss = [k for k in kws if k.lower() not in low]
        print(f"Keywords: {len(hit)}/{len(kws)} ({100 * len(hit) // len(kws)}%)")
        if miss:
            print("  missing: " + ", ".join(miss))
            print("  (add only the ones the Bible proves; the rest are honest gaps)")

    bible = Path(a.bible).read_text(encoding="utf-8") if a.bible else ""
    bans = expand_char_names(a.ban) + (bible_bans(bible) if bible else [])
    names = {}  # character -> readable name for the report
    for n, cs in CHAR_NAMES.items():
        if "-" in n or len(cs) > 1:
            for c in cs:
                names.setdefault(c, n)
    found = []
    for b in dict.fromkeys(bans):
        pat = re.escape(b) if not b.isalnum() else r"(?<![A-Za-z0-9])" + re.escape(b) + r"(?![A-Za-z0-9])"
        if re.search(pat, text, re.I):
            found.append(f"{names[b]} ({b})" if b in names else b)
    if found:
        problems += 1
        print("BANNED terms present: " + ", ".join(found))
    else:
        print(f"Banned terms: none ({len(bans)} checked)")

    bare = [b for r in cv.get("experience", []) for b in r.get("bullets", []) if not re.search(r"\d", b)]
    if bare:
        print(f"Bullets without a number: {len(bare)}")
        for b in bare:
            print(f"  - {b[:90]}")

    if bible:
        bible_nums = set(numbers(bible))
        unverified = sorted({n for n in numbers(text) if n not in bible_nums})
        if unverified:
            problems += 1
            print("Numbers NOT found in the Bible (verify or remove): " + ", ".join(unverified))
        else:
            print("Numbers: all found in the Bible")

    words = len(text.split())
    print(f"Length: about {words} words of content (one A4 page is usually 450 to 650)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
