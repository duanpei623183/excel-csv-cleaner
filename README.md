# excel-csv-cleaner
Clean messy Excel/CSV exports: trim whitespace, normalize dates in date columns to ISO YYYY-MM-DD (e.g. 2026/12/31 and 12-31-2026), drop exact duplicate rows, and get a QA report (rows in/out, duplicates removed, empty cells by column).
## Usage
python src/cleaner.py examples/sample.csv out.csv report.json
## Tests
python -m pytest tests/
Sample data is fictional. MIT License.
