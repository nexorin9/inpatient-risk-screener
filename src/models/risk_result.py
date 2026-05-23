from pydantic import BaseModel, field_validator


class RiskResult(BaseModel):
    """风险评分结果数据模型"""
    patient_id: str
    risk_score: float
    risk_level: str
    interval_days: int
    diagnosis_similarity: float
    amount_anomaly: float
    attribution_text: str

    @field_validator("risk_score")
    @classmethod
    def risk_score_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("风险分数必须在 0-1 之间")
        return v

    @field_validator("risk_level")
    @classmethod
    def risk_level_valid(cls, v: str) -> str:
        if v not in ("高风险", "中风险", "低风险"):
            raise ValueError("风险等级必须是 '高风险'、'中风险' 或 '低风险'")
        return v