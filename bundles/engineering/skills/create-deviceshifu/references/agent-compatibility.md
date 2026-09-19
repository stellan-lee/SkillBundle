# Optional Shifu Agent handoff

Read only when the user explicitly needs an artifact consumed by Shifu Agent.
This standalone skill is not a replacement for Agent's generation/build/deployment FSM.
The observations below are a dated compatibility snapshot, not universal deviceShifu rules.
Inspect the current checked-out Agent contracts and consumers before delivery.

## Keep the ownership boundary

The caller owns workflow state transitions, sandbox/cloud credentials, cloud build
publication identity, registration, and deployment orchestration. Do not invent
`WORKFLOW_ID`, invoke advance/register APIs, or change the workflow on its behalf.
Use supplied handoff paths and environment rather than creating another control plane.
Stop at the requested authored/tested bundle and report its location to the caller.

## Checked 2026-09-19 baseline

The inspected Agent `author-deviceshifu` and `generate-driver` skills require:

- One runtime tree: edge workspace `driver-bundle`, Python entrypoint `src/server.py`.
- Official SDK baseline `v0.0.1`, with Python `kubernetes==28.1.0` exactly pinned.
- One source manifest `driver-bundle/deployment.yaml` with one
  `__SHIFU_MANAGED_IMAGE__` placeholder, for the trusted deployment path to substitute.
- EdgeDevice in `devices`; workload in `deviceshifu`; `edgedevice-sa` ServiceAccount;
  explicit `EDGEDEVICE_NAME` / `EDGEDEVICE_NAMESPACE`; configured SDK API identifiers.
- A read-only ConfigMap mount at `/etc/edgedevice/config` and necessary hardware mounts.
- HTTP capability metadata in a root mapping containing a nonempty `capabilities` list,
  plus `openapi.yaml` matching the declared/implemented HTTP interface.
- For integrated publishing, payload schemas inline in the main runtime source and
  mirrored in `.shifu/device.json` metadata, rather than a separate runtime schema module.
- Bundle-local Dockerfile COPY/ADD sources, numeric non-root USER, and required
  dependency and `.gitignore` declarations.

Do not impose these Python/workspace/image-placeholder/schema-layout restrictions on
standalone projects. Conversely, do not silently violate them when an Agent handoff is
requested. The independently authored standalone publishing schema is not automatically
compatible with Agent's trusted bundle validator.

## Validate the consumer, not only the authoring prompt

Read current generation, build, and registration validators and relevant tests.
Test the produced artifact with the actual consumer where possible. Prompt text is not
proof of accepted syntax or enforced runtime behavior.
A publisher-only requirement can conflict with a consumer demanding HTTP method/path
metadata. Do not add fake endpoints to pass a validator: identify the actual accepted
publishing representation or report a scoped compatibility blocker.
If the SDK/CRD combination fails persisted phase verification, do not call the bundle
Shifu-integrated solely because it imports `shifu_sdk`.

Preserve an existing confirmed device ID and caller-owned metadata. Do not register a
second device during regeneration. Keep real credentials out of the source, bundle,
metadata, logs, and handoff notes; reference separately provisioned Secrets.
Follow the caller's approved access mode. In particular, an Agent readonly onboarding
policy may be stricter than a standalone author's test plan; never relax it here.
