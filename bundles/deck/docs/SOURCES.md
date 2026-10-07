# Configuration references and provenance

Checked on 2026-09-30. This file documents external API/configuration facts; the workflow, policies, examples and code in this bundle are our design, not official Codex features or guarantees.

## Official sources

- OpenAI, Custom subagents: https://learn.chatgpt.com/docs/agent-configuration/subagents
  - `.codex/agents/*.toml` and `~/.codex/agents/*.toml`; required `name`, `description`, `developer_instructions`.
  - Optional per-agent `model`, `model_reasoning_effort`, `sandbox_mode`; live parent permissions still apply.
  - `[agents].max_concurrent_threads_per_session` is a session-wide cap. No automatic per-file sandbox isolation is promised by this bundle.
- OpenAI, Skills: https://learn.chatgpt.com/docs/build-skills
  - `.agents/skills/`; `SKILL.md`, scripts/references/assets; progressive loading.
  - `agents/openai.yaml` is skill metadata, not custom-subagent registration.
  - Local folders suit local/repository workflows; general distribution can use plugins. This user explicitly requested a local skills+agents bundle, so no plugin service is installed.
- OpenAI, AGENTS.md: https://learn.chatgpt.com/docs/agent-configuration/agents-md
  - Project instructions; examples in this bundle are never merged into existing files automatically.
- OpenAI, configuration: https://learn.chatgpt.com/docs/config-file/config-reference
- OpenAI, GPT-6.1 Sol model: https://developers.openai.com/api/docs/models/gpt-6.1-sol
  - Documents the `gpt-6.1-sol` identifier and supported reasoning levels used by the v1.2 default deck-agent policy.
- Playwright screenshot API: https://playwright.dev/docs/screenshots
- Playwright visual testing: https://playwright.dev/docs/test-snapshots
  - Browser/rendering environments affect screenshots. Regression comparison requires compatible local environments.
- PptxGenJS official documentation: https://gitbrent.github.io/PptxGenJS/
- python-pptx official documentation: https://python-pptx.readthedocs.io/en/latest/
  - Library-based editing does not guarantee fidelity for every PowerPoint feature; render and compare.

## Installed-version boundary

The docs describe a current configuration format. This package does not know your account's available models or your installed Codex version. v1.2 installs explicit GPT-6.1 Sol defaults for the four deck agents through the bundle manager; `--model-policy` can override those values without changing the global/main model. Review `doctor.py` output and your current Codex help/config before changing optional settings. No real Codex invocation was available in the build environment; see the test report.

## User material

The optional `css-approved` profile derives expression preferences from the user's accepted `多点智慧能效_CSS_客户主讲_v10(4).pptx` and this editing conversation. Reference images are selected user-supplied rendered pages, not a verified live app. Exact source hash and page mapping: `skills/deck/assets/reference/PROVENANCE.json`.
The generic UI component was newly authored for this bundle. It does not contain the original frontend source, and does not claim a model integration or real customer results.

## Rights and redistribution

No fonts are included. User/third-party logos and customer information inside private reference images retain their owners' rights. The inclusion here is for the requesting user's local reference workflow; it does not grant redistribution or reuse of those materials for other clients. Dependency source/binaries are not redistributed in the ZIP.
