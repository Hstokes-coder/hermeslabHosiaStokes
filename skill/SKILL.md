---
name: security-log-analyzer
description: Analyze an SSH authentication log (auth.log) by running the bundled analyze_auth_log.py script, which counts failed and successful logins, flags brute-force sources and suspicious successful logins, and writes a Markdown report. Use when asked to analyze or report on an authentication or SSH log.
---

# Security Log Analyzer (v3)

The analysis is done by a script, not by you. Never calculate, estimate or invent any number.

## Steps

1. Run this with the terminal tool (change the log or report path only if the user gives different ones):
   ```bash
   python3 /opt/data/skills/security-log-analyzer/scripts/analyze_auth_log.py /opt/data/hermes-lab/task1/auth.log --out /opt/data/hermes-lab/task1/security-report-v3.md
   ```
2. Reply with the script's output exactly as printed. Do not change or add numbers.
3. Verify the report with the terminal tool and show the output:
   ```bash
   sha256sum /opt/data/hermes-lab/task1/security-report-v3.md && grep -c '^## ' /opt/data/hermes-lab/task1/security-report-v3.md
   ```

## Rules

- If a command fails or returns an error, show the error and stop. Do not retry with your own calculation.
- Only say the report was saved if step 1 printed a `report:` line and step 3 showed its checksum.
