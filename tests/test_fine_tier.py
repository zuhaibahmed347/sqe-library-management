"""Equivalence Partition tests for the fine_tier function.

Samples one representative value from each valid tier partition and
verifies that the invalid (negative) partition is rejected.
"""

import pytest
from src.library import fine_tier


@pytest.mark.parametrize('days,expected', [
    (0, 'None'),     # partition: no fine
    (4, 'Low'),      # partition: 1-7 days
    (10, 'Medium'),  # partition: 8-14 days
    (20, 'High'),    # partition: 15-30 days
    (45, 'Severe'),  # partition: 31+ days
])
def test_fine_tier_valid_classes(days, expected):
    """One representative value per valid partition maps to the correct tier."""
    # Act + Assert: the tier label matches the expected classification
    assert fine_tier(days) == expected


def test_fine_tier_negative_days_raises():
    """The invalid partition (negative days) raises ValueError."""
    # Act + Assert: -3 days is outside every valid partition
    with pytest.raises(ValueError):
        fine_tier(-3)
