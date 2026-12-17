# Metric definitions

One page so that everyone reads the numbers the same way. If a definition
changes, it changes here and in the code in the same pull request.

## NPS

- Question: "How likely are you to recommend us to a colleague?" (0 to 10)
- Promoters score 9 or 10. Passives 7 or 8. Detractors 0 to 6.
- NPS = % promoters minus % detractors. Range -100 to 100.
- Response rate = responses / people invited, per survey wave.
- Account NPS uses the same formula on one account's responses. With 2 or 3
  responses it swings a lot, so the scorecard uses it as a warning sign, not
  as a grade.

SQL: `opsscore/sql/nps_by_region.sql`

## Capacity and utilisation

- Available hours = weekly contract hours x (1 - leave days in the next 4 weeks / 20).
- Booked hours = sum of `hours_per_week` across the person's projects.
- Utilisation = booked / available.
- Over capacity: above 100%. Under: below 60%, meaning they can take on a project.
- Team utilisation = all booked hours / all available hours.

Leave is the part most capacity sheets forget. In the sample data Elena looks
fine at 28 of 40 hours until her 10 days off are counted: then it is 140%.

SQL: `opsscore/sql/capacity.sql`

## Customer health score

Starts at 100. Points come off for each warning sign:

| Sign | Points |
|---|---|
| Account NPS below 0 | 25 |
| Account NPS 0 to 29 | 10 |
| Each open P1 ticket (one is enough to drop out of Green) | 30 |
| Each open P2 ticket | 10 |
| Go-live date passed, not live | 20 |
| Signed more than 7 days ago, no delivery project | 15 |
| Go-live within 14 days, still before Training | 10 |
| Tracker not updated for 14 days | 10 |
| No project manager | 10 |
| Nobody booked in the capacity plan | 10 |
| Detractor not followed up within 5 days (counted once per account) | 10 |
| No scope document linked | 5 |

Green 75 and above. Amber 50 to 74. Red below 50.

Why so simple: a CS manager should be able to say why an account is Red in
one sentence, and the "reasons" column does exactly that. Once there is a
year of renewals and churn data, the weights should be tested against which
accounts actually churned and adjusted.

## Controls and their thresholds

All in `opsscore/controls.py`:

| Control | Rule | Severity |
|---|---|---|
| GO_LIVE_OVERDUE | planned go-live passed, not live | high |
| GO_LIVE_AT_RISK | go-live within 14 days, phase is Kickoff, Configuration or Data migration | medium |
| STALE_PROJECT | tracker not updated in 14 days | medium |
| NO_PROJECT_MANAGER | blank project manager | high |
| UNSTAFFED_PROJECT | nobody booked in the capacity plan | high |
| NO_SCOPE_DOC | no signed scope linked | medium |
| SIGNED_WITHOUT_PROJECT | contract signed over 7 days ago, no project | high |
| P1_OPEN_TOO_LONG | P1 open over 3 days | high |
| DETRACTOR_NOT_FOLLOWED_UP | score 0 to 6, no follow-up after 5 days | high |
| OVER_CAPACITY / UNDER_CAPACITY | above 100% / below 60% | high / low |
| PROJECT_UNKNOWN_ACCOUNT | project account id not in Salesforce | medium |
