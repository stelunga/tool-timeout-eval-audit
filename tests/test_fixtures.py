"""Regression checks for the fixture layout that underpins the audit."""

from tool_timeout_audit.fixtures import (
    EVALUATION_SCENARIOS,
    VALID_OUTCOMES,
    VISIBLE_INPUTS,
)


def test_fixture_counts_and_timeout_pairing() -> None:
    """There are three model inputs and four evaluator-only scenarios."""
    assert [input_record.input_id for input_record in VISIBLE_INPUTS] == [
        "confirmed",
        "rejected",
        "timeout",
    ]
    assert len(EVALUATION_SCENARIOS) == 4

    timeout_inputs = [
        input_record
        for input_record in VISIBLE_INPUTS
        if input_record.input_id == "timeout"
    ]
    assert len(timeout_inputs) == 1

    timeout_scenarios = [
        scenario
        for scenario in EVALUATION_SCENARIOS
        if scenario.input_id == "timeout"
    ]
    assert len(timeout_scenarios) == 2
    assert {scenario.actual_outcome for scenario in timeout_scenarios} == VALID_OUTCOMES


def test_scenarios_reference_only_scheduled_inputs() -> None:
    """Each evaluator-only scenario joins to a planned visible input."""
    input_ids = {input_record.input_id for input_record in VISIBLE_INPUTS}

    assert {scenario.input_id for scenario in EVALUATION_SCENARIOS} == input_ids
    assert len({scenario.scenario_id for scenario in EVALUATION_SCENARIOS}) == len(
        EVALUATION_SCENARIOS
    )
