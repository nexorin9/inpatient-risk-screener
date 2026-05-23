# src/engine/rule_loader.py
"""
Rule loader with hot-reload support.
"""
from pathlib import Path

from .rule_dsl import RuleDSLParser
from ..models.rule_config import RuleConfig


class RuleLoader:
    """Rule configuration loader with hot-reload capability."""

    def __init__(self, config_path: str | None = None):
        self.parser = RuleDSLParser()
        self._config_path = config_path
        self._last_modified = None
        self._cached_config: RuleConfig | None = None

    def load(self) -> RuleConfig:
        """Load rule configuration from file or use defaults."""
        if self._config_path:
            config_file = Path(self._config_path)
            if config_file.exists():
                self._cached_config = self.parser.load_from_json(str(config_file))
                self._last_modified = config_file.stat().st_mtime
                return self._cached_config

        return self._default_config()

    def reload(self) -> RuleConfig:
        """Hot-reload configuration if file has been modified."""
        if not self._config_path:
            return self._cached_config or self._default_config()

        config_file = Path(self._config_path)
        if not config_file.exists():
            return self._cached_config or self._default_config()

        current_mtime = config_file.stat().st_mtime
        if current_mtime != self._last_modified:
            self._cached_config = self.parser.load_from_json(str(config_file))
            self._last_modified = current_mtime

        return self._cached_config

    def validate_config(self, config: RuleConfig) -> list[str]:
        """Validate configuration completeness and return list of errors."""
        errors = []

        if config.interval_threshold_days <= 0:
            errors.append("interval_threshold_days must be a positive integer")

        if not 0 < config.high_risk_threshold <= 1:
            errors.append("high_risk_threshold must be between 0 and 1")

        for weight_name in ("interval_weight", "diagnosis_similarity_weight", "amount_anomaly_weight"):
            weight = getattr(config, weight_name)
            if weight < 0:
                errors.append(f"{weight_name} must be non-negative")

        return errors

    def _default_config(self) -> RuleConfig:
        """Return default configuration."""
        return RuleConfig(
            interval_threshold_days=15,
            diagnosis_similarity_weight=1.0,
            amount_anomaly_weight=1.0,
            interval_weight=1.0,
            high_risk_threshold=0.7,
        )