# excel-csv-cleaner
Clean messy Excel/CSV exports: trim whitespace, normalize dates in date columns to ISO YYYY-MM-DD (e.g. 2026/12/31 and 12-31-2026), normalize numbers in amount/price/qty columns (e.g. ¥1,234.50 -> 1234.5, 12% -> 0.12), drop fully empty and exact duplicate rows, collapse extra spaces in text, and get a QA report (rows in/out, duplicates and empty rows removed, empty cells by column).
## Usage
python src/cleaner.py examples/sample.csv out.csv report.json
## Tests
python -m pytest tests/
Sample data is fictional. MIT License.
