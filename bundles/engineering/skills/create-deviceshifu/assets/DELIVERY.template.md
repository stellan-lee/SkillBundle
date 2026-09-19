# deviceShifu delivery

Remove instructional placeholders before final delivery. Reuse an existing delivery
record rather than creating another source of truth.

## Outcome

Result: READY_FOR_REVIEW | VERIFIED_LIVE | BLOCKED
Requested scope:
Delivered artifact/project path:
Remaining blocker(s):

## Implementation choice

Path: existing runtime/config | existing runtime + adapter | custom SDK application
Reason and reused components:
Language/toolchain:
SDK/runtime/protocol-client exact revisions:
Image identifier and tested architecture(s):

## Device and execution boundary

Product device ID -> EdgeDevice namespace/name -> workload namespace/name:
Target protocol/address reference (redacted where necessary):
Document/model/firmware applicability:
Northbound mode and contract location:
Allowed live target/actions; controls excluded from testing:
I/O ownership and rollout strategy:

## Capability coverage

| Required capability | Evidence/location | Implementation | Contract | Test/result | Limitation |
|---|---|---|---|---|---|

## Configuration and controls

Config source, precedence, required fields, and update/reload behavior:
Secret references and prerequisites (no values):
Health/freshness and persisted phase mapping:
Control enablement, validation, authorization, retry/deduplication and confirmation:
Delivery reconnect, retention, queue, and failure behavior:

## Verification

Use PASS / FAIL / BLOCKED / NOT_RUN / NOT_APPLICABLE. Keep unavailable evidence explicit.

| Gate | Result | Evidence / command / artifact | What this does not prove |
|---|---|---|---|
| Capability decoding and validation | | | |
| Dependency/import and actual artifact packaging | | | |
| Actual HTTP client / MQTT broker contract | | | |
| Real Kubernetes API / RBAC / persisted EdgeDevice phase | | | |
| Authorized live reads | | | |
| Authorized live controls and confirmation | | | |
| Authorized target data delivery | | | |

## Use and handoff

Exact local test/run commands:
Explicit target deployment commands (not executed unless authorized):
Prerequisites and rollback/update impact:
Consumer request/subscription example:
Unsupported capabilities or schema questions:
