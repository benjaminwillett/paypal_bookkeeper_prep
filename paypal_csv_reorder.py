from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable


TARGET_COLUMNS = [
    "Date",
    "Type",
    "Currency",
    "Gross",
    "Fee",
    "Net",
    "Balance",
    "From email",
    "Name",
    "Invoice Number",
    "Reference Txn ID",
    "Transaction ID",
    "Item Title",
    "Status",
]

DATE_FORMATS = (
    "%d/%m/%Y",
    "%d/%m/%y",
    "%d-%m-%Y",
    "%d-%m-%y",
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%m/%d/%y",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Keep only selected PayPal CSV columns, reorder them, and write a new CSV "
            "named from the first and last transaction dates."
        )
    )
    parser.add_argument("input_csv", help="Path to the source CSV file")
    parser.add_argument(
        "-o",
        "--output-dir",
        default=".",
        help="Directory for the output CSV file. Defaults to the current directory.",
    )
    return parser.parse_args()


def sniff_dialect(sample: str) -> csv.Dialect:
    try:
        return csv.Sniffer().sniff(sample)
    except csv.Error:
        return csv.excel


def parse_date(value: str) -> datetime:
    value = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {value!r}")


def date_slug(value: datetime) -> str:
    return value.strftime("%d-%m-%Y")


def normalise_row(row: dict[str, str]) -> dict[str, str]:
    return {column: str(row.get(column, "") or "") for column in TARGET_COLUMNS}


def ensure_headers(fieldnames: Iterable[str] | None) -> None:
    if fieldnames is None:
        raise ValueError("The CSV does not contain a header row.")

    missing = [column for column in TARGET_COLUMNS if column not in fieldnames]
    if missing:
        missing_text = ", ".join(missing)
        raise ValueError(f"The CSV is missing required columns: {missing_text}")


def build_output_path(output_dir: Path, rows: list[dict[str, str]]) -> Path:
    if not rows:
        raise ValueError("The CSV contains no data rows.")

    dates = [parse_date(row["Date"]) for row in rows if row.get("Date", "").strip()]
    if not dates:
        raise ValueError("The CSV contains no usable values in the Date column.")

    first_date = min(dates)
    last_date = max(dates)
    filename = f"paypal-{date_slug(first_date)}-{date_slug(last_date)}.csv"
    return output_dir / filename


def process_csv(input_path: Path, output_dir: Path) -> Path:
    with input_path.open("r", encoding="utf-8-sig", newline="") as infile:
        raw_text = infile.read()
    dialect = sniff_dialect(raw_text[:4096])

    with input_path.open("r", encoding="utf-8-sig", newline="") as infile:
        reader = csv.DictReader(infile, dialect=dialect)
        ensure_headers(reader.fieldnames)
        rows = [normalise_row(row) for row in reader]

    output_path = build_output_path(output_dir, rows)
    output_dir.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8-sig", newline="") as outfile:
        writer = csv.DictWriter(
            outfile,
            fieldnames=TARGET_COLUMNS,
            extrasaction="ignore",
            quoting=csv.QUOTE_ALL,
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def main() -> int:
    args = parse_args()
    input_path = Path(args.input_csv).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()

    if not input_path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {input_path}")

    output_path = process_csv(input_path, output_dir)
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())