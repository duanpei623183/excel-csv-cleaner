import sys; sys.path.insert(0, "src")
from cleaner import clean_rows, normalize_date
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
