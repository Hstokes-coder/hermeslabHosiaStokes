# Skill version history

| Version | File | What happened |
|---|---|---|
| v1 | `SKILL.v1.md` | Original skill from the lab (commit `d5c6487`). Hermes loaded it with `skill_view` (S2, S9), but every result produced with it was wrong, incomplete or made up. |
| v2 | `SKILL.v2.md` | Revised instructions: IPs matched by text instead of a fixed `awk` column, every number from a command run in the session, no placeholders, verified saves, and a check for suspicious *successful* logins (the missed `192.0.2.40` pattern). **Acceptance test failed (2026-12-05 UTC):** the test ran in the old lab session, which was at the model's 64K-token context limit; Hermes made no tool calls and twice claimed a report that was never created. |
| v3 | `../SKILL.md` + `../scripts/analyze_auth_log.py` | The calculation moved into a deterministic, tested Python script. The skill only runs it and verifies the file, so the model never does the math. **Live tests (2026-12-05):** attempt 1 failed (Hermes requested `skill_view` and `terminal` together and tried to run a nonexistent `references/command.sh`; Tirith asked for approval and I denied it). Attempt 2, in separate messages, ran the script correctly (report checksum verified), but Hermes reported the step 3 verification without running it and gave a wrong section count. Partial pass. |

Only `../SKILL.md` is the active skill. This folder is kept as evidence of iteration and is not installed on Hermes.
