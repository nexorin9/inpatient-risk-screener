# src/output/csv_logger.py
"""
CSV ledger logger for risk records.
"""
import csv
from datetime import date
from pathlib import Path
from typing import List

from ..models.risk_result import RiskResult


class CSVLogger:
    """Log risk results to CSV file for record keeping."""

    def __init__(self, base_path: str = "data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_filename(self) -> str:
        """Get filename with current date."""
        today = date.today().strftime("%Y%m%d")
        return f"risk_log_{today}.csv"

    def _get_filepath(self) -> Path:
        """Get full filepath for today's log."""
        return self.base_path / self._get_filename()

    def log(self, result: RiskResult):
        """
        Log a single risk result to CSV.

        Args:
            result: RiskResult object to log
        """
        self.log_batch([result])

    def log_batch(self, results: List[RiskResult]):
        """
        Log multiple risk results to CSV (append mode).

        Args:
            results: List of RiskResult objects
        """
        filepath = self._get_filepath()
        file_exists = filepath.exists()

        with open(filepath, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            # Write header if new file
            if not file_exists:
                writer.writerow([
                    "patient_id", "check_date", "risk_score", "risk_level",
                    "interval_days", "diagnosis_similarity", "amount_anomaly",
                    "attribution_text"
                ])

            # Write data rows
            for result in results:
                writer.writerow([
                    result.patient_id,
                    date.today().isoformat(),
                    f"{result.risk_score:.3f}",
                    result.risk_level,
                    result.interval_days,
                    f"{result.diagnosis_similarity:.3f}",
                    f"{result.amount_anomaly:.3f}",
                    result.attribution_text or "",
                ])