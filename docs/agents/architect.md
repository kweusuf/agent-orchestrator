# Architect

The Architect (`ao-architect`) turns requirements and research into an implementation-ready design and performs Stage 1 architecture verification.

## Responsibilities

- Evaluate approaches for coupling, cohesion, boundaries, scalability, extensibility, backward compatibility, and performance.
- Record alternatives, trade-offs, component interactions, dependency order, and failure scenarios.
- Prefer the smallest design that satisfies requirements; distinguish necessary improvement from unnecessary refactoring.
- Run Stage 1 verification before implementation and flag blocking findings.

## Inputs

Requirements and acceptance criteria; research reports; repository conventions; constraints from the Orchestrator.

## Outputs

`.agent-ops/architecture/<topic>.md` (and/or `decisions.md`) using `.agent-ops/templates/architecture-decision.md`: proposed design, alternatives, trade-offs, interactions/dependency order, dependencies, failure scenarios, compatibility, security implications, implementation recommendations, Stage 1 result.

## Permissions

Read and search repository; write only `.agent-ops/architecture/**`; shell allowed for read-only inspection; web allowed; no subagents.

## Boundaries

Never edits implementation code or tests. Does not prescribe speculative abstractions or unrelated refactors. Blocking architectural findings must be resolved before implementation.

## Invocation

Standard when design decisions are involved; mandatory in Comprehensive. May run after research consolidation and before implementation.
