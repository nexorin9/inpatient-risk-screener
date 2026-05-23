# src/adapters/rule_adapter.py
"""
Rule configuration JSON adapter.
"""
import json
from pathlib import Path

from ..models.rule_config import RuleConfig


class RuleAdapter:
    """Adapter for loading DRG rule configuration from JSON."""

    DEFAULT_VALUES = {
        "interval_threshold_days": 15,
        "diagnosis_similarity_weight": 1.0,
        "amount_anomaly_weight": 1.0,
        "interval_weight": 1.0,
        "high_risk_threshold": 0.7,
    }

    def __init__(self, json_path: str | None = None):
        self.json_path = Path(json_path) if json_path else None

    def load(self) -> RuleConfig:
        """Load rule configuration from JSON file or return defaults."""
        if self.json_path and self.json_path.exists():
            with open(self.json_path, encoding="utf-8") as f:
                raw = json.load(f)
            return RuleConfig(**raw)
        return self._default_config()

    def _default_config(self) -> RuleConfig:
        """Return default empirical configuration values."""
        return RuleConfig(**self.DEFAULT_VALUES)

    def validate_config(self, config: RuleConfig) -> list[str]:
        """Validate rule configuration, return list of error messages."""
        errors = []
        if config.interval_threshold_days <= 0:
            errors.append("interval_threshold_days must be positive")
        if not 0 < config.high_risk_threshold <= 1:
            errors.append("high_risk_threshold must be between 0 and 1")
        if config.interval_weight < 0 or config.diagnosis_similarity_weight < 0 or config.amount_anomaly_weight < 0:
            errors.append("Weights must be non-negative")
        return errors