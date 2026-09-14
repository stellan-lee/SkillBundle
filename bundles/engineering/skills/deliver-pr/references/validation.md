# Validate behavior, not confidence

The parent defines required checks from the approved acceptance criteria and repository policy before running them. An environment-dependent optional check is not silently promoted into a blocker; an essential acceptance check is not silently downgraded because it is inconvenient.

Run focused checks first and repository-mandated checks before publication. Validation workers may execute authorized local test commands, use disposable fixtures, and collect artifacts, but must not edit product source or tracked test expectations. Inspect command side effects and destinations; tests are not automatically safe against live databases or services. Ask the parent for missing setup rather than broadening permissions.

Freeze product/test source while checks run. Record which repository/base/current candidate, environment, command, and result each check covers. Include staged, unstaged, intended new files, generated artifacts, and deleted files in candidate accounting. Never run destructive cleanup to obtain a “clean” result.

Report PASS, FAIL, BLOCKED, or NOT RUN per required behavior/check. Capture exit status and a short relevant output excerpt where available. A blocked environment is not a behavioral failure and not a pass. Static reasoning is not an executed E2E test. For applicable bug fixes, show that a regression test distinguishes old and new behavior when feasible; otherwise disclose the limitation.

A material candidate change invalidates affected validation and review evidence. Reuse demonstrably unaffected expensive checks only with an explicit dependency-based rationale; otherwise rerun. Always re-evaluate the integrated current candidate and repository-required final gate. Any source change after final review must go through the affected checks and renewed candidate review.

Use contract checks for cross-boundary changes: field names and optionality, IDs, error behavior, ownership, retry/idempotency, version compatibility, negative cases, and actual callers. Compare both sides; do not invent missing producer/consumer evidence.

Required local failures or missing essential evidence prevent COMPLETED. Optional unavailable checks are disclosed in the Draft PR. Remote CI may be pending at Draft PR creation; state that explicitly. A known candidate-related CI failure triggers correction, not a misleading all-green summary.
