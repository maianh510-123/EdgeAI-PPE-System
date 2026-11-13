# Git-root migration

The Git-root migration is complete. `ce_project` is the working tree.
The former nested worktree and the original Git metadata backup are
preserved under `.migration-backups/20261112_175723/`.

## Finish in Terminal

From `ce_project`, run:

```sh
python3 scripts/finish_git_migration.py
```

For a read-only readiness check, add `--check`. The script moves the existing
metadata, archives the old nested working tree, verifies the root/HEAD/branch/remote,
clears pending notices and appends a completion entry to the daily log.
It does not commit, push, rewrite history or delete the backup.

## Preserved state

- Original commit: `a4fc62042c3d271771b114f5204a3fc94feb0e05` on `khue`.
- Remote: `https://github.com/maianh510-123/EdgeAI-PPE-System.git`.
- All 3407 indexed source files were verified against their Git blob IDs.
- No tracked content modifications were found in the old checkout.
- Restored 3338 repository-only files at workspace paths.
- Retained 69 overlapping workspace files, including
  the newer local test scripts and active five-class checkpoint metadata.
- The virtual environment, working dataset, active model weights and measured
  experiments remain at their original working paths.
- Existing `docs/` and `team_exchange/` organization and compatibility symlinks
  were preserved. Links into the nested checkout now target the merged locations.
- Ignore rules were combined. Local rollback snapshots, environments, large local
  data, model files and generated frame logs are ignored. Explicit exceptions keep
  intentionally shipped outgoing Mai Anh model files eligible for tracking.
- Previously tracked large dataset/model files remain tracked. Migration does not
  silently remove files from history or from Git's index.

## Backups and recovery

Backup directory: `.migration-backups/20261112_175723/`.

- `git-metadata-before/`: full copy of the original Git directory.
- `tracked-repository-tree/`: verified indexed source tree.
- `tracked-snapshot-manifest.json`: indexed Git object IDs and SHA-256 hashes.
- `workspace-before/`: copies of the overlapping workspace files and edited docs.
- `workspace-preserved-sha256.json`: hashes of preserved workspace files.
- `migration.json`: imported paths, original symlink targets and migration phase.
- `original-repository/`: the old worktree after running the finishing script.
- `partial-clone-copy/`: an incomplete preliminary copy; not the primary backup.

For recovery, first preserve subsequent new work. Restore the nested checkout's
metadata using the metadata snapshot, or move the root metadata back into the
archived worktree. Use the journal to distinguish imported files from original
workspace files and restore edited documents from `workspace-before/`.
Do not run broad deletion or reset commands against your working files.

## After finishing

Run `git status` from `ce_project`. Existing local edits, new documents and package
path changes remain available for review and are not committed automatically.
The compatibility symlinks for references, reports and handoffs represent directory
moves; Git may show the old paths as removed and the canonical paths as new until
those changes are staged and committed. Preserve local work before merging main.
