# Architecture and workflow decisions

## Execution layer: native components only

The parent uses one of two installed skills with one workflow: **Understand → Deliver**. Intent and requirement clarity are separate. Clear + DELIVER proceeds; unclear requirements STOP implementation and are clarified read-only; clear + DISCUSS stays in Chat. The original delivery intent survives clarification unless the user explicitly changes it. No Design Doc, approved-plan artifact, design-review loop or human design gate is required.

For existing-code tasks, Understand inspects relevant repository instructions, state, implementation, interfaces/configuration and tests before judging readiness. It establishes Goal, Expected Behavior, Scope and Acceptance Criteria in the conversation. No project edits, experiments, generated files or write-capable execution workers are permitted. If a material ambiguity appears after entry, stop all task mutations, preserve partial/user work and return to Understand.

Each skill supplies local references, including identical self-contained `understand.md` and `dispatch.md` copies. Native role descriptions select specialist work, developer instructions define stable boundaries, and the task packet defines the exact assignment. The parent is the only coordinator, intent/authorization owner and publisher. `designer` and `scope_guard` remain optional read-only analysis tools, not workflow stages.

The duplicated references let either skill be installed independently. Offline tests check that the shared instructions remain identical. This is a source-maintenance trade-off, not a runtime loader or policy engine. Changing native models never requires changing either skill. A missing delivery workflow or required role is reported rather than bypassed on handoff.

The root CLI's bundled user `AGENTS.md` supplies the same intent-driven routing for explicit plain-language requests. The two skill names and explicit-invocation metadata remain unchanged. The collection's project snippet is optional. Installation and actual client discovery are separate from a workflow's authority; no task mutation is granted merely by a skill being available.

The agent inventory has ten responsibilities and eight alternative high-capability configurations. Base and deep developer instructions and sandbox defaults are byte-equivalent. Only identity/description/model/effort differ. Deep variants appear as additional native names but do not add steps, hidden workers, retries, or recursive orchestrators.

## Model precedence

Do not combine a fixed role model with a promise that the spawn call can override it. To request more capability, select that responsibility's deep variant. Model or permission failures do not authorize editing installed config during a task. A model self-identifying by name is not runtime verification.

The exact initial model IDs and effort settings are in the role TOMLs. The skills mention role selection and risk, not vendor/model IDs. A user can customize TOMLs before installing/updating; account access and live loading remain runtime checks.

## Context and focus

Return original source anchors and compact results, not bulk logs. Give each worker only its scope and relevant original evidence. Review uses the original task, settled conversation requirements and complete integrated candidate, not an approved design artifact or the implementer's narrative. A fresh subagent thread is useful separation, not a proof of unbiased judgment. Do not request a full parent context fork for independent review; disclose unavoidable inherited context and use available clean-context controls honestly.

Do not parallelize dependency-bound steps merely to fill slots. Read-heavy unknowns can run together. During Deliver, source and tests must be stable during gates. Test execution may use authorized isolated scratch resources; it is not blanket authority for production writes or a loophole for experimentation during Understand. One writer per worktree includes the test author and the coordinating parent when it edits.

## Management layer: not part of execution

`manage.py` copies native assets and records ownership for install/update/status/uninstall. Workflows never call it. `.codex/skillbundle/state.json` tracks installed file identity and original restore points, not task sessions, approval ledgers or a routing engine. Digests are internal integrity checks; users do not need to type them into workflow commands.

v3.1 migration validates old ownership, snapshots changed content, carries original restore points into new backups and retires the old routing support folder/state. New-name collisions are not silently assumed to belong to this bundle. Updates intentionally replace managed local edits after backup; there is no implicit merge of customized model settings.

Before each operation, destination paths and links are checked. Original snapshots and a restore map are stored before mutation. Caught exceptions trigger reverse-order restoration, including state-write failure. Operations use a local lock against other manager instances, not a lock against Codex or editors. Abrupt process termination or power loss is not covered by cross-directory atomicity. See migration/recovery notes.

## Authorization and limits

Read-only filesystem settings do not block every remote MCP/API side effect; parent runtime settings can affect child permissions. Instructions supplement but do not replace real permission controls. Worker `[agents].enabled=false` and no-recursion instructions are layered safeguards whose actual behavior still requires runtime testing.

Removing routine design approval does not grant high-risk operational authority or override repository/platform confirmations. The optional global configuration can impose a native thread limit. The skill's four-worker guidance is not a custom scheduler. Required independent implementation review cannot be silently replaced when unavailable. There is no promise of unattended execution after a session ends, automatic cross-session recovery from missing context, or automatic model availability.

Relevant primary documentation is summarized in [sources.md](sources.md).
