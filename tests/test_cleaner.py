import sys; sys.path.insert(0, "src")
from cleaner import clean_rows, normalize_date, normalize_number, normalize_whitespace, qa_report
def test_trims_and_dedupes():
    rows=[{" name ":" Alice "},{"name":"Alice"},{"name":"Bob"}]
    out,dupes=clean_rows(rows)
    assert out==[{"name":"Alice"},{"name":"Bob"}] and dupes==1

def test_normalize_date_formats():
    assert normalize_date("2026/12/31") == "2026-12-31"
    assert normalize_date("12-31-2026") == "2026-12-31"
    assert normalize_date("12/31/2026") == "2026-12-31"
    assert normalize_date("2026年12月31日") == "2026-12-31"
    assert normalize_date("2026-12-31") == "2026-12-31"
    assert normalize_date("not a date") == "not a date"
    assert normalize_date("2026-13-40") == "2026-13-40"

def test_clean_rows_normalizes_only_date_columns():
    rows=[{"name":"2026/12/31","signup_date":"2026/12/31"},{"name":"Bob","signup_date":"12-31-2026"}]
    out,dupes=clean_rows(rows)
    assert out[0]=={"name":"2026/12/31","signup_date":"2026-12-31"}
    assert out[1]["signup_date"]=="2026-12-31" and dupes==0

def test_normalize_number_formats():
    assert normalize_number("¥1,234.50") == "1234.5"
    assert normalize_number("$2,000") == "2000"
    assert normalize_number("12%") == "0.12"
    assert normalize_number("（300）") == "-300"
    assert normalize_number("１２３４") == "1234"
    assert normalize_number("00123") == "123"
    assert normalize_number("abc") == "abc"
    assert normalize_number("1,23") == "1,23"

def test_clean_rows_normalizes_only_number_columns():
    rows=[{"order_id":"00123","amount":"¥1,234.50","qty":"１２"}]
    out,dupes=clean_rows(rows)
    assert out==[{"order_id":"00123","amount":"1234.5","qty":"12"}] and dupes==0

def test_drops_fully_empty_rows():
    rows=[{"name":"Alice","qty":"1"},{"name":"  ","qty":""},{"name":"","qty":None},{"name":"Bob","qty":"2"}]
    out,dupes=clean_rows(rows)
    assert [r["name"] for r in out]==["Alice","Bob"] and dupes==0

def test_normalize_whitespace():
    assert normalize_whitespace("  Alice   Smith\t Jr. ") == "Alice Smith Jr."
    assert normalize_whitespace("\u3000Bob\u3000\u3000Lee\u3000") == "Bob Lee"
    rows=[{"name":" Alice   Smith "}]
    out,_=clean_rows(rows)
    assert out==[{"name":"Alice Smith"}]

def test_qa_report_counts_empty_rows():
    report=qa_report(4,[{"name":"Alice"}],0,empty_rows_removed=2)
    assert report["empty_rows_removed"]==2 and report["rows_out"]==1
