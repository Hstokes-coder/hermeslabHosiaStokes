# Skill version history

- `SKILL.v1.md`: the original `security-log-analyzer` skill exactly as created during the lab (commit `d5c6487`).
  Hermes loaded it with `skill_view` (S2 #48–49, S9 #175–193), but every result produced with it was wrong,
  incomplete or made up (see the README's "Custom Agent Skill" section).
- `../SKILL.md`: version 2, revised after the lab to address those failures: IPs are matched by text instead of a
  fixed `awk` column, every number must come from a command run in the session, placeholders are forbidden, the
  saved report must be verified, and suspicious *successful* logins (the missed `192.0.2.40` pattern) are flagged.

Only `../SKILL.md` is the active skill. This folder is kept as evidence of iteration and is not installed on Hermes.
