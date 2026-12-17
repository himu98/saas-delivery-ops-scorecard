# NPS and satisfaction program

How to run it so it gets answers and leads to action, instead of a number
in a quarterly deck.

## Who gets surveyed, and when

- **Relationship NPS**: every user on live accounts, twice a year (Q2 and Q4).
  The first survey goes 60 days after go-live, not sooner: in the first weeks
  people score the project, not the product.
- **Go-live CSAT**: one question to the customer's project lead two weeks
  after go-live ("How satisfied are you with how the project was run?" 1 to 5).
- **Ticket CSAT**: the support tool's own survey on closed tickets. Reported,
  not part of NPS.

## Getting answers

- Send from the CS owner's name, not a no-reply address.
- One reminder after 5 working days. No more.
- Target response rate: 40% or more. The sample data sits at 36%. Below 25%
  the score mostly reflects whoever was annoyed enough to reply.

## Closing the loop

| Score | Who | By when | What |
|---|---|---|---|
| 0 to 6 (detractor) | CS owner | 5 days | Call or email, find the cause, log it in Salesforce, set `followed_up = yes` |
| 7 to 8 (passive) | CS owner | next check-in | Ask what one change would make it a 9 |
| 9 to 10 (promoter) | CS owner | 2 weeks | Thank them. Ask for a case study or reference if the account fits |

The scorecard raises `DETRACTOR_NOT_FOLLOWED_UP` on day 6.

## Reading the comments

Group detractor and passive comments by theme each wave. Claude is good at
the first pass (see `prompts/nps_comment_themes.md`), but a person checks the
grouping before it goes to Product, because a wrong theme sends a roadmap
discussion in the wrong direction.

In the sample data the US region has an NPS of -33. Of its three
detractors, one is about slow reports and slow support answers, one about a
booking flow new staff find confusing, and one about training dates that
moved twice. Two of the three point at onboarding and training rather than
missing features, which makes it a Delivery topic for the VP's weekly update.
