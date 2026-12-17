# Prompt: group NPS comments into themes

Used with Claude on the comments from `data/nps_responses.csv` (or the survey
tool export). Remove names and emails before pasting. A person checks the
output before it is shared.

```
Below are NPS comments from hotel and venue customers of a sales and events
CRM. Each line is: score | region | comment.

Group the comments into at most 6 themes. For each theme give:
- a short name (3 to 5 words)
- how many comments, and how many of them are detractors (0 to 6)
- the 1 or 2 comments that show it best, quoted exactly
- whether it is mainly about the product, the project (implementation), or support

Do not invent themes that only one comment supports; put those under "Other".
Do not summarise the overall mood. Only the themes.

Comments:
<paste here>
```

# Prompt: draft the weekly update from the scorecard

```
Here is this week's weekly_update.md from the ops scorecard and last week's.
Write a 120-word update for the VP Delivery in plain sentences:
what got better, what got worse, and the 3 decisions needed this week with
the owner for each. Use only numbers that appear in the two files.
```
