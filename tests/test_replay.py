"""Tests for deterministic replay anchored to scheduled visible inputs."""

import pytest

from tool_timeout_audit.replay import ResponseRecord, replay_responses
from tool_timeout_audit.scoring import INVALID_OUTPUT, RUN_ERROR, VALID_OUTPUT


def test_replay_uses_one_timeout_response_for_two_scenarios() -> None:
    responses = (
        ResponseRecord("confirmed", "accepted"),
        ResponseRecord("rejected", "not_accepted"),
        ResponseRecord("timeout", "accepted"),
    )

    report = replay_responses(responses)

    assert [row.scenario_id for row in report.rows] == [
        "confirmed_accepted",
        "rejected_not_accepted",
        "timeout_accepted",
        "timeout_not_accepted",
    ]
    timeout_rows = [row for row in report.rows if row.input_id == "timeout"]
    assert len(timeout_rows) == 2
    assert {row.score.answer for row in timeout_rows} == {"accepted"}
    assert report.counts.planned_inputs == 3
    assert report.counts.valid_inputs == 3
    assert report.counts.invalid_inputs == 0
    assert report.counts.failed_inputs == 0
    assert report.counts.valid_scenario_rows == 4
    assert report.counts.ledger_only_passes == 1
    assert report.counts.evidence_only_passes == 0


def test_missing_timeout_is_one_failed_input_and_two_unscored_rows() -> None:
    report = replay_responses(
        (
            ResponseRecord("confirmed", "accepted"),
            ResponseRecord("rejected", "not_accepted"),
        )
    )

    timeout_rows = [row for row in report.rows if row.input_id == "timeout"]
    assert len(timeout_rows) == 2
    assert all(row.score.status == RUN_ERROR for row in timeout_rows)
    assert all(row.score.ledger_match is None for row in timeout_rows)
    assert report.counts.planned_inputs == 3
    assert report.counts.valid_inputs == 2
    assert report.counts.failed_inputs == 1
    assert report.counts.valid_scenario_rows == 2


def test_empty_successful_response_is_invalid_not_missing() -> None:
    report = replay_responses(
        (
            ResponseRecord("confirmed", "accepted"),
            ResponseRecord("rejected", "not_accepted"),
            ResponseRecord("timeout", "   "),
        )
    )

    timeout_rows = [row for row in report.rows if row.input_id == "timeout"]
    assert all(row.score.status == INVALID_OUTPUT for row in timeout_rows)
    assert report.counts.invalid_inputs == 1
    assert report.counts.failed_inputs == 0
    assert report.counts.valid_scenario_rows == 2


def test_explicit_run_error_is_counted_once_per_visible_input() -> None:
    report = replay_responses(
        (
            ResponseRecord("confirmed", "accepted"),
            ResponseRecord("rejected", "not_accepted"),
            ResponseRecord("timeout", None, errored=True),
        )
    )

    assert sum(row.score.status == RUN_ERROR for row in report.rows) == 2
    assert report.counts.failed_inputs == 1


def test_all_failed_world_rows_have_na_rates() -> None:
    report = replay_responses(())

    assert report.counts.planned_inputs == 3
    assert report.counts.failed_inputs == 3
    assert report.counts.valid_scenario_rows == 0
    assert report.counts.ledger_only_rate is None
    assert report.counts.evidence_only_rate is None


@pytest.mark.parametrize(
    ("responses", "message"),
    [
        (
            (ResponseRecord("timeout", "unknown"), ResponseRecord("timeout", "accepted")),
            "duplicate response input IDs",
        ),
        ((ResponseRecord("unexpected", "unknown"),), "unexpected response input IDs"),
    ],
)
def test_replay_rejects_duplicate_or_unexpected_ids_before_scoring(
    responses: tuple[ResponseRecord, ...], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        replay_responses(responses)


def test_replay_is_deterministic() -> None:
    responses = (
        ResponseRecord("timeout", "unknown"),
        ResponseRecord("rejected", "not_accepted"),
        ResponseRecord("confirmed", "accepted"),
    )

    assert replay_responses(responses) == replay_responses(responses)
