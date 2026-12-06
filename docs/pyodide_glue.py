"""Glue between the browser page and csvclean/core.py.

Runs inside Pyodide: the page fetches this file and docs/csvclean_core.py
(an exact copy of the project's csvclean/core.py), then calls run().
Kept as a real file so tests/test_pyodide_glue.py can exercise the same
code in ordinary CPython.
"""

import csv
import io
import json


def run(core_source, text, drop_duplicates=True, drop_empty=True):
    """Profile and clean CSV text with the project's real Python code.

    core_source is the text of csvclean/core.py. Returns a JSON string with
    the cleaned table, the cleaning report, both column profiles and the
    cleaned CSV as text.
    """
    ns = {}
    exec(compile(core_source, "csvclean_core.py", "exec"), ns)
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise ValueError("no rows in input")
    headers, data = rows[0], rows[1:]
    profile_before = ns["profile"](headers, data)
    clean_headers, cleaned, report = ns["clean"](
        headers, data, drop_duplicates=drop_duplicates, drop_empty=drop_empty
    )
    profile_after = ns["profile"](clean_headers, cleaned)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(clean_headers)
    writer.writerows(cleaned)
    return json.dumps(
        {
            "headers": clean_headers,
            "rows": cleaned,
            "report": report,
            "profile_before": profile_before,
            "profile_after": profile_after,
            "cleaned_csv": buf.getvalue(),
        }
    )
