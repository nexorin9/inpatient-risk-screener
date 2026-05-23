# src/engine/attribution_generator.py
"""
Attribution text generator for risk results.
"""


class AttributionGenerator:
    """Generate narrative attribution texts for risk scoring results."""

    TEMPLATES = {
        "高风险": "【警告】该患者距上次出院 {interval_days} 天（阈值 {threshold} 天），诊断相似度 {similarity}，费用偏离 {anomaly_pct}%。建议立即核查。",
        "中风险": "【注意】该患者距上次出院 {interval_days} 天，诊断相似度 {similarity}，费用偏离 {anomaly_pct}%。建议关注。",
        "低风险": "该患者距上次出院 {interval_days} 天，诊断相似度 {similarity}，费用在正常范围内。建议常规关注。",
    }

    def generate(self, risk_result) -> str:
        """
        Generate attribution text for a risk result.

        Args:
            risk_result: RiskResult object with patient_id, risk_score, risk_level,
                        interval_days, diagnosis_similarity, amount_anomaly

        Returns:
            Chinese attribution text explaining the risk score components
        """
        risk_level = risk_result.risk_level
        threshold = 15  # Default threshold, could be passed in
        anomaly_pct = int(risk_result.amount_anomaly * 100)
        similarity_str = f"{risk_result.diagnosis_similarity:.0%}"

        template = self.TEMPLATES.get(risk_level, self.TEMPLATES["低风险"])

        return template.format(
            interval_days=risk_result.interval_days,
            threshold=threshold,
            similarity=similarity_str,
            anomaly_pct=anomaly_pct,
        )