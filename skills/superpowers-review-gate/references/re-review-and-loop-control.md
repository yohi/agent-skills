# Re-review, HOLD and Loop Control

These rules exist because review cycles tend to fail in three ways: every
round raises the bar so the documents never converge, a HOLD on
implementation silently grows into a ban on all work, and the reviewer keeps
recommending "investigate more" without new information. Each rule below
targets one of those.

## Re-review

Input: the previous review output (finding IDs, severities, verdicts) and the
revised documents. If the previous output is not supplied, say so and run a
fresh review instead of guessing earlier IDs.

- Keep previous finding IDs. Give each one of: `RESOLVED`,
  `PARTIALLY RESOLVED`, `UNRESOLVED`, `REGRESSED`, `NOT APPLICABLE`.
- The rubric is fixed. Do not reopen a closed decision only because you want
  more evidence or a stricter standard than last time. An unknown accepted
  last round does not become a defect by changing the bar.
- New findings are allowed when re-reading existing material reveals a
  concrete contradiction, impossibility, traceability break or boundary
  mismatch that was missed. For each, state:
  1. its relation to existing finding IDs
  2. why its root cause differs from theirs
  3. which design boundary or implementability it affects
  4. why it is not merely a stricter evidence standard
- If an existing finding covers it, update that finding instead of issuing a
  new ID. Never re-issue the same root cause under different wording.

## HOLD boundaries

- A HOLD/STOP applies only to the work it names. An implementation, test or
  deploy HOLD does not stop document review, organising open questions, or
  writing a decision record, unless the owner says it does or document changes
  are unapproved.
- If the scope of a HOLD is unclear, assume the action is in scope and do not
  perform it.
- Separate read-only review from new work that needs approval. The
  remediation prompt is not an authorisation.

## Before recommending more investigation

Do not recommend another investigation or independent review as the next step
unless you can state all five:

1. new evidence or a different hypothesis since the last round
2. how the documents change on success and on failure
3. the stop condition
4. why investigating beats recording the gap as a Blocker or asking the owner
5. the permission needed and whether it is granted

If you cannot, record the existing evidence precisely and route the item to
`OWNER_DECISION`. This control never hides a genuinely new serious defect, and
it never upgrades missing evidence to PASS or turns `NOT_PROVEN` into
`PROVEN_IMPOSSIBLE`.

## Finding-to-deliverable mapping

Where possible, map each finding to: Affected Deliverable / Section, Required
Documentation Change, Unproven Condition, Owner Decision, Completion
Criterion.
