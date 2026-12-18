# Design Doc Checklist

Baseline: superpowers `brainstorming` 7.0.2. If an upstream skill was loaded and differs,
the upstream text wins.

A design doc should let a talented builder in the domain plan the work without
going back to the owner. Check against that, not against a fixed template.

## Size first

- **Small change:** a short doc covering the points below in a line or two
  each is correct. Do not demand data-flow diagrams or full interface lists.
- **Project:** the full written design. If a "small change" doc actually
  describes a project (several components, new public interface, new
  persistent state), report that as a finding.
- **Several independent projects in one doc:** report it; brainstorming should
  have split them.

## Required content (both sizes)

- [ ] **Intent and why:** what is wanted, for whom, and why. A doc with no
      "why" leaves the builder unable to make the unstated decisions.
- [ ] **Goals, non-goals, anti-goals:** anti-goals are "what would make this a
      failure even if it technically works".
- [ ] **Constraints.**
- [ ] **Approaches:** two or three ways considered, trade-offs of each, which
      one the owner picked, and why. A doc with only the chosen approach is a
      finding, unless only one reasonable approach exists and the doc says why
      the others do not fit; then it is not a finding, and leaving the choice
      of method to the builder is acceptable.
- [ ] **Decisions and who made them:** owner decisions recorded as the owner
      made them; the agent's own calls marked as proposals/calls, not as
      agreed. An agent call presented as owner agreement is a finding.
- [ ] **What is left to the builder:** an explicit list. Items listed here are
      legitimate open points, not defects, unless they fall in the
      "must close" list below.

## Must close before implementation (project size)

Report as Blocker if the builder would have to pick among options:

- architecture, component boundaries and responsibilities
- data flow between components
- public interfaces and major internal interfaces; main type shapes
- persistent state ownership
- error ownership, propagation policy, retry/fallback policy
- major dependency family and major version
- configuration ownership and precedence
- security/trust boundary, if the change crosses one
- observability/logging boundary
- non-functional requirements that change the design

"Method" must be decided even when exact values are not: which mechanism,
which component owns a transformation. Local variable names and helper
placement are implementation detail.

## Defects to look for

- placeholders (`TBD`, `TODO`, "to be decided")
- internal contradictions between sections
- scope larger than the stated goal; unnecessary refactoring (YAGNI)
- ambiguity that admits two materially different implementations
- claims about the existing code that the code contradicts
- testing strategy missing for a project-size design
