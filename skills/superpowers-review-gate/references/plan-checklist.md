# Implementation Plan Checklist

Baseline: superpowers `writing-plans` 7.0.2. If an upstream skill was loaded and differs,
the upstream text wins.

Core idea of writing-plans: a plan is the set of decisions the implementer
cannot make alone. It fails in two directions, and both are findings:

- **Gap:** a line that decides nothing.
- **Transcript:** code the signature and tests already determine.

Do not ask a plan to contain implementation bodies. writing-plans forbids them
except for an algorithm the signature and tests do not determine, or exact
copy the spec fixes.

## Header

- [ ] Title, `REQUIRED SUB-SKILL` line, Goal, Architecture, Tech Stack
- [ ] **Spec:** path to the design doc the plan implements
- [ ] **Global Constraints:** project-wide requirements with values copied
      verbatim from the spec
- [ ] **Review Focus:** input classes / failure modes the spec implies but no
      task's tests exercise, each with a test added to the owning task. An
      empty section is acceptable only if it reads as "checked, none found".
      Do not penalise fewer than five items.

## Structure

- [ ] File map before tasks: each file created/modified with one clear
      responsibility; follows existing codebase patterns
- [ ] Task size: smallest unit with its own test cycle that a reviewer could
      reject independently; setup/config/docs folded into the task that needs
      them
- [ ] Each task lists Files (Create / Modify with line range / Test)
- [ ] Each task has an **Interfaces** block: Consumes (exact signatures from
      earlier tasks) and Produces (names, parameter and return types later
      tasks rely on)

## Steps

Each step lets the implementer write exactly one reasonable thing.

- [ ] **Test step:** test name and assertions as code, with the spec's exact
      values. Test code is expected here; this is not a transcript.
- [ ] **Run-to-fail step:** command and the expected failure.
- [ ] **Code step:** exact signature, file, and spec-pinned values; one line on
      approach only where the test leaves a choice.
- [ ] **Run-to-pass step:** command and the expected success.
- [ ] **Commit step:** commit boundary.

## Plan failures (Major unless noted)

- `TBD`, `TODO`, "handle edge cases", "add appropriate validation",
  "write tests for the above", "use the appropriate API", "change if needed"
- "Same as Task N" that leaves the implementer to infer code. Pointing to
  another task's Interfaces block for what to use is correct, not a failure.
- a type, function or method no task defines
- names, parameters or return types that differ between the task that
  produces them and the task that consumes them
- a spec requirement with no task (traceability gap)
- a task with no spec origin and no stated reason (scope creep)
- a package, SDK major, constructor/factory, route, config key, error code or
  test seam left as a choice the implementer must make before writing code
- **Proportion:** a plan several times longer than its spec, or mostly
  implementation-body code blocks, is a transcript. Required test code and
  run commands (the Test, Run-to-fail and Run-to-pass steps) do not count
  toward this judgement; only implementation bodies do. Report it with the
  sections to cut back to signatures, test names and assertions. Minor if the
  steps remain unambiguous; Major if the bulk hides missing decisions.

## Traceability (when both documents exist)

Check in both directions:

- every spec requirement → a task and a test
- every task → a spec requirement or Global Constraint; a task with neither
  is a gap only if it also states no reason for being added (same bar as
  "Plan failures")
- terminology, types/interfaces, error handling, test strategy and
  non-functional requirements are identical in both documents

A divergence that affects behaviour, quality or verifiability is at least
Major.
