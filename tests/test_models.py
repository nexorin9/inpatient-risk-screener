import pytest
from datetime import date
from pydantic import ValidationError
from src.models.patient import PatientRecord
from src.models.rule_config import RuleConfig
from src.models.risk_result import RiskResult


class TestPatientRecord:
    def test_valid_record(self):
        record = PatientRecord(
            patient_id="P001",
            admission_date=date(2025, 5, 1),
            discharge_date=date(2025, 5, 10),
            diagnosis_codes=["J18.9", "J20.1"],
            total_amount=5000.0,
            drg_code="DRG-001"
        )
        assert record.patient_id == "P001"
        assert record.total_amount == 5000.0

    def test_negative_amount(self):
        with pytest.raises(ValidationError) as exc_info:
            PatientRecord(
                patient_id="P001",
                admission_date=date(2025, 5, 1),
                discharge_date=date(2025, 5, 10),
                diagnosis_codes=["J18.9"],
                total_amount=-100.0,
                drg_code="DRG-001"
            )
        assert "金额必须非负" in str(exc_info.value)

    def test_empty_diagnosis_codes(self):
        with pytest.raises(ValidationError) as exc_info:
            PatientRecord(
                patient_id="P001",
                admission_date=date(2025, 5, 1),
                discharge_date=date(2025, 5, 10),
                diagnosis_codes=[],
                total_amount=5000.0,
                drg_code="DRG-001"
            )
        assert "诊断代码列表不能为空" in str(exc_info.value)

    def test_discharge_before_admission(self):
        with pytest.raises(ValidationError) as exc_info:
            PatientRecord(
                patient_id="P001",
                admission_date=date(2025, 5, 10),
                discharge_date=date(2025, 5, 1),
                diagnosis_codes=["J18.9"],
                total_amount=5000.0,
                drg_code="DRG-001"
            )
        assert "出院日期不能早于入院日期" in str(exc_info.value)


class TestRuleConfig:
    def test_valid_config(self):
        config = RuleConfig()
        assert config.interval_threshold_days == 15
        assert config.high_risk_threshold == 0.7

    def test_custom_config(self):
        config = RuleConfig(
            interval_threshold_days=20,
            diagnosis_similarity_weight=0.4,
            amount_anomaly_weight=0.3,
            interval_weight=0.3,
            high_risk_threshold=0.6
        )
        assert config.interval_threshold_days == 20
        assert config.high_risk_threshold == 0.6

    def test_invalid_interval_threshold(self):
        with pytest.raises(ValidationError) as exc_info:
            RuleConfig(interval_threshold_days=0)
        assert "住院间隔阈值必须为正整数" in str(exc_info.value)

    def test_invalid_threshold_range(self):
        with pytest.raises(ValidationError) as exc_info:
            RuleConfig(high_risk_threshold=1.5)
        assert "高风险阈值必须在 0-1 之间" in str(exc_info.value)


class TestRiskResult:
    def test_valid_result(self):
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=12,
            diagnosis_similarity=0.8,
            amount_anomaly=0.15,
            attribution_text="该患者距上次出院 12 天"
        )
        assert result.risk_level == "高风险"
        assert result.risk_score == 0.85

    def test_invalid_risk_score(self):
        with pytest.raises(ValidationError) as exc_info:
            RiskResult(
                patient_id="P001",
                risk_score=1.5,
                risk_level="高风险",
                interval_days=12,
                diagnosis_similarity=0.8,
                amount_anomaly=0.15,
                attribution_text="test"
            )
        assert "风险分数必须在 0-1 之间" in str(exc_info.value)

    def test_invalid_risk_level(self):
        with pytest.raises(ValidationError) as exc_info:
            RiskResult(
                patient_id="P001",
                risk_score=0.5,
                risk_level="极高风险",
                interval_days=12,
                diagnosis_similarity=0.8,
                amount_anomaly=0.15,
                attribution_text="test"
            )
        assert "风险等级必须是" in str(exc_info.value)