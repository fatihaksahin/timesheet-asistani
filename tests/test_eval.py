import tempfile
import unittest
from datetime import date
from pathlib import Path

from evals.cases import CASES
from evals.run import score
from timesheet import excel, mailer


class Eval(unittest.TestCase):
    def test_cases_and_score(self):
        self.assertGreaterEqual(len(CASES), 40)
        for _, expected, _ in CASES:
            if isinstance(expected, dict):
                for day in expected:
                    self.assertLess(date.fromisoformat(day).weekday(), 5, day)
        self.assertTrue(score("sor", {}, {}, True)["correct"])
        self.assertTrue(score("sor", {}, {"2026-12-18": 1}, False)["wrong_record"])

    def test_broken_template_and_smtp_error(self):
        with tempfile.TemporaryDirectory() as t:
            from openpyxl import Workbook
            Workbook().save(Path(t) / "bos.xlsx")
            with self.assertRaises(ValueError):
                excel.fill(Path(t) / "bos.xlsx", Path(t) / "c.xlsx", {})

            def fail():
                raise OSError("smtp")

            ledger = Path(t) / "l.json"
            with self.assertRaises(OSError):
                mailer.send_once(ledger, "2026-12", fail)
            with self.assertRaises(RuntimeError):  # otomatik yeniden deneme yok
                mailer.send_once(ledger, "2026-12", lambda: None)
