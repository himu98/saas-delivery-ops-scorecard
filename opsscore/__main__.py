"""Command line entry point.

    python -m opsscore --data data --out out --today 2026-12-14

Exit code is 1 when there are high severity findings and --fail-on-high is
set, so a scheduled run can alert someone.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import controls, db, health, metrics, report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="opsscore", description="Operations scorecard from CSV exports")
    ap.add_argument("--data", default="data", help="folder with the CSV exports")
    ap.add_argument("--out", default="out", help="folder for the reports")
    ap.add_argument("--today", help="run date YYYY-MM-DD (default: today)")
    ap.add_argument("--survey", help="NPS survey wave (default: latest)")
    ap.add_argument("--fail-on-high", action="store_true", help="exit 1 if any high severity finding")
    args = ap.parse_args(argv)

    today = date.fromisoformat(args.today) if args.today else date.today()
    try:
        conn = db.load(args.data)
    except db.DataError as err:
        print(f"Data problem: {err}", file=sys.stderr)
        return 2

    findings = controls.run_controls(conn, today)
    cards = health.scorecard(conn, findings, today)
    cap = metrics.capacity(conn)
    nps = metrics.nps(conn, args.survey)
    util = metrics.team_utilisation(cap)
    head = report.write_all(Path(args.out), today, conn, findings, cards, cap, nps, util)

    print(f"Operations scorecard for {today.isoformat()}")
    print(f"  projects in delivery : {head['projects_in_delivery']} ({head['go_live_overdue']} past go-live)")
    print(f"  findings             : {len(findings)} ({head['high_findings']} high)")
    print(f"  accounts in Red      : {head['red_accounts']} (EUR {head['arr_in_red_eur']:,} ARR)")
    print(f"  NPS {nps['survey']}         : {nps['nps']} ({nps['responses']} responses, {nps['response_rate_pct']}% response rate)")
    print(f"  team utilisation     : {util}% ({head['people_over_capacity']} over capacity)")
    print(f"Reports written to {Path(args.out).resolve()}")
    print("  ops_report.html, weekly_update.md, findings.csv, scorecard.csv, capacity.csv, nps_by_region.csv")
    return 1 if args.fail_on_high and head["high_findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
