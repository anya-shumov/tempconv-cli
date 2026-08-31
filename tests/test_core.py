import unittest

from tempconv.core import (
    TemperatureError,
    convert,
    convert_lines,
    format_temperature,
    parse_scale,
    parse_temperature,
)


class ParseTemperatureTest(unittest.TestCase):
    def test_parses_integer_and_suffix(self):
        self.assertEqual(parse_temperature("21C"), (21.0, "C"))

    def test_parses_decimal_with_spaces(self):
        self.assertEqual(parse_temperature(" -4.5 f "), (-4.5, "F"))

    def test_rejects_missing_suffix(self):
        with self.assertRaises(TemperatureError):
            parse_temperature("21")

    def test_scale_aliases(self):
        self.assertEqual(parse_scale("fahrenheit"), "F")
        self.assertEqual(parse_scale("K"), "K")


class ConvertTest(unittest.TestCase):
    def test_freezing_point(self):
        self.assertAlmostEqual(convert(0, "C", "F"), 32.0)

    def test_boiling_point_in_kelvin(self):
        self.assertAlmostEqual(convert(100, "C", "K"), 373.15)

    def test_fahrenheit_to_celsius(self):
        self.assertAlmostEqual(convert(32, "F", "C"), 0.0)

    def test_absolute_zero_rejected(self):
        with self.assertRaises(TemperatureError):
            convert(-300, "C", "F")


class FormatAndBatchTest(unittest.TestCase):
    def test_format_precision(self):
        self.assertEqual(format_temperature(69.8, "F", 1), "69.8F")

    def test_batch_skips_comments_and_blanks(self):
        lines = ["# sample", "", "0C", "32F"]
        self.assertEqual(convert_lines(lines, "K"), ["273.1K", "273.1K"])

    def test_batch_reports_line_number(self):
        with self.assertRaisesRegex(TemperatureError, "line 2"):
            convert_lines(["0C", "bad"], "F")
