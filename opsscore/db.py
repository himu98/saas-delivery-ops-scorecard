"""Load the CSV exports into an in-memory SQLite database.

Each CSV is an export from a tool the Operations team already uses:
Salesforce (accounts), the project tracker in Jira or Notion (projects),
the support desk (tickets), the survey tool (NPS) and a capacity sheet
(team and assignments). Loading them into one database lets the metrics
be plain SQL joins, the same queries you would run in a warehouse.
"""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

# table -> (file name, columns with SQLite types)
SCHEMA: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "accounts": ("accounts.csv", [
        ("account_id", "TEXT PRIMARY KEY"), ("account_name", "TEXT"), ("region", "TEXT"),
        ("segment", "TEXT"), ("properties", "INTEGER"), ("arr_eur", "INTEGER"),
        ("contract_signed", "TEXT"), ("cs_owner", "TEXT"),
    ]),
    "projects": ("delivery_projects.csv", [
        ("project_id", "TEXT PRIMARY KEY"), ("account_id", "TEXT"), ("project_manager", "TEXT"),
        ("phase", "TEXT"), ("planned_go_live", "TEXT"), ("actual_go_live", "TEXT"),
        ("last_update", "TEXT"), ("scope_doc", "TEXT"),
    ]),
    "team": ("team.csv", [
        ("person", "TEXT PRIMARY KEY"), ("role", "TEXT"), ("weekly_hours", "REAL"),
        ("pto_days_next_4_weeks", "REAL"),
    ]),
    "assignments": ("assignments.csv", [
        ("person", "TEXT"), ("project_id", "TEXT"), ("hours_per_week", "REAL"),
    ]),
    "tickets": ("support_tickets.csv", [
        ("ticket_id", "TEXT PRIMARY KEY"), ("account_id", "TEXT"), ("created", "TEXT"),
        ("priority", "TEXT"), ("status", "TEXT"), ("resolved", "TEXT"),
    ]),
    "nps_invites": ("nps_invites.csv", [
        ("account_id", "TEXT"), ("survey", "TEXT"), ("invited", "INTEGER"),
    ]),
    "nps_responses": ("nps_responses.csv", [
        ("response_id", "TEXT PRIMARY KEY"), ("account_id", "TEXT"), ("survey", "TEXT"),
        ("score", "INTEGER"), ("comment", "TEXT"), ("submitted", "TEXT"), ("followed_up", "TEXT"),
    ]),
}


class DataError(Exception):
    """A CSV is missing, or a column the scorecard needs is not in it."""


def load(data_dir: str | Path) -> sqlite3.Connection:
    data_dir = Path(data_dir)
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    try:
        _fill(conn, data_dir)
    except Exception:
        conn.close()
        raise
    return conn


def _fill(conn: sqlite3.Connection, data_dir: Path) -> None:
    for table, (file_name, columns) in SCHEMA.items():
        path = data_dir / file_name
        if not path.exists():
            raise DataError(f"{file_name} not found in {data_dir}")
        names = [c for c, _ in columns]
        conn.execute(f"CREATE TABLE {table} ({', '.join(f'{c} {t}' for c, t in columns)})")

        # utf-8-sig drops the byte order mark Excel adds when it saves a CSV.
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            header = [h.strip() for h in (reader.fieldnames or [])]
            missing = [c for c in names if c not in header]
            if missing:
                raise DataError(f"{file_name} is missing column(s): {', '.join(missing)}")
            rows = []
            for raw in reader:
                row = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in raw.items() if k}
                rows.append(tuple(_value(row.get(c)) for c in names))
        try:
            conn.executemany(
                f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' for _ in names)})", rows
            )
        except sqlite3.IntegrityError as err:
            raise DataError(f"{file_name}: duplicate id ({err})") from err


def _value(v: str | None) -> str | None:
    # Empty cells become NULL so SQL "IS NULL" checks mean "blank in the export".
    return v if v not in (None, "") else None
