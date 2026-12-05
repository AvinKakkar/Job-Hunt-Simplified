# Running the hunt on a schedule

One to three runs a day is plenty. More mostly re-fetches the same jobs and invites
rate limits. Each run only shows jobs it has not seen before.

## Windows (Task Scheduler)
```powershell
$py = (Get-Command python).Source
$repo = "C:\path\to\Job-Hunt-Simplified"
$action = New-ScheduledTaskAction -Execute $py -Argument "scripts\finder\hunt.py" -WorkingDirectory $repo
$triggers = @((New-ScheduledTaskTrigger -Daily -At 8:00am), (New-ScheduledTaskTrigger -Daily -At 6:00pm))
Register-ScheduledTask -TaskName "Job Hunt" -Action $action -Trigger $triggers
```

## macOS / Linux (cron)
```
0 8,18 * * *  cd /path/to/Job-Hunt-Simplified && /usr/bin/python3 scripts/finder/hunt.py >> workspace/jobs/hunt.log 2>&1
```

## Unattended application prep (auto-prep)
Schedule the `auto-prep` skill about 20 minutes after the finder. It evaluates the best
new jobs, builds CVs, and leaves email drafts and application kits plus a report in
`workspace/apply-report-latest.md`. It never sends or submits.

| Tool | Command (run in the repo folder) |
|---|---|
| Claude Code | `claude -p "auto prep"` |
| Codex | `codex exec "auto prep"` |
| Antigravity CLI | `agy -p "auto prep"` |
| Gemini CLI | `gemini -p "auto prep"` |

Windows example (finder 07:45, auto-prep 08:05):
```powershell
$repo = "C:\path\to\Job-Hunt-Simplified"
$a = New-ScheduledTaskAction -Execute "claude" -Argument '-p "auto prep"' -WorkingDirectory $repo
Register-ScheduledTask -TaskName "Job Hunt Auto Prep" -Action $a -Trigger (New-ScheduledTaskTrigger -Daily -At 8:05am)
```
Headless runs need permission to run `python` and write to `workspace/`. Grant only
that (for Claude Code, an allow rule in `.claude/settings.local.json`; for Codex and
Antigravity, their approval settings). Never grant permission to send email.

## After each run
Open `workspace/jobs/shortlist.md`, or ask your agent: "evaluate the new shortlist".
Agents that support scheduled tasks can run the evaluation step on a schedule too, but
keep a human in the loop before anything is sent or submitted.
