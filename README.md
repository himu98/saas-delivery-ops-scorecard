# SaaS delivery ops scorecard

A weekly operations scorecard for a B2B SaaS delivery team, built from the
CSV exports the team already has: Salesforce accounts, the project tracker,
support tickets, the NPS survey and a capacity sheet.

One command turns those exports into:

- **Controls** that flag gaps early: go-lives slipping, projects nobody updated,
  signed customers with no project, P1 tickets left open, unhappy customers
  nobody called back.
- **A customer health scorecard**: a score, a Red / Amber / Green colour and
  the reasons, per account.
- **A capacity view** for the next four weeks that counts planned leave.
- **NPS by region** with response rates.
- **A weekly update** in plain text the VP can paste into Slack or Notion.

I built it to practise the Operations Analyst work at a hospitality SaaS
company: keeping delivery on track, capacity planning, NPS, KPI reporting.
The sample customers are invented hotel groups and venues.

## Run it (Windows, macOS or Linux)

Needs Python 3.10 or newer. No packages to install.

```
git clone https://github.com/himu98/saas-delivery-ops-scorecard.git
cd saas-delivery-ops-scorecard
python -m opsscore --today 2026-12-14
python -m unittest discover -s tests -t .
```

Open `out/ops_report.html` in a browser. Output:

```
Operations scorecard for 2026-12-14
  projects in delivery : 11 (2 past go-live)
  findings             : 15 (10 high)
  accounts in Red      : 2 (EUR 147,000 ARR)
  NPS Q4-2026          : 20 (20 responses, 36% response rate)
  team utilisation     : 96% (2 over capacity)
```

`--today` pins the date so the sample gives the same result every time. On
real exports, leave it out.

## What comes out

| File | For |
|---|---|
| `out/ops_report.html` | The full report: headline numbers, findings, scorecard, capacity, NPS |
| `out/weekly_update.md` | The Monday update for the VP Delivery |
| `out/findings.csv` | Every finding with owner, to import into Google Sheets or Jira |
| `out/scorecard.csv` | Account health, for the Google Sheet in `apps_script/` |
| `out/capacity.csv` | Booked vs available hours per person |
| `out/nps_by_region.csv` | NPS, promoters, detractors and response rate by region |

## How it is built

```
data/*.csv                     exports (Salesforce, tracker, support, survey, capacity)
   |
opsscore/db.py                 loads them into SQLite, clear error if a column is missing
   |
opsscore/sql/*.sql             NPS by region, capacity, account roll-up (plain SQL)
opsscore/controls.py           the rules, thresholds at the top of the file
opsscore/health.py             health score and RAG with reasons
   |
opsscore/report.py             HTML report, weekly update, CSVs
apps_script/Scorecard.gs       Google Sheets menu: colour RAG rows, email the Red accounts
```

## Docs

- [Metric definitions](docs/METRICS.md): NPS, utilisation, health score weights, every control threshold.
- [Delivery process](docs/DELIVERY_PROCESS.md): signature to go-live with exit checks per phase, a RACI, and the weekly rhythm.
- [NPS program](docs/NPS_PROGRAM.md): who gets surveyed when, response rate target, closing the loop with detractors.
- [Sample data](docs/SAMPLE_DATA.md): the problems planted in the data and what should be flagged.
- [Claude prompts](prompts/nps_comment_themes.md): grouping NPS comments into themes, drafting the weekly update.

## Tests

12 tests check every planted problem is caught, that cases inside their grace
period are not, the NPS and capacity maths against hand counts, the RAG
boundaries, and a CSV saved from Excel (with a byte order mark).

## What I would add next

- Read Salesforce and Jira directly through their APIs instead of CSV exports.
- Keep each week's results to show trends: is the number of overdue go-lives going down?
- Check the health score weights against real renewals once there is a year of data.

## Author

Shakib Hasan Himu · [LinkedIn](https://linkedin.com/in/shakib-hasan-himu) · [GitHub](https://github.com/himu98)
