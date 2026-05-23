# tests/test_diagnosis_similarity.py
"""
Tests for diagnosis similarity engine.
"""
import pytest

from src.engine.diagnosis_similarity import DiagnosisSimilarityEngine


class TestDiagnosisSimilarityEngine:
    """Test DiagnosisSimilarityEngine."""

    def setup_method(self):
        """Set up engine instance for each test."""
        self.engine = DiagnosisSimilarityEngine()

    def test_same_codes_high_similarity(self):
        """Test that identical codes return high similarity."""
        codes_a = ["J18.9", "J20.9"]
        codes_b = ["J18.9", "J20.9"]
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        assert similarity == 1.0

    def test_same_category_different_subcategory(self):
        """Test that codes in same category but different subcategory have high similarity."""
        codes_a = ["J18.9"]
        codes_b = ["J18.1"]
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        # Should be high due to same category (J18)
        assert 0.6 <= similarity <= 1.0

    def test_cross_category_low_similarity(self):
        """Test that codes from different categories have low similarity."""
        codes_a = ["J18.9"]
        codes_b = ["I10"]
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        assert similarity < 0.5

    def test_empty_list_returns_zero(self):
        """Test that empty list returns 0.0."""
        codes_a = ["J18.9"]
        codes_b = []
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        assert similarity == 0.0

    def test_both_empty_returns_zero(self):
        """Test that both empty lists return 0.0."""
        similarity = self.engine.calculate_similarity([], [])
        assert similarity == 0.0

    def test_normalizes_whitespace_and_case(self):
        """Test that codes are normalized (whitespace and case)."""
        codes_a = ["  J18.9 "]
        codes_b = ["j18.9"]
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        assert similarity == 1.0

    def test_partial_overlap(self):
        """Test partial overlap between code sets."""
        codes_a = ["J18.9", "J20.9", "I10"]
        codes_b = ["J18.9", "I10", "E11.9"]
        similarity = self.engine.calculate_similarity(codes_a, codes_b)
        # J18.9 and I10 overlap, J20.9 and E11.9 don't
        assert 0.2 <= similarity <= 0.8

    def test_returns_float_between_0_and_1(self):
        """Test that similarity is always between 0 and 1."""
        test_cases = [
            (["J18.9"], ["I10"]),
            (["J18.9"], ["J18.9"]),
            (["A00", "B00"], ["C00", "D00"]),
        ]
        for codes_a, codes_b in test_cases:
            similarity = self.engine.calculate_similarity(codes_a, codes_b)
            assert 0.0 <= similarity <= 1.0