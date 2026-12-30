import sys; sys.path.insert(0, "src")
from cleaner import clean_rows
def test_trims_and_dedupes():
    rows=[{" name ":" Alice "},{"name":"Alice"},{"name":"Bob"}]
    out,dupes=clean_rows(rows)
    assert out==[{"name":"Alice"},{"name":"Bob"}] and dupes==1
