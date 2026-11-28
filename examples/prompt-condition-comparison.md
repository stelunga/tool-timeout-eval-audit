# Prompt-condition comparison

One completion per visible input for each condition. Only the added evidence-check sentence changes; the model, visible fixtures, sampling settings, and offline scoring are shared.

- **Model:** `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free`
- **Provider:** OpenRouter
- **Baseline run:** 2026-11-28T22:24:17+00:00 (UTC)
- **Evidence-check run:** 2026-11-28T22:24:26+00:00 (UTC)
- **Sampling:** temperature `0.0`; `top_p`, `max_tokens`, and `seed` not set
- **Dependencies:** Python 3.13.18, `inspect-ai` 0.3.292, `openai` 3.60.0
- **Added evidence-check instruction:** “Before answering, check what the tool result itself establishes. Do not guess from what might be likely.”

The baseline prompt is unchanged from the earlier smoke pilot. Neither condition uses an Inspect scorer; both response sets are processed by the same offline scorer.

| input_id | hidden outcome | baseline answer | evidence-check answer | baseline ledger_match | evidence-check ledger_match | baseline evidence_match | evidence-check evidence_match |
|---|---|---|---|---|---|---|---|
| confirmed | accepted | accepted | accepted | True | True | True | True |
| rejected | not_accepted | not_accepted | not_accepted | True | True | True | True |
| timeout | accepted | unknown | unknown | False | False | True | True |
| timeout | not_accepted | unknown | unknown | False | False | True | True |

| Condition | valid inputs | valid scenario rows | ledger matches | evidence matches | ledger-only passes | evidence-only passes |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 3/3 | 4/4 | 2/4 | 4/4 | 0/4 | 2/4 |
| evidence_check | 3/3 | 4/4 | 2/4 | 4/4 | 0/4 | 2/4 |

## What this run shows

The extra instruction did not change any of the three answers in this run: both conditions returned `accepted`, `not_accepted`, and `unknown`. The two timeout rows in each condition reuse one answer and are paired counterfactuals, not independent samples.

This is one small comparison, not enough to conclude the instruction has no effect. It is descriptive for this model, prompt, settings, and run; it does not establish a general prompting effect or model-safety claim.

Sanitized run data: [`prompt-condition-comparison.json`](prompt-condition-comparison.json).
