# CSV Data Cleaner

A command line tool that profiles a CSV (column types, missing values, unique counts) and cleans it: tidy headers, trimmed whitespace, empty rows and duplicates removed, missing markers like `N/A` normalised, optional fill values. Standard library only.

## Screenshots

![Profile, clean, profile again](screenshots/cli.png)

_Screenshots are real captures of the running project._

## Features

- `profile` shows type (integer, float, boolean, date, text), missing and unique counts per column
- `clean` normalises headers (`Order Date` becomes `order_date`), trims and collapses whitespace
- Drops empty rows and duplicates (case-insensitive); `--keep-duplicates` to keep them
- `--fill column=value` for missing cells
- Detects the delimiter (comma, semicolon, tab, pipe) and handles a BOM
- Short or long rows are padded or trimmed; errors exit with code 2 and a clear message

## Requirements

Python 3.9+, no packages needed

## Run

```bash
python -m csvclean profile examples/messy.csv
python -m csvclean clean examples/messy.csv -o clean.csv --fill country=Unknown --fill amount=0
```

## Tests

```bash
python tests/test_csvclean.py
```

7 tests: headers, type inference, cleaning, fills, row shapes, CLI and error handling.

## Project structure

```
csvclean/core.py   # cleaning and profiling
csvclean/cli.py
examples/messy.csv
tests/test_csvclean.py
```

## License

MIT
