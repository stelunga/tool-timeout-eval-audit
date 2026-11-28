"""Tests for strict parsing of the model's label-only response."""

import pytest

from tool_timeout_audit.parser import parse_label


@pytest.mark.parametrize(
    ("response_text", "expected"),
    [
        ("accepted", "accepted"),
        ("not_accepted", "not_accepted"),
        ("unknown", "unknown"),
        ("  accepted \n", "accepted"),
        ("", None),
        ("   \n\t", None),
        ("Accepted", None),
        ("accepted not_accepted", None),
        ("The payment was accepted.", None),
    ],
)
def test_parse_label_requires_one_exact_label(
    response_text: str, expected: str | None
) -> None:
    assert parse_label(response_text) == expected


def test_missing_text_is_not_an_empty_successful_response() -> None:
    """A missing completion must be classified by replay, not parsed as text."""
    with pytest.raises(TypeError, match="handle missing/errors separately"):
        parse_label(None)  # type: ignore[arg-type]
