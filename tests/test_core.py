import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from timesheet import calendar_engine as ce, cli, gates, mailer

HOL = {date(2026, 10, 28): "half", date(2026, 10, 29): "full"}


class Core(unittest.TestCase):
    def test_rules(self):
        work, half, full = date(2026, 10, 27), date(2026, 10, 28), date(2026, 10, 29)
        for args, expected in [
            ((work, None, None), (8, None)), ((work, None, 1), (None, 1)),
            ((work, None, 0.5), (4, 0.5)), ((full, "full", 1), (0, 1)),
            ((half, "half", None), (4, 0.5)), ((half, "half", 0.5), (None, 1)),
            ((date(2026, 10, 31), None, 1), (None, None))]:
            self.assertEqual(ce.day_values(*args), expected, args)

    def test_demo_run_and_window(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self.assertEqual(cli.run(date(2026, 10, 24), root, {}, HOL), "outside_window")
            self.assertEqual(cli.run(date(2026, 10, 25), root, {}, HOL), "demo")
            self.assertEqual(cli.run(date(2026, 10, 31), root, {}, HOL), "demo")
            self.assertTrue((root / "outbox/mail-2026-10.eml").exists())

    def test_bad_data_stops(self):
        cells = ce.month_values(2026, 10, HOL, {})
        self.assertEqual(gates.check(2026, 10, cells, HOL), [])
        self.assertTrue(gates.check(2026, 10, cells | {1: (8, 1)}, HOL))
        self.assertTrue(gates.check(2026, 10, cells, {}))

    def test_send_once_and_unknown_result(self):
        with tempfile.TemporaryDirectory() as t:
            ledger, calls = Path(t) / "l.json", []
            self.assertEqual(mailer.send_once(ledger, "2026-10", lambda: calls.append(1)), "sent")
            self.assertEqual(mailer.send_once(ledger, "2026-10", lambda: calls.append(1)), "already_sent")
            self.assertEqual(len(calls), 1)
            ledger.write_text(json.dumps({"2026-11": "sending"}))
            with self.assertRaises(RuntimeError):
                mailer.send_once(ledger, "2026-11", lambda: None)

    def test_failure_is_logged(self):
        with tempfile.TemporaryDirectory() as t:
            cli.notify("deneme hatası", Path(t))
            self.assertIn("deneme hatası", (Path(t) / "data/errors.log").read_text(encoding="utf-8"))
