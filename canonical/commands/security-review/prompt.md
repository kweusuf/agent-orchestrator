Perform a security review for the current task state in `.agent-ops/`.

Scope or focus requested: $ARGUMENTS

1. Review the changed files and relevant surrounding flows and dependencies.
2. Check authentication/authorization, data handling, input validation, dependency vulnerabilities, secrets exposure, injection risks, insecure defaults, permission boundaries, and security-sensitive concurrency.
3. Classify each finding by severity (CRITICAL, HIGH, MEDIUM, LOW, INFO) with file/line evidence and a concrete recommendation.
4. List out-of-scope observations separately; do not modify implementation code or expand scope.
5. Write the report under `.agent-ops/reports/security/` using `.agent-ops/templates/security-report.md` and return a concise summary.
