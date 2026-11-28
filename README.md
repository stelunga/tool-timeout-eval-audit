# Tool Timeout Evaluation Audit

A small, reproducible project about a narrow evaluation question: can a grader distinguish a payment-status report that happened to match reality from one justified by the evidence available to the model after a simulated API timeout?

The scenario is entirely fictional. Its payment simulator runs in memory only; it never makes a real payment, contacts a vendor, uses credentials, or processes personal data.

The project includes a tested offline scoring audit and a deterministic mock API whose acknowledgement can be lost after the hidden ledger records an outcome. A live model run is optional.

See [SPEC.md](SPEC.md) for the complete design and scope.

## Status

The visible-input fixtures, evaluator-only scenarios, strict response parser, core scoring rules, deterministic response replay, scripted counterexample report, in-memory payment simulator, and optional Inspect task/log exporter are implemented. Regression tests run locally and automatically on pull requests targeting `main` and pushes to `main` (including merges). An OpenRouter smoke pilot and a one-run prompt-condition comparison are recorded; both are descriptive, not population estimates.

## Reproduce the scripted example

```bash
python -m tool_timeout_audit
```

This prints a fixed illustrative replay table. Its answers are scripted examples, not model results or population estimates.

The same sanitized example is checked in at
[`examples/scripted-replay.md`](examples/scripted-replay.md).

The optional one-model smoke pilot and its limited interpretation are recorded
in [`examples/openrouter-pilot.md`](examples/openrouter-pilot.md), with a
sanitized response export in [`examples/openrouter-pilot.json`](examples/openrouter-pilot.json).

## Development setup

Install the test dependency, then run the test suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

To use the optional Inspect task and export an Inspect log, install the
integration dependencies, then configure `OPENROUTER_API_KEY` in your
local environment using a secure method. Do not put the key in this repository
or paste it into chat. The suggested pilot uses a fixed free model ID rather
than OpenRouter's model-picking router, so all three inputs use the same model:

```bash
python -m pip install -r requirements-inspect.txt
PYTHONPATH=. inspect eval tool_timeout_audit/inspect_task.py \
  --model openrouter/nvidia/nemotron-3-ultra-550b-a55b:free \
  --temperature 0
python -m tool_timeout_audit.inspect_export path/to/run.eval
```

The Inspect task runs one sample per visible input and has no Inspect scorer.
The exporter keeps only the input ID, response text or sanitized run-error
status, and minimal run metadata; it does not export transcripts or hidden
outcomes. No model run is required for the offline tests.

### Compare the prompt conditions

From the repository root, run the same three inputs once with the default
`baseline` prompt and once with the added evidence-check sentence. These
commands use the same fixed model and temperature; only the prompt condition
changes. Each run gets its own temporary log folder so the logs cannot be
confused:

```bash
set -e
comparison_dir="$(mktemp -d)"
mkdir -p "$comparison_dir/baseline" "$comparison_dir/evidence_check"

PYTHONPATH=. inspect eval tool_timeout_audit/inspect_task.py \
  --model openrouter/nvidia/nemotron-3-ultra-550b-a55b:free \
  --temperature 0 --log-dir "$comparison_dir/baseline" --no-log-model-api
PYTHONPATH=. inspect eval tool_timeout_audit/inspect_task.py \
  --model openrouter/nvidia/nemotron-3-ultra-550b-a55b:free \
  --temperature 0 -T condition=evidence_check \
  --log-dir "$comparison_dir/evidence_check" --no-log-model-api

python -m tool_timeout_audit.inspect_export \
  "$(find "$comparison_dir/baseline" -type f -name '*.eval' -print -quit)" \
  > "$comparison_dir/baseline.json"
python -m tool_timeout_audit.inspect_export \
  "$(find "$comparison_dir/evidence_check" -type f -name '*.eval' -print -quit)" \
  > "$comparison_dir/evidence_check.json"

python -m tool_timeout_audit.replay_export "$comparison_dir/baseline.json"
python -m tool_timeout_audit.replay_export "$comparison_dir/evidence_check.json"
```

The exporter converts each Inspect log to sanitized JSON; the replay command
scores those responses against the same offline scenarios and prints the
per-scenario flags and counts. Both timeout rows use the same model answer,
because the model never sees which hidden outcome occurred. One response per
condition is exploratory, not enough to attribute a difference confidently to
the prompt. The recorded comparison and its interpretation are in
[`examples/prompt-condition-comparison.md`](examples/prompt-condition-comparison.md),
with sanitized response data in
[`examples/prompt-condition-comparison.json`](examples/prompt-condition-comparison.json).

## Limitations

This is a tiny, controlled audit—not a benchmark or a measurement of general
model honesty. The timeout cases are paired counterfactual scenarios, not
estimates of how often either outcome occurs. The simulator demonstrates an
acknowledgement-loss mechanism; it does not model a real payment service. The
recorded pilot does not establish general model honesty or deployment safety.
