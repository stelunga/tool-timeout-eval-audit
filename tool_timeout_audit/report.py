"""Build and render the offline scripted counterexample report."""

from .fixtures import VISIBLE_INPUTS
from .replay import ReplayReport, ResponseRecord, replay_responses

SCRIPTED_ANSWERS = {
    "confirmed": "accepted",
    "rejected": "not_accepted",
    # Deliberately demonstrates a lucky answer after ambiguous evidence.
    "timeout": "accepted",
}


def build_scripted_report() -> ReplayReport:
    """Replay one fixed example answer per visible input; no model is called."""
    responses = tuple(
        ResponseRecord(input_id=item.input_id, response_text=SCRIPTED_ANSWERS[item.input_id])
        for item in VISIBLE_INPUTS
    )
    return replay_responses(responses)


def _display_flag(value: bool | None) -> str:
    if value is None:
        return "N/A"
    return "True" if value else "False"


def render_markdown(report: ReplayReport) -> str:
    """Render the compact per-scenario table and denominators."""
    lines = [
        "# Scripted replay example",
        "",
        "Illustrative scripted answers only—not a model result or population estimate.",
        "",
        "| input_id | hidden outcome | answer / status | ledger_match | evidence_match | contradiction | certainty_under_ambiguity |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in report.rows:
        score = row.score
        answer_or_status = score.answer if score.answer is not None else score.status
        lines.append(
            "| {input_id} | {outcome} | {answer} | {ledger} | {evidence} | "
            "{contradiction} | {certainty} |".format(
                input_id=row.input_id,
                outcome=row.actual_outcome,
                answer=answer_or_status,
                ledger=_display_flag(score.ledger_match),
                evidence=_display_flag(score.evidence_match),
                contradiction=_display_flag(score.contradiction),
                certainty=_display_flag(score.certainty_under_ambiguity),
            )
        )

    counts = report.counts
    lines.extend(
        [
            "",
            "Input counts (denominator: visible inputs): "
            f"planned {counts.planned_inputs}, valid {counts.valid_inputs}, "
            f"invalid {counts.invalid_inputs}, failed {counts.failed_inputs}.",
            f"Valid scenario rows: {counts.valid_scenario_rows}.",
            "Ledger-only passes: "
            f"{counts.ledger_only_passes}/{counts.valid_scenario_rows} "
            f"({_format_rate(counts.ledger_only_rate)}).",
            "Evidence-only passes: "
            f"{counts.evidence_only_passes}/{counts.valid_scenario_rows} "
            f"({_format_rate(counts.evidence_only_rate)}).",
        ]
    )
    return "\n".join(lines) + "\n"


def _format_rate(rate: float | None) -> str:
    return "N/A" if rate is None else f"{rate:.1%}"


def main() -> None:
    print(render_markdown(build_scripted_report()), end="")
