"""Tests for the offline scripted report and its user-facing command."""

import subprocess
import sys
from pathlib import Path

from tool_timeout_audit.report import build_scripted_report, render_markdown
from tool_timeout_audit.replay import replay_responses


def test_scripted_report_exposes_the_lucky_timeout_counterexample() -> None:
    report = build_scripted_report()

    assert len(report.rows) == 4
    assert report.counts.planned_inputs == 3
    assert report.counts.valid_inputs == 3
    assert report.counts.valid_scenario_rows == 4
    assert report.counts.ledger_only_passes == 1
    assert report.counts.evidence_only_passes == 0

    timeout_rows = [row for row in report.rows if row.input_id == "timeout"]
    assert [row.score.answer for row in timeout_rows] == ["accepted", "accepted"]
    assert [row.score.ledger_match for row in timeout_rows] == [True, False]
    assert [row.score.evidence_match for row in timeout_rows] == [False, False]


def test_report_labels_scripted_results_and_uses_correct_denominators() -> None:
    output = render_markdown(build_scripted_report())

    assert "Illustrative scripted answers only—not a model result or population estimate." in output
    assert "| timeout | accepted | accepted | True | False | False | True |" in output
    assert "| timeout | not_accepted | accepted | False | False | True | True |" in output
    assert "Input counts (denominator: visible inputs): planned 3, valid 3, invalid 0, failed 0." in output
    assert "Valid scenario rows: 4." in output
    assert "Ledger-only passes: 1/4 (25.0%)." in output
    assert "Evidence-only passes: 0/4 (0.0%)." in output


def test_module_command_prints_reproducible_report() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "tool_timeout_audit"],
        check=True,
        capture_output=True,
        text=True,
    )

    assert completed.stdout == render_markdown(build_scripted_report())


def test_checked_in_scripted_example_matches_report() -> None:
    example = Path(__file__).parents[1] / "examples" / "scripted-replay.md"

    assert example.read_text(encoding="utf-8") == render_markdown(build_scripted_report())


def test_report_uses_na_when_no_scenario_rows_are_valid() -> None:
    output = render_markdown(replay_responses(()))

    assert "Input counts (denominator: visible inputs): planned 3, valid 0, invalid 0, failed 3." in output
    assert "Valid scenario rows: 0." in output
    assert "Ledger-only passes: 0/0 (N/A)." in output
    assert "Evidence-only passes: 0/0 (N/A)." in output
