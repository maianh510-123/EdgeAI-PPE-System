"""Package the chapter, reproducible scripts and selected immutable raw evidence.

Model binaries and source images are deliberately referenced by manifest/hash,
not duplicated. ZIP paths are relative to ce_project. No historical files change.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/reports/week10'


def main():
    files = set()
    def add_tree(path, suffixes=None):
        for p in path.rglob('*'):
            if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts:
                if suffixes is None or p.suffix in suffixes:
                    files.add(p)
    for folder in ['scripts/week4','scripts/week5','scripts/week6','scripts/week7_9','scripts/week10']:
        add_tree(ROOT / folder, {'.py','.txt','.md'})
    for folder in ['experiments/week7_9/mac_20261112_controlled', 'experiments/week7_9/onnx_recall_20261112_local',
                   'experiments/week6/week6_5class_full_20261105_local_rerun/dataset_comparison',
                   'experiments/week6/week6_5class_full_20261105_local_rerun/video_results',
                   'experiments/week5/results']:
        add_tree(ROOT / folder, {'.json','.jsonl','.csv','.log','.txt'})
    for p in (ROOT / 'experiments/week4').iterdir():
        if p.is_file() and p.suffix in {'.json','.csv','.txt','.log'}:
            files.add(p)
    for name in ['yolo11n','yolo26n']:
        files.add(ROOT / f'team_exchange/incoming/quoc_hao/week6_5class_full_20261105/{name}_cpu_benchmark.json')
        files.add(ROOT / f'models/{name}/{name}_best.export_info.json')
    files.add(ROOT / 'experiments/week10/graph_audit_20261119.json')
    for folder in ['tables','figures','sources','evidence']:
        add_tree(DOC / folder)
    for name in ['main.tex','chapter4.tex','edge_feasibility.tex','references.bib','README.md','output/pdf/chapter4.pdf']:
        files.add(DOC / name)
    files = sorted(files)
    contents = {}
    print(f'Reading {len(files)} source files', flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending = {pool.submit(p.read_bytes):p for p in files}
        for i, future in enumerate(as_completed(pending), 1):
            p = pending[future]
            contents[p] = future.result()
            if i % 25 == 0 or i == len(files):
                print(f'Read {i}/{len(files)}', flush=True)
    target = DOC / 'output/chapter4_week10_evidence.zip'
    target.parent.mkdir(parents=True, exist_ok=True)
    manifest = []
    partial = target.with_suffix('.partial')
    with zipfile.ZipFile(partial, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            content = contents[p]
            relative = p.relative_to(ROOT).as_posix()
            z.writestr(relative, content)
            manifest.append(f'{hashlib.sha256(content).hexdigest()}  {relative}')
        z.writestr('MANIFEST.sha256', '\n'.join(manifest)+'\n')
        z.writestr('README.txt', 'Start at docs/reports/week10/README.md. Paths preserve ce_project layout.\nModels/images are not included; restore hashed inputs before repeating inference.\n')
    with zipfile.ZipFile(partial) as z:
        assert z.testzip() is None
        for line in manifest:
            digest, name = line.split('  ',1)
            assert hashlib.sha256(z.read(name)).hexdigest() == digest
    partial.replace(target)
    result = {'archive':str(target.relative_to(ROOT)), 'source_files':len(files), 'bytes':target.stat().st_size,
              'sha256':hashlib.sha256(target.read_bytes()).hexdigest(), 'crc_and_all_member_hashes':'passed'}
    (DOC / 'output/package_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
