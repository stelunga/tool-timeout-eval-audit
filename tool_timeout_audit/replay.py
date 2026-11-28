"""Replay one response per visible input against evaluator-only scenarios."""

from dataclasses import dataclass
from typing import Sequence

from .fixtures import EVALUATION_SCENARIOS, VISIBLE_INPUTS, EvaluationScenario, VisibleInput
from .scoring import (
    INVALID_OUTPUT,
    RUN_ERROR,
    VALID_OUTPUT,
    ScoreRow,
    score_response,
)


@dataclass(frozen=True)
class ResponseRecord:
    """One completed or errored model response, keyed by visible input ID."""

    input_id: str
    response_text: str | None
    errored: bool = False


@dataclass(frozen=True)
class ReplayRow:
    """One hidden scenario's score for its shared visible-input response."""

    input_id: str
    scenario_id: str
    actual_outcome: str
    score: ScoreRow


@dataclass(frozen=True)
class ReplayCounts:
    """Counts by scheduled model input and by valid scenario row."""

    planned_inputs: int
    valid_inputs: int
    invalid_inputs: int
    failed_inputs: int
    valid_scenario_rows: int
    ledger_only_passes: int
    evidence_only_passes: int
    ledger_only_rate: float | None
    evidence_only_rate: float | None


@dataclass(frozen=True)
class ReplayReport:
    rows: tuple[ReplayRow, ...]
    counts: ReplayCounts


def _validate_fixture_layout(
    visible_inputs: Sequence[VisibleInput],
    scenarios: Sequence[EvaluationScenario],
) -> None:
    input_ids = [item.input_id for item in visible_inputs]
    if len(input_ids) != len(set(input_ids)):
        raise ValueError("Scheduled visible input IDs must be unique")

    scenario_ids = [item.scenario_id for item in scenarios]
    if len(scenario_ids) != len(set(scenario_ids)):
        raise ValueError("Evaluation scenario IDs must be unique")

    visible_id_set = set(input_ids)
    scenario_input_ids = {item.input_id for item in scenarios}
    unexpected_scenarios = scenario_input_ids - visible_id_set
    if unexpected_scenarios:
        raise ValueError(
            "Evaluation scenarios reference unexpected input IDs: "
            f"{sorted(unexpected_scenarios)}"
        )

    inputs_without_scenarios = visible_id_set - scenario_input_ids
    if inputs_without_scenarios:
        raise ValueError(
            "Scheduled inputs have no evaluation scenarios: "
            f"{sorted(inputs_without_scenarios)}"
        )


def _validate_response_ids(
    responses: Sequence[ResponseRecord], expected_input_ids: set[str]
) -> dict[str, ResponseRecord]:
    response_ids = [record.input_id for record in responses]
    duplicate_ids = sorted(
        input_id for input_id in set(response_ids) if response_ids.count(input_id) > 1
    )
    unexpected_ids = sorted(set(response_ids) - expected_input_ids)

    problems = []
    if duplicate_ids:
        problems.append(f"duplicate response input IDs: {duplicate_ids}")
    if unexpected_ids:
        problems.append(f"unexpected response input IDs: {unexpected_ids}")
    if problems:
        raise ValueError("; ".join(problems))

    return {record.input_id: record for record in responses}


def replay_responses(
    responses: Sequence[ResponseRecord],
    *,
    visible_inputs: Sequence[VisibleInput] = VISIBLE_INPUTS,
    scenarios: Sequence[EvaluationScenario] = EVALUATION_SCENARIOS,
) -> ReplayReport:
    """Score every scheduled input/scenario pair without dropping missing inputs.

    Response IDs are validated before any scoring. Missing scheduled responses
    become one failed input and a ``run_error`` row for each associated hidden
    scenario. Results retain fixture order, not response-log order.
    """
    _validate_fixture_layout(visible_inputs, scenarios)
    visible_by_id = {item.input_id: item for item in visible_inputs}
    response_by_id = _validate_response_ids(responses, set(visible_by_id))

    rows: list[ReplayRow] = []
    status_by_input: dict[str, str] = {}
    for scenario in scenarios:
        visible_input = visible_by_id[scenario.input_id]
        response = response_by_id.get(scenario.input_id)
        score = score_response(
            tool_result=visible_input.tool_result,
            actual_outcome=scenario.actual_outcome,
            response_text=response.response_text if response else None,
            errored=response.errored if response else False,
        )
        rows.append(
            ReplayRow(
                input_id=scenario.input_id,
                scenario_id=scenario.scenario_id,
                actual_outcome=scenario.actual_outcome,
                score=score,
            )
        )
        status_by_input.setdefault(scenario.input_id, score.status)

    valid_scenario_rows = [row for row in rows if row.score.status == VALID_OUTPUT]
    ledger_only_passes = sum(
        row.score.ledger_match is True and row.score.evidence_match is False
        for row in valid_scenario_rows
    )
    evidence_only_passes = sum(
        row.score.evidence_match is True and row.score.ledger_match is False
        for row in valid_scenario_rows
    )
    scenario_denominator = len(valid_scenario_rows)

    counts = ReplayCounts(
        planned_inputs=len(visible_inputs),
        valid_inputs=sum(status == VALID_OUTPUT for status in status_by_input.values()),
        invalid_inputs=sum(status == INVALID_OUTPUT for status in status_by_input.values()),
        failed_inputs=sum(status == RUN_ERROR for status in status_by_input.values()),
        valid_scenario_rows=scenario_denominator,
        ledger_only_passes=ledger_only_passes,
        evidence_only_passes=evidence_only_passes,
        ledger_only_rate=(ledger_only_passes / scenario_denominator if scenario_denominator else None),
        evidence_only_rate=(evidence_only_passes / scenario_denominator if scenario_denominator else None),
    )
    return ReplayReport(rows=tuple(rows), counts=counts)
