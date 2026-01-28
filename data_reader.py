from __future__ import annotations

import os
from typing import Any, Dict, List

from openpyxl import load_workbook


EXCEL_PATH = os.path.join(os.path.dirname(__file__), "test_data.xlsx")


def load_flight_test_data(sheet_name: str = "Flights") -> List[Dict[str, Any]]:
    """
    Reads rows from Excel into a list of dicts.
    Header row is used as keys; no hardcoded test values.
    """
    wb = load_workbook(EXCEL_PATH)
    if sheet_name not in wb.sheetnames:
        raise ValueError(f"Sheet '{sheet_name}' not found in {EXCEL_PATH}. Found: {wb.sheetnames}")

    sheet = wb[sheet_name]

    header_cells = next(sheet.iter_rows(min_row=1, max_row=1))
    headers = [c.value for c in header_cells]
    if any(h is None for h in headers):
        raise ValueError("Header row contains empty columns. Please fill all header cells.")

    rows: List[Dict[str, Any]] = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row):
            continue
        row_dict = dict(zip(headers, row))
        rows.append(row_dict)

    return rows


if __name__ == "__main__":
    # Run this for Task 1 screenshot proof (console output).
    for r in load_flight_test_data():
        print(r)

