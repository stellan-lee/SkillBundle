# Source notes

Checked on 2026-09-11. This is a verification date, not a claimed page update date.

## Official subagent configuration

https://learn.chatgpt.com/docs/agent-configuration/subagents

Documents standalone personal/project agent TOMLs; required name, description and developer instructions; role-file model/effort precedence; native [agents] settings; and parent live permission overrides. v4 uses fixed native roles and separate stronger variants, not spawn overrides of fixed models.

## Official skills documentation

https://learn.chatgpt.com/docs/build-skills

Documents local skill discovery, SKILL.md, optional agents/openai.yaml, explicit invocation policy and duplicate skill names. v4 uses those locations and keeps method references inside each skill.

## Official model identifiers

https://learn.chatgpt.com/docs/models

Lists gpt-6-astra, gpt-5.6-terra and gpt-5.6-luna. Availability depends on client, account and rollout.

## Bundle-specific decisions

Role responsibilities, effort assignments, deep variants, approval semantics, four-worker guidance, one-writer rule, management state and backup behavior are this bundle's design. They are not additional Codex configuration APIs, vendor mandates, or measured performance guarantees. The installer does not run a model or access an account. No documentation text is treated as proof of local runtime behavior.
