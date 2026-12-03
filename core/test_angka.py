"""Tes emas formatter angka Indonesia bersama."""

from decimal import Decimal
import unittest

from core.angka import format_angka, parse_angka


class FormatAngkaTests(unittest.TestCase):
    def test_formats_grouping_and_decimal_comma(self):
        cases = [
            (Decimal("1234567.89"), "1.234.567,89"),
            (Decimal("1234.5000"), "1.234,5"),
            (Decimal("0.0000"), "0"),
            (Decimal("-0.0000"), "0"),
            (Decimal("-0.5000"), "-0,5"),
            (Decimal("1000"), "1.000"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(format_angka(value), expected)

    def test_limits_decimals_with_half_up_rounding(self):
        cases = [
            (Decimal("1234.5678"), 2, "1.234,57"),
            (Decimal("1.005"), 2, "1,01"),
            (Decimal("9.999"), 2, "10"),
            (Decimal("0.005"), 2, "0,01"),
            (Decimal("-9.999"), 2, "-10"),
            (Decimal("1234.5"), 0, "1.235"),
            (Decimal("1.0000"), 2, "1"),
        ]
        for value, decimals, expected in cases:
            with self.subTest(value=value, decimals=decimals):
                self.assertEqual(format_angka(value, desimal=decimals), expected)

    def test_rejects_non_finite_and_empty_values(self):
        self.assertEqual(format_angka(None), "")
        self.assertEqual(format_angka(""), "")
        with self.assertRaises(ValueError):
            format_angka(Decimal("NaN"))

    def test_parser_keeps_canonical_values_consistent_with_formatter(self):
        self.assertEqual(parse_angka("1.234,56"), Decimal("1234.56"))
        self.assertEqual(parse_angka("0,5"), Decimal("0.5"))
        self.assertEqual(parse_angka("0.5"), Decimal("0.5"))
        self.assertIsNone(parse_angka(""))
