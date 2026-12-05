# CV Building Rules (the author's playbook)

These are the CV instructions the author of this repo wrote and refined over a real job
search: the CV-rules section of their own Professional Bible, their house rules, and the
resume-tailoring prompt they used for every application. `cv-tailor` follows them by
default. Anything personal (their banned skill, their colours) is shown as an example;
replace it with your own rules in section 8 of your Bible. **Your Bible's rules always win
over these defaults.**

---

## Part 1: Before you write anything

1. **Audit the Bible.** Re-read the experience, skills, and metrics ledger. Note which
   quantified achievements exist for each role.
2. **Deconstruct the job description.** Pull out:
   - mandatory skills and qualifications
   - preferred qualifications
   - 15 to 20 keywords and phrases, exactly as the posting writes them
   - core responsibilities
   - seniority expectations (years, scope, people leadership)
3. **Gap honesty first.** Before building, flag any genuine hard-filter mismatch (title,
   domain, experience band) in two or three lines. If the user then says the role fits
   their level, go ahead without asking again.

## Part 2: Absolute rules (never broken)

| Rule | Instruction |
|---|---|
| Fabrication | Never add experience, skills, tools, numbers, or titles that are not in the Bible. Keywords get reworded, never invented. |
| Banned skills | Never list a skill from the Bible's "Never claim" list, on any CV, cover letter, or form answer. (Example from the author: a database language they would fail a test on.) |
| Banned characters | Never use characters the user banned. (The author bans the em-dash; replace it with a comma, semicolon, or colon.) |
| Role boundaries | Respect every "What this role is NOT" note. Never write "managed a team" for an individual contributor, never upgrade "contributed" to "led". |
| Work at the right employer | Each achievement stays under the employer where it happened. Never move a project to a more impressive role. |
| Confidential clients | Never name a client company. Use a descriptor ("a global retail client"). The user's own employers are named as normal. |
| Degree status | Write completed degrees with their real dates; never "in progress" once finished. |
| Metrics | Every experience bullet carries a number, a percentage, or a concrete result, from the Bible's metrics ledger. |
| Length | One page, strict, and full. |

## Part 3: Structure, section by section

**Header**
- Full name: large and bold.
- One-line headline under the name, focused on the role and tailored to the posting
  (for example "Competitive Intelligence Analyst | Market Sizing, Landscape Mapping,
  Executive Briefs").
- Contact row: phone | email | LinkedIn | portfolio or website (always include it if
  you have one) | city.

**Professional Summary**
- 4 to 5 concise lines (3 to 4 sentences), tailored to the posting.
- Years of experience, the 2 or 3 proof points that hit the posting's must-haves, and
  high-level impact numbers.
- Work in the posting's core keywords naturally.

**Key Skills**
- 4 to 6 rows, each "Category: item, item, item".
- Grouped by relevance to this posting; the posting's exact keywords first.
- Only skills the user really has, as proven in the Bible.

**Professional Experience**
- Strictly reverse-chronological by dates.
- One entry per employer. Never combine two employers under one heading.
- Heading line: **Company | Role | Location | Dates**.
- 3 to 4 bullets per role (the most recent and most relevant roles can carry more if the
  page has room; older roles can drop to 2).
- Every bullet: starts with a strong action verb true to the ownership level, says what
  was done and at what scale, and ends with a measurable result. Rewritten to echo the
  posting's language.

**Projects**
- Only when a project strongly bridges a gap with the posting. Otherwise leave it out.

**Education**
- Concise: Degree | Institution | Dates.

**Certifications / Awards**
- Only if relevant and room allows.

## Part 4: Format (ATS-safe)

- **Plain template only.** Single column. No tables, text boxes, columns, icons, photos,
  skill bars, colour blocks, pills, or graphics. Real text, never images of text.
- Font: Arial (or Helvetica / Liberation Sans), 9.5 to 10 pt body.
- Section headers in one dark accent colour (the author uses navy `#1B3A5C`); all other
  text black.
- No letter-spacing and no ligatures: both make PDF text extractors split or merge
  words, and the ATS then misreads your keywords.
- Standard section names: Professional Summary, Key Skills, Professional Experience,
  Projects, Education, Certifications.
- Tight but readable spacing; margins around 0.45 in (11 to 12 mm).
- **Fill the page.** If it is visibly short, add the next most relevant true bullets or
  skills. If it spills onto a second page, cut the least relevant bullets. Never shrink
  the font to make it fit.
- PDF is the default file format. Offer a DOCX only if a recruiter or portal asks.

## Part 5: The ATS gate (after every build)

1. Check keyword coverage against the posting's 15 to 20 keywords
   (`scripts/cv/check_cv.py --keywords ...`).
2. If a keyword is missing and the Bible proves the user has it, work it in and rebuild.
   If they do not have it, leave it out: that is a gap, not a fix.
3. Check banned characters and words, bullets without numbers, and numbers that do not
   appear in the Bible.
4. Aim for a high structural ATS score (the author's bar: 97 or higher on their checker)
   and 80% or more keyword coverage from true skills.

## Part 6: What to report after every CV

- An estimated ATS match percentage.
- A short gap analysis: the posting's requirements the profile lacks, so the user can
  prepare for those interview questions.
- The file paths.

## Part 7: Files and naming

- Keep the working file with a tracker-friendly name (for example
  `012-acme-strategy-analyst.pdf`).
- Save the copy you attach or upload as **`{Full Name}_{Position}_{Company}.pdf`**, for
  example `Jane Doe_Associate General Consulting_Acme.pdf`. Position is the role title
  without punctuation; Company is the employer (or the market, if the employer is not
  named). Use that file in emails and uploads, and name it in the email body.

## Part 8: Emails that go with the CV

- Always give two variants: **formal** and **conversational**.
- Tone: professional and assured, never boastful or confrontational.
- Only to addresses from the posting or given by the user. Drafts only; the user sends.

## Part 9: How the author wanted requests handled

- Direct output, no preamble, no clarifying questions on straightforward requests.
  Given a posting, use judgment on structure and content.
- Flag real gaps once, briefly, then build.
- After each CV: the ATS estimate and the gap analysis, every time.

---

### A copy-paste prompt for any chat app

> Using only the facts in my Professional Bible (attached), build a one-page,
> ATS-friendly CV for the job description below. Follow these rules: plain single-column
> layout; headline tailored to the role; a 4 to 5 line summary with impact metrics and
> the posting's core keywords; Key Skills grouped by relevance with the posting's exact
> keywords first (only skills I have); Professional Experience in reverse-chronological
> order, one entry per employer, heading "Company | Role | Location | Dates", 3 to 4
> bullets each, every bullet starting with a strong verb and ending with a measurable
> result from my Bible; projects only if they bridge a gap; education as "Degree |
> Institution | Dates". Never invent anything, never name confidential clients, never use
> anything on my Never-claim list or my banned characters. Before writing, list any hard
> mismatches in two lines. After writing, give an estimated ATS match % and a short gap
> analysis.
>
> Job description: [paste]
