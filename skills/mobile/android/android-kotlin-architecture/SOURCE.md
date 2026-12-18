# Source

Vendored by `scripts/vendor.py`. Do not edit files in this folder by hand:
change the manifest or patches in the script and re-run it.

- **Upstream:** https://github.com/haidrrrry/compose-kotlin-agent-skills/tree/3851303e27882f02a75809dab1deeb7deecdf50c/skills/android-kotlin-architecture
- **Commit:** `3851303e27882f02a75809dab1deeb7deecdf50c`
- **Retrieved:** 2026-12-11
- **License:** MIT (see `LICENSE`)

## Modifications

- Bundled the four parent-kit references this sub-skill links to (`references/01,04,05,06-*.md`) and rewrote `../../references/` links to `references/`.
- Parent-kit / index links now point upstream.
- Sample fix: added `searchQuery` to `FeatureUiState` (the sample called `it.copy(searchQuery = query)` on a state without that field).
