# src/adapters/patient_adapter.py
"""
CSV patient record adapter for HIS discharge data.
"""
import csv
from pathlib import Path
from typing import Optional

from ..models.patient import PatientRecord


class CSVPatientAdapter:
    """Adapter for reading patient discharge records from HIS CSV exports."""

    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)
        self._errors = []

    def read_all(self) -> list[Optional[PatientRecord]]:
        """Read all patient records from CSV, returning None for invalid rows."""
        results = []
        with open(self.csv_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                try:
                    record = self._parse_row(row, row_num)
                    results.append(record)
                except ValueError as e:
                    self._errors.append(f"Row {row_num}: {e}")
                    results.append(None)
        return results

    def _parse_row(self, row: dict, row_num: int) -> PatientRecord:
        """Parse a single CSV row into PatientRecord."""
        # Parse diagnosis_codes (semicolon-separated string to list)
        diag_str = row.get("diagnosis_codes", "").strip()
        diagnosis_codes = [d.strip() for d in diag_str.split(";") if d.strip()]

        # Parse dates
        admission_date = row.get("admission_date", "").strip()
        discharge_date = row.get("discharge_date", "").strip()

        # Parse numeric fields
        total_amount_str = row.get("total_amount", "").strip()
        total_amount = float(total_amount_str) if total_amount_str else 0.0

        patient_id = row.get("patient_id", "").strip()
        drg_code = row.get("drg_code", "").strip()

        return PatientRecord(
            patient_id=patient_id,
            admission_date=admission_date,
            discharge_date=discharge_date,
            diagnosis_codes=diagnosis_codes,
            total_amount=total_amount,
            drg_code=drg_code,
        )

    def get_errors(self) -> list[str]:
        """Return parsing errors encountered during read."""
        return self._errors.copy()