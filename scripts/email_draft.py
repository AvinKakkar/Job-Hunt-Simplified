"""
Create an application email as an UNSENT draft file (.eml) with the CV attached, and
optionally open it in your mail app for review. It never sends anything: you check the
draft and click Send yourself. No passwords, no mail-server login.

  python scripts/email_draft.py --to recruiter@company.com \
      --subject "Application: Strategy Analyst | Jane Doe" \
      --body-file workspace/drafts/012-acme-body.txt \
      --attach "workspace/cvs/to-send/Jane Doe_Strategy Analyst_Acme.pdf"

Options: --to (repeatable, required) --cc (repeatable) --from --subject --body-file
         --attach (repeatable) --out PATH --open --allow-no-attach

Opening the .eml:
  - Outlook (Windows, classic and new): opens as an editable draft (the X-Unsent header).
  - Thunderbird: opens the message; use "Edit as New Message".
  - Apple Mail: opens read-only; use Message > Send Again to get an editable copy.
  - Gmail web cannot open .eml files: copy the subject and body, attach the CV by hand.

Recipients must come from the job posting or from the user. Never a guessed address.
"""

import argparse
import mimetypes
import os
import re
import subprocess
import sys
from datetime import datetime
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from workspace_dir import safe_console, workspace  # noqa: E402

EMAIL_RE = re.compile(r"^[^\s@<>,;\"]+@[^\s@<>,;\"]+\.[^\s@<>,;\"]+$")
MAX_BYTES = 20 * 1024 * 1024


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "draft"


def open_file(path):
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa: S606 (opens with the default mail app)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(path)], check=False)
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def main():
    safe_console()
    ap = argparse.ArgumentParser(description="Write an unsent .eml draft. Never sends.")
    ap.add_argument("--to", action="append", required=True)
    ap.add_argument("--cc", action="append", default=[])
    ap.add_argument("--from", dest="sender", default="")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--body-file", required=True)
    ap.add_argument("--attach", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--open", action="store_true", help="open the draft in the default mail app")
    ap.add_argument("--allow-no-attach", action="store_true")
    a = ap.parse_args()

    for addr in a.to + a.cc + ([a.sender] if a.sender else []):
        if not EMAIL_RE.match(addr):
            sys.exit(f"Not a valid email address: {addr}")
    if not a.attach and not a.allow_no_attach:
        sys.exit("No attachment. Add --attach your CV, or pass --allow-no-attach.")
    body = Path(a.body_file).read_text(encoding="utf-8-sig").strip() + "\n"

    msg = EmailMessage()
    msg["To"] = ", ".join(a.to)
    if a.cc:
        msg["Cc"] = ", ".join(a.cc)
    if a.sender:
        msg["From"] = a.sender
    msg["Subject"] = a.subject
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    msg["X-Unsent"] = "1"  # Outlook opens this as an editable, unsent draft
    msg.set_content(body)

    for p in a.attach:
        path = Path(p)
        if not path.exists():
            sys.exit(f"Attachment not found: {p}")
        if path.stat().st_size > MAX_BYTES:
            sys.exit(f"Attachment over 20 MB: {p}")
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        main_t, sub_t = ctype.split("/", 1)
        msg.add_attachment(path.read_bytes(), maintype=main_t, subtype=sub_t, filename=path.name)

    out = Path(a.out) if a.out else workspace() / "drafts" / (
        f"{datetime.now():%Y%m%d-%H%M}-{slug(a.subject)}.eml")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(bytes(msg))
    print(f"Draft written (NOT sent): {out}")
    print(f"  To: {msg['To']}  Subject: {a.subject}  Attachments: {', '.join(Path(p).name for p in a.attach) or 'none'}")
    if a.open:
        open_file(out)
        print("  Opened in your mail app. Review it, then click Send yourself.")


if __name__ == "__main__":
    main()
