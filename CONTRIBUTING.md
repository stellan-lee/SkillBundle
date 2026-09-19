# Maintaining SkillBundle

## Change a collection

1. Edit the source in its `bundles/NAME/` collection. Installed copies are
   deployment targets, not the source of truth.
2. Keep skill-relative links, assets, agent names, and metadata consistent.
3. Bump the collection's `VERSION` when changing shipped behavior. Update the root
   catalog, bundle documentation, and any bundle manifests/checksums accordingly.
4. Run the root integration tests and the changed collection's tests. Review the
   final diff for ownership, backup, migration, and unrelated-file preservation.
5. Preview an update with `./skills update COLLECTION --user --dry-run` before
   updating your actual installation.

The supplied bundle validation reports describe the original releases. Record new
repository evidence in `docs/validation.md`; do not present old reports as new runs.
`docs/imports.json` records immutable archive provenance. Record intentional changes
from those archives in the validation report.

## Test locally

Root command, standalone manager, and engineering tests use the Python 3.11+ standard library:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s bundles/engineering/tests -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s bundles/create-deviceshifu/tests -v
PYTHONDONTWRITEBYTECODE=1 python3 bundles/engineering/scripts/validate.py
```

Deck helper tests need the bundle's Python dependencies. Use an isolated development
environment; the `skills` command itself never installs dependencies:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r bundles/deck/skills/deck/requirements.txt
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s bundles/deck/tests -v
```

Run collection suites separately because both contain a module named `test_bundle`.
On macOS, canonicalize temporary directories with `Path(...).resolve()` before
passing them directly to engineering snapshot helpers. Their symlink rejection is
intentional; do not weaken it to accommodate `/var` pointing at `/private/var`.

The root tests isolate `HOME`, `CODEX_HOME`, and project paths. They exercise the
public CLI from another working directory, including paths with spaces, and never
write to real personal installations. Terminal UI tests use isolated PTYs and never write into real user scopes.
They also inject a late manager failure to
check that partial completion is reported. No test claims live Codex discovery,
model execution, or human-quality slide review.

## Add a collection

Place its complete source under `bundles/NAME/` with `VERSION`, `skills/`, and
`scripts/manage.py`. Add an entry to `bundles.json` with `path`, `adapter`, and
`description`. Names use lowercase letters, digits, and hyphens; `all` is reserved.

The current adapters encode engineering, deck, and standalone skill command contracts.
Reuse an adapter only if the new manager actually supports that contract. Otherwise,
add an explicit adapter to the root `skills` script and integration tests for its
scope translation, option handling, non-mutating dry-run, and failure behavior.
Managers must track ownership independently and never silently claim another
collection's files. Keep selected collections' skill and agent names disjoint.

Catalog metadata explicitly identifies each collection's agent directory and
companion-agent metadata. New collections must support the selection contract or
reject unsupported selections before writing. Skills include their complete local
resources; skill-local `agents/openai.yaml` files are not standalone subagents.
Keep selection rendering separate from operation planning and preserve one ownership
record per collection for both bundle and individual installation modes.

## Review expectations

For non-trivial changes, document the problem and approach before implementation,
review the code after implementation, and record the validation actually performed.
Keep imported workflow instructions as content; they do not automatically control
repository maintenance tasks. Avoid unrelated model, prompt, UI, and runtime changes.
