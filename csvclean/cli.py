"""Command line: csvclean profile|clean FILE"""
import argparse
import sys

from . import core


def parse_fill(items):
    fill = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"--fill expects column=value, got {item!r}")
        col, value = item.split("=", 1)
        fill[core.normalize_header(col)] = value
    return fill


def main(argv=None):
    ap = argparse.ArgumentParser(prog="csvclean", description="Profile and clean CSV files.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("profile", help="show column types, missing values and unique counts")
    p.add_argument("file")
    c = sub.add_parser("clean", help="normalize headers, trim, drop empty rows and duplicates")
    c.add_argument("file")
    c.add_argument("-o", "--output", required=True, help="where to write the cleaned CSV")
    c.add_argument("--fill", action="append", metavar="COLUMN=VALUE", help="fill missing values in a column")
    c.add_argument("--keep-duplicates", action="store_true")
    args = ap.parse_args(argv)
    try:
        headers, rows = core.read_rows(args.file)
        if args.cmd == "profile":
            headers = core.clean_headers(headers)
            print(f"{len(rows)} rows, {len(headers)} columns")
            print(f"{'column':<20}{'type':<10}{'missing':>8}{'unique':>8}")
            for r in core.profile(headers, rows):
                print(f"{r['column']:<20}{r['type']:<10}{r['missing']:>8}{r['unique']:>8}")
            return 0
        headers, cleaned, report = core.clean(headers, rows, fill=parse_fill(args.fill), drop_duplicates=not args.keep_duplicates)
        core.write_rows(args.output, headers, cleaned)
        print(f"wrote {len(cleaned)} rows to {args.output}")
        for k, v in report.items():
            print(f"  {k.replace('_', ' ')}: {v}")
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc.args[0] if isinstance(exc, KeyError) else exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
