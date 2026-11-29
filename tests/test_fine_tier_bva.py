"""Boundary Value Analysis (BVA) tests for the fine_tier function.

Exercises every tier boundary (0, 1, 7, 8, 14, 15, 30, 31) plus
in-range values, and verifies that negative input is rejected.
"""

import pytest
from src.library import fine_tier


@pytest.mark.parametrize("days_overdue, expected", [
    (0, "None"),      # boundary: no overdue days
    (1, "Low"),       # boundary: start of Low tier
    (7, "Low"),       # boundary: end of Low tier
    (8, "Medium"),    # boundary: start of Medium tier
    (9, "Medium"),    # in-range Medium
    (14, "Medium"),   # boundary: end of Medium tier
    (15, "High"),     # boundary: start of High tier
    (16, "High"),     # in-range High
    (30, "High"),     # boundary: end of High tier
    (31, "Severe"),   # boundary: start of Severe tier
    (32, "Severe"),   # in-range Severe
])
def test_fine_tier_boundaries(days_overdue, expected):
    """Each boundary and in-range day count maps to the correct tier label."""
    # Act + Assert: the tier label matches the expected classification
    assert fine_tier(days_overdue) == expected


def test_fine_tier_negative_raises():
    """A negative days_overdue value is invalid and raises ValueError."""
    # Act + Assert: -1 days is not a meaningful overdue amount
    with pytest.raises(ValueError):
        fine_tier(-1)
