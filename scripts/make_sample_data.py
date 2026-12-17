"""Write the sample CSV exports in data/.

The data is invented: fictional hotel groups, people and numbers. Each
problem the scorecard should catch is planted on purpose and listed in
docs/SAMPLE_DATA.md, so the tests can check that every one is found.

Run:  python scripts/make_sample_data.py
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

ACCOUNTS = [
    # account_id, account_name, region, segment, properties, arr_eur, contract_signed, cs_owner
    ("A001", "Harbourline Hotels", "Europe", "Hotel group", 12, 96000, "2026-05-04", "Claire"),
    ("A002", "Saffron Coast Resorts", "Middle East", "Hotel group", 9, 81000, "2026-06-15", "Omar"),
    ("A003", "Maison Verger", "Europe", "Independent", 1, 9000, "2026-09-01", "Claire"),
    ("A004", "Northgate Conference Centre", "Europe", "Venue", 1, 14000, "2026-08-10", "Claire"),
    ("A005", "Lotus Bay Hotels", "Asia", "Hotel group", 6, 52000, "2026-07-20", "Mei"),
    ("A006", "Kestrel Urban Stays", "US", "Hotel group", 14, 118000, "2026-04-02", "Jordan"),
    ("A007", "Alpenrose Lodge", "Europe", "Independent", 1, 8000, "2026-10-05", "Claire"),
    ("A008", "Desert Pearl Hotels", "Middle East", "Hotel group", 7, 63000, "2026-09-14", "Omar"),
    ("A009", "Riverside Events Hall", "US", "Venue", 1, 12000, "2026-06-01", "Jordan"),
    ("A010", "Coral Reef Retreats", "Asia", "Hotel group", 5, 41000, "2026-03-10", "Mei"),
    ("A011", "Old Mill Inn", "Europe", "Independent", 1, 7000, "2026-02-02", "Claire"),
    ("A012", "Skyline Business Hotels", "Asia", "Hotel group", 8, 70000, "2026-11-23", "Mei"),
    ("A013", "Grand Atrium Venues", "US", "Venue", 3, 29000, "2026-05-18", "Jordan"),
    ("A014", "Cedar & Stone Hotels", "Middle East", "Hotel group", 4, 38000, "2026-01-12", "Omar"),
    ("A015", "Bluewater Marina Hotel", "Europe", "Independent", 1, 9500, "2026-12-10", "Claire"),
    ("A016", "Lantern Quarter Hotels", "Asia", "Hotel group", 3, 27000, "2025-11-03", "Mei"),
]

PROJECTS = [
    # project_id, account_id, project_manager, phase, planned_go_live, actual_go_live, last_update, scope_doc
    ("P01", "A001", "Sofia", "Data migration", "2026-12-21", "", "2026-12-11", "yes"),
    ("P02", "A002", "Sofia", "Training", "2027-01-12", "", "2026-12-12", "yes"),
    ("P03", "A003", "Luca", "Configuration", "2026-12-01", "", "2026-12-09", "yes"),
    ("P04", "A004", "Luca", "Kickoff", "2027-02-15", "", "2026-11-20", "yes"),
    ("P05", "A005", "Aiko", "Configuration", "2027-02-01", "", "2026-12-10", ""),
    ("P06", "A006", "Sofia", "Hypercare", "2026-11-16", "2026-11-18", "2026-12-08", "yes"),
    ("P07", "A007", "", "Kickoff", "2027-03-01", "", "2026-12-02", "yes"),
    ("P08", "A008", "Aiko", "Data migration", "2027-01-25", "", "2026-12-13", "yes"),
    ("P09", "A009", "Luca", "Go-live", "2026-12-15", "", "2026-12-14", "yes"),
    ("P10", "A010", "Aiko", "Live", "2026-07-01", "2026-07-08", "2026-08-05", "yes"),
    ("P11", "A011", "Luca", "Live", "2026-04-15", "2026-04-20", "2026-05-20", "yes"),
    ("P12", "A013", "Sofia", "Training", "2026-12-05", "", "2026-12-12", "yes"),
    ("P13", "A099", "Luca", "Configuration", "2027-01-30", "", "2026-12-10", "yes"),
    ("P14", "A014", "Aiko", "Live", "2026-03-25", "2026-03-30", "2026-04-28", "yes"),
    ("P15", "A016", "Sofia", "Live", "2026-01-10", "2026-01-15", "2026-02-12", "yes"),
]

TEAM = [
    # person, role, weekly_hours, pto_days_next_4_weeks
    ("Sofia", "Project Manager", 40, 0),
    ("Luca", "Project Manager", 40, 5),
    ("Aiko", "Project Manager", 32, 0),
    ("Ravi", "Solution Consultant", 40, 0),
    ("Elena", "Solution Consultant", 40, 10),
    ("Tom", "Data Migration Specialist", 40, 0),
]

ASSIGNMENTS = [
    # person, project_id, hours_per_week
    ("Sofia", "P01", 16), ("Sofia", "P02", 12), ("Sofia", "P06", 6), ("Sofia", "P12", 12),
    ("Luca", "P03", 8), ("Luca", "P04", 4), ("Luca", "P09", 10), ("Luca", "P13", 6),
    ("Aiko", "P05", 8), ("Aiko", "P08", 10),
    ("Ravi", "P01", 10), ("Ravi", "P02", 8), ("Ravi", "P05", 12), ("Ravi", "P08", 8),
    ("Elena", "P03", 10), ("Elena", "P09", 10), ("Elena", "P12", 8),
    ("Tom", "P01", 20), ("Tom", "P08", 16),
]

TICKETS = [
    # ticket_id, account_id, created, priority, status, resolved
    ("SUP-101", "A006", "2026-12-08", "P1", "Open", ""),
    ("SUP-102", "A006", "2026-12-02", "P2", "Open", ""),
    ("SUP-103", "A006", "2026-11-25", "P2", "Resolved", "2026-11-27"),
    ("SUP-104", "A002", "2026-12-13", "P1", "Open", ""),
    ("SUP-105", "A010", "2026-12-01", "P3", "Resolved", "2026-12-03"),
    ("SUP-106", "A010", "2026-12-09", "P3", "Open", ""),
    ("SUP-107", "A011", "2026-11-30", "P3", "Resolved", "2026-12-01"),
    ("SUP-108", "A013", "2026-12-04", "P2", "Open", ""),
    ("SUP-109", "A013", "2026-12-10", "P2", "Open", ""),
    ("SUP-110", "A014", "2026-11-18", "P3", "Resolved", "2026-11-20"),
    ("SUP-111", "A016", "2026-12-11", "P3", "Open", ""),
    ("SUP-112", "A001", "2026-12-07", "P3", "Resolved", "2026-12-08"),
    ("SUP-113", "A009", "2026-12-12", "P2", "Resolved", "2026-12-13"),
    ("SUP-114", "A014", "2026-12-06", "P2", "Resolved", "2026-12-09"),
]

INVITES = [
    # account_id, survey, invited
    ("A006", "Q4-2026", 12), ("A010", "Q4-2026", 6), ("A011", "Q4-2026", 3),
    ("A013", "Q4-2026", 5), ("A014", "Q4-2026", 6), ("A016", "Q4-2026", 4),
    ("A002", "Q4-2026", 8), ("A001", "Q4-2026", 10), ("A003", "Q4-2026", 2),
]

NPS = [
    # response_id, account_id, survey, score, comment, submitted, followed_up
    ("R01", "A006", "Q4-2026", 3, "Reports are slow and support takes days to answer", "2026-12-01", "no"),
    ("R02", "A006", "Q4-2026", 5, "Group booking flow is confusing for new staff", "2026-12-02", "no"),
    ("R03", "A006", "Q4-2026", 8, "", "2026-12-03", "no"),
    ("R04", "A006", "Q4-2026", 9, "Big step up from spreadsheets", "2026-12-03", "no"),
    ("R05", "A010", "Q4-2026", 10, "Proposals take minutes now", "2026-11-28", "no"),
    ("R06", "A010", "Q4-2026", 9, "", "2026-11-29", "no"),
    ("R07", "A010", "Q4-2026", 7, "", "2026-12-01", "no"),
    ("R08", "A011", "Q4-2026", 9, "", "2026-11-30", "no"),
    ("R09", "A013", "Q4-2026", 4, "Training dates moved twice", "2026-12-04", "yes"),
    ("R10", "A013", "Q4-2026", 7, "", "2026-12-05", "no"),
    ("R11", "A014", "Q4-2026", 10, "Deposits are finally tracked properly", "2026-11-27", "no"),
    ("R12", "A014", "Q4-2026", 9, "", "2026-11-28", "no"),
    ("R13", "A014", "Q4-2026", 8, "", "2026-12-02", "no"),
    ("R14", "A016", "Q4-2026", 10, "", "2026-11-29", "no"),
    ("R15", "A016", "Q4-2026", 6, "Would like a mobile view for banquet managers", "2026-12-01", "yes"),
    ("R16", "A002", "Q4-2026", 8, "", "2026-12-06", "no"),
    ("R17", "A002", "Q4-2026", 9, "Project team answers fast", "2026-12-07", "no"),
    ("R18", "A001", "Q4-2026", 7, "", "2026-12-08", "no"),
    ("R19", "A001", "Q4-2026", 9, "", "2026-12-09", "no"),
    ("R20", "A003", "Q4-2026", 6, "Go-live date keeps slipping", "2026-12-12", "no"),
]

FILES = {
    "accounts.csv": (["account_id", "account_name", "region", "segment", "properties", "arr_eur", "contract_signed", "cs_owner"], ACCOUNTS),
    "delivery_projects.csv": (["project_id", "account_id", "project_manager", "phase", "planned_go_live", "actual_go_live", "last_update", "scope_doc"], PROJECTS),
    "team.csv": (["person", "role", "weekly_hours", "pto_days_next_4_weeks"], TEAM),
    "assignments.csv": (["person", "project_id", "hours_per_week"], ASSIGNMENTS),
    "support_tickets.csv": (["ticket_id", "account_id", "created", "priority", "status", "resolved"], TICKETS),
    "nps_invites.csv": (["account_id", "survey", "invited"], INVITES),
    "nps_responses.csv": (["response_id", "account_id", "survey", "score", "comment", "submitted", "followed_up"], NPS),
}


def main() -> None:
    DATA.mkdir(exist_ok=True)
    for name, (header, rows) in FILES.items():
        with open(DATA / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        print(f"wrote data/{name} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
