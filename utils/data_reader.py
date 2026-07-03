"""
External test-data readers: CSV, JSON and Excel.

Used with `pytest.mark.parametrize` - the pytest equivalent of
TestNG's @DataProvider - so test data lives outside the test code.
"""
import csv
import json
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from config.config import Config


def _resolve(file_name: str) -> Path:
    path = Config.DATA_DIR / file_name
    if not path.exists():
        raise FileNotFoundError(f"Test data file not found: {path}")
    return path


def read_csv(file_name: str) -> list[dict[str, str]]:
    """Return each CSV row as a dict keyed by header."""
    with _resolve(file_name).open(newline="", encoding="utf-8") as fh:
        return [dict(row) for row in csv.DictReader(fh)]


def read_json(file_name: str, key: str | None = None) -> Any:
    """Return parsed JSON; optionally a single top-level key."""
    with _resolve(file_name).open(encoding="utf-8") as fh:
        data = json.load(fh)
    return data[key] if key else data


def read_excel(file_name: str, sheet: str | None = None) -> list[dict[str, Any]]:
    """Return each Excel row as a dict keyed by the header row."""
    wb = load_workbook(_resolve(file_name), read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.active
    rows = ws.iter_rows(values_only=True)
    headers = [str(h).strip() for h in next(rows)]
    records = [dict(zip(headers, row)) for row in rows if any(c is not None for c in row)]
    wb.close()
    return records
