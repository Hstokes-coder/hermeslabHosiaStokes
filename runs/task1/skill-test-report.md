# Security Log Analysis - Skill Test

## Summary
Total SSH events: 29
Failed login attempts: 11
Successful logins: 5
Other SSH events: 13

## Failed Attempts by IP
192.0.2.10: 5
192.0.2.20: 4
192.0.2.30: 2

## Suspicious Activity
Only 192.0.2.10 meets the threshold of five or more failed login attempts.

## Recommendations
- Monitor suspicious login activity.
- Use SSH key authentication.
- Disable direct root login where appropriate.
