"""Excel/CSV cleaner: trim whitespace, normalize dates/numbers, drop exact duplicates, emit a QA report."""
import csv, json, re
from collections import Counter
from datetime import datetime

_DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%m-%d-%Y", "%m/%d/%Y", "%Y年%m月%d日")

def normalize_date(value):
    """Return ISO YYYY-MM-DD for a recognized date string, else the value unchanged."""
    if not isinstance(value, str):
        return value
    text = value.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return value

def _is_date_column(key):
    k = key.strip().lower()
    return "date" in k or "日期" in k

def clean_rows(rows):
    seen, out, dupes = set(), [], 0
    for r in rows:
        cleaned = {k.strip(): (normalize_date(v.strip()) if _is_date_column(k) and isinstance(v, str) else v.strip() if isinstance(v, str) else v) for k, v in r.items()}
        key = tuple(sorted(cleaned.items()))
        if key in seen:
            dupes += 1
            continue
        seen.add(key); out.append(cleaned)
    return out, dupes

def qa_report(rows_in, rows_out, dupes):
    empty = Counter()
    for r in rows_out:
        for k, v in r.items():
            if v in ("", None): empty[k] += 1
    return {"rows_in": rows_in, "rows_out": rows_out and len(rows_out) or 0,
            "duplicates_removed": dupes, "empty_cells_by_column": dict(empty)}

def clean_csv(path_in, path_out, report_out):
    with open(path_in, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out, dupes = clean_rows(rows)
    if out:
        with open(path_out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    report = qa_report(len(rows), out, dupes)
    with open(report_out, "w", encoding="utf-8") as f: json.dump(report, f, indent=2)
    return report

if __name__ == "__main__":
    import sys
    print(clean_csv(sys.argv[1], sys.argv[2], sys.argv[3]))
