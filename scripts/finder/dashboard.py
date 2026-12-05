"""
Build a self-contained HTML dashboard of every job the finder has seen.
Open it in any browser; no server, no install.

  python scripts/finder/dashboard.py              # writes workspace/jobs/dashboard.html and opens it
  python scripts/finder/dashboard.py --no-open

Filters: score range, source, text search, posted within N days, hide rejected, hide
opened. Click "Open" to view a posting; opened jobs are remembered in your browser.
"""

import argparse
import json
import sqlite3
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console, workspace  # noqa: E402

JOBS = workspace() / "jobs"

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Job Finder</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial,Helvetica,sans-serif;margin:0;color:#111;background:#f6f7f9}
header{background:#1B3A5C;color:#fff;padding:12px 20px}h1{margin:0;font-size:20px}
.bar{display:flex;flex-wrap:wrap;gap:12px;align-items:center;padding:12px 20px;background:#fff;border-bottom:1px solid #ddd;position:sticky;top:0}
.bar label{font-size:13px}input,select{font-size:13px;padding:4px}
table{border-collapse:collapse;width:100%;background:#fff}th,td{padding:7px 10px;border-bottom:1px solid #eee;font-size:13px;text-align:left;vertical-align:top}
th{cursor:pointer;background:#fafafa;position:sticky;top:57px}tr.opened td{color:#1b7f3b}tr.rej td{color:#999}
.why{color:#555;font-size:12px}a.btn{background:#1B3A5C;color:#fff;padding:3px 8px;border-radius:3px;text-decoration:none}
#count{font-size:13px;color:#555}
</style></head><body>
<header><h1>Job Finder</h1></header>
<div class="bar">
 <label>Min score <input id="min" type="number" value="60" style="width:60px"></label>
 <label>Posted within <select id="days"><option value="0">any time</option><option>1</option><option>3</option><option selected>7</option><option>14</option><option>30</option></select> days</label>
 <label>Source <select id="src"><option value="">all</option></select></label>
 <label>Search <input id="q" placeholder="title or company"></label>
 <label><input id="hideRej" type="checkbox" checked> hide rejected</label>
 <label><input id="hideOpen" type="checkbox"> hide opened</label>
 <span id="count"></span>
</div>
<table><thead><tr><th data-k="score">Score</th><th data-k="posted_ts">Posted</th><th data-k="title">Title</th><th data-k="company">Company</th><th data-k="location">Location</th><th data-k="source">Source</th><th></th></tr></thead><tbody id="rows"></tbody></table>
<script>
const JOBS = __DATA__;
const opened = JSON.parse(localStorage.getItem("opened") || "{}");
let sortKey = "score", asc = false;
const $ = id => document.getElementById(id);
[...new Set(JOBS.map(j => j.source))].sort().forEach(s => $("src").add(new Option(s, s)));
function esc(s){return String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function render(){
  const min = +$("min").value || 0, days = +$("days").value, src = $("src").value, q = $("q").value.toLowerCase();
  const cutoff = days ? Date.now()/1000 - days*86400 : 0;
  const rows = JOBS.filter(j => (j.score >= min || (!$("hideRej").checked && j.rejected))
    && (!$("hideRej").checked || !j.rejected) && (!days || (j.posted_ts || 0) >= cutoff)
    && (!src || j.source === src) && (!$("hideOpen").checked || !opened[j.id])
    && (!q || (j.title + " " + j.company).toLowerCase().includes(q)))
    .sort((a, b) => { const x = a[sortKey] ?? "", y = b[sortKey] ?? ""; return (x > y ? 1 : x < y ? -1 : 0) * (asc ? 1 : -1); });
  $("count").textContent = rows.length + " of " + JOBS.length + " jobs";
  $("rows").innerHTML = rows.map(j => `<tr class="${opened[j.id] ? "opened" : ""} ${j.rejected ? "rej" : ""}">
    <td>${j.rejected ? "-" : j.score}</td><td>${j.posted_ts ? new Date(j.posted_ts*1000).toISOString().slice(0,10) : "?"}</td>
    <td><b>${esc(j.title)}</b><div class="why">${esc(j.reason)}</div></td><td>${esc(j.company)}</td>
    <td>${esc(j.location)}</td><td>${esc(j.source)}</td>
    <td><a class="btn" href="${/^https?:[/][/]/i.test(j.url || "") ? esc(j.url) : "#"}" target="_blank" rel="noopener" data-id="${j.id}">Open</a>${opened[j.id] ? "<div class='why'>opened " + opened[j.id] + "</div>" : ""}</td></tr>`).join("");
}
document.addEventListener("click", e => {
  const a = e.target.closest("a.btn"); if (a) { opened[a.dataset.id] = new Date().toISOString().slice(0,10); localStorage.setItem("opened", JSON.stringify(opened)); setTimeout(render, 50); }
  const th = e.target.closest("th[data-k]"); if (th) { asc = sortKey === th.dataset.k ? !asc : false; sortKey = th.dataset.k; render(); }
});
["min","days","src","q","hideRej","hideOpen"].forEach(id => $(id).addEventListener("input", render));
render();
</script></body></html>"""


def main():
    safe_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    db_path = JOBS / "jobs.db"
    if not db_path.exists():
        raise SystemExit("No jobs yet. Run scripts/finder/hunt.py first.")
    db = sqlite3.connect(db_path)
    rows = db.execute("SELECT id,title,company,location,url,source,posted_ts,score,rejected,reason FROM jobs").fetchall()
    db.close()
    keys = ["id", "title", "company", "location", "url", "source", "posted_ts", "score", "rejected", "reason"]
    jobs = [dict(zip(keys, r)) for r in rows]
    data = json.dumps(jobs, ensure_ascii=False).replace("</", "<\\/")
    out = JOBS / "dashboard.html"
    out.write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
    print(f"Dashboard: {out} ({len(jobs)} jobs)")
    if not a.no_open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
