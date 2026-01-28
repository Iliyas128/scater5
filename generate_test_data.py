from __future__ import annotations

import os
from datetime import date

from openpyxl import Workbook


def main() -> None:
    """
    Generates test_data.xlsx (sheet: Flights) with 2 rows.
    Edit values in Excel freely—tests read from Excel at runtime.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Flights"

    ws.append(["TestCaseID", "Origin", "Destination", "DepartureDate", "Browser", "OS"])
    ws.append([1, "New York", "London", date(2025, 12, 10), "chrome", "Windows 11"])
    ws.append([2, "Paris", "Berlin", date(2025, 11, 5), "firefox", "Windows 11"])

    out_path = os.path.join(os.path.dirname(__file__), "test_data.xlsx")
    wb.save(out_path)
    print(f"Created: {out_path}")


if __name__ == "__main__":
    main()

