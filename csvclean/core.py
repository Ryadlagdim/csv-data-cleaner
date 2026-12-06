"""CSV cleaning and profiling with only the standard library."""
import csv
import re
from collections import Counter

MISSING = {"", "na", "n/a", "null", "none", "nan", "-", "?"}
TRUE = {"true", "yes", "y", "1"}
FALSE = {"false", "no", "n", "0"}


def normalize_header(name):
    """'  Order Date ' -> 'order_date'; blanks become 'column_N' later."""
    return re.sub(r"[^0-9a-z]+", "_", name.strip().lower()).strip("_")


def clean_headers(headers):
    out, seen = [], Counter()
    for i, h in enumerate(headers, 1):
        base = normalize_header(h) or f"column_{i}"
        seen[base] += 1
        out.append(base if seen[base] == 1 else f"{base}_{seen[base]}")
    return out


def is_missing(value):
    return value is None or value.strip().lower() in MISSING


def infer_type(values):
    vals = [v.strip() for v in values if not is_missing(v)]
    if not vals:
        return "empty"
    def all_match(fn):
        return all(fn(v) for v in vals)
    def is_int(v):
        return re.fullmatch(r"[+-]?\d+", v) is not None
    def is_float(v):
        try:
            float(v.replace(",", ""))
            return True
        except ValueError:
            return False
    if all_match(lambda v: v.lower() in TRUE | FALSE) and not all_match(is_int):
        return "boolean"
    if all_match(is_int):
        return "integer"
    if all_match(is_float):
        return "float"
    if all_match(lambda v: re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) is not None):
        return "date"
    return "text"


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.reader(fh, dialect))
    if not rows:
        raise ValueError("file is empty")
    return rows[0], rows[1:]


def clean(headers, rows, fill=None, drop_duplicates=True, drop_empty=True):
    """Return (headers, cleaned_rows, report). `fill` maps column -> replacement for missing values."""
    headers = clean_headers(headers)
    n = len(headers)
    report = Counter()
    out, seen = [], set()
    for row in rows:
        row = (row + [""] * n)[:n]           # pad short rows, trim long ones
        row = [re.sub(r"\s+", " ", c).strip() for c in row]
        if drop_empty and all(is_missing(c) for c in row):
            report["empty_rows_dropped"] += 1
            continue
        row = ["" if is_missing(c) else c for c in row]
        key = tuple(c.lower() for c in row)
        if drop_duplicates and key in seen:
            report["duplicates_dropped"] += 1
            continue
        seen.add(key)
        out.append(row)
    for col, value in (fill or {}).items():
        if col not in headers:
            raise KeyError(f"unknown column for --fill: {col}")
        i = headers.index(col)
        for row in out:
            if row[i] == "":
                row[i] = value
                report["values_filled"] += 1
    return headers, out, dict(report)


def profile(headers, rows):
    result = []
    for i, h in enumerate(headers):
        col = [r[i] for r in rows]
        present = [v for v in col if not is_missing(v)]
        result.append({"column": h, "type": infer_type(col), "missing": len(col) - len(present), "unique": len(set(present))})
    return result


def write_rows(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)
