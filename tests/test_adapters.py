# tests/test_adapters.py
"""
Tests for CSV and rule adapters.
"""
import json
import tempfile
import pytest

from src.adapters.patient_adapter import CSVPatientAdapter
from src.adapters.rule_adapter import RuleAdapter
from src.models.patient import PatientRecord


class TestCSVPatientAdapter:
    """Test CSVPatientAdapter."""

    def setup_method(self):
        """Create a temporary CSV file for testing."""
        self.temp_csv = tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8-sig"
        )
        self.csv_path = self.temp_csv.name

    def teardown_method(self):
        """Clean up temp file."""
        import os
        os.unlink(self.csv_path)

    def test_read_valid_csv(self):
        """Test reading a valid CSV file."""
        self.temp_csv.write(
            "patient_id,admission_date,discharge_date,diagnosis_codes,total_amount,drg_code\n"
            "P001,2026-05-10,2026-05-15,J18.9;J20.9,8500.00,RU11\n"
        )
        self.temp_csv.close()

        adapter = CSVPatientAdapter(self.csv_path)
        results = adapter.read_all()
        assert len(results) == 1
        assert results[0].patient_id == "P001"
        assert results[0].diagnosis_codes == ["J18.9", "J20.9"]
        assert results[0].total_amount == 8500.0

    def test_read_multiple_records(self):
        """Test reading multiple records from CSV."""
        self.temp_csv.write(
            "patient_id,admission_date,discharge_date,diagnosis_codes,total_amount,drg_code\n"
            "P001,2026-05-10,2026-05-15,J18.9,8500.00,RU11\n"
            "P002,2026-05-01,2026-05-08,I10,12000.00,RH13\n"
        )
        self.temp_csv.close()

        adapter = CSVPatientAdapter(self.csv_path)
        results = adapter.read_all()
        assert len(results) == 2
        assert results[0].patient_id == "P001"
        assert results[1].patient_id == "P002"

    def test_field_missing_returns_none(self):
        """Test that missing fields produce None in results list."""
        self.temp_csv.write(
            "patient_id,admission_date,discharge_date,diagnosis_codes,total_amount,drg_code\n"
            "P001,invalid-date,2026-05-15,J18.9,8500.00,RU11\n"
        )
        self.temp_csv.close()

        adapter = CSVPatientAdapter(self.csv_path)
        results = adapter.read_all()
        assert len(results) == 1
        assert results[0] is None
        assert len(adapter.get_errors()) > 0

    def test_illegal_format_returns_none(self):
        """Test that illegal format returns None."""
        self.temp_csv.write(
            "patient_id,admission_date,discharge_date,diagnosis_codes,total_amount,drg_code\n"
            "P001,2026-05-10,2026-05-15,J18.9,-100.00,RU11\n"
        )
        self.temp_csv.close()

        adapter = CSVPatientAdapter(self.csv_path)
        results = adapter.read_all()
        assert results[0] is None


class TestRuleAdapter:
    """Test RuleAdapter."""

    def test_load_from_json(self):
        """Test loading rule config from JSON file."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(
                {
                    "interval_threshold_days": 20,
                    "diagnosis_similarity_weight": 1.5,
                    "amount_anomaly_weight": 1.0,
                    "interval_weight": 1.0,
                    "high_risk_threshold": 0.8,
                },
                f,
            )
            temp_path = f.name

        try:
            adapter = RuleAdapter(temp_path)
            config = adapter.load()
            assert config.interval_threshold_days == 20
            assert config.high_risk_threshold == 0.8
        finally:
            import os
            os.unlink(temp_path)

    def test_default_values_when_no_file(self):
        """Test that default values are returned when no file exists."""
        adapter = RuleAdapter("nonexistent.json")
        config = adapter.load()
        assert config.interval_threshold_days == 15
        assert config.diagnosis_similarity_weight == 1.0

    def test_validate_config_valid(self):
        """Test config validation with valid config."""
        adapter = RuleAdapter()
        config = adapter.load()
        errors = adapter.validate_config(config)
        assert len(errors) == 0

    def test_validate_config_invalid_interval(self):
        """Test config validation with invalid interval threshold."""
        from pydantic import ValidationError
        from src.models.rule_config import RuleConfig

        with pytest.raises(ValidationError):
            RuleConfig(
                interval_threshold_days=0,
                diagnosis_similarity_weight=1.0,
                amount_anomaly_weight=1.0,
                interval_weight=1.0,
                high_risk_threshold=0.7,
            )

    def test_validate_config_invalid_threshold(self):
        """Test config validation with invalid high risk threshold."""
        from pydantic import ValidationError
        from src.models.rule_config import RuleConfig

        with pytest.raises(ValidationError):
            RuleConfig(
                interval_threshold_days=15,
                diagnosis_similarity_weight=1.0,
                amount_anomaly_weight=1.0,
                interval_weight=1.0,
                high_risk_threshold=1.5,
            )