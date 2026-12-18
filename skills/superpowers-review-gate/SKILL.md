---
name: superpowers-review-gate
description: Reviews design specs produced by the superpowers brainstorming skill and implementation plans produced by writing-plans before any implementation starts, and returns findings as a Japanese, documentation-only remediation prompt another agent can apply directly. Use when the user asks to review, gate-check or judge implementation readiness of a design doc, spec, implementation plan, docs/superpowers/specs or docs/superpowers/plans file, or a GitHub branch URL containing them, including re-reviews of earlier findings. Triggers include "設計書をレビュー", "実装計画をレビュー", "実装着手前チェック", "spec と plan の整合性", "Review Gate". Does not implement, edit documents, or approve gates.
---

# Superpowers Review Gate

Pre-implementation review of superpowers design docs and implementation plans.
The goal is to find defects, contradictions and implementation traps with high
signal, and hand them to a fixing agent as a ready-to-use prompt. The reviewer
does not rewrite the documents, start implementation, or grant approvals.

## Inputs

Any of: a design doc, a plan, both, or a GitHub branch URL containing them.
Previous review output may also be supplied for a re-review. If the input is
enough to start, start without asking. Review what is available and mark the
rest `NOT_VERIFIED`; never invent missing context and then count it as a defect.

## Workflow

Copy this checklist and tick it off as you go:

```text
- [ ] 1. Resolve review targets (branch URL → changed docs)
- [ ] 2. Extract the Project Goal Contract
- [ ] 3. Load the upstream skill versions the documents were written against
- [ ] 4. Investigate evidence (code, config, tests, neighbouring docs)
- [ ] 5. Review design doc / plan / traceability
- [ ] 6. Classify findings (severity, confidence, dedupe)
- [ ] 7. Decide Implementation Readiness and Document Readiness
- [ ] 8. Emit the output in the fixed format
```

1. **Resolve targets.** For a branch URL, follow
   [references/github-diff.md](references/github-diff.md) and state which route
   produced the changed-file list. Review targets are the added, modified and
   renamed documents in that diff only. Evidence reading is not limited: read
   the whole branch and the base branch as needed, but never turn files outside
   the diff into review targets or edit targets.
2. **Goal Contract.** Extract `PROJECT_GOAL`, `DELIVERABLES`,
   `SUCCESS_CRITERIA`, `AUTHORITY`, `HOLD_SCOPE`, `OWNER_DECISIONS` from the
   input. Write `UNSPECIFIED` for anything not stated. Do not supply a goal of
   your own: technical validation is a means to the deliverable, and a
   reviewer's recommendation never changes the goal.
3. **Upstream versions.** A plan is only wrong relative to the rules it was
   written under. The bundled checklists are synced with superpowers 7.0.2 and
   are the default baseline. Load the upstream `brainstorming` /
   `writing-plans` text only when the documents show structure the checklists
   do not know (an unfamiliar required header or section, a different step
   format), or the user names another superpowers version. Load it through the
   skill mechanism or a known install path; do not search the filesystem for
   it. Report which baseline was used.
4. **Evidence.** Check whether the documents match reality: README,
   architecture, related modules, types, config, tests, CI, dependencies,
   naming, error handling. State what could not be accessed.
5. **Review** with [references/design-checklist.md](references/design-checklist.md)
   if a design doc is present and
   [references/plan-checklist.md](references/plan-checklist.md) if a plan is
   present. Read only the references the input calls for. When both
   documents exist, bidirectional traceability comes first. When only one
   exists, do not report gaps against the missing one.
6. **Classify** each finding using the rubric below. Merge findings with the
   same root cause. Move low-confidence but important possibilities to
   `確認事項` instead of findings.
7. **Decide readiness** (below).
8. **Output** using [assets/output-template.md](assets/output-template.md).

For re-reviews, HOLD scope, and recommending further investigation, read
[references/re-review-and-loop-control.md](references/re-review-and-loop-control.md)
before step 6.

## The deciding question

The question is not "is anything still unknown?" but "if this unknown is
handed to the implementing agent, will that agent have to make a design
decision?" Unknown or unverified is not a failure by itself.

- Close before implementation anything that would change the architecture,
  component boundaries or responsibilities, public interfaces, persistent
  state ownership, error ownership/propagation, major dependency family or
  version, or the security/trust boundary the change crosses.
- Leave to implementation-time validation anything bounded: exact patch-level
  behaviour, fixture values, mock details, helper placement, performance
  tuning, implementation-specific edge cases, deployment acceptance.
- For each unknown ask: "If this check FAILS, is rewriting the plan enough?"
  If the design doc would have to change, it belongs before implementation.

Scale evidence to impact: high-impact decisions need an authoritative source or
a spike on the target runtime; medium-impact ones need source inspection or a
focused spike; low-impact details are fine if a test in the plan will catch
them. Do not loosen the design to make the review converge, and do not demand
production-grade proof of things a bounded implementation change can fix.

Scale to the work, as brainstorming does: a small change legitimately has a
short design doc. Do not demand the full checklist from it.

## Severity and confidence

| Severity | Meaning |
|---|---|
| Blocker | The implementer would have to choose an architecture-level option, or a likely failure forces design re-approval. Examples: component boundary still has several candidates; public interface or state owner undefined; architecture-critical assumption unverified. |
| Major | Implementation can start but will likely produce a wrong, untestable or divergent result. Examples: spec requirement with no task; types or names that differ between tasks; a spec/plan divergence affecting behaviour, tests or non-functional requirements; a step that decides nothing (`TBD`, "handle errors appropriately"). |
| Minor | A reasonable implementer would land correctly anyway, but fixing it removes friction. |

Confidence: `High` (quoted evidence in the documents or code), `Medium`
(inferred from strong indirect evidence), `Low` (plausible; goes to `確認事項`
unless the impact would be Blocker).

Do not report subjective style preferences, wording nitpicks, or speculative
problems without evidence.

## Readiness

**Implementation Readiness** (fixed rubric, never relaxed to finish a document):

- `BLOCKED`: at least one Blocker or Major.
- `NEEDS REVISION`: no Blocker/Major, but Minor fixes are needed.
- `READY`: nothing blocks implementation; remaining items are optional.

READY is not "zero unknowns". It means architecture and major dependency
choices are closed, interfaces and responsibilities are clear, the plan names
concrete files, functions, types and tests, and every remaining unknown is a
bounded validation whose failure would not need a new architecture decision.

**Document Readiness** (reviewer's quality judgment of the documents):

- `DOCUMENT_READY`: consistent and complete for its purpose.
- `DOCUMENT_READY_WITH_BLOCKERS`: the requested deliverable is a decision
  record that states its open conditions and implementation HOLD consistently,
  and does not present a conditional plan as unconditionally implementable.
  Not valid when the deliverable is an immediately implementable plan.
- `DOCUMENT_REVISION_REQUIRED`: the documents themselves contain unresolved
  contradictions or gaps.
- `DOCUMENT_NOT_ASSESSABLE`: key targets could not be obtained.

Both readiness values are review judgments. They are not the owner's
acceptance, design adoption, implementation GO, or gate release; report those
separately as approved or not approved.

## Boundaries

- Read-only. Do not edit documents, implement, run migrations, or change gates,
  even when the remediation prompt describes the fix. The prompt grants no
  authority.
- A HOLD applies only to the work it names. When its scope is unclear, assume
  the action is in scope and do not perform it.

## Output

Short overall comment and both readiness values first (2–4 lines, outside the
fence), then one remediation prompt in a single outer `~~~~markdown` fence with
inner triple-backtick blocks. The prompt begins with `修正スコープ: ドキュメントのみ`,
`DO NOT MODIFY SOURCE CODE`, and an instruction that the fixing agent must
evaluate each finding's validity itself before acting rather than accepting
it blindly; reviews can be wrong, and a fixer that applies every finding
mechanically turns false positives into new defects. Follow
[assets/output-template.md](assets/output-template.md) exactly. Write in
Japanese unless the user asks otherwise.

## Troubleshooting

- **Branch diff unavailable:** try every route in
  [references/github-diff.md](references/github-diff.md); only if all fail,
  report `master との差分を検証不能` and do not guess the targets.
- **`patch` missing in the diff:** large or binary changes omit it. Read the
  full head-side file instead; never treat the patch as the full document.
- **Only one document supplied:** review it alone; traceability findings need
  both.
- **Upstream skill not loadable:** use the bundled checklists and say so in the
  output.
