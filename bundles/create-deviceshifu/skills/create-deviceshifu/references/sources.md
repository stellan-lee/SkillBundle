# Source and compatibility notes

Package version: 1.0.0. Source inspection date: 2026-09-19.
This package is an independently authored standalone skill, not an upstream Shifu release.
The research checked source/contracts, not an actual deployed device or live Codex session.
Repository files were retrieved through the connected GitHub integration. Their returned
SHAs below are **file/blob SHAs**, not repository commit IDs and not install pins.
Do not use a blob SHA as a dependency commit. Resolve and lock the required commit/tag
when building an actual deviceShifu.

## Primary sources inspected

1. `Edgenesis/ShifuAgent`, `sandbox/image/skills/author-deviceshifu/SKILL.md`, default branch.
   Blob: `32590993a5bb8abdcc2d49cabcfcc4756fc15900`.
   Defines a complete application, official SDK integration, real-device health,
   shared serial access, required manifest integration, and publisher-only behavior.
   Source: `https://github.com/Edgenesis/ShifuAgent/blob/main/sandbox/image/skills/author-deviceshifu/SKILL.md`

2. `Edgenesis/ShifuAgent`, `sandbox/image/skills/author-deviceshifu/references/sdk-contract.md`.
   Blob: `d66a168b5eab0a9ffab3c6422a79bc698ab116f8`.
   Lists the checked Python APIs, SDK boundary, Agent dependency pins, environment
   variables, and ConfigMap sections. Its embedded verification date is 2026-07-15;
   this package does not relabel that older date as a newly tested SDK release.
   Source: `https://github.com/Edgenesis/ShifuAgent/blob/main/sandbox/image/skills/author-deviceshifu/references/sdk-contract.md`

3. `Edgenesis/ShifuAgent`, `sandbox/image/skills/generate-driver/SKILL.md`, lines 95–255.
   Blob: `eef5815dd013c12e97b812bcaad85b8601aa7478`.
   Describes HTTP capabilities, OpenAPI, integrated publishing, readonly policy,
   and Agent-specific artifact packaging. Standalone mode does not copy all restrictions.
   Source: `https://github.com/Edgenesis/ShifuAgent/blob/main/sandbox/image/skills/generate-driver/SKILL.md`

4. `Edgenesis/shifu_sdk`, `shifu-sdk-python/src/shifu_sdk/core.py`, ref `v0.0.1`, lines 195–290.
   Blob: `1398d313065ddcba0114bc427a463fe003af6d48`.
   Confirms callback-driven phase reporting, a blocking health loop, and whole-resource
   phase update behavior. It does not prove persistence with a particular installed CRD.
   Source: `https://github.com/Edgenesis/shifu_sdk/blob/v0.0.1/shifu-sdk-python/src/shifu_sdk/core.py`

5. `Edgenesis/shifu`, `pkg/k8s/api/v1alpha1/edgedevice_types.go`, lines 158–246.
   Blob: `34a857560685dd4f2668fa44221f8edcb7b9b7cd`.
   Describes EdgeDevice spec, the `edgedevicephase` status field, status-subresource marker,
   and phase names. The generated/installed CRD still needs direct verification.
   Source: `https://github.com/Edgenesis/shifu/blob/main/pkg/k8s/api/v1alpha1/edgedevice_types.go`

6. OpenAI, “Build skills”, retrieved 2026-09-19 via the official Codex skills URL.
   Documents SKILL.md metadata, progressive disclosure, local `.agents/skills`
   discovery, explicit invocation, and optional invocation policy in `agents/openai.yaml`.
   Source: `https://developers.openai.com/codex/skills/`
   The retrieved page redirected to `https://learn.chatgpt.com/docs/build-skills`.

## What is a design decision in this skill, not an upstream promise

Reuse-first implementation, a standalone output tree, narrow execution authority,
operation-specific live control approval, actual-client integration tests, phase readback,
and explicit evidence grades are this skill's acceptance rules. They are not proof that
all existing deviceShifu implementations or Agent-generated artifacts already meet them.
The sample telemetry envelope is a user-provided project preference, not an official
Shifu-wide standard. Its successful example does not fully specify error semantics.
Publisher-only capability representation outside Agent is consumer-specific.

## Updating this package

Recheck only the relevant APIs/contracts; do not turn each invocation into product-wide
research. Preserve a project's working versions unless the requested change requires more.
When changing an SDK pin, verify imports, startup, health-loop behavior, real API status
persistence, and the actual built image. When changing Agent handoff metadata, test the
actual current consumer rather than copying updated prose alone.
Do not commit internal device documents, endpoints, credentials, or site-specific IDs
into this reusable skill. Keep site/project configuration in the project itself.
