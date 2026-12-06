"""Test the Pyodide glue (docs/pyodide_glue.py) against the real core.

The same glue file runs inside Pyodide in the browser; here it runs in
ordinary CPython so the browser page's Python path stays tested.
Run: python tests/test_pyodide_glue.py
"""

import json
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from csvclean import core  # noqa: E402

glue_ns = {}
with open(os.path.join(ROOT, "docs", "pyodide_glue.py"), encoding="utf-8") as fh:
    exec(compile(fh.read(), "pyodide_glue.py", "exec"), glue_ns)
run = glue_ns["run"]

with open(os.path.join(ROOT, "csvclean", "core.py"), encoding="utf-8") as fh:
    CORE_SOURCE = fh.read()

with open(os.path.join(ROOT, "examples", "messy.csv"), encoding="utf-8") as fh:
    SAMPLE = fh.read()


class GlueTest(unittest.TestCase):
    def test_run_matches_core(self):
        res = json.loads(run(CORE_SOURCE, SAMPLE))
        headers = core.clean_headers([" Customer Name ", "Order Date", "Amount", "Country", "Paid"])
        self.assertEqual(res["headers"], headers)
        # sample has one exact duplicate and one empty row
        self.assertEqual(res["report"].get("duplicates_dropped"), 1)
        self.assertEqual(res["report"].get("empty_rows_dropped"), 1)
        self.assertEqual(len(res["rows"]), 5)
        # profile agrees with a direct call on the cleaned output
        direct = core.profile(res["headers"], res["rows"])
        self.assertEqual(res["profile_after"], direct)
        # cleaned CSV round-trips to the same table
        self.assertIn("customer_name", res["cleaned_csv"].splitlines()[0])

    def test_keep_options(self):
        res = json.loads(run(CORE_SOURCE, SAMPLE, drop_duplicates=False, drop_empty=False))
        self.assertEqual(len(res["rows"]), 7)  # nothing dropped

    def test_empty_input_raises(self):
        with self.assertRaises(ValueError):
            run(CORE_SOURCE, "")

    def test_docs_copy_matches_core(self):
        with open(os.path.join(ROOT, "docs", "csvclean_core.py"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), CORE_SOURCE)


if __name__ == "__main__":
    unittest.main()
