"""Tests for Library.export_catalog using a mocked file system.

Verifies the exact CSV content written and that OS-level write errors
are wrapped in the domain-specific LibraryIOError.
"""

import pytest
from unittest.mock import mock_open, patch
from src.library import LibraryIOError


def test_export_catalog_writes_expected_content(populated_library):
    """export_catalog writes one CSV line per book in catalog order."""
    # Arrange: mock the built-in open() so no real file is created
    m = mock_open()
    # Act: export the catalog through the mocked file handle
    with patch("builtins.open", m):
        populated_library.export_catalog("catalog.csv")

    # Assert: the file was opened for writing at the requested path
    m.assert_called_once_with("catalog.csv", "w")
    # Assert: the written content matches the expected CSV format
    expected = (
        "9780132350884,Clean Code,R. Martin,2\n"
        "9780135957059,The Pragmatic Programmer,D. Thomas,1"
    )
    m.return_value.write.assert_called_once_with(expected)


def test_export_catalog_raises_custom_error_on_oserror(populated_library):
    """An OSError during export is wrapped in LibraryIOError with the cause preserved."""
    # Arrange: make open() fail with a simulated disk error
    with patch("builtins.open", side_effect=OSError("disk full")):
        # Act: attempt the export and expect the custom exception
        with pytest.raises(LibraryIOError) as exc_info:
            populated_library.export_catalog("catalog.csv")

    # Assert: the message includes the target path and the original
    # OSError is chained as __cause__ (via `raise ... from e`)
    assert "catalog.csv" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, OSError)
