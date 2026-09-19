# Verification and delivery gates

A Markdown rule is not an executable enforcement mechanism. Implement and run the
applicable checks in the device project; report what actually ran and its result.
Do not report this checklist itself as proof that a deviceShifu is correct.

## Gate A — requested capability correctness

Create a traceable matrix: required ability -> source evidence -> implementation/config
-> contract -> test -> observed result. Keep unsupported and unknown abilities explicit.
Use golden fixtures for representative decoding, units, signed values, byte/word order,
sentinels, invalid values, timeouts, and partial failure where applicable.
Tests must exercise the real conversion implementation, not separately duplicated logic.
For controls, test validation, preconditions, no-op/rejection paths, retries, duplicates,
readback, and unknown outcomes using a simulator. Prove invalid requests cause zero I/O.

## Gate B — packaging and dependencies

Install the declared/locked dependencies in a clean environment. Import or compile the
exact SDK and protocol libraries used by the entrypoint; do not only test local modules.
For a custom application, build its actual Dockerfile and run the resulting image with
representative config. Check build context, copied assets, schema files, user permissions,
startup, shutdown, and configuration errors. Test no local checkout/venv is required.
For an existing runtime image, run the exact selected image with the delivered config;
a configuration-only artifact does not require a redundant custom image build.
Only build architectures required by the delivery target. If multi-architecture is
required, prove each target builds; an OCI index alone does not prove both images run.
Record exact SDK/client/runtime revisions and image identifiers. Do not use `latest`
as a claim of reproducible delivery. Do not push to a registry without authorization.

## Gate C — consumer contracts

HTTP: use a real test client against the actual application routes. Compare route set,
methods, capabilities, OpenAPI, bodies, media types, and success/error behavior.
MQTT: use the actual library against a disposable local broker and observe messages with
an independent subscriber. Test serialization, reconnect, stale samples, bounded buffering,
and retained/replayed behavior. Mock-only publish calls are not a broker integration test.
For controls, test actual command parsing/routing with simulated device I/O and assert
that target, permission, expiry, and duplicate checks happen before the physical call.
Use local simulation for negative/risky cases, not the live site's equipment.

## Gate D — real Kubernetes integration

Use only an explicitly selected authorized local/test cluster or the requested target.
Do not silently use the current production context. Never install a cluster by default.
When creating a local harness is in scope, prefer the repository's existing kind setup.
Use a real API server with the actual Shifu CRD for SDK/RBAC contract tests.
Offline YAML parsing and mocked Kubernetes clients cannot prove status persistence.

Verify the rendered resources, object identities, namespace references, Service selectors,
config mounts, hardware placement, permission model, and update strategy.
Server-side dry run is validation, not deployment, and still contacts the selected API.
After an authorized deployment, verify the exact image and read back EdgeDevice state
across healthy, failed, and recovery observations using a simulated device when possible.
Distinguish device phase, workload readiness, and data-delivery observations.
An SDK log saying "updated" or a Pod being Ready does not pass this gate alone.

## Gate E — authorized physical-device verification

Use the specified target, protocol, access mode, and rate limits. Avoid broad probing.
Reads: obtain actual device observations and verify decoding/ranges using the supplied
documentation and independent feedback where available. A plausible value is not proof.
Writes: require operation-specific authorization, a safe test sequence, and defined
confirmation. Execute only approved safe cases; boundary tests belong in simulation.
Publishing: separately authorize the broker/topic. Observe received normalized payloads;
do not mix test messages with a production topic without approval.
Do not force physical faults or disconnect critical equipment just to exercise recovery.
Report untested controls clearly even when read-only capabilities are live-verified.

## Result labels and evidence

For each gate/check use `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, or `NOT_APPLICABLE` and a reason.
State evidence such as command, redacted output, fixture/test name, target context, image
identifier, observation time, and readback. Do not include credentials or raw sensitive URLs.
Use one of these overall labels:

- `READY_FOR_REVIEW`: implementation, relevant offline tests, and artifact packaging passed;
  remaining target/device checks are explicitly not claimed.
- `VERIFIED_LIVE`: the requested scope passed the applicable artifact, integration, and
  authorized live checks. Name any intentionally excluded controls or optional abilities.
- `BLOCKED`: a required semantic, build, contract, integration, or requested verification
  gate cannot pass. Still hand off useful completed work and exact remaining blockers.

Do not collapse "not run" into success or failure. Do not call a partially checked image
production-ready. Keep the final report brief and preserve detailed evidence in the project.
If a required dependency cannot be inspected or built in the environment, say so instead
of inventing a compatible API or pinning an unverified version as known-good.

## Deliverables

Prefer the existing repository structure. A small new custom implementation may contain:

```text
deviceshifu-<instance>/
  src/                    # device I/O, normalized capabilities, runtime integration
  tests/                  # unit, actual-client contract, and integration cases
  deployment.yaml         # or one deterministic template + explicit values
  Dockerfile              # only for a custom image
  <dependency lockfiles>
  capabilities.yaml       # HTTP shape, or an actual publishing contract as appropriate
  openapi.yaml            # HTTP only
  schemas/                # publishing only; external Agent packaging may differ
  README.md               # run/configuration/deploy/rollback instructions
  DELIVERY.md             # scope, evidence, unresolved items; may merge into existing doc
```

No arbitrary file count or forced extra service. For reused runtimes, replace source/
Dockerfile requirements with pinned runtime/image plus validated configuration.
Provide authorized deployment commands with explicit context/namespace, prerequisites,
and rollback impact. Do not execute those commands just because they are in the handoff.
