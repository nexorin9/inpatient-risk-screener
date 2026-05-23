# tests/test_attribution_generator.py
"""
Tests for attribution generator.
"""
import pytest

from src.engine.attribution_generator import AttributionGenerator


class MockRiskResult:
    """Mock RiskResult for testing."""

    def __init__(self, patient_id, risk_score, risk_level, interval_days, diagnosis_similarity, amount_anomaly):
        self.patient_id = patient_id
        self.risk_score = risk_score
        self.risk_level = risk_level
        self.interval_days = interval_days
        self.diagnosis_similarity = diagnosis_similarity
        self.amount_anomaly = amount_anomaly
        self.attribution_text = ""


class TestAttributionGenerator:
    """Test AttributionGenerator."""

    def setup_method(self):
        """Set up generator for each test."""
        self.generator = AttributionGenerator()

    def test_generate_high_risk_attribution(self):
        """Test high risk attribution contains warning message."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
        )
        text = self.generator.generate(risk_result)
        assert "【警告】" in text
        assert "建议立即核查" in text

    def test_generate_medium_risk_attribution(self):
        """Test medium risk attribution contains attention message."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.55,
            risk_level="中风险",
            interval_days=20,
            diagnosis_similarity=0.5,
            amount_anomaly=0.3,
        )
        text = self.generator.generate(risk_result)
        assert "【注意】" in text
        assert "建议关注" in text

    def test_generate_low_risk_attribution(self):
        """Test low risk attribution contains routine message."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.2,
            risk_level="低风险",
            interval_days=45,
            diagnosis_similarity=0.2,
            amount_anomaly=0.05,
        )
        text = self.generator.generate(risk_result)
        assert "建议常规关注" in text

    def test_attribution_contains_interval_days(self):
        """Test that attribution text includes interval days."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.75,
            risk_level="高风险",
            interval_days=12,
            diagnosis_similarity=0.7,
            amount_anomaly=0.4,
        )
        text = self.generator.generate(risk_result)
        assert "12" in text

    def test_attribution_contains_threshold(self):
        """Test that attribution text includes threshold."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.75,
            risk_level="高风险",
            interval_days=12,
            diagnosis_similarity=0.7,
            amount_anomaly=0.4,
        )
        text = self.generator.generate(risk_result)
        assert "15" in text

    def test_attribution_contains_similarity(self):
        """Test that attribution text includes diagnosis similarity."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.75,
            risk_level="中风险",
            interval_days=20,
            diagnosis_similarity=0.65,
            amount_anomaly=0.3,
        )
        text = self.generator.generate(risk_result)
        assert "65%" in text

    def test_attribution_contains_anomaly_pct(self):
        """Test that attribution text includes amount anomaly percentage."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.75,
            risk_level="高风险",
            interval_days=12,
            diagnosis_similarity=0.7,
            amount_anomaly=0.45,
        )
        text = self.generator.generate(risk_result)
        assert "45%" in text

    def test_unknown_risk_level_defaults_to_low(self):
        """Test that unknown risk level defaults to low risk template."""
        risk_result = MockRiskResult(
            patient_id="P001",
            risk_score=0.5,
            risk_level="未知风险",  # Not a valid level
            interval_days=30,
            diagnosis_similarity=0.5,
            amount_anomaly=0.2,
        )
        text = self.generator.generate(risk_result)
        # Should use low risk template
        assert "建议常规关注" in text