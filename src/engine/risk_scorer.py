# src/engine/risk_scorer.py
"""
Multi-dimensional risk scoring engine.
"""
from datetime import datetime, date
from typing import List, Optional

from ..models.patient import PatientRecord
from ..models.rule_config import RuleConfig
from ..models.risk_result import RiskResult
from .diagnosis_similarity import DiagnosisSimilarityEngine


class RiskScorer:
    """Multi-dimensional risk scoring engine for patient admission risk."""

    # Default DRG historical average costs for demo purposes
    DEFAULT_DRG_AVERAGES = {
        "RU11": 7500.0,
        "RH13": 11000.0,
        "FL23": 13000.0,
        "TU31": 9000.0,
        "FL25": 10500.0,
    }

    def __init__(self, historical_records: Optional[List[PatientRecord]] = None):
        self.diag_engine = DiagnosisSimilarityEngine()
        self._historical_records = historical_records or []

    def score(
        self, patient_record: PatientRecord, rule_config: RuleConfig
    ) -> RiskResult:
        """
        Calculate risk score for a patient record.

        Args:
            patient_record: Patient admission record
            rule_config: Rule configuration with thresholds and weights

        Returns:
            RiskResult with score, level, and component details
        """
        # Interval score: how recently was the patient discharged
        interval_days = self._calculate_interval_days(patient_record.discharge_date)
        interval_score = self._calculate_interval_score(
            interval_days, rule_config.interval_threshold_days
        )

        # Diagnosis similarity: compare with recent patients with same DRG
        diagnosis_similarity = self._calculate_diagnosis_similarity(
            patient_record.diagnosis_codes, patient_record.drg_code
        )

        # Amount anomaly: how much does current cost deviate from DRG average
        amount_anomaly = self._calculate_amount_anomaly(
            patient_record.total_amount, patient_record.drg_code
        )

        # Weighted fusion
        raw_score = (
            rule_config.interval_weight * interval_score
            + rule_config.diagnosis_similarity_weight * diagnosis_similarity
            + rule_config.amount_anomaly_weight * amount_anomaly
        )

        # Normalize by total weight
        total_weight = (
            rule_config.interval_weight
            + rule_config.diagnosis_similarity_weight
            + rule_config.amount_anomaly_weight
        )
        if total_weight > 0:
            risk_score = min(raw_score / total_weight, 1.0)
        else:
            risk_score = 0.0

        # Determine risk level
        risk_level = self._determine_risk_level(risk_score, rule_config.high_risk_threshold)

        return RiskResult(
            patient_id=patient_record.patient_id,
            risk_score=round(risk_score, 3),
            risk_level=risk_level,
            interval_days=interval_days,
            diagnosis_similarity=round(diagnosis_similarity, 3),
            amount_anomaly=round(amount_anomaly, 3),
            attribution_text="",  # Will be filled by AttributionGenerator
        )

    def _calculate_interval_days(self, discharge_date: str | date) -> int:
        """Calculate days since discharge from given discharge date string or date object."""
        try:
            if isinstance(discharge_date, str):
                discharge = datetime.strptime(discharge_date, "%Y-%m-%d").date()
            elif isinstance(discharge_date, date):
                discharge = discharge_date
            else:
                return 999
            today = date.today()
            return (today - discharge).days
        except (ValueError, TypeError):
            return 999  # Default to very old (low risk) if parse fails

    def _calculate_interval_score(self, interval_days: int, threshold: int) -> float:
        """
        Calculate interval score based on days since last discharge.

        Higher score for more recent discharge (higher risk of readmission).
        Score decays as interval increases.
        """
        if interval_days <= 0:
            return 1.0  # Same day discharge = maximum risk
        if interval_days >= threshold * 2:
            return 0.0  # Beyond 2x threshold = minimum risk
        # Linear decay between 0 and 2x threshold
        return max(0.0, 1.0 - (interval_days / (threshold * 2)))

    def _calculate_diagnosis_similarity(
        self, diagnosis_codes: List[str], drg_code: str
    ) -> float:
        """
        Calculate diagnosis similarity with recent patients.

        In a real system, this would query the historical records database.
        For demo purposes, we use a simplified approach.
        """
        if not self._historical_records or not diagnosis_codes:
            return 0.3  # Default medium-low similarity if no history

        # Find patients with same DRG in recent records
        same_drg_patients = [
            p for p in self._historical_records[-20:] if p.drg_code == drg_code
        ]

        if not same_drg_patients:
            return 0.3

        # Calculate average similarity to recent same-DRG patients
        similarities = [
            self.diag_engine.calculate_similarity(diagnosis_codes, p.diagnosis_codes)
            for p in same_drg_patients
        ]
        return sum(similarities) / len(similarities) if similarities else 0.3

    def _calculate_amount_anomaly(self, total_amount: float, drg_code: str) -> float:
        """
        Calculate amount anomaly score.

        Returns 0-1 score where higher means more anomalous (deviates more from DRG average).
        """
        drg_average = self.DEFAULT_DRG_AVERAGES.get(drg_code, 10000.0)
        if drg_average == 0:
            return 0.0

        deviation = abs(total_amount - drg_average) / drg_average

        # Anomaly score: 0 if within ±20%, 1 if exceeds ±50%
        if deviation <= 0.2:
            return 0.0
        if deviation >= 0.5:
            return 1.0
        # Linear interpolation between 20% and 50%
        return (deviation - 0.2) / 0.3

    def _determine_risk_level(
        self, risk_score: float, high_risk_threshold: float
    ) -> str:
        """Determine risk level based on score and threshold."""
        if risk_score > high_risk_threshold:
            return "高风险"
        elif risk_score > 0.4:
            return "中风险"
        else:
            return "低风险"