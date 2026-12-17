import csv
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from opsscore import controls, db, health, metrics, report

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TODAY = date(2026, 12, 14)


def load():
    return db.load(DATA)


def codes(findings, ref):
    return sorted(f.code for f in findings if f.ref == ref)


class ControlsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = load()
        cls.addClassCleanup(cls.conn.close)
        cls.findings = controls.run_controls(cls.conn, TODAY)

    def test_every_planted_delivery_problem_is_found(self):
        f = self.findings
        self.assertEqual(codes(f, "P01"), ["GO_LIVE_AT_RISK"])
        self.assertEqual(codes(f, "P03"), ["GO_LIVE_OVERDUE"])
        self.assertEqual(codes(f, "P04"), ["STALE_PROJECT"])
        self.assertEqual(codes(f, "P05"), ["NO_SCOPE_DOC"])
        self.assertEqual(codes(f, "P07"), ["NO_PROJECT_MANAGER", "UNSTAFFED_PROJECT"])
        self.assertEqual(codes(f, "P12"), ["GO_LIVE_OVERDUE"])
        self.assertEqual(codes(f, "P13"), ["PROJECT_UNKNOWN_ACCOUNT"])
        self.assertEqual(codes(f, "A012"), ["SIGNED_WITHOUT_PROJECT"])

    def test_customer_and_capacity_problems_are_found(self):
        f = self.findings
        self.assertEqual(codes(f, "SUP-101"), ["P1_OPEN_TOO_LONG"])
        self.assertEqual(codes(f, "R01"), ["DETRACTOR_NOT_FOLLOWED_UP"])
        self.assertEqual(codes(f, "R02"), ["DETRACTOR_NOT_FOLLOWED_UP"])
        self.assertEqual(codes(f, "Elena"), ["OVER_CAPACITY"])
        self.assertEqual(codes(f, "Sofia"), ["OVER_CAPACITY"])
        self.assertEqual(codes(f, "Aiko"), ["UNDER_CAPACITY"])

    def test_things_inside_their_grace_period_are_not_flagged(self):
        f = self.findings
        self.assertEqual(codes(f, "A015"), [], "signed 4 days ago, a project can wait a few days")
        self.assertEqual(codes(f, "SUP-104"), [], "P1 opened yesterday")
        self.assertEqual(codes(f, "R20"), [], "detractor from 2 days ago, still inside the 5 day window")
        self.assertEqual(codes(f, "R09"), [], "detractor already followed up")
        self.assertEqual(codes(f, "P06"), [], "went live, now in hypercare")
        self.assertEqual(codes(f, "P09"), [], "go-live tomorrow, already in the Go-live phase")
        self.assertEqual(codes(f, "P10"), [], "live projects are not checked")

    def test_findings_are_sorted_by_severity(self):
        sev = [f.severity for f in self.findings]
        self.assertEqual(sev, sorted(sev, key={"high": 0, "medium": 1, "low": 2}.get))
        self.assertEqual(len(self.findings), 15)


class MetricsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = load()
        cls.addClassCleanup(cls.conn.close)

    def test_nps_matches_a_hand_count(self):
        n = metrics.nps(self.conn)
        # 20 responses: 9 promoters (9-10), 6 passives (7-8), 5 detractors (0-6)
        self.assertEqual((n["responses"], n["invited"]), (20, 56))
        self.assertEqual(n["nps"], round(100 * (9 - 5) / 20))
        self.assertEqual(n["response_rate_pct"], 36)
        us = next(r for r in n["by_region"] if r["region"] == "US")
        self.assertEqual((us["promoters"], us["passives"], us["detractors"]), (1, 2, 3))
        self.assertEqual(us["nps"], -33)

    def test_capacity_takes_leave_into_account(self):
        cap = {r["person"]: r for r in metrics.capacity(self.conn)}
        self.assertEqual(cap["Elena"]["available_hours"], 20.0)  # 10 of 20 days off
        self.assertEqual(cap["Elena"]["utilisation_pct"], 140)
        self.assertEqual(cap["Luca"]["available_hours"], 30.0)
        self.assertEqual(cap["Luca"]["status"], "OK")
        self.assertEqual(metrics.team_utilisation(list(cap.values())), 96)


class HealthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = load()
        cls.addClassCleanup(conn.close)
        cls.cards = {c["account_id"]: c for c in health.scorecard(conn, controls.run_controls(conn, TODAY), TODAY)}

    def test_scores_and_colours(self):
        self.assertEqual((self.cards["A006"]["score"], self.cards["A006"]["rag"]), (25, "Red"))
        self.assertEqual((self.cards["A013"]["score"], self.cards["A013"]["rag"]), (35, "Red"))
        self.assertEqual(self.cards["A003"]["rag"], "Amber")
        self.assertEqual(self.cards["A008"]["score"], 100)
        self.assertEqual(self.cards["A002"]["rag"], "Amber", "an open P1 means the account is not Green")

    def test_two_unanswered_detractors_cost_points_once(self):
        self.assertEqual(self.cards["A006"]["reasons"].count("detractor not followed up"), 1)

    def test_rag_boundaries(self):
        self.assertEqual(health.rag(75), "Green")
        self.assertEqual(health.rag(74), "Amber")
        self.assertEqual(health.rag(50), "Amber")
        self.assertEqual(health.rag(49), "Red")


class DataLoadingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(DATA, self.tmp / "data")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_missing_column_gives_a_clear_error(self):
        path = self.tmp / "data" / "team.csv"
        with open(path, encoding="utf-8") as f:
            rows = list(csv.reader(f))
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([r[:3] for r in rows])  # drop pto column
        with self.assertRaisesRegex(db.DataError, "team.csv is missing column.*pto_days_next_4_weeks"):
            db.load(self.tmp / "data")

    def test_excel_byte_order_mark_is_handled(self):
        path = self.tmp / "data" / "accounts.csv"
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
        conn = db.load(self.tmp / "data")
        self.addCleanup(conn.close)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0], 16)

    def test_reports_are_written(self):
        conn = db.load(self.tmp / "data")
        self.addCleanup(conn.close)
        findings = controls.run_controls(conn, TODAY)
        cards = health.scorecard(conn, findings, TODAY)
        cap = metrics.capacity(conn)
        nps = metrics.nps(conn)
        out = self.tmp / "out"
        head = report.write_all(out, TODAY, conn, findings, cards, cap, nps, metrics.team_utilisation(cap))
        for name in ("ops_report.html", "weekly_update.md", "findings.csv", "scorecard.csv", "capacity.csv", "nps_by_region.csv"):
            self.assertTrue((out / name).exists(), name)
        self.assertEqual(head["arr_in_red_eur"], 147000)
        update = (out / "weekly_update.md").read_text(encoding="utf-8")
        self.assertIn("Kestrel Urban Stays", update)
        self.assertNotIn("Elena: Elena", update)


if __name__ == "__main__":
    unittest.main()
