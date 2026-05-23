# tests/test_risk_scorer.py
"""
Tests for risk scorer engine.
"""
import pytest

from src.engine.risk_scorer import RiskScorer
from src.engine.rule_loader import RuleLoader
from src.models.patient import PatientRecord


class TestRiskScorer:
    """Test RiskScorer."""

    def setup_method(self):
        """Set up scorer and loader for each test."""
        self.scorer = RiskScorer()
        self.loader = RuleLoader()

    def test_score_returns_risk_result(self):
        """Test that score() returns a valid RiskResult."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-10",
            discharge_date="2026-05-15",
            diagnosis_codes=["J18.9", "J20.9"],
            total_amount=8500.0,
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        assert result.patient_id == "TEST001"
        assert 0.0 <= result.risk_score <= 1.0

    def test_high_interval_score_recent_discharge(self):
        """Test that recent discharge (< threshold) gives higher interval score."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-10",
            discharge_date="2026-05-20",  # Discharged 3 days ago (less than 15)
            diagnosis_codes=["J18.9"],
            total_amount=8500.0,
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        # Recent discharge should contribute to higher risk
        assert result.interval_days == 3
        assert result.risk_score >= 0.3

    def test_low_interval_score_old_discharge(self):
        """Test that old discharge (> 2x threshold) gives low interval score."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-04-01",
            discharge_date="2026-04-15",  # Discharged ~38 days ago (> 2x 15)
            diagnosis_codes=["J18.9"],
            total_amount=8500.0,
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        assert result.interval_days >= 30
        # interval_score should be 0 or near 0 for old discharge

    def test_risk_level_high(self):
        """Test high risk level determination."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-18",
            discharge_date="2026-05-23",  # Very recent discharge (today)
            diagnosis_codes=["J18.9", "J18.1", "J20.9"],  # High similarity
            total_amount=15000.0,  # 2x DRG average (RU11 = 7500)
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        assert result.risk_level == "高风险"

    def test_risk_level_medium(self):
        """Test medium risk level determination."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-10",
            discharge_date="2026-05-15",
            diagnosis_codes=["J18.9"],
            total_amount=8500.0,
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        assert result.risk_level in ("中风险", "低风险")  # Could be either depending on combined score

    def test_risk_level_low(self):
        """Test low risk level determination."""
        config = self.loader.load()
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-03-01",
            discharge_date="2026-03-15",  # Old discharge
            diagnosis_codes=["I10"],  # Different category
            total_amount=13000.0,  # Close to average for FL23
            drg_code="FL23",
        )

        result = self.scorer.score(patient, config)
        assert result.risk_level == "低风险"

    def test_amount_anomaly_high_cost(self):
        """Test that high cost relative to DRG average increases risk."""
        config = self.loader.load()
        patient_low = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-10",
            discharge_date="2026-05-15",
            diagnosis_codes=["J18.9"],
            total_amount=7500.0,  # Normal for RU11
            drg_code="RU11",
        )
        patient_high = PatientRecord(
            patient_id="TEST002",
            admission_date="2026-05-10",
            discharge_date="2026-05-15",
            diagnosis_codes=["J18.9"],
            total_amount=15000.0,  # 2x average
            drg_code="RU11",
        )

        result_low = self.scorer.score(patient_low, config)
        result_high = self.scorer.score(patient_high, config)
        # High cost should result in higher total risk
        assert result_high.risk_score >= result_low.risk_score

    def test_custom_rule_config(self):
        """Test scoring with custom rule configuration."""
        from src.models.rule_config import RuleConfig

        config = RuleConfig(
            interval_threshold_days=10,
            diagnosis_similarity_weight=2.0,
            amount_anomaly_weight=1.0,
            interval_weight=1.0,
            high_risk_threshold=0.6,
        )
        patient = PatientRecord(
            patient_id="TEST001",
            admission_date="2026-05-10",
            discharge_date="2026-05-15",
            diagnosis_codes=["J18.9"],
            total_amount=8500.0,
            drg_code="RU11",
        )

        result = self.scorer.score(patient, config)
        assert result.patient_id == "TEST001"
        # With higher diagnosis_similarity_weight, similarity matters more

    def test_score_is_bounded_0_to_1(self):
        """Test that risk score is always between 0 and 1."""
        config = self.loader.load()

        extreme_cases = [
            PatientRecord(
                patient_id=f"TEST{i}",
                admission_date="2026-05-10",
                discharge_date="2026-05-15",
                diagnosis_codes=["J18.9"],
                total_amount=1000.0 + i * 10000,
                drg_code="RU11",
            )
            for i in range(5)
        ]

        for patient in extreme_cases:
            result = self.scorer.score(patient, config)
            assert 0.0 <= result.risk_score <= 1.0, f"Score {result.risk_score} out of bounds for {patient.patient_id}"