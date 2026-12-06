# CSV Data Cleaner

**Live demo:** [https://ryadlagdim.github.io/csv-data-cleaner/](https://ryadlagdim.github.io/csv-data-cleaner/) (static browser demo of this project, see the note below)


A command line tool that profiles a CSV (column types, missing values, unique counts) and cleans it: tidy headers, trimmed whitespace, empty rows and duplicates removed, missing markers like `N/A` normalised, optional fill values. Standard library only.


## Live demos

**Real Python in the browser:** [python.html](https://ryadlagdim.github.io/csv-data-cleaner/python.html) runs this project's actual `csvclean/core.py` with Pyodide (CPython compiled to WebAssembly). No server; the CSV never leaves the page. First load downloads the Python runtime.

**Static demo:** GitHub Pages cannot host a Python server, so `docs/index.html` is a static JavaScript port of the same project. It is responsive (checked at 375, 768 and 1280 px) and has its own visual style. The model or results come from this project's own Python code: `export_demo.py` writes `docs/data.js`, and `tests/` check the browser code against the Python output. The data is synthetic, so this is a teaching demo, not a benchmark.

![Desktop](screenshots/demo-desktop.png)

<img src="screenshots/demo-mobile.png" alt="Mobile view" width="260">

Run the demo checks with `node tests/test_demo_*.js` (or `node tests/test_js_port.js` for the CSV cleaner).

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
