# Maintenance Log
## 2026-12-30
- Initial project scaffold: cleaner core (trim + dedupe + QA report), unit test, fictional sample data, README.
## 2026-12-31
- Date normalization: date columns unified to ISO YYYY-MM-DD, with unit tests for slash, US, and Chinese date formats; invalid dates left unchanged.
## 2027-01-01
- Number normalization: amount/price/qty columns unified to plain numbers (currency symbols, thousands separators, percent, full-width digits, accounting negatives), with unit tests; id/text columns untouched.
## 2027-01-02
- Empty-row and whitespace cleanup: fully empty rows are dropped and counted in the QA report (empty_rows_removed); runs of spaces/tabs/full-width spaces in text values and headers collapse to a single space, with unit tests and a messy sample file.
- Next: Excel (.xlsx) input support.
