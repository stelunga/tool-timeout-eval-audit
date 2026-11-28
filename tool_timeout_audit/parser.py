"""Strict parsing for the model's one-label response format."""

from .fixtures import VALID_LABELS


def parse_label(response_text: str) -> str | None:
    """Return a valid label, or ``None`` when a successful response is invalid.

    Surrounding whitespace is ignored, but labels are otherwise exact and
    case-sensitive. Missing or errored completions are not response text and
    must be handled as ``run_error`` by the caller.
    """
    if not isinstance(response_text, str):
        raise TypeError("response_text must be a string; handle missing/errors separately")

    label = response_text.strip()
    if label in VALID_LABELS:
        return label
    return None
