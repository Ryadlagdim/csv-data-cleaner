import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from csvclean import cli, core

HERE = os.path.dirname(os.path.abspath(__file__))
MESSY = os.path.join(HERE, "..", "examples", "messy.csv")


class CoreTests(unittest.TestCase):
    def test_headers(self):
        self.assertEqual(core.clean_headers([" Order Date ", "Amount ($)", "", "amount"]), ["order_date", "amount", "column_3", "amount_2"])

    def test_infer_types(self):
        self.assertEqual(core.infer_type(["1", "2", "N/A"]), "integer")
        self.assertEqual(core.infer_type(["1.5", "2", ""]), "float")
        self.assertEqual(core.infer_type(["yes", "no"]), "boolean")
        self.assertEqual(core.infer_type(["2026-01-01", "2026-02-01"]), "date")
        self.assertEqual(core.infer_type(["a", "1"]), "text")
        self.assertEqual(core.infer_type(["", "na"]), "empty")

    def test_clean_drops_and_trims(self):
        headers, rows = core.read_rows(MESSY)
        h, out, report = core.clean(headers, rows)
        self.assertEqual(h[0], "customer_name")
        self.assertEqual(report, {"empty_rows_dropped": 1, "duplicates_dropped": 1})
        self.assertEqual(len(out), 5)
        self.assertEqual(out[1][0], "bob stone")
        self.assertEqual(out[2][2], "")  # N/A became an empty cell

    def test_fill(self):
        headers, rows = core.read_rows(MESSY)
        h, out, report = core.clean(headers, rows, fill={"country": "Unknown", "amount": "0"})
        self.assertEqual(report["values_filled"], 2)
        self.assertIn("Unknown", [r[3] for r in out])
        with self.assertRaises(KeyError):
            core.clean(headers, rows, fill={"nope": "x"})

    def test_short_and_long_rows_are_normalised(self):
        h, out, _ = core.clean(["a", "b"], [["1"], ["1", "2", "3"]])
        self.assertEqual(out, [["1", ""], ["1", "2"]])


class CliTests(unittest.TestCase):
    def test_profile_and_clean(self):
        with tempfile.TemporaryDirectory() as d:
            dest = os.path.join(d, "clean.csv")
            self.assertEqual(cli.main(["profile", MESSY]), 0)
            self.assertEqual(cli.main(["clean", MESSY, "-o", dest, "--fill", "Country=Unknown"]), 0)
            text = open(dest, encoding="utf-8").read()
            self.assertTrue(text.startswith("customer_name,order_date,amount,country,paid"))
            self.assertIn("Unknown", text)

    def test_errors_are_friendly(self):
        self.assertEqual(cli.main(["profile", "/no/such/file.csv"]), 2)
        with tempfile.TemporaryDirectory() as d:
            empty = os.path.join(d, "e.csv"); open(empty, "w").close()
            self.assertEqual(cli.main(["profile", empty]), 2)
            self.assertEqual(cli.main(["clean", MESSY, "-o", os.path.join(d, "o.csv"), "--fill", "bad"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
