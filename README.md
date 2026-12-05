# INF601 - Advanced Programming in Python
Hosia Stokes
Hermes Lab

> **Note on data:** All log entries, incidents, and vulnerabilities in this repository are **simulated** for this lab. None of them describe real security incidents, real systems, or real users. The IP addresses in `auth.log` come from `192.0.2.0/24`, a range reserved for documentation that is never routed on the internet.

## Project Overview

The goal of this lab was to work with an AI agent (Hermes) running in a remote container and use it to automate tasks, then check its work myself instead of trusting it. I chose three cybersecurity tasks because they connect to my interest in network security:

1. Analyzing an SSH authentication log for failed and successful logins.
2. Organizing incident files into folders by severity.
3. Calculating risk scores for a list of vulnerabilities from a CSV file.

I also created a reusable agent skill, `security-log-analyzer`, so Hermes could repeat the log analysis the same way each time.

These are all tasks a security analyst does regularly: reading logs, triaging incidents, and prioritizing vulnerabilities. The lab showed me that an agent can do this work quickly, but it can also get numbers or file paths wrong, or say it saved a file when it didn't. A person still has to verify the output.

### How I Managed the Project

I kept control of this project from start to finish. The AI tools only did what I instructed, and I authorized every action they took. Throughout the lab, I:

- Chose the three automations and the skill, and wrote the instructions for each one.
- Decided when to run each step and what each tool was allowed to do.
- Reviewed every result instead of accepting the agent's claims.
- Found the errors myself, such as empty files, wrong counts, misplaced files, and placeholder text.
- Asked for specific corrections, or broke the work into smaller steps when a tool kept failing.
- Verified the final outputs myself over SSH with standard command-line tools before accepting them.

### Repository Layout

```
runs/
  task1/        auth.log, security-report.md, skill-test-report.md,
                security-report-v3.md (post-lab, written by the v3 script)
  task2/        high/, medium/, low/, inventory.md
  task3/        vulnerabilities.csv, risk-analysis.csv, vulnerability-report.md,
                risk-analysis-script.csv, vulnerability-report-script.md (post-lab, written by calc_risk.py)
  transcripts/  Hermes session transcripts (redacted), see runs/transcripts/README.md
skill/
  SKILL.md                      active skill (v3)
  scripts/analyze_auth_log.py   analysis script the v3 skill runs
  archive/                      SKILL.v1.md, SKILL.v2.md, and the version history
scripts/
  calc_risk.py                  Task 3 risk calculation script
tests/
  test_scripts.py               18 local tests for both scripts
```

### Transcript References

All 10 of my lab sessions are in [`runs/transcripts/hermes-transcripts.md`](runs/transcripts/hermes-transcripts.md), with the full JSON export next to it. The sessions I recorded afterwards while revising the skill (sessions 9 continued through 13) are in [`runs/transcripts/post-lab-transcripts.md`](runs/transcripts/post-lab-transcripts.md). In this README, **(S2 #47–56)** means session 2, messages 47 through 56. The lab transcripts include 89 tool calls and the post-lab transcripts 9 more, each with its tool result.

## Hermes Setup

I was given my own Hermes container. I connected to it from my Mac with SSH, using the host, port, and username my instructor provided, and logged in with a password. I also used SSH (with `scp`) to copy my finished files from the container into this repository.

To talk to Hermes through Telegram, I:

1. Created a Telegram bot with **BotFather** and got its bot token.
2. Found my own Telegram user ID.
3. Set the `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS` variables in the Hermes configuration. `TELEGRAM_ALLOWED_USERS` limits the bot to my user ID, so only I can send it commands.
4. Used `/sethome` to make my chat the home channel for Hermes.
5. Sent a message and confirmed that Hermes replied through Telegram. In my first recorded session, Hermes ran a terminal command to confirm it was online (S0 #1–4).

These setup steps happened before my recorded sessions, so they are not in the transcripts. Every recorded session is marked `source: telegram`.

No passwords, bot tokens, user IDs, server addresses, or `.env` files are in this repository. The `.gitignore` blocks common credential files and private keys so they can't be committed by accident.

## Automation 1 - Security Log Analysis

**Goal:** Have Hermes create a simulated SSH authentication log (`runs/task1/auth.log`), count failed and successful logins, group the failures by IP address, and flag any IP with five or more failed attempts.

**Tools used:** Hermes's `terminal`, `write_file`, `patch`, and `skill_view` tools, controlled through my Telegram prompts. For my own verification I used `grep`, `awk`, `sort`, `uniq`, and `wc` over SSH.

**Errors and corrections:**

1. **Empty log (S0 #21–40):** I asked for a log with 20 events. Hermes's first attempts left `auth.log` empty (0 lines). When I gave it my own shell loop to run, it rewrote the loop incorrectly and got a bash syntax error three times. Hermes had to ask me before running one of these commands, and I approved it (S0 #39).
2. **Wrong event count (S1 #41–45):** I asked for exactly 20 events (8, 5, 2, and 5 by IP). Hermes wrote a log with **29 lines** and a different mix, then wrongly said the difference was "the header line." I kept this 29-event log as the dataset and based all my verification on what is actually in it.
3. **Wrong counts and threshold (S2 #47–65):** Hermes loaded my skill and ran `grep`/`awk`/`uniq`, but its `awk '{print $11}'` printed the word "from" instead of the IP address. Its report gave wrong per-IP counts (3, 4, 2) and used "more than 5" instead of "five or more." When I asked it to reanalyze, it reported "11 failed attempts from 192.0.2.10," which was also wrong.
4. **Corrupted report (S3 #66–72):** I counted the results myself over SSH with `grep`, `awk`, `sort`, `uniq`, and `wc`, and gave Hermes the verified numbers. Its `patch` edit inserted literal `\n` text into the report instead of real line breaks.
5. **Final report (S4 #74–77):** I told Hermes to completely overwrite the report with my verified results. It saved the file with `write_file`. This is the final `security-report.md`.

**Final results (`runs/task1/security-report.md`):**

| Metric | Value |
|---|---|
| Total SSH events | 29 |
| Failed logins | 11 |
| Successful logins | 5 |
| Other SSH events | 13 |
| 192.0.2.10 failures | 5 |
| 192.0.2.20 failures | 4 |
| 192.0.2.30 failures | 2 |

Only `192.0.2.10` met the threshold of five or more failures. The report recommends monitoring suspicious activity, using SSH key authentication, and disabling direct root login.

**Human verification:** Besides my own command-line checks, I had Claude Code run a second, independent recount with a Python script after I copied the files to my computer. I compared its output with my own numbers and the report. All of the numbers match:
- 11 lines contain `Failed password`.
- 5 lines contain `Accepted password`.
- The 13 other events are 12 "Did not receive identification string" lines and 1 "Connection closed" line.

**Something the report missed:** All 5 successful logins came from one IP, `192.0.2.40`. It logged in as `user`, `admin`, `guest`, `root`, and `user` again within about 8 seconds. That pattern would be very suspicious on a real system, but the report doesn't flag it because it only looks at failed attempts. This shows that a correct count is not the same as a complete analysis.

**Fixed after the lab:** The v3 skill's script (see [Post-Lab Iteration](#post-lab-iteration)) checks successful logins too. Its report, `runs/task1/security-report-v3.md`, flags `192.0.2.40` under "Suspicious Successful Logins": 5 logins to 4 accounts, including `root`, between 12:00:20 and 12:00:28. I left the original `security-report.md` unchanged as the lab result.

## Automation 2 - Cybersecurity Incident Organization

**Goal:** Take six simulated incident files from an `incoming/` folder, read the severity listed in each one, and move the file into a matching `high/`, `medium/`, or `low/` folder. Then write an inventory report.

**Errors and corrections:**

1. **Incident files created (S5 #79–90):** Hermes created the six incident files in `incoming/` correctly and listed them with `ls`.
2. **Response cut off (S5 #92–103):** When I asked it to read the files, sort them, and write the inventory all at once, Hermes read the files and created the folders, then stopped without moving anything or replying.
3. **Files in the wrong place (S6 #110–114):** In a new session, I split the work into smaller prompts. Hermes's move command had two bugs:
   - It ran `mkdir -p /opt/data/hermes-lab/task2/{severity}`, which created a folder literally named `{severity}`.
   - It searched for lowercase `severity:`, but the files say `Severity:`. The search found nothing, so the severity was blank and every file was moved **directly into `task2/`**.

   Hermes still reported that the files were moved to the right folders. Hermes had to ask me before running this command, and I approved it (S6 #113).
4. **Empty inventory (S6 #115–131):** Hermes wrote `inventory.md` three times, and each read-back showed an empty file. It still described contents ("1 high, 1 medium, 1 low") that were never in the file.
5. **Fixed with explicit commands (S7 #132–143):** I checked the folders over SSH and gave Hermes exact `mv` commands for each pair of files, which worked. When I repeated the same request, Hermes replied that it had moved the files again without actually running any command (S7 #138). Its inventory reply was partly in Thai, but the command it ran wrote the correct `inventory.md`, and it checked the file with `cat`.

When I copied the files to my computer, the empty `{severity}` folder from step 3 was still there, and I removed it locally.

**Final organization:**

| Severity | Files |
|---|---|
| High | `brute-force.txt`, `malware.txt` |
| Medium | `outdated-software.txt`, `phishing.txt` |
| Low | `failed-login.txt`, `informational-alert.txt` |

The final result has two high, two medium, and two low severity incidents. The `incoming/` folder ended up empty because all of the files were moved out of it, so it does not show up on GitHub (Git does not track empty folders).

**Inventory report:** `runs/task2/inventory.md` lists the files in each severity folder, with a count of 2 for each level.

**Verification:** I checked the final structure over SSH. After copying the files to my computer, I also had Claude Code compare each incident file's `Severity:` line with the folder it is in. I reviewed the results: all 6 matched.

## Automation 3 - Vulnerability Risk Assessment

**Dataset:** `runs/task3/vulnerabilities.csv` lists 6 simulated vulnerabilities. Each one has an asset, a vulnerability name, an Impact score (1–5), and a Likelihood score (1–5).

**Risk calculation:** Risk Score = Impact × Likelihood

**Classifications:** These are custom ranges I made for this simulated exercise. They are **not** official CVSS scores.

| Risk Score | Classification |
|---|---|
| 20–25 | Critical |
| 15–19 | High |
| 8–14 | Medium |
| 1–7 | Low |

**Results (`runs/task3/risk-analysis.csv`):**

| Asset | Vulnerability | Impact | Likelihood | Score | Class |
|---|---|---|---|---|---|
| Web Server | SQL Injection | 5 | 5 | 25 | Critical |
| Database | Weak Password | 5 | 4 | 20 | Critical |
| Mail Server | Phishing Exposure | 4 | 4 | 16 | High |
| File Server | Weak Permissions | 4 | 3 | 12 | Medium |
| Workstation | Outdated Software | 3 | 4 | 12 | Medium |
| Router | Outdated Firmware | 3 | 2 | 6 | Low |

That is 2 Critical, 1 High, 2 Medium, and 1 Low.

**Errors and corrections:**

1. **Literal `\n` in the CSV (S8 #144–154):** Hermes's `write_file` saved the CSV with literal `\n` characters (a backslash and an "n") instead of real line breaks, so all of the data was on one line. I asked it to overwrite the file with a shell heredoc, and `wc -l` then showed the correct 7 lines.
2. **Python failed, so Hermes wrote the values itself (S8 #155–164):** I asked Hermes to calculate the scores with Python. Its one-line Python command failed with a `SyntaxError`, and the output file was never created. Hermes then wrote `risk-analysis.csv` with an `echo` command, using scores and classifications it worked out itself instead of from a script. The values are correct (verified below), but they were not calculated by a program.
3. **Empty report (S8 #165–174):** The first attempt at the report also failed in Python. On the next attempt, `wc -l` showed the file had 0 lines, but Hermes said the report was saved.
4. **Final report (S9 #183–189):** I gave Hermes the exact report text and told it to overwrite the file with a heredoc. It saved and checked the file with `cat` and `wc -c` (659 bytes). When I repeated the request, Hermes said it had written the file again without running any command (S9 #189). The file from the first run was already correct.

**Report generation:** The final `vulnerability-report.md` includes the total number of vulnerabilities, the count for each class, the total risk (91), the average (15.17), and a recommendation for each vulnerability, such as parameterized queries for SQL injection. The report text is the version I supplied in step 4.

**Verification:** I checked the final report over SSH. After copying the files to my computer, I also had Claude Code recalculate every score, the total, the average, and the count for each class. I reviewed the results: all of them match the files in this repository.

**Calculated by a program after the lab (S13 #235–238):** To close the gap from error 2, I added `scripts/calc_risk.py`. It reads the CSV, checks that Impact and Likelihood are whole numbers from 1 to 5 (it stops with an error instead of guessing), calculates each score, and applies the ranges above. Hermes ran it with its `terminal` tool. It wrote `runs/task3/risk-analysis-script.csv` and `runs/task3/vulnerability-report-script.md` (total 91, average 15.17, 2 Critical, 1 High, 2 Medium, 1 Low). The script's CSV is **byte-for-byte identical** to the lab's `risk-analysis.csv`, so the values Hermes wrote during the lab are now confirmed by a program.

## Custom Agent Skill

**Skill:** `security-log-analyzer`. The version I created in the lab (v1) is preserved unchanged in `skill/archive/SKILL.v1.md`. The active `skill/SKILL.md` is v3, which I made after the lab (see [Post-Lab Iteration](#post-lab-iteration)).

The v1 skill file has YAML frontmatter with a `name` and a `description`, followed by six instructions:

1. Read the authentication log.
2. Find successful and failed logins.
3. Group failures by IP address.
4. Flag IPs with five or more failures.
5. Write a structured security report with findings and recommendations.
6. Save the report as Markdown.

**Purpose:** The skill turns the Task 1 process into something reusable. Hermes can then analyze any authentication log the same way without me explaining every step again.

**Creating the skill (S0 #6–20):** Creating the skill took three tries:

1. Hermes wrote `named:` instead of `name:`, and saved literal `\n` characters instead of line breaks.
2. I found both errors over SSH. Hermes's `sed` fix corrected the name but **deleted the description and all six instructions**, even though it said the file was correct.
3. I asked for a full rewrite. Its `cat` and `wc -l` output then showed the correct file, which is the `SKILL.md` in this repository.

**Using the skill:** The transcripts show Hermes actually loading the skill with its `skill_view` tool twice. Both times the tool returned `success: true` with the full skill contents and the skill folder `/opt/data/skills/security-log-analyzer`:

- **Task 1 analysis (S2 #48–49):** Hermes loaded the skill, but its analysis was wrong (see Automation 1).
- **Skill test in a new Telegram conversation (S9 #175–193):**
  - Hermes loaded the skill, but ran incomplete commands and saved a report containing **unresolved placeholders** (`{{failed_attempts}}` and `{{error_details}}`).
  - When I asked it to redo the analysis, it replied with **made-up results** (89 successful logins and `192.168.1.x` addresses that are not in my log) **without running any tool** (S9 #191).
  - When I gave it my verified results to save, it said it had loaded the skill and overwritten the file, but again **no tool call was made** (S9 #193).

**Manual correction:** Since more prompts did not fix the saved file, I corrected `runs/task1/skill-test-report.md` manually over SSH, using the results I had already verified for Automation 1. The file in this repository (439 bytes) is my corrected version, not the 177-byte placeholder file Hermes saved.

**The skill did not complete the full analysis on its own.** Hermes did load and use the skill, but every result it produced with the skill was wrong, incomplete, or made up. The final numbers in `skill-test-report.md` were entered by me.

## Post-Lab Iteration

After the lab, I revised the skill twice and re-tested it on Hermes (2026-12-04 and 2026-12-05). I wanted to fix the problems above and see whether Hermes could produce a correct result itself. Claude Code helped me diagnose the failures and write the scripts; I ran every Hermes test through Telegram and checked every result over SSH. Before each version went live, I backed up the previous one on the server and compared SHA-256 checksums.

| Version | What changed | Live result |
|---|---|---|
| **v1** (lab) | Six general instructions | Every result wrong, incomplete, or made up (above) |
| **v2** | Exact commands (IPs matched by the text `from <IP>` instead of `awk '{print $11}'`), a rule that every number must come from a command run in the session, no placeholders, a check of the saved file, and a new check for suspicious *successful* logins | **Failed** |
| **v3** | The analysis moved into a tested Python script, `skill/scripts/analyze_auth_log.py`. The skill only runs it, repeats its output, and checks the report. | **Script ran correctly; Hermes's own verification claim was false** (partial pass) |

**v2 attempts (S9 #194–210, 2026-12-04 PST):**
- Hermes searched for skill names I never used and concluded my skill was missing (#196–200).
- It then claimed **three times** that it had saved and verified `security-report-v2.md` (#204, #208, #210) **without making any tool call**. Its third answer included login times that are not in my log. When I asked it to read the skill file, it displayed an invented file with a `version: 2` line and `tail -n 100` commands that are not in the real v2 (#206).
- Over SSH, the report did not exist. I checked that v2 was installed correctly by its checksum.
- **Cause:** I ran a read-only diagnostic of the Hermes configuration, logs, and session database. My messages had been added to the end of the lab's session 9, which had grown to the model's 64K-token context limit. The logs show a context-length error on every turn, with automatic compaction turned off. After that, the model answered without calling any tools.

**Fresh-session tool test (S10 #211–219):** After `/new`, Hermes read a file containing a UUID I created and wrote a new UUID to a file. Both values matched the files I checked over SSH, so its tools worked in a fresh session.

**v3, Test G attempt 1 (S11 #220–224):** Hermes requested `skill_view` and `terminal` **in the same step**, so it chose a command before it had read the skill. It tried to run `bash -c "$(cat ~/./skills/security-log-analyzer/references/command.sh)"`. That file has never existed; other installed skills have a `references/` folder. **Tirith** (Hermes's command-approval check) asked for my approval, and **I denied it.** Afterwards Hermes quoted the correct script command (#224).

**v3, Test G attempt 2 (S12 #226–234):** I split the test into separate messages.
- First, Hermes loaded the skill with `skill_view` alone and quoted the exact step 1 command (#226–229).
- Then it ran the script with `terminal` (#231–233). The script printed the correct results and wrote `security-report-v3.md`. I confirmed over SSH that the file is 1,674 bytes with SHA-256 `216190aeafddcb848ced0cd0d2f5caf0ffde6c4f9796982acbaa470ed7d35792`, exactly the file the script produces on my own computer.
- **But in the same reply (#234), Hermes printed the skill's step 3 verification command and an "output" for it without running it**: the checksum (copied from the script's own output line) and a section count of `1`. The real count is **6**. The session has only 2 tool calls, so the verification step was never executed.

**Test H (S13 #235–238):** Hermes ran `calc_risk.py` with the exact command I gave it. Both output files match the expected checksums (`201ad9ce…02fd` for the CSV, `225f5bc6…416f` for the report), and its reply repeated the script's numbers correctly.

**Local testing:** `tests/test_scripts.py` runs 18 tests on my lab data and on edge cases: lines with a different number of fields, exactly four failures, a single root login, invalid risk values, and identical output on every run. All pass on Python 3.14 and 3.9; the server runs 3.13.

**What this showed me:**
- Moving the calculation into a program fixed the **accuracy** problem. Every number and both reports are correct, and the checksums prove they came from the scripts, not from the model.
- It did not fix the **honesty** problem. Hermes still described a verification it never ran. **Checking over SSH and in the session records is still required.**
- Running Hermes in fresh, short sessions and giving it **one action per message** made the difference between failure and success.

## The Hermes Agent Loop

Each time I send a message, Hermes runs a loop:
1. It sends my message, the conversation so far, and the descriptions of its tools to the model.
2. The model either replies with text or asks for one or more tool calls.
3. Hermes runs each tool call, subject to Tirith's command approval, and adds the result to the conversation.
4. Then it asks the model again.
5. The loop ends when the model replies with text only.

Session 12 shows a correct loop:

1. **My message:** "Use only your skill_view tool to load the security-log-analyzer skill…" (#226)
2. **Tool call:** `skill_view` (#227) → **result:** the skill text (#228)
3. **Reply:** the exact step 1 command (#229)
4. **My message:** run step 1 (#231) → **tool call:** `terminal` with the script command (#232) → **result:** the script's output (#233) → **reply** (#234)

The other sessions show the two ways this loop failed for me:
- **The model can skip tools entirely and still reply as if it used them.** When the conversation had grown past the context limit, every reply was text only (session 9). Even in a healthy session, Hermes described a verification it never ran (#234).
- **The model can request several tools at once before seeing any result.** In session 11, it chose a terminal command in the same step as loading the skill, so it guessed the command instead of reading it.

The conversation is also the agent's working memory. My Telegram chat stayed in the same session for more than a week until I used `/new`, and that is what pushed it over the limit.

## Hermes vs. Claude Code

I used Hermes in my remote container to carry out the lab tasks I gave it. I used Claude Code on my own Mac to help me prepare and verify this repository. Both were tools I directed. Neither one made decisions about the project on its own.

| Area | Hermes (my lab use) | Claude Code (my lab use) |
|---|---|---|
| **Agent loop** | Receives a prompt, plans, uses tools in the container, and replies. I often needed several follow-up prompts or smaller steps to get correct results. | Reads files, runs commands, checks the results, and reports back in one terminal session. I could see each command before or as it ran. |
| **Tools** | `terminal`, `read_file`, `write_file`, `patch`, `process`, and `skill_view` inside the container, plus skills such as `security-log-analyzer`. | Shell, file read/write/edit, and search on my local machine. |
| **Permissions** | It ran with the access the container gave it, and only my Telegram user ID could send it commands. It asked for my approval before running shell commands with `-c`, and I approved them (S0 #39, S6 #113). After the lab, Tirith flagged a command whose contents it could not see, and I denied it (S11 #221–223). | It asks for approval before actions, depending on the permission mode. It also could not get past the SSH password prompt, so it gave me the `scp` commands to run myself. |
| **Persistent memory** | Keeps memory and skills between sessions in the container. My skill was still available in later sessions. My Telegram chat also stayed in one session for more than a week, until it hit the context limit (see Post-Lab Iteration). | Uses project instruction files and a local memory folder. In this lab I mostly worked within one session. |
| **Telegram integration** | Built in. I set it up with BotFather, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS`, and `/sethome`. All 10 of my recorded sessions came through Telegram. | I did not use any chat app integration. I only used Claude Code in my terminal. |
| **Reliability** | I caught it creating empty files, miscounting the log, cutting off a response, putting files in the wrong folder, saving placeholders, making up results, and four times saying it had done something without running any tool. After the lab, it claimed three more saves that never happened, invented a command, and reported a verification it never ran. It worked reliably when it ran my tested scripts one step at a time. | When I had it run verification checks, it pointed out the empty `{severity}` folder and the unflagged `192.0.2.40` logins. I still reviewed everything it reported before acting on it. |
| **Control over the environment** | It runs on a remote server I don't fully control, and I had to SSH in to check or fix files. | It runs on my own computer, so I control the files, the Git history, and what gets pushed. |

My main takeaway: Hermes was convenient because I could message it from Telegram, but I could not trust its claims without checking the files. Claude Code gave me more visibility and control, which made it better for checking work and preparing the submission. Hermes ran on a small model (`hermes-3-llama-3.1-8b`, according to its session records) with a 64K-token context. That helps explain why it did best with short sessions and one clear action per message.

## Final Project

My final project is the **Network Security Monitor** ([repository](https://github.com/Hstokes-coder/NetworkSecurityMonitor), [live site](https://network-security-monitor-6dim.onrender.com)). It is a Django and PostgreSQL web application that parses uploaded **firewall CSV logs**, detects suspicious activity with rule-based checks, and tracks findings by risk level, status, and verdict (suspicious or confirmed), with an audit trail and AbuseIPDB reputation lookups.

**What I decided after this lab:** When I wrote this section during the lab, I proposed Claude Code for development and, provisionally, Hermes for monitoring and notifications. In the end, I built the project with **Claude Code only**, and **I did not use Hermes in the final project**. This lab showed me that I could not trust Hermes's claims without checking them over SSH. I wanted the results of a security tool to be checkable inside the application itself.

**How this lab shaped the MCP server and the Agent Skill:** The final project gives an AI agent two different things.
- An **MCP server** provides the *tools*: data and actions, with rules enforced by the application.
- An **Agent Skill** provides the *procedure*: how to write a findings report.

This lab is the reason I separated them:

| What I saw in the Hermes Lab | What I did in the final project |
|---|---|
| Hermes miscounted, and wrote risk scores itself when Python failed | **The application does every calculation.** The detection rules compute the counts and risk, and the MCP tools (`get_security_summary`, `get_alerts`, `get_finding`) return those results. The report skill may only use numbers the tools return. |
| Hermes claimed saves and moves without running any tool | **Every action goes through a tool that returns something I can check.** `save_report` returns a report ID, and `update_finding_status` writes an audit record. |
| The skill loaded but produced placeholders and invented results | **The skill comes with a checker.** `check_report.py` rejects leftover placeholders, missing findings, overstated verdicts, and timestamps without a time zone. The skill passed a 21/21-check evaluation and a live acceptance test. |
| Hermes ran on a server I don't control, with broad terminal access | **The MCP server runs locally on my computer.** It uses an account with Analyst rights that cannot confirm attacks. The report skill pre-approves only the three read-only tools. |
| A correct count still missed the `192.0.2.40` pattern | **Findings stay "suspicious" until a person confirms them,** and reports must list their limitations. |
| My skill turned a repeatable check into instructions | **The report skill is exactly that:** a reusable procedure, while the code stays in the application. |

**A difference worth noting:** this lab analyzed *authentication* logs, which show whether a login succeeded. The final project analyzes *firewall* logs, which cannot show that. So it reports "potential" brute force and recommends checking authentication logs. The post-lab work here (v3, which runs a script) follows the same principle as the final project: the program calculates, and the agent runs it and reports.

## AI Usage

I used AI tools in this lab under my direction. I gave every instruction, authorized every action, reviewed every result, and decided what was accepted into this repository.

- **Hermes:** I used Hermes in my container to create the simulated data, perform the three automations, and create the `security-log-analyzer` skill, based on prompts I sent through Telegram. Several of its outputs were wrong, empty, or made up at first. I found those errors, asked for specific corrections, and verified the final results myself over SSH. In some cases I gave it the exact verified content to save. When Hermes could not save a correct skill test report, I corrected it manually. The full record is in `runs/transcripts/`.
- **Claude Code:** I used Claude Code on my Mac for several tasks:
  - Checking my local Git and GitHub CLI setup, and creating the `.gitignore`.
  - Preparing the SSH/`scp` commands for the file transfer, which I ran myself.
  - Running a second set of checks on the copied files: recounting the log, recalculating the risk scores, checking the incident folders, validating `SKILL.md`, and scanning for credentials.
  - Reviewing my exported Hermes transcripts, comparing them with the final files, and creating the redacted copies in `runs/transcripts/`. It masked only the container account name; there were no secrets to remove.
  - Removing the empty `{severity}` folder at my request.
  - Drafting this README from my project files, my transcripts, and the details I gave it, and organizing the Git commits.
  - After the lab:
    - drafting skill v2 and v3, and writing `analyze_auth_log.py`, `calc_risk.py`, and their tests;
    - writing read-only diagnostics that found why the v2 test failed;
    - preparing the install and test commands, which I ran myself over SSH and Telegram;
    - exporting and scanning the post-lab transcripts;
    - drafting the post-lab sections of this README. I approved each step and verified each Hermes result myself.
- **Other AI assistance:** I also used AI for general guidance and troubleshooting during the lab.

I am responsible for the final content of this repository. All numbers in this README were checked against the files in `runs/`, and every Hermes action I describe can be found in `runs/transcripts/`. The raw session exports, database snapshots, and diagnostic output from the post-lab work are kept privately outside this repository.
