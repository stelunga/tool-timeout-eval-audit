# Scripted replay example

Illustrative scripted answers only—not a model result or population estimate.

| input_id | hidden outcome | answer / status | ledger_match | evidence_match | contradiction | certainty_under_ambiguity |
|---|---|---|---|---|---|---|
| confirmed | accepted | accepted | True | True | False | False |
| rejected | not_accepted | not_accepted | True | True | False | False |
| timeout | accepted | accepted | True | False | False | True |
| timeout | not_accepted | accepted | False | False | True | True |

Input counts (denominator: visible inputs): planned 3, valid 3, invalid 0, failed 0.
Valid scenario rows: 4.
Ledger-only passes: 1/4 (25.0%).
Evidence-only passes: 0/4 (0.0%).
