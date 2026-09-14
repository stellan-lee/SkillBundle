# Delegation — four roles, one deck owner

Main agent retains brief/story/final PPT ownership. Start at most 3 child tasks concurrently by convention; an actual Codex concurrency cap must be configured separately. No child may recursively delegate.
Do not spawn all roles for tiny edits. A full product deck often needs source + UI + data at different stages, then a fresh reviewer.

| Agent name | Use | Read on demand | Write ownership |
|---|---|---|---|
| `deck_source_analyst` | evidence map / claim or scope audit | intake + brief + relevant sources | read-only, return report |
| `deck_experience_builder` | scoped demo + screenshots | product-experience + profile + UI scaffold | delegated UI/assets directory only |
| `deck_data_modeler` | shared datasets, quantitative models/tests | data-and-finance + scoped inputs | delegated data/charts/tests directory only |
| `deck_visual_reviewer` | final readable-slide inspection | quality-gates + profile + relevant reference images | read-only, return review JSON |

## Handoff packet (always explicit)
- task ID and exact goal; scope and exclusions
- absolute `skill_root` and job directory
- frozen brief path/version/SHA-256, relevant slide IDs
- exact input files/ranges/images, status of those sources
- read-set paths and permitted output directory (or read-only)
- required output schema, expected checks and done criterion
- no secrets or unrelated conversation dumps

Do not assume child inherits the parent's loaded references or correct skill path. Parent passes absolute locations. Sources/prototype and final presentation may have different truth status.
Each response: status, produced files/hashes or returned JSON, source locators, checks run, unresolved questions. Avoid logs in main context.
Main accepts artifacts only when role boundary and dataset version match. Failed/timeout task: state failure, retry once with narrower scope or perform explicitly labeled fallback; never fabricate completion.

## Models
Model policy lives in agent TOML / installer overrides, NOT skill workflow. Defaults inherit the user's available parent model to avoid unavailable hard-coded model IDs. An installation-time JSON policy may set models/effort per role.
Use adequate visual capability for visual review; do not assign a text-only model merely to save tokens. Increase capability only for unresolved hard reasoning or persistent layout failures, not every task by default.
Standalone custom agents are addressed by their `name`; `skills/*/agents/openai.yaml` is skill UI metadata, not subagent configuration.

## If custom agents cannot be spawned
Record the concrete runtime failure. Use available built-in subagents with the same handoff only if permitted; label role + actual agent. Otherwise run sequentially and disclose reduced independence. No parallel pretend-work or unsupported tool promises.
