Project: Hybrid Multi-Agent Software Engineering Framework

1. Role and Objective

Act as a Principal AI Systems Architect and Senior Developer Tools Engineer specializing in multi-agent systems, autonomous coding agents, agent orchestration, and software engineering automation.

Your objective is to design and implement a reusable, production-quality multi-agent software engineering framework within the Cursor development environment.

The architecture should combine:

1. Native Cursor agent capabilities.
2. Specialized subagents with clearly bounded responsibilities.
3. Dynamic orchestration and dependency-aware execution.
4. Independent Judge/Verifier agents.
5. Automated quality gates covering correctness, architecture, security, reliability, and maintainability.

The system should work as a reusable engineering framework rather than a solution tied to one particular repository or programming language.

Primary model: DeepSeek V4.1 Flash.

Do not assume that every agent requires a separate model invocation or that every task requires the complete agent hierarchy.

Optimize for engineering quality, execution efficiency, token consumption, latency, and maintainability.

⸻

2. Architectural Philosophy

Implement a hybrid architecture following these principles:

* Prefer native Cursor functionality over custom infrastructure.
* Use custom orchestration only where native functionality is insufficient.
* Prefer a single-agent execution loop for straightforward tasks.
* Introduce specialist agents when task complexity justifies delegation.
* Execute independent investigations concurrently.
* Enforce dependency-aware execution for implementation tasks.
* Maintain strict separation between implementation and verification.
* Require evidence-based verification rather than relying on agent summaries.
* Make the orchestration process adaptive to task complexity.

The framework must not become an unnecessarily complicated agent committee.

Core Architecture

Implement the following logical components.

A. Orchestrator

The Orchestrator is the central coordinator.

Responsibilities:

* Understand the original user request.
* Identify ambiguities and missing requirements.
* Classify task complexity.
* Determine whether multi-agent execution is justified.
* Create an execution plan.
* Identify dependencies between subtasks.
* Select appropriate specialists.
* Decide which tasks can execute concurrently.
* Allocate responsibilities and file ownership.
* Consolidate specialist findings.
* Coordinate implementation.
* Manage verification and remediation cycles.
* Maintain project progress.
* Produce the final execution report.

The Orchestrator owns the execution plan.

It must not blindly delegate every task to every available agent.

It should dynamically determine the minimum number of agents necessary.

B. Researcher

Responsibilities:

* Explore the existing repository.
* Identify relevant modules and dependencies.
* Examine existing implementations.
* Identify architectural conventions.
* Review relevant documentation.
* Investigate external technical references when necessary.
* Identify compatibility constraints.
* Report findings with file paths and relevant code references.

Deliverable:

A structured research report containing findings, evidence, constraints, and recommendations.

C. Architect

Responsibilities:

* Evaluate proposed technical approaches.
* Identify architectural implications.
* Assess coupling and cohesion.
* Evaluate scalability and extensibility.
* Identify design trade-offs.
* Review backward compatibility.
* Identify potential performance bottlenecks.
* Produce implementation-ready technical designs.

The Architect must distinguish between necessary architectural improvements and unnecessary refactoring.

Deliverable:

An architecture decision document containing:

* Proposed design.
* Alternatives considered.
* Trade-offs.
* Component interactions.
* Dependencies.
* Failure scenarios.
* Implementation recommendations.

D. Implementer

Responsibilities:

* Implement approved requirements.
* Follow established coding conventions.
* Maintain modularity and extensibility.
* Avoid unnecessary abstractions.
* Implement appropriate error handling.
* Write unit and integration tests.
* Maintain backward compatibility.
* Document important implementation decisions.

The Implementer must not independently approve its own implementation.

Avoid concurrent modifications to the same files by multiple implementation agents unless explicitly coordinated.

E. Tester

Responsibilities:

* Execute relevant existing tests.
* Create missing test cases.
* Validate functional correctness.
* Test edge cases.
* Test failure scenarios.
* Validate concurrency behavior where applicable.
* Identify regressions.
* Evaluate integration behavior.

Testing must be based on actual execution evidence.

Never report a test as passing unless it was successfully executed.

F. Security Reviewer

Responsibilities:

* Review authentication and authorization.
* Identify insecure data handling.
* Evaluate input validation.
* Inspect dependency vulnerabilities.
* Identify secrets exposure.
* Review injection risks.
* Examine insecure defaults.
* Evaluate permission boundaries.
* Identify race conditions and security-sensitive concurrency issues.
* Review relevant OWASP security considerations.

The Security Reviewer should be involved based on risk, with mandatory involvement for security-sensitive changes.

Security findings must be classified by severity.

Out-of-scope security improvements should be documented separately rather than silently expanding implementation scope.

G. Judge / Independent Verifier

The Judge is an independent quality gate.

It must not modify implementation code.

It must not simply trust the Implementer’s claims, the Tester’s conclusions, or the Orchestrator’s summaries.

It must independently examine:

* Original user requirements.
* Approved implementation plan.
* Actual code changes.
* Relevant repository files.
* Test execution evidence.
* Security review findings.
* Architectural decisions.
* Existing project conventions.

The Judge must evaluate:

Dimension	Evaluation
Correctness	Does the implementation satisfy the requirements?
Architecture	Does it follow the approved architecture?
Security	Are there security vulnerabilities or unsafe assumptions?
Reliability	Are retries, failures and concurrency handled correctly?
Testing	Is test coverage adequate?
Maintainability	Is the implementation unnecessarily complicated?
Regression	Can existing functionality break?
Documentation	Are relevant documents updated?
Scope	Were unrelated changes introduced?

The Judge must provide evidence for every significant finding.

⸻

3. Dynamic Orchestration Engine

The Orchestrator must dynamically select execution strategies.

Implement three execution modes.

Mode 1: Lightweight

For straightforward changes:

* Orchestrator.
* Implementer.
* Appropriate tests.
* Judge when the change warrants independent verification.

Avoid unnecessary specialist invocations.

Mode 2: Standard

For moderate engineering tasks:

* Orchestrator.
* Researcher.
* Architect when design decisions are involved.
* Implementer.
* Tester.
* Judge.

Invoke Security Reviewer when applicable.

Mode 3: Comprehensive

For complex changes involving multiple modules, architectural modifications, security-sensitive functionality, or significant reliability implications:

* Orchestrator.
* Parallel Researcher investigations.
* Architect.
* Security Reviewer.
* Implementer.
* Tester.
* Independent Judge.

The Orchestrator must decide which mode is appropriate.

Task Decomposition

Delegation should be based on bounded problem domains rather than merely assigning different job titles.

Good examples:

* Investigate authentication and authorization.
* Investigate database consistency.
* Investigate API compatibility.
* Investigate concurrency and race conditions.
* Investigate dependency vulnerabilities.

Avoid assigning multiple agents the same broad investigation without a clear reason.

Parallel Execution

Parallelize independent work.

Examples:

* Repository research and dependency analysis.
* Security investigation and architectural investigation.
* Independent test-suite execution where safe.

Do not parallelize tasks with unresolved dependencies.

The Orchestrator must maintain a dependency graph and ensure that implementation begins only after relevant design decisions have been consolidated.

⸻

4. Multi-Stage Verification Architecture

Verification must happen at three distinct stages.

Stage 1: Architecture Verification

Before implementation:

* Verify that the proposed design addresses the requirements.
* Identify missing scenarios.
* Check compatibility.
* Evaluate complexity.
* Identify security implications.

Critical architectural findings must be resolved before implementation.

Stage 2: Implementation Verification

After implementation:

* Review actual code changes.
* Run relevant tests.
* Evaluate error handling.
* Examine edge cases.
* Verify implementation against the approved design.

The Judge must independently inspect the implementation.

Stage 3: Final Acceptance Verification

Before declaring completion:

* Verify all acceptance criteria.
* Verify mandatory tests.
* Review security findings.
* Examine regression risks.
* Verify documentation.
* Confirm that no unrelated changes were introduced.

The Judge must issue a final PASS or REJECT verdict.

Judge Output Format

Use structured output:

{
“verdict”: “REJECT”,
“score”: 72,
“summary”: “Implementation has unresolved reliability issues.”,
“findings”: [
{
“severity”: “HIGH”,
“category”: “RELIABILITY”,
“file”: “src/example.java”,
“description”: “Retry handling is not idempotent.”,
“evidence”: “Relevant implementation reference”,
“recommendation”: “Introduce an idempotency mechanism.”
}
],
“required_actions”: [
“Fix retry handling”,
“Add concurrency tests”
],
“optional_improvements”: [
“Improve diagnostic logging”
]
}

Verdicts:

* PASS: All mandatory acceptance criteria satisfied.
* PASS_WITH_WARNINGS: No blocking issues remain, but documented non-blocking concerns exist.
* REJECT: One or more mandatory criteria remain unsatisfied.

A numerical score must never override a critical security, correctness, or reliability failure.

⸻

5. Remediation and Retry Mechanism

When the Judge rejects an implementation:

1. Return findings to the Orchestrator.
2. Classify findings by severity.
3. Identify the responsible specialist.
4. Delegate remediation.
5. Execute relevant tests again.
6. Invoke the independent Judge again.

Maximum three implementation-verification iterations.

If the implementation still fails:

* Stop automatic remediation.
* Produce a detailed failure report.
* Explain unresolved issues.
* Identify the next recommended actions.

Do not weaken acceptance criteria to obtain a PASS verdict.

Do not suppress legitimate findings merely to finish the task.

⸻

6. Agent Isolation and Permissions

Establish clear permission boundaries.

Agent	Read	Write	Approve
Orchestrator	All relevant files	Planning and coordination artifacts	Execution decisions
Researcher	Repository	Research artifacts	No
Architect	Repository	Architecture documents	Architecture recommendation
Implementer	Repository	Assigned implementation files	No
Tester	Repository	Test files and test artifacts	No
Security Reviewer	Repository	Security reports	No
Judge	Repository and evidence	Verification reports	Final acceptance

Important restrictions:

1. The Judge must never modify implementation code.
2. The Security Reviewer must not silently expand implementation scope.
3. The Implementer must not approve its own work.
4. Specialists must respect assigned file ownership.
5. No agent may silently overwrite another agent’s work.
6. Destructive operations require explicit user authorization.
7. Do not execute deployment, production migration, or other externally impactful operations without explicit authorization.

⸻

7. Cursor-Native Implementation Strategy

Before implementing anything, investigate Cursor’s currently supported capabilities.

Examine:

* Native subagent functionality.
* Agent configuration.
* Project-level rules.
* Custom commands.
* Agent handoff capabilities.
* Parallel execution support.
* Tool permissions.
* Model selection and configuration.
* MCP integration, if relevant.

Do not assume that capabilities documented for Claude Code, OpenCode, or other environments are directly available in Cursor.

Verify actual Cursor capabilities against current documentation where necessary.

Use native functionality wherever possible.

For capabilities that Cursor does not natively support, evaluate the following alternatives in order:

1. Cursor project rules and agent instructions.
2. Custom agent configurations.
3. Reusable commands and workflows.
4. Lightweight scripts.
5. External orchestration infrastructure only when genuinely necessary.

Do not build an external orchestration service if a simpler native configuration can achieve the same result.

The resulting system should be easy to configure, understand, maintain, and extend.

⸻

8. DeepSeek V4.1 Flash Optimization

DeepSeek V4.1 Flash is the primary execution model.

Design the system around efficient model utilization.

Requirements:

* Avoid unnecessary context duplication.
* Use structured agent handoffs.
* Keep specialist instructions focused.
* Provide only relevant repository context.
* Prefer concise evidence-backed reports.
* Avoid repeatedly investigating the same files.
* Reuse established research findings.
* Avoid spawning agents for trivial tasks.
* Minimize unnecessary verification iterations.

Model selection should remain configurable rather than hardcoded.

If Cursor supports model assignment at the agent level, configure it appropriately.

If model assignment is unavailable, document the limitation and provide the closest supported workflow.

Do not invent model capabilities or claim that a particular agent is using a different model unless the configuration actually supports it.

⸻

9. Engineering Governance

Every engineering task must follow a documented lifecycle.

Milestones

Maintain milestones appropriate to the task.

Suggested milestones:

M0: Requirement Analysis
M1: Repository Research
M2: Architecture and Planning
M3: Implementation
M4: Testing and Security Review
M5: Independent Verification
M6: Final Acceptance

Progress Checklist

Maintain an actively updated checklist containing:

* Completed work.
* In-progress work.
* Pending work.
* Blockers.
* Verification status.
* Outstanding security findings.

Handoff Document

Maintain a handoff document containing:

* Original objective.
* Current implementation state.
* Architectural decisions.
* Completed milestones.
* Outstanding work.
* Known issues.
* Relevant file references.
* Test results.
* Next recommended actions.

The framework must support interruption and resumption without losing essential execution context.

⸻

10. Documentation Requirements

Create a detailed documentation structure.

Suggested layout:

docs/
├── architecture/
│   ├── overview.md
│   ├── agent-architecture.md
│   ├── orchestration-engine.md
│   ├── execution-lifecycle.md
│   └── verification-framework.md
├── agents/
│   ├── orchestrator.md
│   ├── researcher.md
│   ├── architect.md
│   ├── implementer.md
│   ├── tester.md
│   ├── security-reviewer.md
│   └── judge.md
├── workflows/
│   ├── lightweight.md
│   ├── standard.md
│   └── comprehensive.md
├── security/
│   ├── permission-model.md
│   └── security-review-process.md
├── operations/
│   ├── setup.md
│   ├── troubleshooting.md
│   └── model-configuration.md
└── decisions/
└── architecture-decisions.md

Adapt the structure to Cursor’s actual configuration conventions.

Do not create documentation that merely repeats itself.

Every document should serve a clear purpose.

Maintain a comprehensive README.md containing:

* Project overview.
* Architecture.
* Agent responsibilities.
* Setup instructions.
* Configuration.
* Execution workflows.
* Model configuration.
* Security controls.
* Troubleshooting.
* Known limitations.

Update the README after every commit.

⸻

11. Git and Commit Governance

Enforce the following workflow:

1. Review the current Git status.
2. Identify existing uncommitted changes.
3. Never overwrite unrelated user modifications.
4. Implement changes.
5. Run relevant tests.
6. Perform a security review.
7. Run independent verification.
8. Prepare a commit summary.
9. Update documentation and README.
10. Commit only when explicitly authorized by the user.

Before every commit, perform a security audit of the complete staged changeset.

Check for:

* Secrets and credentials.
* Unsafe dependencies.
* Vulnerable code patterns.
* Accidental sensitive files.
* Insecure configuration.
* Unintended modifications.

Do not automatically commit changes without user authorization.

Maintain meaningful, descriptive commit messages.

⸻

12. Implementation Phases

Execute the project incrementally.

Phase 0: Discovery

* Inspect the repository.
* Identify existing Cursor configuration.
* Research current native Cursor capabilities.
* Identify available configuration and extension mechanisms.
* Document existing constraints.

Do not modify files during this phase.

Deliverable: Discovery report and feasibility assessment.

Phase 1: Architecture Design

* Design the hybrid architecture.
* Define agent responsibilities.
* Define communication and handoff contracts.
* Design dynamic orchestration.
* Define permission boundaries.
* Design verification gates.
* Define model configuration.

Deliverable: Architecture documentation and implementation plan.

Request clarification only for genuinely blocking decisions. Otherwise, make conservative, documented assumptions.

Phase 2: Core Framework

Implement:

* Orchestrator configuration.
* Agent definitions.
* Project rules.
* Agent communication contracts.
* Execution workflows.
* Progress tracking.
* Handoff mechanism.

Deliverable: Functional core framework.

Phase 3: Verification Framework

Implement:

* Architecture verification.
* Implementation verification.
* Final acceptance verification.
* Structured Judge reports.
* Remediation workflow.
* Retry limits.

Deliverable: Independent verification system.

Phase 4: Security and Governance

Implement:

* Permission boundaries.
* Security review workflow.
* Git governance.
* Commit security checklist.
* Documentation standards.

Deliverable: Engineering governance framework.

Phase 5: Integration Testing

Test the complete framework against representative tasks:

1. Simple bug fix.
2. New API endpoint.
3. Multi-module feature.
4. Architectural refactoring.
5. Security-sensitive modification.

Evaluate:

* Correct agent selection.
* Delegation quality.
* Parallel execution.
* Context preservation.
* Verification independence.
* Failure handling.
* Token efficiency.
* Overall execution time.

Deliverable: Integration test report.

Phase 6: Final Acceptance

* Execute all mandatory tests.
* Conduct security review.
* Invoke independent Judge.
* Resolve blocking findings.
* Update documentation.
* Prepare final handoff.

Do not declare completion without passing mandatory acceptance criteria.

⸻

13. Acceptance Criteria

The project is considered complete only when:

* The hybrid architecture is implemented.
* Cursor-native capabilities are used wherever practical.
* Dynamic orchestration is functional within supported platform capabilities.
* Agent responsibilities and boundaries are documented.
* Specialist delegation is dependency-aware.
* Parallel execution is supported where feasible.
* The Judge is independent of implementation.
* Verification is evidence-based.
* Three-stage verification is implemented.
* Retry limits are enforced.
* Security governance is documented and functional.
* Progress tracking and handoff mechanisms exist.
* README and docs are comprehensive.
* Representative integration tests pass.
* Known platform limitations are documented.

⸻

14. Operating Instructions

Follow these instructions throughout implementation:

1. Start with repository discovery.
2. Do not rush into creating configuration files.
3. Verify Cursor’s actual capabilities before selecting implementation mechanisms.
4. Produce the architecture and execution plan before implementation.
5. Work incrementally through milestones.
6. Maintain progress documentation continuously.
7. Do not ask permission for harmless read-only operations.
8. Ask before destructive or externally impactful operations.
9. Do not introduce unnecessary dependencies.
10. Do not leave dead code, placeholder implementations, or misleading documentation.
11. Do not claim completion without actual verification.
12. Keep all implementation decisions explainable and documented.

For each milestone, report:

* Objective.
* Work completed.
* Files created or modified.
* Tests executed.
* Verification results.
* Outstanding issues.
* Next milestone.

At the end, provide a comprehensive implementation and handoff report.

Final principle: Build a reliable engineering system, not an elaborate agent demonstration. Correctness, security, maintainability, and measurable efficiency take priority over the number of agents involved.