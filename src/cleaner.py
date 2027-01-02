"""Excel/CSV cleaner: trim whitespace, normalize dates/numbers, drop empty/duplicate rows, emit a QA report."""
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

_NUMBER_HINTS = ("amount", "price", "qty", "quantity", "total", "金额", "价格", "数量", "合计")
_CURRENCY = "¥￥$€£"
_FULLWIDTH = str.maketrans("０１２３４５６７８９．，", "0123456789.,")

def normalize_number(value):
    """Return a plain number string for currency/thousands/percent/full-width input, else unchanged.

    "¥1,234.50" -> "1234.50", "12%" -> "0.12", "（300）" -> "-300".
    Values that are not clearly numeric (ids, text) are left as-is.
    """
    if not isinstance(value, str):
        return value
    text = value.strip().translate(_FULLWIDTH)
    if not text:
        return value
    negative = False
    if text.startswith(("(", "（")) and text.endswith((")", "）")):
        negative, text = True, text[1:-1].strip()
    percent = text.endswith("%")
    if percent:
        text = text[:-1].strip()
    text = text.strip(_CURRENCY).strip()
    if text.startswith(("+", "-")):
        negative = negative or text[0] == "-"
        text = text[1:]
    if not re.fullmatch(r"\d{1,3}(,\d{3})*(\.\d+)?|\d+(\.\d+)?", text):
        return value
    number = float(text.replace(",", ""))
    if percent:
        number /= 100
    if negative:
        number = -number
    return ("%.10f" % number).rstrip("0").rstrip(".") or "0"

def _is_number_column(key):
    k = key.strip().lower()
    return any(h in k for h in _NUMBER_HINTS)

def _is_date_column(key):
    k = key.strip().lower()
    return "date" in k or "日期" in k

def normalize_whitespace(value):
    """Collapse runs of spaces/tabs/full-width spaces to one space; trim ends."""
    return re.sub(r"[ \t\u3000]+", " ", value).strip()

def _clean_value(key, value):
    if not isinstance(value, str):
        return value
    text = normalize_whitespace(value)
    if _is_date_column(key):
        return normalize_date(text)
    if _is_number_column(key):
        return normalize_number(text)
    return text

def clean_rows(rows):
    seen, out, dupes = set(), [], 0
    for r in rows:
        cleaned = {normalize_whitespace(k): _clean_value(k, v) for k, v in r.items()}
        if all(v in ("", None) for v in cleaned.values()):
            continue
        key = tuple(sorted(cleaned.items()))
        if key in seen:
            dupes += 1
            continue
        seen.add(key); out.append(cleaned)
    return out, dupes

def qa_report(rows_in, rows_out, dupes, empty_rows_removed=0):
    empty = Counter()
    for r in rows_out:
        for k, v in r.items():
            if v in ("", None): empty[k] += 1
    return {"rows_in": rows_in, "rows_out": rows_out and len(rows_out) or 0,
            "duplicates_removed": dupes, "empty_rows_removed": empty_rows_removed,
            "empty_cells_by_column": dict(empty)}

def clean_csv(path_in, path_out, report_out):
    with open(path_in, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out, dupes = clean_rows(rows)
    if out:
        with open(path_out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    empty_rows = sum(1 for r in rows if all(not str(v).strip() for v in r.values() if v is not None) and r)
    report = qa_report(len(rows), out, dupes, empty_rows)
    with open(report_out, "w", encoding="utf-8") as f: json.dump(report, f, indent=2)
    return report

if __name__ == "__main__":
    import sys
    print(clean_csv(sys.argv[1], sys.argv[2], sys.argv[3]))
