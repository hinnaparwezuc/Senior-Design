
"""Unit tests for C3 reflection submission validation."""

import pytest
from pydantic import ValidationError

from app.schemas import TurnIn


def test_valid_answer():
    submission = TurnIn(answer_text="I built a dashboard.")
    assert submission.answer_text == "I built a dashboard."


def test_empty_submission():
    with pytest.raises(ValidationError):
        TurnIn()


def test_whitespace_answer():
    with pytest.raises(ValidationError):
        TurnIn(answer_text="   ")


def test_skipped_question():
    submission = TurnIn(skipped=True)
    assert submission.skipped is True


def test_answer_and_skip():
    with pytest.raises(ValidationError):
        TurnIn(answer_text="My reflection", skipped=True)


def test_maximum_answer_length():
    submission = TurnIn(answer_text="a" * 20_000)
    assert len(submission.answer_text) == 20_000


def test_answer_exceeds_maximum_length():
    with pytest.raises(ValidationError):
        TurnIn(answer_text="a" * 20_001)
