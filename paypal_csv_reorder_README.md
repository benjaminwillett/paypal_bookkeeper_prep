# PayPal CSV Reorder

`paypal_csv_reorder.py` is a small command-line script that:

- reads a PayPal CSV export,
- keeps only a fixed set of columns,
- reorders those columns into a specific sequence,
- writes a new CSV file named from the first and last transaction dates.

## Output Columns

The script keeps only these columns, in this exact order:

1. `Date`
2. `Type`
3. `Currency`
4. `Gross`
5. `Fee`
6. `Net`
7. `Balance`
8. `From email`
9. `Name`
10. `Invoice Number`
11. `Reference Txn ID`
12. `Transaction ID`
13. `Item Title`
14. `Status`

All other columns are removed.

## Output File Name

The output file is named using the earliest and latest dates found in the `Date` column:

```text
paypal-<first-date>-<last-date>.csv
```

Example:

```text
paypal-20-01-2026-27-04-2026.csv
```

Dates in the file name are always written as `dd-mm-yyyy`.

## Usage

Run the script with the input CSV path:

```powershell
c:/Users/BenWillett/Desktop/tools/.venv-1/Scripts/python.exe c:/Users/BenWillett/Desktop/tools/paypal_csv_reorder.py "C:/Users/BenWillett/Downloads/paypal.csv"
```

Write the output to a specific directory:

```powershell
c:/Users/BenWillett/Desktop/tools/.venv-1/Scripts/python.exe c:/Users/BenWillett/Desktop/tools/paypal_csv_reorder.py "C:/Users/BenWillett/Downloads/paypal.csv" -o "C:/Users/BenWillett/Desktop/tools/output"
```

The script prints the full path of the generated CSV when it completes successfully.

## Requirements

- Python 3.12 or newer is recommended.
- The input file must be a CSV with a header row.
- The CSV must contain all required columns listed above.

If any required column is missing, the script exits with an error.

## Supported Date Formats

The script currently accepts these formats in the `Date` column:

- `dd/mm/yyyy`
- `dd/mm/yy`
- `dd-mm-yyyy`
- `dd-mm-yy`
- `yyyy-mm-dd`
- `mm/dd/yyyy`
- `mm/dd/yy`

If a date does not match one of these formats, the script exits with an error.

## How Text Is Handled

The script reads every kept value as a string and writes every output field as quoted text.

This helps preserve values when the CSV is opened later, but CSV files do not support true cell formatting. That means there is no real "format as text" setting stored inside a `.csv` file.

If you need actual text formatting at the cell level, the output would need to be written as an Excel `.xlsx` file instead.

## Behavior Notes

- The script auto-detects the CSV delimiter where possible.
- It reads and writes using UTF-8 with BOM for better Excel compatibility.
- The output directory is created automatically if it does not already exist.
- If the input CSV has no data rows, the script exits with an error.
- If the `Date` column is empty for all rows, the script exits with an error.

## File Location

- Script: [paypal_csv_reorder.py](c:/Users/BenWillett/Desktop/tools/paypal_csv_reorder.py)
