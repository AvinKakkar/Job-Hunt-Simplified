"""
Render a CV payload (JSON) to a plain, single-column, ATS-friendly HTML file, and to PDF
when a browser engine is available. Standard library only.

  python scripts/cv/build_cv.py workspace/cvs/012-acme-analyst.json
  python scripts/cv/build_cv.py my.json --out my.html --no-pdf

PDF engines tried, in order:
  1. Playwright for Python (pip install playwright; playwright install chromium)
  2. Chrome or Edge installed on this machine (headless --print-to-pdf)
If neither is found, open the HTML in a browser and Print > Save as PDF.
"""

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workspace_dir import safe_console  # noqa: E402

# Matches the author's plain ATS template: one column, Arial, black body text, one accent
# colour for section headers, no letter-spacing or ligatures (they make PDF text
# extractors split words, so an ATS misreads keywords), no tables, boxes, or icons.
ACCENT = "#1B3A5C"  # navy; override with "accent_color" in the payload

CSS = """
@page { size: A4; margin: 0.45in; }
* { margin: 0; padding: 0; box-sizing: border-box; font-variant-ligatures: none;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: Arial, "Liberation Sans", Helvetica, sans-serif; font-size: 9.5pt;
       line-height: 1.25; color: #000; background: #fff; }
a { color: #000; text-decoration: none; }
.header { text-align: center; margin-bottom: 7pt; break-inside: avoid; }
h1 { font-size: 18pt; font-weight: 700; line-height: 1.15; }
.headline { font-size: 10pt; font-weight: 700; margin-top: 2pt; }
.contact { margin-top: 3pt; }
.section { margin-bottom: 7pt; }
h2 { font-size: 10.5pt; font-weight: 700; text-transform: uppercase; color: ACCENT;
     border-bottom: 0.75pt solid ACCENT; padding-bottom: 1pt; margin-bottom: 4pt;
     break-after: avoid; }
.skill { margin-bottom: 1.5pt; break-inside: avoid; }
.job { margin-bottom: 6pt; }
.job-head { break-after: avoid; }
.job ul, .projects ul { padding-left: 13pt; margin-top: 2pt; }
li { margin-bottom: 1.5pt; }
.edu { margin-bottom: 2pt; break-inside: avoid; }
"""


def e(text):
    return html.escape(str(text or ""))


def section(title, body):
    return f"<div class='section'><h2>{title}</h2>{body}</div>"


def render(cv):
    c = cv.get("contact", {})
    bits = []
    if c.get("phone"):
        bits.append(f"<a href='tel:{e(c['phone'])}'>{e(c['phone'])}</a>")
    if c.get("email"):
        bits.append(f"<a href='mailto:{e(c['email'])}'>{e(c['email'])}</a>")
    for k in ("linkedin", "portfolio"):
        if c.get(k):
            url = c[k] if str(c[k]).startswith("http") else "https://" + str(c[k])
            bits.append(f"<a href='{e(url)}'>{e(c[k])}</a>")
    if c.get("location"):
        bits.append(f"<span>{e(c['location'])}</span>")

    head = f"<div class='header'><h1>{e(cv['name'])}</h1>"
    if cv.get("headline"):
        head += f"<div class='headline'>{e(cv['headline'])}</div>"
    head += f"<div class='contact'>{' | '.join(bits)}</div></div>"
    parts = [head]

    if cv.get("summary"):
        parts.append(section("Professional Summary", f"<p>{e(cv['summary'])}</p>"))
    if cv.get("skills"):
        parts.append(section("Key Skills", "".join(
            f"<div class='skill'><b>{e(s['category'])}:</b> {e(s['items'])}</div>" for s in cv["skills"])))
    if cv.get("experience"):
        jobs = []
        for r in cv["experience"]:
            # Heading line: Company | Role | Location | Dates
            line = " | ".join(x for x in [f"<b>{e(r['company'])}</b>", f"<b>{e(r['title'])}</b>",
                                          e(r.get("location")), e(r.get("dates"))] if x)
            bullets = "".join(f"<li>{e(b)}</li>" for b in r.get("bullets", []))
            jobs.append(f"<div class='job'><div class='job-head'>{line}</div><ul>{bullets}</ul></div>")
        parts.append(section("Professional Experience", "".join(jobs)))
    if cv.get("projects"):
        parts.append(section("Projects", "<div class='projects'><ul>" + "".join(
            f"<li><b>{e(p['name'])}:</b> {e(p.get('description'))}</li>" for p in cv["projects"]) + "</ul></div>"))
    if cv.get("education"):
        # Degree | Institution | Dates
        parts.append(section("Education", "".join(
            "<div class='edu'>" + " | ".join(x for x in [f"<b>{e(ed['degree'])}</b>", e(ed['institution']),
                                                         e(ed.get('dates')), e(ed.get('note'))] if x) + "</div>"
            for ed in cv["education"])))
    if cv.get("certifications"):
        parts.append(section("Certifications", "<p>" + "; ".join(e(x) for x in cv["certifications"]) + "</p>"))

    css = CSS.replace("ACCENT", cv.get("accent_color") or ACCENT)
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{e(cv['name'])} CV</title><style>{css}</style></head><body>"
            + "\n".join(parts) + "</body></html>")

def find_browser():
    names = ["chrome", "google-chrome", "chromium", "chromium-browser", "msedge"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    return next((p for p in candidates if os.path.exists(p)), None)


def to_pdf(html_path, pdf_path):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page()
            page.goto(Path(html_path).resolve().as_uri())
            page.pdf(path=str(pdf_path), format="A4", prefer_css_page_size=True)
            b.close()
        return "playwright"
    except Exception:
        pass
    browser = find_browser()
    if not browser:
        return None
    subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={Path(pdf_path).resolve()}", Path(html_path).resolve().as_uri()],
                   check=False, capture_output=True, timeout=120)
    return Path(browser).stem if Path(pdf_path).exists() else None


def page_count(pdf_path):
    data = Path(pdf_path).read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def main():
    safe_console()
    ap = argparse.ArgumentParser(description="CV JSON -> HTML (+ PDF).")
    ap.add_argument("payload")
    ap.add_argument("--out", help="HTML path (default: next to the JSON)")
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()

    src = Path(a.payload)
    cv = json.loads(src.read_text(encoding="utf-8-sig"))
    out = Path(a.out) if a.out else src.with_suffix(".html")
    out.write_text(render(cv), encoding="utf-8")
    print(f"HTML: {out}")
    if a.no_pdf:
        return

    pdf = out.with_suffix(".pdf")
    engine = to_pdf(out, pdf)
    if not engine:
        print("No PDF engine found. Open the HTML in a browser and Print > Save as PDF.")
        return
    pages = page_count(pdf)
    print(f"PDF:  {pdf} ({pages} page{'s' if pages != 1 else ''}, via {engine})")
    if pages > 1:
        print("  ! Over one page: cut the least relevant bullets, then rebuild.")
    if cv.get("send_as"):
        dest = src.parent / "to-send" / cv["send_as"]
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(pdf, dest)
        print(f"Send copy: {dest}")


if __name__ == "__main__":
    sys.exit(main())
