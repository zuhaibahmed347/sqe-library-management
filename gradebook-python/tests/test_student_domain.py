"""Unit tests for the Student domain class (including the add_score regression)."""
import pytest

from src.gradebook.gradebook import Student


def test_add_score_stores_the_score():
    student = Student("Ali", 101, [])
    student.add_score(80)
    assert student.scores == [80]  # regression: the append used to be unreachable


@pytest.mark.parametrize("bad", [-1, 101, "90", None])
def test_add_score_rejects_invalid_values(bad):
    student = Student("Ali", 101, [])
    with pytest.raises(ValueError):
        student.add_score(bad)
    assert student.scores == []


@pytest.mark.parametrize("score", [0, 100])
def test_add_score_accepts_boundaries(score):
    student = Student("Ali", 101, [])
    student.add_score(score)
    assert student.scores == [score]


def test_average_of_no_scores_is_zero():
    assert Student("Ali", 101, []).average() == 0.0


def test_average_is_mean_rounded_to_two_decimals():
    assert Student("Ali", 101, [70, 80, 80]).average() == 76.67
