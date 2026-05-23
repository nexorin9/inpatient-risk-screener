# tests/test_wechat_mock.py
"""
Tests for WeChat mock sender.
"""
import json
import tempfile
import pytest
from pathlib import Path

from src.output.wechat_mock import WechatMockSender
from src.models.risk_result import RiskResult


class TestWechatMockSender:
    """Test WechatMockSender."""

    def setup_method(self):
        """Create temporary output directory."""
        self.temp_dir = tempfile.mkdtemp()
        self.sender = WechatMockSender(self.temp_dir)

    def test_send_single_alert_creates_file(self):
        """Test that sending a single alert creates a JSON file."""
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="测试归因",
        )

        card = self.sender.send_risk_alert(result)
        filepath = Path(self.temp_dir) / "P001_card.json"
        assert filepath.exists()

    def test_card_json_format(self):
        """Test that card JSON has correct format."""
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="测试归因",
        )

        card = self.sender.send_risk_alert(result)
        assert "msgtype" in card
        assert card["msgtype"] == "markdown"
        assert "markdown" in card
        assert "content" in card["markdown"]
        content = card["markdown"]["content"]
        assert "P001" in content
        assert "0.850" in content
        assert "高风险" in content

    def test_send_batch_alert(self):
        """Test sending batch alerts."""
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

        self.sender.send_batch_alert(results)
        assert (Path(self.temp_dir) / "P001_card.json").exists()
        assert (Path(self.temp_dir) / "P002_card.json").exists()

    def test_card_contains_risk_info(self):
        """Test that card contains all required risk information."""
        result = RiskResult(
            patient_id="P002",
            risk_score=0.55,
            risk_level="中风险",
            interval_days=20,
            diagnosis_similarity=0.5,
            amount_anomaly=0.3,
            attribution_text="测试归因说明",
        )

        card = self.sender.send_risk_alert(result)
        content = card["markdown"]["content"]
        # Check for key elements
        assert "P002" in content
        assert "0.550" in content
        assert "中风险" in content
        assert "20" in content
        assert "50%" in content or "0.5" in content