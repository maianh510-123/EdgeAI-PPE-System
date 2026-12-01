"""Finish the prepared Git-root migration from the user's Terminal.

Run from ce_project: python3 scripts/finish_git_migration.py
Use --check to inspect readiness without moving or modifying anything.
"""
from __future__ import annotations
import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
BACKUP = ROOT / '.migration-backups/20261112_175723'
JOURNAL = BACKUP / 'migration.json'
NOTICE = '> Git migration is prepared. The environment blocked the final `.git` move. Run `python3 scripts/finish_git_migration.py` from `ce_project` in your Terminal to finish.\n\n'


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True, timeout=60).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Inspect readiness; do not move files')
    args = parser.parse_args()
    state = json.loads(JOURNAL.read_text())
    old = ROOT / 'EdgeAI-PPE-System'
    archived = BACKUP / 'original-repository'
    assert (BACKUP / 'git-metadata-before/index').is_file(), 'Git metadata backup is missing'
    assert (BACKUP / 'tracked-snapshot-manifest.json').is_file(), 'Verified tree snapshot is missing'
    assert (BACKUP / 'workspace-preserved-sha256.json').is_file(), 'Workspace backup record is missing'
    assert (ROOT / '.git').is_dir() or (old / '.git').is_dir(), 'Cannot locate the existing repository metadata'
    print('Workspace:', ROOT, flush=True)
    print('Backup:', BACKUP, flush=True)
    print('Original commit:', state['head_before'], flush=True)
    if args.check:
        print('Ready. No files were changed.', flush=True)
        return
    if not (ROOT / '.git').exists():
        (old / '.git').rename(ROOT / '.git')
        print('Moved existing Git metadata to ce_project/.git', flush=True)
    if old.exists():
        assert not (old / '.git').exists(), 'Nested Git metadata still exists'
        assert not archived.exists(), 'Archive destination already exists; do not overwrite it'
        old.rename(archived)
        print('Archived the former nested working tree.', flush=True)
    state['phase'] = 'git_moved'
    JOURNAL.write_text(json.dumps(state, indent=2) + '\n')
    assert Path(git('rev-parse', '--show-toplevel')).resolve() == ROOT
    assert git('rev-parse', 'HEAD') == state['head_before'], 'Unexpected history change'
    assert git('symbolic-ref', '--short', 'HEAD') == 'khue', 'Unexpected active branch'
    assert git('remote', 'get-url', 'origin') == 'https://github.com/maianh510-123/EdgeAI-PPE-System.git'
    for name in ['README.md', 'docs/README.md', 'docs/PROJECT_INSTRUCTIONS.md']:
        p = ROOT / name
        text = p.read_text()
        if text.startswith(NOTICE):
            p.write_text(text[len(NOTICE):])
    report = ROOT / 'docs/workspace/GIT_MIGRATION.md'
    text = report.read_text()
    start = text.index('The workspace merge is prepared.')
    end = text.index('## Finish in Terminal', start)
    text = text[:start] + ('The Git-root migration is complete. `ce_project` is the working tree.\n'
                           'The former nested worktree and the original Git metadata backup are\n'
                           'preserved under `.migration-backups/20261112_175723/`.\n\n') + text[end:]
    report.write_text(text)
    state['phase'] = 'complete'
    state['completed_at'] = datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat()
    JOURNAL.write_text(json.dumps(state, indent=2) + '\n')
    log = ROOT / 'docs/logs' / (datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).strftime('%Y-%m-%d') + '.log')
    with log.open('a') as out:
        out.write(f"\n[{state['completed_at']}] Completed Git-root migration\nActions: Moved the original Git metadata to ce_project/.git and archived the nested worktree under {archived.relative_to(ROOT)}.\nValidation: Repository root, HEAD, branch khue and origin URL match the pre-migration state. No commit, push or history rewrite performed.\nPending: Review git status from ce_project and commit local work when ready.\n")
    print('Complete: ce_project is the Git working tree. History and branch are unchanged.', flush=True)
    print('No commit or push was performed. Run git status to review your local work.', flush=True)


if __name__ == '__main__':
    main()
