# tests/test_rule_dsl.py
"""
Tests for rule DSL parser and loader.
"""
import json
import tempfile
import pytest

from src.engine.rule_dsl import RuleDSLParser
from src.engine.rule_loader import RuleLoader
from src.models.rule_config import RuleConfig


class TestRuleDSLParser:
    """Test RuleDSLParser."""

    def test_load_valid_config(self):
        """Test loading a valid configuration file."""
        config_data = {
            "interval_threshold_days": 20,
            "diagnosis_similarity_weight": 1.5,
            "amount_anomaly_weight": 1.2,
            "interval_weight": 0.8,
            "high_risk_threshold": 0.75,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            parser = RuleDSLParser()
            config = parser.load_from_json(temp_path)
            assert config.interval_threshold_days == 20
            assert config.diagnosis_similarity_weight == 1.5
            assert config.high_risk_threshold == 0.75
        finally:
            import os
            os.unlink(temp_path)

    def test_load_missing_field_uses_default(self):
        """Test that missing fields use default values."""
        config_data = {
            "interval_threshold_days": 25,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            parser = RuleDSLParser()
            config = parser.load_from_json(temp_path)
            assert config.interval_threshold_days == 25
            assert config.diagnosis_similarity_weight == 1.0  # default
            assert config.high_risk_threshold == 0.7  # default
        finally:
            import os
            os.unlink(temp_path)

    def test_load_nonexistent_file_raises(self):
        """Test that loading a nonexistent file raises FileNotFoundError."""
        parser = RuleDSLParser()
        with pytest.raises(FileNotFoundError):
            parser.load_from_json("nonexistent_config.json")

    def test_load_invalid_json_raises(self):
        """Test that invalid JSON raises JSONDecodeError."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            f.write("{ invalid json }")
            temp_path = f.name

        try:
            parser = RuleDSLParser()
            with pytest.raises(json.JSONDecodeError):
                parser.load_from_json(temp_path)
        finally:
            import os
            os.unlink(temp_path)


class TestRuleLoader:
    """Test RuleLoader."""

    def test_load_with_defaults_when_no_file(self):
        """Test loading returns defaults when no file exists."""
        loader = RuleLoader("nonexistent.json")
        config = loader.load()
        assert config.interval_threshold_days == 15
        assert config.high_risk_threshold == 0.7

    def test_load_from_file(self):
        """Test loading configuration from file."""
        config_data = {
            "interval_threshold_days": 18,
            "diagnosis_similarity_weight": 1.3,
            "amount_anomaly_weight": 1.0,
            "interval_weight": 1.0,
            "high_risk_threshold": 0.65,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            loader = RuleLoader(temp_path)
            config = loader.load()
            assert config.interval_threshold_days == 18
            assert config.high_risk_threshold == 0.65
        finally:
            import os
            os.unlink(temp_path)

    def test_reload_detects_file_change(self):
        """Test that reload detects file modifications."""
        config_data = {
            "interval_threshold_days": 15,
            "diagnosis_similarity_weight": 1.0,
            "amount_anomaly_weight": 1.0,
            "interval_weight": 1.0,
            "high_risk_threshold": 0.7,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            loader = RuleLoader(temp_path)
            initial_config = loader.load()
            assert initial_config.interval_threshold_days == 15

            # Modify file
            config_data["interval_threshold_days"] = 25
            with open(temp_path, "w", encoding="utf-8") as f2:
                json.dump(config_data, f2)

            reloaded = loader.reload()
            assert reloaded.interval_threshold_days == 25
        finally:
            import os
            os.unlink(temp_path)

    def test_validate_config_valid(self):
        """Test validation of a valid configuration."""
        loader = RuleLoader()
        config = loader.load()
        errors = loader.validate_config(config)
        assert len(errors) == 0

    def test_validate_config_invalid_interval(self):
        """Test validation catches invalid interval threshold."""
        from pydantic import ValidationError
        loader = RuleLoader()
        with pytest.raises(ValidationError):
            RuleConfig(
                interval_threshold_days=0,
                diagnosis_similarity_weight=1.0,
                amount_anomaly_weight=1.0,
                interval_weight=1.0,
                high_risk_threshold=0.7,
            )

    def test_validate_config_invalid_threshold(self):
        """Test validation catches invalid high risk threshold."""
        from pydantic import ValidationError
        loader = RuleLoader()
        with pytest.raises(ValidationError):
            RuleConfig(
                interval_threshold_days=15,
                diagnosis_similarity_weight=1.0,
                amount_anomaly_weight=1.0,
                interval_weight=1.0,
                high_risk_threshold=1.5,
            )

    def test_validate_config_negative_weight(self):
        """Test validation catches negative weights."""
        loader = RuleLoader()
        config = RuleConfig(
            interval_threshold_days=15,
            diagnosis_similarity_weight=-0.5,
            amount_anomaly_weight=1.0,
            interval_weight=1.0,
            high_risk_threshold=0.7,
        )
        errors = loader.validate_config(config)
        assert any("diagnosis_similarity_weight must be non-negative" in e for e in errors)