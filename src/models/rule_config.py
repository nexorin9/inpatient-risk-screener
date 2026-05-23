from pydantic import BaseModel, field_validator


class RuleConfig(BaseModel):
    """DRG 规则配置数据模型"""
    interval_threshold_days: int = 15
    diagnosis_similarity_weight: float = 1.0 / 3.0
    amount_anomaly_weight: float = 1.0 / 3.0
    interval_weight: float = 1.0 / 3.0
    high_risk_threshold: float = 0.7

    @field_validator("interval_threshold_days")
    @classmethod
    def interval_threshold_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("住院间隔阈值必须为正整数")
        return v

    @field_validator("high_risk_threshold")
    @classmethod
    def threshold_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("高风险阈值必须在 0-1 之间")
        return v