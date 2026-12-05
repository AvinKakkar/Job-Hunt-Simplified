# Beginner's Guide: your AI job search, step by step

**No coding needed.** If you can use ChatGPT, Gemini, or Claude, and save a file on your
computer, you can use this. This guide walks you through every click.

**Time needed:**
- Setup: 2 to 4 hours in total, split over a few days (most of it is talking about your
  career with the AI, which is time well spent).
- After that: 30 to 60 minutes a day while you are actively searching.

---

## Contents
- Part 1: What this does, in plain words
- Part 2: Pick your path
- Part 3: Path A, the easiest, in ChatGPT, Gemini, or Claude (no installs)
- Part 4: Your first week, day by day
- Part 5: Path B, automatic job finding (optional, a few installs)
- Part 6: Everyday prompts you can copy
- Part 7: Good habits
- Part 8: Troubleshooting
- Part 9: Words you will see

---

## Part 1: What this does, in plain words

Think of it as hiring a careful career coach who works inside your AI chat app.

1. **It interviews you** about your whole career and writes your **Professional Bible**:
   one document with every job, project, number, and skill you have, checked by you.
   This is the only place it is allowed to take facts from, so it never makes things up.
2. **It asks why you want to switch** and what you want next (roles, cities, salary,
   deal-breakers), and writes your **Search Brief**.
3. **It plans how to present you** for each kind of job (your **Positioning**).
4. **It finds jobs** (you paste them in, or a small program fetches them for you).
5. **It scores each job** from 1 to 5 and tells you honestly which are worth applying to.
6. **It writes a tailored one-page CV** for each good job, and checks it.
7. **It prepares your application**: form answers, an email to the recruiter, a cover
   note. **You** press Submit or Send; it never does.
8. **It tracks everything**, reminds you about follow-ups, and **prepares you for
   interviews**.

---

## Part 2: Pick your path

| | Path A: chat app only | Path B: chat app + job finder |
|---|---|---|
| Installs | Nothing | Python (free, 5 minutes) |
| How jobs are found | You paste job posts or job-alert emails into the chat | A program fetches new jobs from LinkedIn, Indeed, Google Jobs, Naukri, and company sites, then ranks them |
| Best for | Everyone; start here | When you want new jobs found for you every day |

**Start with Path A.** You can add Path B any time later; nothing is lost.

---

## Part 3: Path A, step by step

### Step 1: Download the files (2 minutes)
1. Open this project's page on GitHub: https://github.com/AvinKakkar/Job-Hunt-Simplified
2. Click the green **Code** button, then **Download ZIP**.
3. Find the ZIP in your Downloads folder. Right-click it and choose **Extract All**
   (Windows) or double-click it (Mac).
4. The extracted folder is called `Job-Hunt-Simplified-main`. Rename it to `Job-Hunt-Simplified` and move it
   somewhere easy, like `Documents`.
5. Inside it there is a folder called **`workspace`**. This is where you will keep
   your own files. (Keep it private. It is set up so it never gets uploaded to GitHub.)

You only need two files from the download, both in the `dist` folder:
- `job-hunt-instructions.md` (short instructions for the AI)
- `job-hunt-bundle.md` (the full playbook)

### Step 2: Set up your AI assistant (5 minutes)
Pick the app you already use. A paid plan works best (longer memory, file uploads,
web browsing), but free plans can work with the "no custom assistant" option.

**ChatGPT (Plus or higher): make a Custom GPT**
1. Go to chatgpt.com. In the left sidebar click **GPTs**, then **+ Create**.
2. Click the **Configure** tab.
3. Name: `My Job Hunt Coach`.
4. Open `job-hunt-instructions.md` (right-click > Open with > Notepad or TextEdit),
   select all, copy, and paste it into the **Instructions** box.
5. Under **Knowledge**, click **Upload files** and choose `job-hunt-bundle.md`.
6. Under Capabilities, tick **Web Search** (lets it read job links).
7. Click **Create** (top right), choose **Only me**, and save.

**Google Gemini (Advanced): make a Gem**
1. Go to gemini.google.com. Click **Gem manager** (or **Explore Gems**), then **New Gem**.
2. Name: `My Job Hunt Coach`.
3. Paste the contents of `job-hunt-instructions.md` into **Instructions**.
4. Add `job-hunt-bundle.md` as a knowledge file.
5. Save.

**Claude (Pro or higher): make a Project**
1. Go to claude.ai. Click **Projects**, then **Create project**.
2. Name: `My Job Hunt Coach`.
3. Click **Set project instructions** and paste `job-hunt-instructions.md`.
4. Under **Project knowledge**, add `job-hunt-bundle.md`.

**No custom assistant on your plan?** Start every new chat by attaching both files and
typing: `Follow job-hunt-instructions.md. Start my job hunt.`

### Step 3: Gather your material (10 minutes, before the first chat)
The more you give, the fewer questions you will be asked. Collect any of:
- Your current CV and any older CVs
- Your LinkedIn profile as a PDF (on LinkedIn: your profile > **More** > **Save to PDF**)
- Appraisal or review comments, award or promotion emails
- Project summaries, case studies, portfolio links

### Step 4: Start (the first session)
Open your assistant and type:

```
Start my job hunt. I'm attaching my CV and LinkedIn PDF.
```

Attach the files. The coach will read them and start the interview.

### Step 5: Save every file it gives you (this matters)
Whenever the coach writes a file, it shows it in a grey box with a file name above it,
such as `professional-bible.md`. To save it:
1. Click the **copy** icon on the grey box.
2. Open Notepad (Windows) or TextEdit (Mac; first choose Format > **Make Plain Text**).
3. Paste, then **Save As** into your `workspace` folder with exactly that name.
   On Windows, set "Save as type" to **All files** so it does not add `.txt`.

When a file is updated later, save over the old one.

**Tip for Projects and Gems:** once your Bible, Search Brief, and Positioning are
finished, also upload them to the assistant's knowledge, so you do not have to attach
them in every chat. Replace them there when they change.

---

## Part 4: Your first week, day by day

### Day 1 (60 to 90 min): the Professional Bible, part 1
Say: `Start my job hunt` (with your CV attached).
The coach asks 3 to 6 questions at a time about your details, education, and your most
recent job. Answer in your own words; rough is fine.

**What makes a great Bible:**
- **Numbers.** "Improved reporting" is weak. "Cut weekly reporting from 6 hours to 1"
  is strong. If you do not know a number, say so; the coach will help you estimate
  honestly and mark it as an estimate.
- **Honesty about your role.** Say "I contributed" if you did not lead. The coach will
  write it that way, and it protects you in interviews.
- **Boundaries.** When asked "what is this role NOT?", say what people wrongly assume
  (for example "I did not manage people"). This stops the AI from overselling you.
- **Confidential clients.** Tell the coach which client names must never appear.

Save `professional-bible.md` before you stop. You can stop any time.

### Day 2 (60 to 90 min): the Bible, part 2
Attach your saved Bible and say: `Continue my Professional Bible.`
Cover your older jobs, skills, projects, and your writing rules (for example, words you
never want used). At the end, the coach reads it all back. Correct anything wrong.
When everything is right, say `Yes, it's verified.` Save it.

### Day 3 (30 to 45 min): why you're switching
Attach the Bible and say: `Next step: my motivation and search brief.`
Be candid. It asks what is pushing you out, what you want, your target roles,
industries, cities, current and expected salary, notice period, and deal-breakers.
It also writes a polite, interview-safe answer to "why are you leaving?". Save
`search-brief.md`.

### Day 4 (30 min): positioning and answer bank
Attach the Bible and brief. Say: `Next step: positioning.`
Then: `Now build my answer bank.` (The answer bank is the standard answers for job
application forms, like your notice period and expected salary, written once and
confirmed by you.) Save `positioning.md` and `answer-bank.md`.

### Day 5 onward: the daily loop (30 to 60 min a day)
1. **Find jobs.** Set up job alerts (see below), then paste the day's alerts or job
   posts into the chat: `Here are today's jobs. Rank them.`
2. **Evaluate.** `Evaluate the top 5.` Each gets a score from 1 to 5. **Apply only to
   4.0 and above** unless you have a strong reason.
3. **CV.** `Make my CV for job #2.` See "Getting your CV as a PDF" below.
4. **Apply.** `Help me apply to job #2.` Paste the form's questions; you get answers
   to copy. For email applications you get two versions of the email to choose from.
5. **Track.** After you submit, say `I applied to #2.` The coach updates your tracker
   (save `tracker.csv`; it opens in Excel or Google Sheets).
6. **Follow up.** Once or twice a week: `What follow-ups are due?`

**Setting up job alerts (your free job feed):**
- **LinkedIn:** search a job title, filter by location and **Date posted: Past 24
  hours**, then switch on **Set alert**.
- **Naukri / Indeed / Glassdoor / Foundit:** search, filter, then **Create job alert**.
- Use 2 or 3 boards and your top 3 to 5 job titles. Each morning, copy the alert
  emails into the chat.

**Getting your CV as a PDF (no coding):**
1. The coach gives you a Markdown CV (and a JSON version for Path B).
2. Easiest: open Google Docs, create a blank document, and paste. Use a plain style:
   Arial, 10 pt, one column, no tables or text boxes. Headings in one dark colour.
3. **File > Download > PDF.** Check it is **one page**. If it is longer, ask the coach:
   `Trim this to one page.`
4. Name the file the way your Bible says (for example `Jane Doe_Analyst_Acme.pdf`).

When an interview comes: `I have an interview with Acme on Friday. Prepare me.` Ask for
a mock interview too: `Run a mock interview.`

---

## Part 5: Path B, automatic job finding (optional)

This adds a small program that fetches new jobs for you and ranks them, so you do not
have to paste anything. You still use your chat assistant for everything else. Or use
an AI app that can open your folder (Part 5b) and it does even more for you.

### Step 1: Install Python (one time, 5 minutes)
**Windows**
1. Open the **Microsoft Store**, search **Python 3.12** (or newer), click **Get**.
   Or download it from python.org; when installing, **tick "Add python.exe to PATH"**.
2. Check: press the Windows key, type `cmd`, press Enter, type `python --version` and
   press Enter. You should see a version number.

**Mac**
1. Download Python from python.org (the yellow Download button) and run the installer.
2. Open **Applications**, then the **Python 3.x** folder, and double-click
   **Install Certificates.command**. Without this one step, Python cannot open secure
   websites and the job finder fetches nothing.
3. Check: open **Terminal** (Spotlight: type Terminal), type `python3 --version`.

### Step 2: Put your settings in place
The finder reads your settings from the `workspace` folder, where your other files already are.
1. Ask the coach: `Build my search settings file.` (It writes `search-config.json`.)
2. Save it into `Job-Hunt-Simplified/workspace/` exactly as `search-config.json`.

### Step 3: Open a terminal in the project folder
- **Windows:** open the `Job-Hunt-Simplified` folder in File Explorer, click the address
  bar at the top, type `cmd`, and press Enter. A black window opens in that folder.
- **Mac:** open **Terminal**, type `cd ` (with a space), drag the `Job-Hunt-Simplified`
  folder into the Terminal window, and press Enter.

The commands below use `python`. On a Mac, type `python3` instead.

### Step 4: Install the job-board add-on (one time, 2 minutes)
```
python -m pip install -r requirements.txt
```
This adds LinkedIn, Indeed and Naukri (it needs Python 3.10 or newer). Foundit,
IIMJobs, Hirist and company career pages work without it.

### Step 5: Find jobs
```
python scripts/finder/hunt.py --open
```
It takes a few minutes. When it finishes, your shortlist opens. Next time, repeat Step 3
and this step only.

Your shortlist is saved in `workspace/jobs/shortlist.md`. Attach it to the chat and say
`Evaluate this shortlist.`

**Too few or wrong jobs?** Tell the coach: `These results are off: [paste a few]. Fix
my search settings.` It adjusts `search-config.json`; save the new one and run again.
A couple of rounds of this makes a big difference.

**Make it automatic (optional):** see `docs/scheduling.md`, or ask any AI assistant:
`Help me schedule scripts/finder/hunt.py in my Job-Hunt-Simplified folder to run every day at 8 am.`

### 5b: Let an AI app work in your folder (most automatic)
Apps such as the **Claude desktop app** (Code tab) or Claude Code, **Codex**,
**Google Antigravity**, or **Cursor** can open the project folder, read and save files
themselves, and run the job finder for you. No copy-pasting. The skills are already set
up for each of them (see `docs/supported-tools.md`).
1. Install the app and sign in.
2. Open the `Job-Hunt-Simplified` folder in it (for example "Select folder").
3. Type: `Start my job hunt.`
The app reads `AGENTS.md` and follows the same steps, saving everything into
`workspace/` for you. It will ask your permission before running anything. In Claude
Code and Antigravity you can also type `/job-hunt`.

These apps can also:
- **Write email drafts for you:** an unsent email with your CV attached opens in Outlook
  (or your mail app) for you to check and send.
- **Prepare applications while you are away** (`auto prep`, on a schedule): you come back
  to a report of CVs, drafts, and application kits waiting for your review.

---

## Part 6: Everyday prompts you can copy

| You want to | Say |
|---|---|
| Start or continue | `Start my job hunt` / `What's next?` |
| Add a new job or project to your Bible | `Update my Bible: I finished a project ...` |
| Rank pasted jobs | `Here are today's jobs. Rank them.` |
| Check one job | `Evaluate this job: [link or pasted text]` |
| Get a CV | `Make my CV for this job.` |
| Shorter CV | `Trim it to one page; keep the strongest bullets.` |
| Fill a form | `Help me fill this application. Questions: [paste]` |
| Email a recruiter | `Draft an email to the recruiter in this posting.` |
| Ask for a referral | `Draft a referral request to [name] at [company].` |
| Follow-ups | `What follow-ups are due?` |
| A reply came in | `I got this reply: [paste]. What now?` |
| Interview | `Prepare me for my interview with [company] on [day].` |
| Practice | `Run a mock interview for this role.` |
| Weekly check | `Run my weekly review.` |
| A LinkedIn post says "send your CV to ..." | `Here is a LinkedIn hiring post: [paste]. Prepare my application.` |
| Improve your LinkedIn profile | `Fix my LinkedIn profile.` (attach your LinkedIn PDF) |
| See every job found (Path B) | double-click the dashboard: run `python scripts/finder/dashboard.py` once, then open `workspace/jobs/dashboard.html` |
| Applications prepared while you were away (5b) | `Auto prep`, then later `Open drafts` |

---

## Part 7: Good habits

- **Quality over quantity.** 5 to 15 strong applications a week beats 100 generic ones.
- **Trust the skip.** If a job scores below 4.0, let it go unless you have a referral or
  it is a dream company.
- **Always review before sending.** Read every CV and answer. You are the final check.
- **Keep the Bible current.** New project or new number? Update it the same day.
- **Never paste passwords** into the chat. Sign in to job sites yourself.
- **Keep `workspace` private.** It holds your salary and contact details.
- **Referrals win.** If you know someone at a company, ask the coach to draft a
  referral request before you apply through the portal.

---

## Part 8: Troubleshooting

| Problem | Fix |
|---|---|
| The coach forgot my details | Attach your Bible and Search Brief again, or add them to the Project / Gem knowledge. |
| The CV claims something untrue | Tell it: `This is wrong: ... Fix the Bible and rebuild.` Then fix it in your saved Bible. |
| The CV is two pages | `Trim to one page; cut the least relevant bullets, not the font size.` |
| My file saved as `.md.txt` | Rename it and delete `.txt` (Windows: View > show File name extensions). |
| It asks too many questions at once | `Ask me 3 questions at a time, please.` |
| `python` is not recognised (Windows) | Reinstall Python and tick "Add python.exe to PATH", or install it from the Microsoft Store. |
| The finder finds nothing | Your settings may be too strict, or a site is rate-limiting. Ask the coach to loosen `search-config.json`, and try again later. |
| "secure connection failed" or `CERTIFICATE_VERIFY_FAILED` (Mac) | Open Applications > Python 3.x and double-click **Install Certificates.command**, then run again. |
| "needs JobSpy ... skipped" | Install the add-on (Part 5, step 4). It needs Python 3.10 or newer; if yours is older, install a newer one (Part 5, step 1). Foundit, IIMJobs, Hirist and company career pages work either way. |
| "No search settings yet" | Do Part 5, step 2 first: the finder needs `workspace/search-config.json`. |
| "Rate limited, paused 24 hours" | Normal. That site asked for a break. The finder skips it until tomorrow. Do not try to get around it. |
| A site shows "verify you are human" | Do it yourself in your browser. The tools never solve these. |

---

## Part 9: Words you will see

| Word | Meaning |
|---|---|
| **Professional Bible** | Your complete, verified career record. The only source of facts. |
| **Search Brief** | What you want next and why, plus salary, notice period, and deal-breakers. |
| **Positioning** | How to present yourself for each type of role. |
| **JD** | Job description (the job posting). |
| **ATS** | Applicant Tracking System: the software that reads CVs before a human does. Plain, one-column CVs with the right keywords get through it best. |
| **Keywords** | Words from the job post that should appear in your CV, but only if true. |
| **Shortlist** | The best new jobs from today's search. |
| **Score (1 to 5)** | How well a job fits you. 4.0 and above means apply. |
| **Tracker** | Your list of every job you evaluated or applied to, and where it stands. |
| **CTC / LPA** | (India) Cost to company; lakhs per annum. |
| **Notice period** | How long you must work at your current job after resigning. |
| **Markdown (.md)** | A plain-text file format. Opens in Notepad or TextEdit. |
| **JSON (.json)** | A settings or data file format. Only edit it through the coach. |
