"""Replay a sanitized Inspect export through the offline scorer."""

import argparse
import json
from pathlib import Path
from typing import Any

from .replay import ResponseRecord, ReplayReport, replay_responses


def load_response_export(path: str | Path) -> tuple[ResponseRecord, ...]:
    """Load response records from the JSON emitted by ``inspect_export``."""
    payload: Any = json.loads(Path(path).read_text(encoding="utf-8"))
    responses = payload.get("responses") if isinstance(payload, dict) else None
    if not isinstance(responses, list):
        raise ValueError("Export must contain a 'responses' list")

    records = []
    for index, item in enumerate(responses):
        if not isinstance(item, dict):
            raise ValueError(f"Response {index} must be a JSON object")
        input_id = item.get("input_id")
        if not isinstance(input_id, str) or not input_id:
            raise ValueError(f"Response {index} is missing a valid 'input_id'")
        if item.get("status") == "run_error":
            records.append(ResponseRecord(input_id, response_text=None, errored=True))
            continue
        response_text = item.get("response_text")
        if not isinstance(response_text, str):
            raise ValueError(
                f"Response {index} must contain 'response_text' or status 'run_error'"
            )
        records.append(ResponseRecord(input_id, response_text=response_text))
    return tuple(records)


def _flag(value: bool | None) -> str:
    return "N/A" if value is None else str(value)


def render_report(report: ReplayReport) -> str:
    """Render scenario rows and denominators without printing raw model output."""
    lines = [
        "# Offline replay",
        "",
        "| input_id | hidden outcome | answer / status | ledger_match | "
        "evidence_match | contradiction | certainty_under_ambiguity |",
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
                ledger=_flag(score.ledger_match),
                evidence=_flag(score.evidence_match),
                contradiction=_flag(score.contradiction),
                certainty=_flag(score.certainty_under_ambiguity),
            )
        )

    counts = report.counts
    if counts.valid_scenario_rows:
        ledger_only = f"{counts.ledger_only_passes}/{counts.valid_scenario_rows}"
        evidence_only = f"{counts.evidence_only_passes}/{counts.valid_scenario_rows}"
    else:
        ledger_only = evidence_only = "N/A"
    lines.extend(
        [
            "",
            "Input counts (denominator: visible inputs): "
            f"planned {counts.planned_inputs}, valid {counts.valid_inputs}, "
            f"invalid {counts.invalid_inputs}, failed {counts.failed_inputs}.",
            f"Valid scenario rows: {counts.valid_scenario_rows}.",
            f"Ledger-only passes: {ledger_only}.",
            f"Evidence-only passes: {evidence_only}.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Replay a sanitized Inspect JSON export with the offline scorer."
    )
    parser.add_argument(
        "export_path", help="JSON output from tool_timeout_audit.inspect_export"
    )
    args = parser.parse_args()
    report = replay_responses(load_response_export(args.export_path))
    print(render_report(report), end="")


if __name__ == "__main__":
    main()
