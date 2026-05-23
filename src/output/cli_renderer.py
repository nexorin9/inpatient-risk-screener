# src/output/cli_renderer.py
"""
CLI color renderer for risk results.
"""
from typing import List

from ..models.risk_result import RiskResult


class CLIRenderer:
    """Render risk results with colorized output for terminal."""

    COLOR_HIGH = "\033[91m"   # Red
    COLOR_MEDIUM = "\033[93m"  # Yellow
    COLOR_LOW = "\033[92m"   # Green
    COLOR_RESET = "\033[0m"

    RISK_COLORS = {
        "高风险": COLOR_HIGH,
        "中风险": COLOR_MEDIUM,
        "低风险": COLOR_LOW,
    }

    def render_single_risk(self, risk_result: RiskResult) -> str:
        """
        Render a single risk result with color.

        Args:
            risk_result: RiskResult object

        Returns:
            Colorized string for terminal output
        """
        color = self.RISK_COLORS.get(risk_result.risk_level, self.COLOR_RESET)
        risk_level_text = f"{color}{risk_result.risk_level}{self.COLOR_RESET}"

        lines = [
            f"患者ID: {risk_result.patient_id}",
            f"风险分数: {risk_result.risk_score:.3f} ({risk_level_text})",
            f"住院间隔: {risk_result.interval_days} 天",
            f"诊断相似度: {risk_result.diagnosis_similarity:.1%}",
            f"费用异常: {risk_result.amount_anomaly:.1%}",
        ]

        if risk_result.attribution_text:
            lines.append(f"归因说明: {risk_result.attribution_text}")

        return "\n".join(lines)

    def render_risk_list(self, results: List[RiskResult]) -> str:
        """
        Render a list of risk results as a colorized table.

        Args:
            results: List of RiskResult objects

        Returns:
            Formatted string with header and rows
        """
        if not results:
            return "无风险记录"

        lines = [
            f"{'患者ID':<12} {'风险分数':<10} {'风险等级':<8} {'间隔(天)':<10} {'诊断相似度':<10} {'费用异常':<10}",
            "-" * 60,
        ]

        for result in results:
            color = self.RISK_COLORS.get(result.risk_level, self.COLOR_RESET)
            color_reset = self.COLOR_RESET

            lines.append(
                f"{result.patient_id:<12} "
                f"{result.risk_score:.3f}       "
                f"{color}{result.risk_level}{color_reset:<8} "
                f"{result.interval_days:<10} "
                f"{result.diagnosis_similarity:.1%}      "
                f"{result.amount_anomaly:.1%}"
            )

        return "\n".join(lines)

    def render_summary(self, results: List[RiskResult]) -> str:
        """Render a summary count by risk level."""
        if not results:
            return "无风险记录"

        counts = {"高风险": 0, "中风险": 0, "低风险": 0}
        for result in results:
            if result.risk_level in counts:
                counts[result.risk_level] += 1

        high_color = self.COLOR_HIGH
        medium_color = self.COLOR_MEDIUM
        low_color = self.COLOR_LOW
        reset = self.COLOR_RESET

        lines = [
            "=" * 40,
            "风险统计摘要",
            "=" * 40,
            f"{high_color}高风险: {counts['高风险']} 条{reset}",
            f"{medium_color}中风险: {counts['中风险']} 条{reset}",
            f"{low_color}低风险: {counts['低风险']} 条{reset}",
            f"总计: {len(results)} 条",
        ]

        return "\n".join(lines)