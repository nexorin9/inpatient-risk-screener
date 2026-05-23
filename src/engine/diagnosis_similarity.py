# src/engine/diagnosis_similarity.py
"""
Diagnosis similarity engine using ICD-10 code hierarchy and Levenshtein distance.
"""
from typing import List


class DiagnosisSimilarityEngine:
    """Calculate similarity between two sets of ICD-10 diagnosis codes."""

    def calculate_similarity(
        self, diagnosis_codes_a: List[str], diagnosis_codes_b: List[str]
    ) -> float:
        """
        Calculate similarity between two sets of diagnosis codes.

        Uses ICD-10 category code (first 3 characters) overlap as primary similarity,
        with Levenshtein distance as secondary adjustment for codes within the same
        category.

        Args:
            diagnosis_codes_a: First list of ICD-10 codes (e.g., ['J18.9', 'J20.9'])
            diagnosis_codes_b: Second list of ICD-10 codes

        Returns:
            Float between 0 and 1 representing similarity score
        """
        if not diagnosis_codes_a or not diagnosis_codes_b:
            return 0.0

        codes_a = [self._normalize_code(c) for c in diagnosis_codes_a]
        codes_b = [self._normalize_code(c) for c in diagnosis_codes_b]

        # Calculate category-level overlap (primary signal)
        categories_a = {self._get_category_code(c) for c in codes_a}
        categories_b = {self._get_category_code(c) for c in codes_b}

        if not categories_a or not categories_b:
            return 0.0

        overlap = len(categories_a & categories_b)
        union = len(categories_a | categories_b)
        category_similarity = overlap / union if union > 0 else 0.0

        # Within-category refinement using Levenshtein distance
        refinement = 0.0
        for cat_a in categories_a:
            for cat_b in categories_b:
                if cat_a == cat_b:
                    # Same category, add small refinement based on code-level similarity
                    codes_in_cat_a = [c for c in codes_a if self._get_category_code(c) == cat_a]
                    codes_in_cat_b = [c for c in codes_b if self._get_category_code(c) == cat_b]
                    refinement += self._code_level_similarity(codes_in_cat_a, codes_in_cat_b)

        # Combine category and code-level similarity
        similarity = 0.7 * category_similarity + 0.3 * min(refinement / max(len(categories_a), len(categories_b)), 1.0)
        return round(similarity, 3)

    def _normalize_code(self, code: str) -> str:
        """Normalize ICD-10 code by removing whitespace and converting to uppercase."""
        return code.strip().upper()

    def _get_category_code(self, code: str) -> str:
        """Get ICD-10 category code (first 3 characters before any decimal)."""
        # Remove dots for category determination: J18.9 -> J18
        base = code.split(".")[0] if "." in code else code
        # Return first 3 characters (letter + 2 digits for ICD-10)
        return base[:3] if len(base) >= 3 else base

    def _code_level_similarity(
        self, codes_a: List[str], codes_b: List[str]
    ) -> float:
        """
        Calculate code-level similarity within same category using Levenshtein distance.

        Returns average pairwise similarity normalized to [0, 1].
        """
        if not codes_a or not codes_b:
            return 0.0

        total_similarity = 0.0
        for code_a in codes_a:
            for code_b in codes_b:
                # Levenshtein distance normalized by max length
                dist = self._levenshtein_distance(code_a, code_b)
                max_len = max(len(code_a), len(code_b))
                similarity = 1.0 - (dist / max_len) if max_len > 0 else 0.0
                total_similarity += similarity

        return total_similarity / (len(codes_a) * len(codes_b))

    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein (edit) distance between two strings."""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]