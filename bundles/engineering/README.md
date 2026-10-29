# SkillBundle v4 — Native-first

[中文说明](README.zh-CN.md)

```text
$deliver-pr Describe the engineering task  # Understand read-only, then Deliver

# Optional discussion-only entry:
$investigate Describe the problem or question
```

Two entry paths, one pipeline: **Understand → Deliver**. A clear delivery request proceeds after relevant repository inspection. An unclear delivery request stops before writes, clarifies in Chat, then continues automatically. Discussion-only requests stay read-only even when clear; an explicit later delivery request changes intent. No Design Doc, approved plan, or design-approval stage.

Understand establishes Goal, Expected Behavior, Scope and Acceptance Criteria from conversation and verified repository evidence. It permits no project edits, prototypes, fixtures, write-producing tests/builds, or write-capable execution workers. A material ambiguity discovered later stops all task mutations and returns to Chat; partial/user work is preserved. Engineering details within clear requirements remain autonomous. Operational permissions are separate from design approval.

The existing `investigate` and `deliver-pr` names and explicit-invocation metadata remain compatible. The root CLI's bundled user instructions (`skillbundle/config/AGENTS.md`) route explicit plain-language delivery requests too; a literal command or a second invocation after clarification is not required. Discussion acknowledgements never grant write authority. The optional project snippet provides the same intent rules without being required for explicit skill use.

Two self-contained workflow skills, ten specialist responsibilities, and eight native `_deep` variants for difficult/high-risk work. A variant replaces its base role; it is not another workflow step. `designer` and `scope_guard` remain optional analysis capabilities, not mandatory design gates.

Engineering 4.6.0 contains only `investigate` and `deliver-pr`. The deviceShifu
skill is now an [independent collection](../create-deviceshifu/README.md).
If upgrading from engineering 4.1.0, its managed deviceShifu copy is backed up and
removed (or its pre-bundle original restored). Then install the standalone collection
from the repository root with `./skills install create-deviceshifu --user`.

## Install or update

Requires Python 3.11+ for management only; standard library, no network installation. The workflows themselves require no Python router.

```bash
# First installation, from this extracted release:
python3 scripts/manage.py install --user

# Existing v3.1 or v4 installation, from the NEW release:
python3 scripts/manage.py update --user --dry-run
python3 scripts/manage.py update --user

python3 scripts/manage.py status --user
python3 scripts/manage.py uninstall --user --dry-run
python3 scripts/manage.py uninstall --user
```

Use `--repo /absolute/project/root` instead of `--user` for project-scoped installation. Do not install both scopes without considering duplicate skill names. Add `--replace` to explicitly back up and replace conflicting unowned paths; ordinary updates of recorded bundle-owned paths already back them up.

The collection manager does not modify `config.toml`, `AGENTS.md`, the main model, MCP or permission settings. The repository-root CLI separately manages its bundled user `AGENTS.md` on user-scoped commands; see the root README for that existing behavior. Skills go to the native `.agents/skills` location; standalone role TOMLs go to `.codex/agents`. The user target respects `CODEX_HOME` for Codex files but keeps skills under `$HOME/.agents/skills`.

The management-only directory `.codex/skillbundle` contains `manage.py`, `VERSION` and `state.json`. No workflow reads it. The installed manager supports status/uninstall even after deleting this release directory:

```bash
python3 ~/.codex/skillbundle/manage.py status --user
python3 ~/.codex/skillbundle/manage.py uninstall --user
```

Updates are local release replacement, not downloads. Managed local edits, including customized models, are backed up and replaced. Uninstall backs up the current managed content and restores the original pre-bundle files when applicable. Keep backups until you no longer need those originals. Missing or changed original backups stop restoration safely.

## Individual skills and subagents

From the repository root, run `./skills install` for the interactive selector, or:

```sh
./skills install --mode skill --skill investigate --agent repo_mapper --user
./skills update --mode skill --skill investigate --user
./skills uninstall --mode skill --agent repo_mapper --user
```

Only selected skills and agent TOMLs are installed. Workflow references to other
agents are shown as companion notices; those agents are not implicitly installed.
Installing `engineering` later fills in missing bundle items while preserving
already-managed files. Updating a partial collection keeps its installed selection.
Selective removal leaves all other items and their original-file recovery records
intact. Existing installations made before this feature are treated as full bundles.

A discussion-to-delivery handoff needs the delivery workflow and its required roles to be available. Report missing capabilities honestly; do not install them during Chat or silently skip validation/review. Installing/updating this source does not edit a running task's context; start a fresh task after updating.

## Native model selection, without a custom router

Each role file sets `model` and `model_reasoning_effort`. **Those values take precedence over explicit spawn values.** The parent selects a corresponding `_deep` role instead of trying to override a fixed role at spawn. Base responsibilities and permissions are identical between normal and deep variants. Models do not appear in the workflow skills.

Base defaults: Luna/low for mapping and documentation lookup; Luna/medium for bounded behavior verification; GPT-6.1 Sol/medium for flow tracing, contract analysis, implementation and test writing; GPT-6.1 Sol/high for design and independent code review; GPT-6.1 Sol/medium for scope review. Deep variants use Astra/high. These are bundle choices, not benchmark results. Model identifiers, role discovery and precedence references are in [sources.md](docs/sources.md).

The optional `config/config.toml.example` contains only native global subagent settings. Merge keys into an existing `[agents]` table; never append a duplicate. `config/AGENTS.md.snippet` is optional and is not installed by the collection manager or needed for explicit skill invocation.

## Workflow boundaries

One parent owns task scope, intent, decision escalation, integration and publication. Workers receive bounded assignments and do not recursively delegate. Roles are selected only when they supply missing evidence or a necessary result. Understand permits only read-only analysis. During Deliver, default to one writer per worktree and freeze the candidate for validation and review. Independent reviewers do not fix their own findings. A changed candidate invalidates affected evidence.

Clear requirements and delivery intent are separate entry conditions, not a human approval form. New product decisions stop delivery until clarified; new scope and unsafe operations still require authorization. Delivery creates or updates Draft PRs only. No merge, deployment, release or destructive/history-rewriting Git actions. Required gate failures cannot be hidden by same-context self-review or model fallback.

## Compatibility and verification

Targets the current documented local Codex App / CLI / IDE custom-agent format, not a generic ChatGPT web plugin. No unverified minimum version or account model availability is promised. Restart/start a fresh task after changes. Check actual role discovery and runtime metadata using [runtime-smoke-test.md](docs/runtime-smoke-test.md).

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

See [historical bundle validation](docs/VALIDATION.md), [current repository validation](../../docs/validation.md), [architecture](docs/architecture.md), [migration and recovery](docs/migration.zh-CN.md), and [behavioral evaluation cases](evals/cases.md). Static workflow-contract tests are not evidence that Codex has passed the live behavioral scenarios. The manager backs up before changes and rolls back caught failures; it is not crash-atomic across directories and should not run alongside active bundle workflows or concurrent edits.
