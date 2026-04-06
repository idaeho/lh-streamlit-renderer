import os
import pytest
from lib.loader import load_dataframe, _ext_from_url

def test_ext_from_csv():
    assert _ext_from_url("https://x/y.csv?token=abc") == "csv"

def test_ext_from_xlsx():
    assert _ext_from_url("https://x/y.xlsx") == "xlsx"

def test_load_local_csv(tmp_path, monkeypatch):
    src = os.path.abspath("tests/fixtures/sample.csv")
    df = load_dataframe(f"file://{src}")
    assert list(df.columns) == ["region", "amount", "ymd"]
    assert len(df) == 4

def test_load_local_xlsx():
    src = os.path.abspath("tests/fixtures/sample.xlsx")
    df = load_dataframe(f"file://{src}")
    assert "amount" in df.columns
    assert len(df) == 4
