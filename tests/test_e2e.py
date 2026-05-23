# tests/test_e2e.py
"""
End-to-end tests for the inpatient risk screener.
"""
import tempfile
from pathlib import Path

from src.adapters.patient_adapter import CSVPatientAdapter
from src.adapters.rule_adapter import RuleAdapter
from src.engine.rule_loader import RuleLoader
from src.engine.risk_scorer import RiskScorer
from src.engine.attribution_generator import AttributionGenerator
from src.output.csv_logger import CSVLogger
from src.output.cli_renderer import CLIRenderer
from src.output.pdf_generator import PDFGenerator
from src.output.wechat_mock import WechatMockSender


class TestEndToEnd:
    """End-to-end integration tests."""

    def setup_method(self):
        """Set up test fixtures."""
        # Create sample CSV
        self.temp_csv = tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8-sig"
        )
        self.temp_csv.write(
            "patient_id,admission_date,discharge_date,diagnosis_codes,total_amount,drg_code\n"
            "P001,2026-05-10,2026-05-20,J18.9;J20.9,8500.00,RU11\n"
            "P002,2026-05-01,2026-05-08,I10;E78.5,12000.00,RH13\n"
            "P003,2026-05-12,2026-05-18,I10;I25.2,15000.00,FL23\n"
        )
        self.temp_csv.close()

        self.temp_output_dir = tempfile.mkdtemp()

    def test_full_pipeline_csv_to_results(self):
        """Test complete pipeline from CSV to risk results."""
        # Load data
        adapter = CSVPatientAdapter(self.temp_csv.name)
        patients = adapter.read_all()
        valid_patients = [p for p in patients if p is not None]
        assert len(valid_patients) == 3

        # Load rules
        loader = RuleLoader()
        config = loader.load()

        # Score patients
        scorer = RiskScorer()
        attr_gen = AttributionGenerator()
        results = []

        for patient in valid_patients:
            result = scorer.score(patient, config)
            result.attribution_text = attr_gen.generate(result)
            results.append(result)

        assert len(results) == 3
        # All results should have valid scores
        for result in results:
            assert 0.0 <= result.risk_score <= 1.0

    def test_csv_logger_integration(self):
        """Test CSV logger with actual results."""
        adapter = CSVPatientAdapter(self.temp_csv.name)
        patients = [p for p in adapter.read_all() if p is not None]

        loader = RuleLoader()
        config = loader.load()
        scorer = RiskScorer()

        results = [scorer.score(p, config) for p in patients]

        # Log to CSV
        csv_logger = CSVLogger(self.temp_output_dir)
        csv_logger.log_batch(results)

        # Verify file created
        log_files = list(Path(self.temp_output_dir).glob("risk_log_*.csv"))
        assert len(log_files) == 1

    def test_cli_renderer_integration(self):
        """Test CLI renderer with results."""
        adapter = CSVPatientAdapter(self.temp_csv.name)
        patients = [p for p in adapter.read_all() if p is not None]

        loader = RuleLoader()
        config = loader.load()
        scorer = RiskScorer()
        attr_gen = AttributionGenerator()

        results = []
        for p in patients:
            r = scorer.score(p, config)
            r.attribution_text = attr_gen.generate(r)
            results.append(r)

        renderer = CLIRenderer()
        summary = renderer.render_summary(results)
        assert "高风险" in summary or "中风险" in summary or "低风险" in summary

        list_output = renderer.render_risk_list(results)
        assert "P001" in list_output
        assert "P002" in list_output
        assert "P003" in list_output

    def test_pdf_generator_integration(self):
        """Test PDF generator with results."""
        adapter = CSVPatientAdapter(self.temp_csv.name)
        patients = [p for p in adapter.read_all() if p is not None]

        loader = RuleLoader()
        config = loader.load()
        scorer = RiskScorer()

        results = [scorer.score(p, config) for p in patients]

        pdf_gen = PDFGenerator()
        pdf_path = Path(self.temp_output_dir) / "e2e_report.pdf"
        pdf_gen.generate_report(results, str(pdf_path))

        assert pdf_path.exists()
        assert pdf_path.stat().st_size > 0

    def test_wechat_mock_integration(self):
        """Test WeChat mock sender with results."""
        adapter = CSVPatientAdapter(self.temp_csv.name)
        patients = [p for p in adapter.read_all() if p is not None]

        loader = RuleLoader()
        config = loader.load()
        scorer = RiskScorer()
        attr_gen = AttributionGenerator()

        results = []
        for p in patients:
            r = scorer.score(p, config)
            r.attribution_text = attr_gen.generate(r)
            results.append(r)

        wechat_sender = WechatMockSender(self.temp_output_dir)
        wechat_sender.send_batch_alert(results)

        # Verify cards created
        card_files = list(Path(self.temp_output_dir).glob("*_card.json"))
        assert len(card_files) == 3