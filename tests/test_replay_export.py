"""Tests for replaying sanitized Inspect exports without a model run."""

import json
import subprocess
import sys
from pathlib import Path

from tool_timeout_audit.replay import ResponseRecord, replay_responses
from tool_timeout_audit.replay_export import load_response_export
from tool_timeout_audit.replay_export import render_report


def test_replay_export_cli_scores_sanitized_responses(tmp_path: Path) -> None:
    export_path = tmp_path / "responses.json"
    export_path.write_text(
        json.dumps(
            {
                "run": {"model": "mockllm/model"},
                "responses": [
                    {"input_id": "confirmed", "response_text": "accepted"},
                    {"input_id": "rejected", "response_text": "not_accepted"},
                    {"input_id": "timeout", "response_text": "unknown"},
                ],
            }
        ),
        encoding="utf-8",
    )

    completed = subprocess.run(
        [sys.executable, "-m", "tool_timeout_audit.replay_export", str(export_path)],
        cwd=Path(__file__).parents[1],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert completed.returncode == 0, completed.stderr
    assert (
        "| timeout | accepted | unknown | False | True | False | False |"
        in completed.stdout
    )
    assert (
        "| timeout | not_accepted | unknown | False | True | False | False |"
        in completed.stdout
    )
    assert "planned 3, valid 3, invalid 0, failed 0" in completed.stdout
    assert "Evidence-only passes: 2/4." in completed.stdout


def test_replay_export_converts_sanitized_run_error(tmp_path: Path) -> None:
    export_path = tmp_path / "responses.json"
    export_path.write_text(
        json.dumps({"responses": [{"input_id": "timeout", "status": "run_error"}]}),
        encoding="utf-8",
    )

    (record,) = load_response_export(export_path)

    assert record.input_id == "timeout"
    assert record.response_text is None
    assert record.errored is True


def test_replay_export_marks_pass_rates_not_applicable_when_no_rows_are_valid() -> None:
    report = replay_responses(
        tuple(
            ResponseRecord(input_id=input_id, response_text=None, errored=True)
            for input_id in ("confirmed", "rejected", "timeout")
        )
    )

    rendered = render_report(report)

    assert "Ledger-only passes: N/A." in rendered
    assert "Evidence-only passes: N/A." in rendered
