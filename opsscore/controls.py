"""Controls: rules that flag delivery and customer gaps early.

Each rule is one small function over the database, so adding a control is a
few lines and a test. Thresholds sit at the top of the file where the team
can argue about them in a pull request instead of in a spreadsheet cell.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, asdict
from datetime import date

from .metrics import capacity

STALE_DAYS = 14             # project tracker not updated for two weeks
AT_RISK_WINDOW_DAYS = 14    # go-live within two weeks...
EARLY_PHASES = ("Kickoff", "Configuration", "Data migration")  # ...while still in one of these
SIGNED_GRACE_DAYS = 7       # a signed contract should have a project within a week
P1_MAX_OPEN_DAYS = 3
DETRACTOR_FOLLOW_UP_DAYS = 5

PHASES = ["Kickoff", "Configuration", "Data migration", "Training", "Go-live", "Hypercare", "Live"]


@dataclass
class Finding:
    code: str
    severity: str        # high, medium, low
    area: str            # Delivery, Customer, Capacity, Data quality
    ref: str             # project, ticket, response or person id
    account: str         # account name, or "" for team-level findings
    owner: str           # who should act
    message: str

    def as_dict(self) -> dict:
        return asdict(self)


def days_between(a: str, b: date) -> int:
    return (b - date.fromisoformat(a)).days


def run_controls(conn: sqlite3.Connection, today: date) -> list[Finding]:
    findings: list[Finding] = []
    for rule in (_delivery, _signed_without_project, _unknown_accounts, _tickets, _detractors, _capacity):
        findings.extend(rule(conn, today))
    order = {"high": 0, "medium": 1, "low": 2}
    areas = {"Delivery": 0, "Customer": 1, "Capacity": 2, "Data quality": 3}
    return sorted(findings, key=lambda f: (order[f.severity], areas[f.area], f.ref))


def _delivery(conn: sqlite3.Connection, today: date) -> list[Finding]:
    out: list[Finding] = []
    rows = conn.execute(
        """SELECT p.*, a.account_name,
                  (SELECT COUNT(*) FROM assignments s WHERE s.project_id = p.project_id) AS staffed
           FROM projects p LEFT JOIN accounts a ON a.account_id = p.account_id
           WHERE p.phase <> 'Live'"""
    ).fetchall()
    for p in rows:
        name = p["account_name"] or p["account_id"]
        pm = p["project_manager"] or "VP Delivery"
        live = p["actual_go_live"] is not None

        if p["project_manager"] is None:
            out.append(Finding("NO_PROJECT_MANAGER", "high", "Delivery", p["project_id"], name, "VP Delivery",
                               f"No project manager assigned ({p['phase']} phase)"))
        if p["staffed"] == 0:
            out.append(Finding("UNSTAFFED_PROJECT", "high", "Delivery", p["project_id"], name, "VP Delivery",
                               "Nobody is booked on this project in the capacity plan"))
        if not live and p["planned_go_live"]:
            days_to_go_live = -days_between(p["planned_go_live"], today)
            if days_to_go_live < 0:
                out.append(Finding("GO_LIVE_OVERDUE", "high", "Delivery", p["project_id"], name, pm,
                                   f"Planned go-live {p['planned_go_live']} passed {-days_to_go_live} days ago, still in {p['phase']}"))
            elif days_to_go_live <= AT_RISK_WINDOW_DAYS and p["phase"] in EARLY_PHASES:
                out.append(Finding("GO_LIVE_AT_RISK", "medium", "Delivery", p["project_id"], name, pm,
                                   f"Go-live in {days_to_go_live} days but still in {p['phase']}"))
        if p["last_update"] and days_between(p["last_update"], today) > STALE_DAYS:
            out.append(Finding("STALE_PROJECT", "medium", "Delivery", p["project_id"], name, pm,
                               f"Tracker not updated for {days_between(p['last_update'], today)} days"))
        if p["scope_doc"] is None:
            out.append(Finding("NO_SCOPE_DOC", "medium", "Delivery", p["project_id"], name, pm,
                               "No signed scope document linked"))
    return out


def _signed_without_project(conn: sqlite3.Connection, today: date) -> list[Finding]:
    rows = conn.execute(
        """SELECT a.* FROM accounts a
           WHERE a.contract_signed IS NOT NULL
             AND NOT EXISTS (SELECT 1 FROM projects p WHERE p.account_id = a.account_id)"""
    ).fetchall()
    return [
        Finding("SIGNED_WITHOUT_PROJECT", "high", "Delivery", a["account_id"], a["account_name"], "VP Delivery",
                f"Contract signed {a['contract_signed']} ({days_between(a['contract_signed'], today)} days ago), no delivery project yet")
        for a in rows
        if days_between(a["contract_signed"], today) > SIGNED_GRACE_DAYS
    ]


def _unknown_accounts(conn: sqlite3.Connection, today: date) -> list[Finding]:
    rows = conn.execute(
        """SELECT p.project_id, p.account_id, p.project_manager FROM projects p
           WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.account_id = p.account_id)"""
    ).fetchall()
    return [
        Finding("PROJECT_UNKNOWN_ACCOUNT", "medium", "Data quality", r["project_id"], r["account_id"],
                r["project_manager"] or "Ops", f"Account {r['account_id']} is not in the Salesforce export. Typo or deleted account?")
        for r in rows
    ]


def _tickets(conn: sqlite3.Connection, today: date) -> list[Finding]:
    rows = conn.execute(
        """SELECT t.*, a.account_name, a.cs_owner FROM tickets t
           LEFT JOIN accounts a ON a.account_id = t.account_id
           WHERE t.status <> 'Resolved' AND t.priority = 'P1'"""
    ).fetchall()
    return [
        Finding("P1_OPEN_TOO_LONG", "high", "Customer", t["ticket_id"], t["account_name"] or t["account_id"],
                "Support lead", f"P1 ticket open for {days_between(t['created'], today)} days")
        for t in rows
        if days_between(t["created"], today) > P1_MAX_OPEN_DAYS
    ]


def _detractors(conn: sqlite3.Connection, today: date) -> list[Finding]:
    rows = conn.execute(
        """SELECT r.*, a.account_name, a.cs_owner FROM nps_responses r
           LEFT JOIN accounts a ON a.account_id = r.account_id
           WHERE r.score <= 6 AND COALESCE(r.followed_up, 'no') <> 'yes'"""
    ).fetchall()
    return [
        Finding("DETRACTOR_NOT_FOLLOWED_UP", "high", "Customer", r["response_id"], r["account_name"] or r["account_id"],
                r["cs_owner"] or "Customer Success",
                f"Scored {r['score']} on {r['submitted']}, no follow-up after {days_between(r['submitted'], today)} days"
                + (f': "{r["comment"]}"' if r["comment"] else ""))
        for r in rows
        if days_between(r["submitted"], today) > DETRACTOR_FOLLOW_UP_DAYS
    ]


def _capacity(conn: sqlite3.Connection, today: date) -> list[Finding]:
    out: list[Finding] = []
    for r in capacity(conn):
        if r["status"] == "Over":
            leave = f", {r['pto_days_next_4_weeks']:g} days of leave planned" if r["pto_days_next_4_weeks"] else ""
            out.append(Finding("OVER_CAPACITY", "high", "Capacity", r["person"], "", "VP Delivery",
                               f"{r['person']} is booked {r['booked_hours']:g}h a week against {r['available_hours']:g}h available ({r['utilisation_pct']}%){leave}"))
        elif r["status"] == "Under":
            out.append(Finding("UNDER_CAPACITY", "low", "Capacity", r["person"], "", "VP Delivery",
                               f"{r['person']} has {r['available_hours'] - r['booked_hours']:g}h a week free ({r['utilisation_pct']}% booked)"))
    return out
