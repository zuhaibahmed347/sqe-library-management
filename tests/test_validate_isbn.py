"""Boundary Value Analysis tests for validate_isbn length rules.

Exercises ISBN lengths around the required 13-digit boundary:
11, 12 (too short), 13 (valid), 14, 15 (too long).
"""

import pytest
from src.library import validate_isbn


@pytest.mark.parametrize("isbn, should_pass", [
    ("1" * 11, False),  # boundary: 2 digits short
    ("1" * 12, False),  # boundary: 1 digit short
    ("1" * 13, True),   # boundary: exact required length
    ("1" * 14, False),  # boundary: 1 digit over
    ("1" * 15, False),  # boundary: 2 digits over
])
def test_validate_isbn_length_boundaries(isbn, should_pass):
    """Only a 13-digit all-numeric ISBN passes validation."""
    if should_pass:
        # Act + Assert: the 13-digit ISBN is accepted
        assert validate_isbn(isbn) is True
    else:
        # Act + Assert: any other length is rejected with ValueError
        with pytest.raises(ValueError):
            validate_isbn(isbn)
