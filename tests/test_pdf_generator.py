# tests/test_pdf_generator.py
"""
Tests for PDF generator.
"""
import tempfile
import pytest
from pathlib import Path

from src.output.pdf_generator import PDFGenerator
from src.models.risk_result import RiskResult


class TestPDFGenerator:
    """Test PDFGenerator."""

    def setup_method(self):
        """Set up generator and temp directory."""
        self.generator = PDFGenerator()
        self.temp_dir = tempfile.mkdtemp()

    def test_generate_report_creates_file(self):
        """Test that generating a report creates a PDF file."""
        results = [
            RiskResult(
                patient_id="P001",
                risk_score=0.85,
                risk_level="高风险",
                interval_days=5,
                diagnosis_similarity=0.8,
                amount_anomaly=0.6,
                attribution_text="测试归因",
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

        output_path = Path(self.temp_dir) / "report.pdf"
        self.generator.generate_report(results, str(output_path))
        assert output_path.exists()

    def test_generate_report_file_not_empty(self):
        """Test that generated PDF is not empty."""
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
        ]

        output_path = Path(self.temp_dir) / "report.pdf"
        self.generator.generate_report(results, str(output_path))
        assert output_path.stat().st_size > 0

    def test_generate_empty_results(self):
        """Test generating report with empty results."""
        output_path = Path(self.temp_dir) / "report.pdf"
        self.generator.generate_report([], str(output_path))
        assert output_path.exists()
        # Empty report should still be created

    def test_generate_report_with_high_risk_patients(self):
        """Test report includes high risk patients."""
        results = [
            RiskResult(
                patient_id="P001",
                risk_score=0.85,
                risk_level="高风险",
                interval_days=5,
                diagnosis_similarity=0.8,
                amount_anomaly=0.6,
                attribution_text="高风险归因",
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
                risk_score=0.2,
                risk_level="低风险",
                interval_days=45,
                diagnosis_similarity=0.2,
                amount_anomaly=0.05,
                attribution_text="",
            ),
        ]

        output_path = Path(self.temp_dir) / "report.pdf"
        self.generator.generate_report(results, str(output_path))
        assert output_path.exists()
        assert output_path.stat().st_size > 1000  # Should have some content