# Using the skills in ChatGPT, Gemini, or Claude.ai

Chat apps cannot read this repo's folders or run its scripts, so you give them one
bundled file and keep your workspace files yourself.

## 1. Build the bundle
```bash
python scripts/build_bundle.py
```
This writes `dist/job-hunt-instructions.md` (short) and `dist/job-hunt-bundle.md`
(everything: rules, skills, question bank, templates).

## 2. Set up an assistant

**ChatGPT (Custom GPT):** Explore GPTs > Create > Configure. Paste
`job-hunt-instructions.md` into Instructions. Upload `job-hunt-bundle.md` under
Knowledge. Turn on web browsing if you want it to read job links.

**Gemini (Gem):** Gems > New Gem. Paste the instructions; add the bundle as a file.

**Claude.ai (Project):** New Project. Paste the instructions into project
instructions; add the bundle to project knowledge.

No custom assistants on your plan? Start each chat by uploading both files and saying
"Follow job-hunt-instructions.md".

## 3. Keep your workspace
The assistant writes each file (Professional Bible, Search Brief, Positioning, Search
Config, Answer Bank, reports, tracker) as a code block. Save each to a folder on your
computer with the file name it gives. In later chats, upload the ones the task needs:

| Task | Upload |
|---|---|
| Build or update the Bible | the Bible (if started), old CVs, LinkedIn PDF |
| Evaluate a job | Bible, Search Brief, Positioning |
| Tailor a CV | Bible, Positioning, the job's report |
| Fill a form / draft an email | Bible, Search Brief, Answer Bank, report |
| Follow-ups / weekly review | Tracker (CSV) |

Tip: in a Project or Gem, add your finished Bible, Search Brief, and Positioning to
the knowledge as well, so you do not upload them every time. Update them there when
they change.

## 4. Finding jobs without scripts
- Set up job alerts (last 24 hours, your titles and cities) on 2 or 3 boards, and paste
  a day's alerts into the chat.
- Paste a job board's results page text, or individual postings.
- With browsing on, ask it to search specific boards or company career pages.
The assistant ranks them with the same rules as the script.

## 5. What the assistant will not do
Submit applications, send emails, sign in, or solve CAPTCHAs. It prepares everything;
you click.
