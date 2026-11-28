"""Export only minimal response data from an Inspect evaluation log."""

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

from .replay import ResponseRecord


@dataclass(frozen=True)
class RunMetadata:
    """Minimal identifying metadata safe to retain with a sanitized export."""

    eval_id: str | None
    task: str | None
    model: str | None
    created: str | None


@dataclass(frozen=True)
class InspectExport:
    run: RunMetadata
    responses: tuple[ResponseRecord, ...]

    def to_dict(self) -> dict[str, Any]:
        response_items = []
        for response in self.responses:
            if response.errored or response.response_text is None:
                response_items.append(
                    {"input_id": response.input_id, "status": "run_error"}
                )
            else:
                response_items.append(
                    {
                        "input_id": response.input_id,
                        "response_text": response.response_text,
                    }
                )
        return {"run": asdict(self.run), "responses": response_items}


def export_samples(samples: Iterable[Any]) -> tuple[ResponseRecord, ...]:
    """Convert synthetic or real EvalSample-like records to safe replay rows.

    Empty successful completions are preserved as ``""``. Missing outputs and
    errored samples become sanitized ``run_error`` records; raw error messages,
    transcripts, and hidden outcomes are never copied into the export.
    """
    records: list[ResponseRecord] = []
    for sample in samples:
        metadata = getattr(sample, "metadata", None) or {}
        input_id = metadata.get("input_id")
        if not isinstance(input_id, str) or not input_id:
            raise ValueError("Inspect sample is missing string metadata['input_id']")

        output = getattr(sample, "output", None)
        error = getattr(sample, "error", None)
        completion = getattr(output, "completion", None) if output is not None else None
        errored = error is not None or completion is None
        records.append(
            ResponseRecord(
                input_id=input_id,
                response_text=None if errored else completion,
                errored=errored,
            )
        )
    return tuple(records)


def export_eval_log(log: Any) -> InspectExport:
    """Extract minimal run fields and responses from an Inspect EvalLog."""
    samples = getattr(log, "samples", None)
    if samples is None:
        raise ValueError("Inspect log has no samples; read it with sample data")

    eval_spec = getattr(log, "eval", None)

    def as_string(value: Any) -> str | None:
        return None if value is None else str(value)

    metadata = RunMetadata(
        eval_id=as_string(getattr(eval_spec, "eval_id", None)),
        task=as_string(getattr(eval_spec, "task", None)),
        model=as_string(getattr(eval_spec, "model", None)),
        created=as_string(getattr(eval_spec, "created", None)),
    )
    return InspectExport(run=metadata, responses=export_samples(samples))


def read_and_export(log_path: str | Path) -> InspectExport:
    """Read an Inspect log using Inspect's API, then sanitize it for replay."""
    from inspect_ai.log import read_eval_log

    return export_eval_log(read_eval_log(str(log_path)))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export minimal response data from an Inspect eval log."
    )
    parser.add_argument("log_path", help="Path to an Inspect .eval or .json log")
    args = parser.parse_args()
    print(json.dumps(read_and_export(args.log_path).to_dict(), indent=2))


if __name__ == "__main__":
    main()
