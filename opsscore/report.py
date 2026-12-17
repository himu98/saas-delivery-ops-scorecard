"""Write the outputs: CSVs for Google Sheets, an HTML report, a weekly update."""
from __future__ import annotations

import csv
import html
from datetime import date
from pathlib import Path

from .controls import Finding

RAG_COLOURS = {"Green": "#1e8e3e", "Amber": "#e37400", "Red": "#c5221f"}
SEV_COLOURS = {"high": "#c5221f", "medium": "#e37400", "low": "#5f6368"}


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def headline(findings: list[Finding], cards: list[dict], cap: list[dict], nps: dict, util: int, conn) -> dict:
    in_delivery = conn.execute("SELECT COUNT(*) FROM projects WHERE phase NOT IN ('Live')").fetchone()[0]
    return {
        "projects_in_delivery": in_delivery,
        "go_live_overdue": sum(f.code == "GO_LIVE_OVERDUE" for f in findings),
        "high_findings": sum(f.severity == "high" for f in findings),
        "red_accounts": sum(c["rag"] == "Red" for c in cards),
        "arr_in_red_eur": sum(c["arr_eur"] for c in cards if c["rag"] == "Red"),
        "nps": nps["nps"],
        "nps_response_rate_pct": nps["response_rate_pct"],
        "team_utilisation_pct": util,
        "people_over_capacity": sum(c["status"] == "Over" for c in cap),
    }


def weekly_update(today: date, head: dict, findings: list[Finding], cards: list[dict], nps: dict) -> str:
    """Short text the VP can paste into Slack or Notion. Facts only, no adjectives."""
    lines = [f"Operations update, week of {today.isoformat()}", ""]
    lines.append(
        f"Delivery: {head['projects_in_delivery']} projects in progress, {head['go_live_overdue']} past their go-live date. "
        f"Team booked at {head['team_utilisation_pct']}% of available hours, {head['people_over_capacity']} people over capacity."
    )
    lines.append(
        f"Customers: {head['red_accounts']} accounts in Red (EUR {head['arr_in_red_eur']:,} ARR). "
        f"{nps['survey']} NPS is {nps['nps']} from {nps['responses']} responses ({nps['response_rate_pct']}% response rate)."
    )
    lines += ["", "Needs a decision or a nudge this week:"]
    for f in [f for f in findings if f.severity == "high"]:
        if f.area == "Capacity":
            lines.append(f"- {f.message}. Owner: {f.owner}")
        else:
            lines.append(f"- {f.ref} ({f.account}): {f.message}. Owner: {f.owner}")
    reds = [c for c in cards if c["rag"] == "Red"]
    if reds:
        lines += ["", "Red accounts:"]
        for c in reds:
            lines.append(f"- {c['account_name']} ({c['region']}, EUR {c['arr_eur']:,} ARR), score {c['score']}: {c['reasons']}")
    return "\n".join(lines) + "\n"


def html_report(today: date, head: dict, findings: list[Finding], cards: list[dict], cap: list[dict], nps: dict) -> str:
    e = html.escape

    def tiles() -> str:
        items = [
            ("Projects in delivery", head["projects_in_delivery"]),
            ("Past go-live date", head["go_live_overdue"]),
            ("High priority findings", head["high_findings"]),
            ("Accounts in Red", head["red_accounts"]),
            ("ARR in Red accounts", f"EUR {head['arr_in_red_eur']:,}"),
            (f"NPS ({e(str(nps['survey']))})", nps["nps"]),
            ("NPS response rate", f"{head['nps_response_rate_pct']}%"),
            ("Team utilisation", f"{head['team_utilisation_pct']}%"),
        ]
        return "".join(f'<div class="tile"><div class="v">{v}</div><div class="l">{l}</div></div>' for l, v in items)

    def findings_rows() -> str:
        return "".join(
            f'<tr><td><span class="pill" style="background:{SEV_COLOURS[f.severity]}">{f.severity}</span></td>'
            f"<td>{e(f.area)}</td><td><code>{e(f.code)}</code></td><td>{e(f.ref)}</td><td>{e(f.account)}</td>"
            f"<td>{e(f.message)}</td><td>{e(f.owner)}</td></tr>"
            for f in findings
        )

    def card_rows() -> str:
        return "".join(
            f'<tr><td><span class="pill" style="background:{RAG_COLOURS[c["rag"]]}">{c["rag"]}</span></td>'
            f"<td>{c['score']}</td><td>{e(c['account_name'])}</td><td>{e(c['region'])}</td><td>{e(c['phase'])}</td>"
            f"<td class='num'>{c['arr_eur']:,}</td><td>{'' if c['account_nps'] is None else c['account_nps']}</td>"
            f"<td>{e(c['reasons'])}</td><td>{e(c['cs_owner'] or '')}</td></tr>"
            for c in cards
        )

    def cap_rows() -> str:
        out = []
        for c in cap:
            pct = c["utilisation_pct"] or 0
            colour = "#c5221f" if c["status"] == "Over" else "#5f6368" if c["status"] == "Under" else "#1e8e3e"
            out.append(
                f"<tr><td>{e(c['person'])}</td><td>{e(c['role'])}</td><td class='num'>{c['booked_hours']:g} / {c['available_hours']:g}h</td>"
                f"<td><div class='bar'><div style='width:{min(pct, 150) / 1.5:.0f}%;background:{colour}'></div>"
                f"<span class='mark'></span></div></td><td class='num'>{pct}%</td><td>{c['status']}</td></tr>"
            )
        return "".join(out)

    def nps_rows() -> str:
        return "".join(
            f"<tr><td>{e(r['region'])}</td><td class='num'>{r['nps']}</td><td class='num'>{r['responses']}</td>"
            f"<td class='num'>{r['promoters']}</td><td class='num'>{r['passives']}</td><td class='num'>{r['detractors']}</td>"
            f"<td class='num'>{'' if r['response_rate_pct'] is None else str(r['response_rate_pct']) + '%'}</td></tr>"
            for r in nps["by_region"]
        )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Operations scorecard {today.isoformat()}</title>
<style>
 body{{font-family:Arial,Helvetica,sans-serif;color:#202124;margin:24px;font-size:13px;background:#fff}}
 h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:16px;margin:28px 0 8px;border-bottom:2px solid #1a73e8;padding-bottom:4px}}
 .sub{{color:#5f6368;margin-bottom:16px}}
 .tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
 .tile{{border:1px solid #dadce0;border-radius:8px;padding:10px 12px}} .tile .v{{font-size:22px;font-weight:bold}} .tile .l{{color:#5f6368}}
 table{{border-collapse:collapse;width:100%}} th,td{{border-bottom:1px solid #e8eaed;padding:6px 8px;text-align:left;vertical-align:top}}
 th{{background:#f1f3f4;font-weight:bold}} td.num,th.num{{text-align:right;white-space:nowrap}}
 .pill{{color:#fff;border-radius:10px;padding:2px 8px;font-size:11px;font-weight:bold}}
 .bar{{position:relative;height:12px;background:#f1f3f4;border-radius:6px;width:220px}} .bar div{{height:12px;border-radius:6px}}
 .bar .mark{{position:absolute;left:66.7%;top:-3px;height:18px;border-left:2px dashed #202124}}
 code{{font-size:11px}} .note{{color:#5f6368;font-size:12px}}
 @media print{{body{{margin:0}} h2{{break-after:avoid}} tr{{break-inside:avoid}}}}
</style></head><body>
<h1>Operations scorecard</h1>
<div class="sub">Run on {today.isoformat()} from CSV exports (Salesforce accounts, project tracker, support tickets, NPS survey, capacity plan). Sample data.</div>
<div class="tiles">{tiles()}</div>
<h2>What needs attention ({len(findings)} findings)</h2>
<table><tr><th>Severity</th><th>Area</th><th>Control</th><th>Ref</th><th>Account</th><th>Detail</th><th>Owner</th></tr>{findings_rows()}</table>
<h2>Customer health scorecard</h2>
<table><tr><th>RAG</th><th>Score</th><th>Account</th><th>Region</th><th>Phase</th><th class='num'>ARR (EUR)</th><th>NPS</th><th>Why</th><th>CS owner</th></tr>{card_rows()}</table>
<p class="note">Score starts at 100 and loses points for each warning sign. Green 75+, Amber 50 to 74, Red under 50. Weights in docs/METRICS.md.</p>
<h2>Team capacity, next 4 weeks</h2>
<table><tr><th>Person</th><th>Role</th><th class='num'>Booked / available</th><th>Load (dashed line = 100%)</th><th class='num'>%</th><th>Status</th></tr>{cap_rows()}</table>
<h2>NPS by region, {e(str(nps['survey']))}</h2>
<table><tr><th>Region</th><th class='num'>NPS</th><th class='num'>Responses</th><th class='num'>Promoters</th><th class='num'>Passives</th><th class='num'>Detractors</th><th class='num'>Response rate</th></tr>{nps_rows()}</table>
<p class="note">Overall NPS {nps['nps']} from {nps['responses']} responses out of {nps['invited']} invited.</p>
</body></html>
"""


def write_all(out_dir: Path, today: date, conn, findings, cards, cap, nps, util) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    head = headline(findings, cards, cap, nps, util, conn)
    write_csv(out_dir / "findings.csv", [f.as_dict() for f in findings])
    write_csv(out_dir / "scorecard.csv", cards)
    write_csv(out_dir / "capacity.csv", cap)
    write_csv(out_dir / "nps_by_region.csv", nps["by_region"])
    (out_dir / "ops_report.html").write_text(html_report(today, head, findings, cards, cap, nps), encoding="utf-8")
    (out_dir / "weekly_update.md").write_text(weekly_update(today, head, findings, cards, nps), encoding="utf-8")
    return head
