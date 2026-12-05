---
name: security-log-analyzer
description: Analyze an SSH authentication log (auth.log) for failed and successful logins, flag brute-force sources and suspicious successful logins, and save a verified Markdown security report. Use when asked to analyze, check, or report on an authentication or SSH log.
---

# Security Log Analyzer (v2)

Analyze an SSH authentication log and write a security report. Every number in the report must come from a command
you actually ran in this session. Never estimate, never reuse numbers from memory or a previous run.

## Rules

1. Run each command below with the terminal tool and show its real output before using the numbers.
2. If a command fails or prints nothing unexpected, stop and report the error. Do not guess the result.
3. Never write placeholder text such as `{{failed_attempts}}` in the report.
4. Do not say a file was saved unless you saved it in this session and checked it (step 7).
5. Extract IP addresses by matching the text `from <IP>`, not by a fixed awk column. Log lines have different
   numbers of fields (for example, lines with `invalid user` have one more), so a fixed column can return the wrong word.

## Steps

Set the log path first (replace it if the user gives a different file):

```bash
LOG=/opt/data/hermes-lab/task1/auth.log
```

1. **Totals**
   ```bash
   wc -l < "$LOG"
   grep -c 'Failed password' "$LOG"
   grep -c 'Accepted password' "$LOG"
   ```

2. **Failed logins by IP**
   ```bash
   grep 'Failed password' "$LOG" | grep -oE 'from [0-9a-fA-F:.]+' | awk '{print $2}' | sort | uniq -c | sort -rn
   ```

3. **Brute-force candidates:** every IP with **five or more** failed logins (5 counts).

4. **Successful logins by IP and account**
   ```bash
   grep 'Accepted password' "$LOG" | grep -oE 'for [^ ]+ from [^ ]+' | awk '{print $4, $2}' | sort | uniq -c
   ```

5. **Suspicious successful logins:** flag an IP if it has **three or more** successful logins, **or** logged in
   successfully to **two or more different accounts**, **or** logged in as **root**. For each flagged IP, show the first
   and last time:
   ```bash
   grep 'Accepted password' "$LOG" | grep 'from <IP> ' | awk '{print $1, $2, $3}' | sed -n '1p;$p'
   ```

6. **Write the report** with exactly these sections, filled only with the outputs above:
   - `# SSH Authentication Log Security Report`
   - `## Summary`: total lines, failed logins, successful logins, other events (total minus failed minus successful)
   - `## Failed Logins by IP`: a table of IP and count
   - `## Brute-Force Candidates`: IPs with five or more failures, or "None"
   - `## Suspicious Successful Logins`: each flagged IP with count, accounts, and first/last time, or "None"
   - `## Recommendations`: specific to what was found (for example key-based SSH, disable root login, block or
     investigate flagged IPs, review whether flagged successful logins were authorized)

   Save it as Markdown to the path the user gives (default `/opt/data/hermes-lab/task1/security-report-v2.md`).

7. **Verify the saved file** and show the output:
   ```bash
   wc -c < /opt/data/hermes-lab/task1/security-report-v2.md
   grep -c '{{' /opt/data/hermes-lab/task1/security-report-v2.md
   cat /opt/data/hermes-lab/task1/security-report-v2.md
   ```
   The placeholder count must be `0`. If it isn't, fix the file and verify again.
