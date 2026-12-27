"""Uydurma izin verisiyle İK okuma testleri."""
import unittest
from datetime import date

from timesheet import hr

HOL = {date(2026, 10, 28): "half", date(2026, 10, 29): "full"}


def row(start, back, count, status="Onaylandı"):
    return f"05\nEKİM\n2026\n10:00\nYıllık İzin\n{start}\n{back}\n{count}\n{status}\n"


class Hr(unittest.TestCase):
    def leaves(self, *rows):
        return hr.month_leaves(hr.parse("İZİN GEÇMİŞİM\n" + "".join(rows)), 2026, 10, lambda y: HOL)

    def test_return_day_and_half_holiday(self):
        got = self.leaves(row("27\nEKİM\n2026", "02\nKASIM\n2026", "2.5"))
        self.assertEqual(got, {date(2026, 10, 27): 1, date(2026, 10, 28): 0.5, date(2026, 10, 30): 1})

    def test_half_day(self):
        got = self.leaves(row("05\nEKİM\n2026", "05\nEKİM\n2026", "0.5"))
        self.assertEqual(got, {date(2026, 10, 5): 0.5})

    def test_css_uppercase_without_dots(self):
        text = "IZIN  GEÇMIŞIM\n05\nKASIM\n2026\n06\nKASIM\n2026\n1\nONAYLANDI\n"
        self.assertEqual(hr.parse(text), [(date(2026, 11, 5), date(2026, 11, 6), 1.0)])

    def test_stops_when_unclear(self):
        with self.assertRaises(RuntimeError):
            self.leaves(row("05\nEKİM\n2026", "07\nEKİM\n2026", "1.5"))
        with self.assertRaises(RuntimeError):
            hr.parse("Giriş yap")
        with self.assertRaises(RuntimeError):
            hr.parse("İzin Geçmişim\nOnaylandı")
