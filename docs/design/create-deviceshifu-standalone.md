# Independently installable create-deviceshifu

Date: 2026-09-19

The user wants to install this skill alone. Engineering 4.1.0 incorrectly coupled
it to the investigation/delivery skills and 18 agents. Move the unchanged skill
payload into a create-deviceshifu collection, version 1.0.0, and release engineering
4.2.0 with its original two skills.

Provide a small, standard-library, single-skill manager using the existing root
command with a skill adapter. It installs only the named skill and records separate
ownership under .codex/create-deviceshifu-bundle. Support user/project scopes,
CODEX_HOME, install/update/status/uninstall, dry runs, and explicit backup of local
edits. Refuse unowned content, symlinks, malformed ownership, and overlapping
engineering ownership. Back up the complete previous directory before replacement
or removal, preserve unrelated paths, and restore on caught write failures. No
cross-filesystem rename or crash-atomic guarantee is assumed.

Engineering retains a retired ownership slot for its v4.1.0 copy so its existing
update/uninstall transaction can remove it safely, back up edits, and restore any
pre-bundle original. It never newly claims this slot. Users update engineering
first, then install the standalone skill; an original restored by engineering must
be moved aside before standalone installation. Do not mutate personal installs.

Validate fresh standalone installs (no other skills/agents), complete lifecycle,
custom Codex home, dry-run immutability, modified/unowned content protection,
rollback and symlink refusal, and migration from engineering 4.1.0. Run root,
engineering, and standalone suites and both structural/archive checks. Review
ownership transitions and the final diff before handoff. Preserve historical
provenance and explicitly document the new location.
