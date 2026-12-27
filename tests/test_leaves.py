import tempfile
import unittest
from datetime import date
from types import SimpleNamespace

from timesheet.leaves import Session


class Leaves(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.s = Session(self.tmp.name, date(2026, 12, 20))

    def tearDown(self):
        self.tmp.cleanup()

    def test_pending_blocks_until_saved(self):
        self.s.start_turn("belki cuma")
        self.s.call("ask_clarification", {"question": "Hangi cuma?"})
        self.assertFalse(self.s.end_turn())
        self.assertTrue(self.s.read("pending.json"))
        self.s.start_turn("25'i yarım")
        self.s.call("add_leave", {"date": "2026-12-25", "amount": 0.5})
        self.assertTrue(self.s.end_turn())
        self.assertEqual(self.s.read("pending.json"), {})

    def test_callbacks(self):
        def pre(name, args):
            return self.s.before_tool(SimpleNamespace(name=name), args, None)

        self.assertTrue(pre("run_skill_script", {}))
        self.assertTrue(pre("add_leave", {"date": "2025-01-01", "amount": 1}))
        self.assertTrue(pre("add_leave", {"date": "2026-12-21", "amount": 2}))
        self.assertIsNone(pre("add_leave", {"date": "2026-12-21", "amount": 1}))
