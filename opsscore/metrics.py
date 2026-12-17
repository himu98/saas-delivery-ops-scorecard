"""Metrics computed with the SQL files in opsscore/sql/."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parent / "sql"

OVER_PCT = 100   # booked above available hours
UNDER_PCT = 60   # room to take another project


def run_sql(conn: sqlite3.Connection, name: str, **params) -> list[dict]:
    sql = (SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def latest_survey(conn: sqlite3.Connection) -> str | None:
    row = conn.execute("SELECT MAX(survey) AS s FROM nps_responses").fetchone()
    return row["s"] if row else None


def nps(conn: sqlite3.Connection, survey: str | None = None) -> dict:
    survey = survey or latest_survey(conn)
    regions = run_sql(conn, "nps_by_region", survey=survey)
    total = conn.execute(
        """SELECT COUNT(*) AS n, SUM(score >= 9) AS p, SUM(score <= 6) AS d
           FROM nps_responses WHERE survey = ?""",
        (survey,),
    ).fetchone()
    invited = conn.execute("SELECT SUM(invited) FROM nps_invites WHERE survey = ?", (survey,)).fetchone()[0] or 0
    n = total["n"] or 0
    return {
        "survey": survey,
        "responses": n,
        "invited": invited,
        "response_rate_pct": round(100 * n / invited) if invited else None,
        "nps": round(100 * ((total["p"] or 0) - (total["d"] or 0)) / n) if n else None,
        "by_region": regions,
    }


def capacity(conn: sqlite3.Connection) -> list[dict]:
    rows = run_sql(conn, "capacity")
    for r in rows:
        u = r["utilisation_pct"]
        r["status"] = "Over" if u is not None and u > OVER_PCT else "Under" if u is not None and u < UNDER_PCT else "OK"
    return rows


def team_utilisation(rows: list[dict]) -> int:
    available = sum(r["available_hours"] for r in rows)
    booked = sum(r["booked_hours"] for r in rows)
    return round(100 * booked / available) if available else 0
