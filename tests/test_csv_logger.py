# tests/test_csv_logger.py
"""
Tests for CSV logger.
"""
import csv
import tempfile
import pytest
from pathlib import Path

from src.output.csv_logger import CSVLogger
from src.models.risk_result import RiskResult


class TestCSVLogger:
    """Test CSVLogger."""

    def setup_method(self):
        """Create temporary directory."""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = CSVLogger(self.temp_dir)

    def test_log_single_result(self):
        """Test logging a single result."""
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="测试归因",
        )

        self.logger.log(result)
        # Check file exists and contains data
        files = list(Path(self.temp_dir).glob("risk_log_*.csv"))
        assert len(files) == 1

    def test_log_batch_results(self):
        """Test logging multiple results."""
        results = [
            RiskResult(
                patient_id="P001",
                risk_score=0.85,
                risk_level="高风险",
                interval_days=5,
                diagnosis_similarity=0.8,
                amount_anomaly=0.6,
                attribution_text="",
            ),
            RiskResult(
                patient_id="P002",
                risk_score=0.3,
                risk_level="低风险",
                interval_days=45,
                diagnosis_similarity=0.2,
                amount_anomaly=0.05,
                attribution_text="",
            ),
        ]

        self.logger.log_batch(results)
        files = list(Path(self.temp_dir).glob("risk_log_*.csv"))
        assert len(files) == 1

        # Read and verify content
        with open(files[0], encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            rows = list(reader)
            assert len(rows) == 3  # header + 2 data rows

    def test_csv_format(self):
        """Test CSV has correct format."""
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="测试归因",
        )

        self.logger.log(result)
        files = list(Path(self.temp_dir).glob("risk_log_*.csv"))

        with open(files[0], encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 1
            assert rows[0]["patient_id"] == "P001"
            assert "0.850" in rows[0]["risk_score"]

    def test_log_creates_file_if_not_exists(self):
        """Test that logging creates file if it doesn't exist."""
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="",
        )

        self.logger.log(result)
        files = list(Path(self.temp_dir).glob("risk_log_*.csv"))
        assert files[0].exists()