# src/engine/rule_dsl.py
"""
Rule DSL parser for loading and parsing DRG rule configurations from JSON.
"""
import json
from pathlib import Path
from typing import Any

from ..models.rule_config import RuleConfig


class RuleDSLParser:
    """Parser for DRG rule DSL configuration files."""

    def load_from_json(self, path: str) -> RuleConfig:
        """
        Load rule configuration from a JSON file.

        Args:
            path: Path to the JSON configuration file.

        Returns:
            RuleConfig instance with parsed values.

        Raises:
            FileNotFoundError: If the configuration file does not exist.
            json.JSONDecodeError: If the file contains invalid JSON.
        """
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with open(config_path, encoding="utf-8") as f:
            raw = json.load(f)

        return self._parse_config(raw)

    def _parse_config(self, raw: dict[str, Any]) -> RuleConfig:
        """Parse raw dictionary into RuleConfig."""
        return RuleConfig(
            interval_threshold_days=raw.get("interval_threshold_days", 15),
            diagnosis_similarity_weight=raw.get("diagnosis_similarity_weight", 1.0),
            amount_anomaly_weight=raw.get("amount_anomaly_weight", 1.0),
            interval_weight=raw.get("interval_weight", 1.0),
            high_risk_threshold=raw.get("high_risk_threshold", 0.7),
        )