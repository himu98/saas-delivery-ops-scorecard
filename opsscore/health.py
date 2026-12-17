"""Customer health scorecard: one score and colour per account, with reasons.

Score starts at 100 and loses points for each warning sign. The weights are
deliberately simple so a Customer Success manager can explain any score in
one sentence. See docs/METRICS.md for the reasoning behind each number.
"""
from __future__ import annotations

import sqlite3
from datetime import date

from .controls import Finding
from .metrics import run_sql

DEDUCTIONS = {
    "nps_negative": 25,      # account NPS below 0
    "nps_low": 10,           # account NPS 0 to 29
    "open_p1": 30,           # each open P1 ticket: one is enough to leave Green
    "open_p2": 10,           # each open P2 ticket
    "GO_LIVE_OVERDUE": 20,
    "GO_LIVE_AT_RISK": 10,
    "STALE_PROJECT": 10,
    "NO_PROJECT_MANAGER": 10,
    "UNSTAFFED_PROJECT": 10,
    "NO_SCOPE_DOC": 5,
    "SIGNED_WITHOUT_PROJECT": 15,
    "DETRACTOR_NOT_FOLLOWED_UP": 10,
}
GREEN_FROM = 75
AMBER_FROM = 50


def rag(score: int) -> str:
    return "Green" if score >= GREEN_FROM else "Amber" if score >= AMBER_FROM else "Red"


def scorecard(conn: sqlite3.Connection, findings: list[Finding], today: date) -> list[dict]:
    rows = run_sql(conn, "account_rollup")
    # Map project and response ids back to accounts so findings land on the right customer.
    project_account = {r["project_id"]: r["account_id"] for r in conn.execute("SELECT project_id, account_id FROM projects")}
    response_account = {r["response_id"]: r["account_id"] for r in conn.execute("SELECT response_id, account_id FROM nps_responses")}

    account_ids = {r["account_id"] for r in rows}

    by_account: dict[str, list[Finding]] = {}
    for f in findings:
        acc = project_account.get(f.ref) or response_account.get(f.ref) or (f.ref if f.ref in account_ids else None)
        if acc and f.code in DEDUCTIONS:
            by_account.setdefault(acc, []).append(f)

    out = []
    for r in rows:
        score = 100
        reasons: list[str] = []
        nps_val = r["account_nps"]
        if nps_val is not None and nps_val < 0:
            score -= DEDUCTIONS["nps_negative"]
            reasons.append(f"NPS {nps_val}")
        elif nps_val is not None and nps_val < 30:
            score -= DEDUCTIONS["nps_low"]
            reasons.append(f"NPS {nps_val}")
        if r["open_p1"]:
            score -= DEDUCTIONS["open_p1"] * r["open_p1"]
            reasons.append(f"{r['open_p1']} open P1")
        if r["open_p2"]:
            score -= DEDUCTIONS["open_p2"] * r["open_p2"]
            reasons.append(f"{r['open_p2']} open P2")
        seen: set[str] = set()
        for f in by_account.get(r["account_id"], []):
            if f.code in seen:  # two unanswered detractors count once
                continue
            seen.add(f.code)
            score -= DEDUCTIONS[f.code]
            reasons.append(f.code.replace("_", " ").lower())
        score = max(score, 0)
        out.append({
            "account_id": r["account_id"],
            "account_name": r["account_name"],
            "region": r["region"],
            "segment": r["segment"],
            "arr_eur": r["arr_eur"],
            "cs_owner": r["cs_owner"],
            "phase": r["phase"] or ("Not started" if r["contract_signed"] else ""),
            "account_nps": nps_val,
            "open_p1": r["open_p1"],
            "open_p2": r["open_p2"],
            "score": score,
            "rag": rag(score),
            "reasons": "; ".join(reasons) or "no warning signs",
        })
    return sorted(out, key=lambda x: (x["score"], -x["arr_eur"]))
