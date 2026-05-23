# src/output/wechat_mock.py
"""
WeChat Work (企业微信) mock sender for risk alert cards.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List

from ..models.risk_result import RiskResult


class WechatMockSender:
    """Mock sender for WeChat Work message cards (local preview only)."""

    def __init__(self, output_dir: str = "data/wechat_preview"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def send_risk_alert(self, risk_result: RiskResult) -> dict:
        """
        Generate a WeChat card for a single risk result.

        Args:
            risk_result: RiskResult object

        Returns:
            Card JSON dict
        """
        card = self._create_card(risk_result)
        # Save preview
        filepath = self.output_dir / f"{risk_result.patient_id}_card.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(card, f, ensure_ascii=False, indent=2)
        return card

    def send_batch_alert(self, results: List[RiskResult]):
        """
        Generate WeChat cards for multiple risk results.

        Args:
            results: List of RiskResult objects
        """
        for result in results:
            self.send_risk_alert(result)

    def _create_card(self, risk_result: RiskResult) -> dict:
        """Create WeChat card JSON structure."""
        # Color based on risk level
        color_map = {
            "高风险": "#FF0000",
            "中风险": "#FFA500",
            "低风险": "#00FF00",
        }
        color = color_map.get(risk_result.risk_level, "#999999")

        return {
            "msgtype": "markdown",
            "markdown": {
                "content": f"""### 住院患者风险预警

> **患者ID**: {risk_result.patient_id}
>
> **风险分数**: {risk_result.risk_score:.3f}
>
> **风险等级**: <font color="{color}">{risk_result.risk_level}</font>
>
> **住院间隔**: {risk_result.interval_days} 天
>
> **诊断相似度**: {risk_result.diagnosis_similarity:.1%}
>
> **费用异常**: {risk_result.amount_anomaly:.1%}
>
> ---
>
> **归因说明**: {risk_result.attribution_text}
>
> **生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
            }
        }