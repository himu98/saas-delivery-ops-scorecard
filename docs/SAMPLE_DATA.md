# Sample data

All names and numbers are invented. "Today" for the sample is 2026-12-14
(`--today 2026-12-14`). These problems are planted on purpose and the tests
check that each one is found, and that nothing else is.

| Ref | What is wrong | Expected control |
|---|---|---|
| P01 Harbourline | Go-live in 7 days, still in Data migration | GO_LIVE_AT_RISK |
| P03 Maison Verger | Go-live was 2026-12-01, still in Configuration | GO_LIVE_OVERDUE |
| P04 Northgate | Tracker last updated 24 days ago | STALE_PROJECT |
| P05 Lotus Bay | No scope document | NO_SCOPE_DOC |
| P07 Alpenrose | No PM, nobody booked | NO_PROJECT_MANAGER, UNSTAFFED_PROJECT |
| P12 Grand Atrium | Go-live was 2026-12-05, still in Training | GO_LIVE_OVERDUE |
| P13 | Account A099 does not exist in Salesforce | PROJECT_UNKNOWN_ACCOUNT |
| A012 Skyline | Signed 21 days ago, no project | SIGNED_WITHOUT_PROJECT |
| SUP-101 Kestrel | P1 open 6 days | P1_OPEN_TOO_LONG |
| R01, R02 Kestrel | Detractors, no follow-up after 12 to 13 days | DETRACTOR_NOT_FOLLOWED_UP |
| Elena | 28h booked, 20h available after 10 days of leave | OVER_CAPACITY |
| Sofia | 46h booked of 40h | OVER_CAPACITY |
| Aiko | 18h booked of 32h | UNDER_CAPACITY |

And things that look close but should **not** be flagged:

| Ref | Why it is fine |
|---|---|
| A015 Bluewater | Signed 4 days ago, inside the 7 day grace period |
| SUP-104 | P1 opened yesterday |
| R20 | Detractor from 2 days ago, still inside the 5 day window |
| R09, R15 | Detractors already followed up |
| P06 Kestrel | Past its planned date but already live (hypercare) |
| P09 Riverside | Go-live tomorrow, already in the Go-live phase |

To regenerate the CSVs: `python scripts/make_sample_data.py`
