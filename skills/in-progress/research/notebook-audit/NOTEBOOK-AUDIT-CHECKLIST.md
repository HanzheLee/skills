# Notebook Audit Checklist

A flat review sheet for an explanatory notebook. Each item is yes/no. A notebook passes only when every item is yes.

## Raw samples
- [ ] Shows the actual input rows (not a description of them).

## Intermediate tables
- [ ] Shows the output of each transform step.

## Processed output
- [ ] Shows the final shape of the Data artifact.

## Policy flags
- [ ] Shows quarantine reasons.
- [ ] Shows eligibility flags.
- [ ] Shows partition labels (or other fate-deciding columns).

## Excluded rows
- [ ] Shows excluded rows with the reason.
- [ ] Shows quarantined rows with the reason.

## Explanations
- [ ] Walks through why each interesting row passes or fails (not just a filtered table).

## Test links
- [ ] Links to the contract tests.
- [ ] Links to the parser tests.
- [ ] Links to the artifact tests.

## Claim eligibility
- [ ] States what Claim the artifact can support.
- [ ] States what Claim the artifact cannot support.
