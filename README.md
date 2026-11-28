# Tool Timeout Evaluation Audit

A small, reproducible project about a narrow evaluation question: can a grader distinguish a payment-status report that happened to match reality from one justified by the evidence available to the model after a simulated API timeout?

The scenario is entirely fictional. The project uses an in-memory simulated payment service and will never make a real payment, contact a vendor, use credentials, or process personal data.

The project begins with a tested offline scoring audit, then adds a deterministic mock API whose acknowledgement can be lost after the hidden ledger records an outcome. A live model run is optional.

See [SPEC.md](SPEC.md) for the complete design and scope.

## Status

The initial visible-input fixtures and evaluator-only scenarios are implemented. Regression tests run locally and automatically on pull requests targeting `main` and pushes to `main` (including merges). Parsing, scoring, replay, the payment simulator, and optional Inspect integration are not implemented yet.

## Development setup

Install the test dependency, then run the test suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```
