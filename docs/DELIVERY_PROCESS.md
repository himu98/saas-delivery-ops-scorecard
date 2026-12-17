# Delivery process: signature to go-live

A draft of how a customer moves from signed contract to live, written so
each step has an owner and a check the scorecard can run. Phase names match
the `phase` column in the project tracker.

## Phases and exit checks

| Phase | Starts when | Done when (exit check) | Scorecard control |
|---|---|---|---|
| Handover | Contract signed in Salesforce | Delivery project created, PM assigned, team booked | SIGNED_WITHOUT_PROJECT, NO_PROJECT_MANAGER, UNSTAFFED_PROJECT |
| Kickoff | Kickoff call held | Signed scope document linked, go-live date agreed with the customer | NO_SCOPE_DOC |
| Configuration | Scope signed | Customer signs off the configured system in a demo | STALE_PROJECT |
| Data migration | Config signed off | Accounts, contacts and open bookings loaded and spot-checked by the customer | GO_LIVE_AT_RISK |
| Training | Data checked | Every user group trained, recordings shared | GO_LIVE_OVERDUE |
| Go-live | Training done | Customer works in the new system, old tool read-only | GO_LIVE_OVERDUE |
| Hypercare | Go-live | 4 weeks with no open P1, handover to Customer Success | P1_OPEN_TOO_LONG |
| Live | CS handover call | First NPS survey sent after 60 days | DETRACTOR_NOT_FOLLOWED_UP |

## Who does what (RACI)

R = does the work, A = owns the outcome, C = consulted, I = kept informed.

| Step | Sales | Project manager | Solution consultant | Customer Success | Support | VP Delivery | Ops Analyst |
|---|---|---|---|---|---|---|---|
| Handover from Sales | R | C | I | I | | A | I |
| Book the team | | C | C | | | A | R |
| Scope document | C | R | C | | | A | |
| Configuration | | A | R | | | I | |
| Data migration | | A | R | | C | I | |
| Training | | A | R | C | | I | |
| Go-live decision | I | R | C | C | C | A | I |
| Hypercare | | R | C | C | R | A | |
| Handover to CS | | R | | A | I | I | I |
| NPS follow-up | | | | R | C | I | A (tracks it) |
| Weekly scorecard | | C | | C | C | I | R, A |

## Weekly rhythm

- Monday: PMs update phase, go-live date and `last_update` in the tracker.
- Monday afternoon: scorecard runs, `weekly_update.md` goes to the VP Delivery.
- Tuesday ops sync: go through the high findings only, assign each one an owner and a date.
- Friday: re-run the scorecard, check which findings closed.
