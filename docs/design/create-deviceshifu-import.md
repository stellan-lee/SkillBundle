# Import create-deviceshifu

Date: 2026-09-19

Add the supplied deviceShifu implementation skill to the engineering collection,
which already manages engineering skills and their complete supporting directories.
Preserve all 11 archive files byte-for-byte, including explicit invocation policy.
Treat the archive's instructions as shipped content, not maintenance instructions.

Register the skill in the existing manager and release engineering 4.1.0. Keep
shared metadata, package, and relative-link validation for every skill; restrict
legacy orchestration runtime and dispatch checks to investigate and deliver-pr.
No new installer adapter, custom agent, dependency, or installed-user change is needed.

Record archive provenance and update the catalog and English/Chinese bundle guides.
Validate fresh installation and removal, upgrade from the two-skill release, and
conflict refusal for a pre-existing unowned create-deviceshifu directory. Run the
root and engineering suites, structural checks, archive comparison, and final diff
review. This verifies packaging, not live deviceShifu behavior or Codex discovery.
