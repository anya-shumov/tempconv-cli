import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tempconv.cli import main


class SingleValueTest(unittest.TestCase):
    def test_converts_to_fahrenheit(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["21C", "--to", "F"])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().strip(), "69.8F")

    def test_reports_bad_input(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["nope", "--to", "F"])
        self.assertEqual(code, 2)
        self.assertIn("tempconv:", err.getvalue())

    def test_rejects_out_of_range_precision(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["21C", "--to", "F", "--precision", "9"])
        self.assertEqual(code, 2)
        self.assertIn("precision", err.getvalue())


class BatchFileTest(unittest.TestCase):
    def test_reads_and_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "temps.txt"
            target = Path(tmp) / "out.txt"
            source.write_text("# values\n0C\n32F\n", encoding="utf-8")
            code = main(["--file", str(source), "--to", "K", "--output", str(target)])
            self.assertEqual(code, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "273.1K\n273.1K\n")

    def test_rejects_value_with_file(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["21C", "--file", "temps.txt", "--to", "F"])
        self.assertEqual(code, 2)
        self.assertIn("either VALUE", err.getvalue())
