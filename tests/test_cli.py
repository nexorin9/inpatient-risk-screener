# tests/test_cli.py
"""
Tests for CLI functionality.
"""
import json
import tempfile
import pytest
from click.testing import CliRunner

from cli import cli


class TestCLI:
    """Test Click CLI commands."""

    def setup_method(self):
        """Set up CLI runner."""
        self.runner = CliRunner()

    def test_cli_help(self):
        """Test CLI help output."""
        result = self.runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "住院患者风险筛查工具" in result.output

    def test_check_command_help(self):
        """Test check command help."""
        result = self.runner.invoke(cli, ["check", "--help"])
        assert result.exit_code == 0

    def test_check_single_command_help(self):
        """Test check-single command help."""
        result = self.runner.invoke(cli, ["check-single", "--help"])
        assert result.exit_code == 0

    def test_check_nonexistent_csv(self):
        """Test check with nonexistent CSV file."""
        result = self.runner.invoke(cli, ["check", "--csv", "nonexistent.csv"])
        assert result.exit_code != 0

    def test_check_single_missing_params(self):
        """Test check-single with missing parameters."""
        result = self.runner.invoke(cli, ["check-single"])
        assert result.exit_code != 0


class TestCLIRenderer:
    """Test CLIRenderer output."""

    def test_render_single_risk(self):
        """Test rendering single risk result."""
        from src.output.cli_renderer import CLIRenderer
        from src.models.risk_result import RiskResult

        renderer = CLIRenderer()
        result = RiskResult(
            patient_id="P001",
            risk_score=0.85,
            risk_level="高风险",
            interval_days=5,
            diagnosis_similarity=0.8,
            amount_anomaly=0.6,
            attribution_text="测试归因",
        )

        output = renderer.render_single_risk(result)
        assert "P001" in output
        assert "0.850" in output
        assert "高风险" in output

    def test_render_risk_list(self):
        """Test rendering risk list."""
        from src.output.cli_renderer import CLIRenderer
        from src.models.risk_result import RiskResult

        renderer = CLIRenderer()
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

        output = renderer.render_risk_list(results)
        assert "P001" in output
        assert "P002" in output

    def test_render_summary(self):
        """Test rendering summary."""
        from src.output.cli_renderer import CLIRenderer
        from src.models.risk_result import RiskResult

        renderer = CLIRenderer()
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
                risk_score=0.55,
                risk_level="中风险",
                interval_days=20,
                diagnosis_similarity=0.5,
                amount_anomaly=0.3,
                attribution_text="",
            ),
            RiskResult(
                patient_id="P003",
                risk_score=0.3,
                risk_level="低风险",
                interval_days=45,
                diagnosis_similarity=0.2,
                amount_anomaly=0.05,
                attribution_text="",
            ),
        ]

        output = renderer.render_summary(results)
        assert "高风险: 1" in output
        assert "中风险: 1" in output
        assert "低风险: 1" in output
        assert "总计: 3" in output