"""Compile the standalone Chapter 4 preview from the repository root."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/reports/week10'
TMP = DOC / 'tmp/latex'
OUT = DOC / 'output/pdf'


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    latex = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory=tmp/latex', 'main.tex']
    for cmd in [latex, ['bibtex', 'tmp/latex/main'], latex, latex]:
        r = subprocess.run(cmd, cwd=DOC, capture_output=True, text=True)
        (TMP / ('bibtex.stdout' if cmd[0] == 'bibtex' else 'pdflatex.stdout')).write_text(r.stdout + r.stderr)
        if r.returncode:
            raise RuntimeError(f'{cmd[0]} failed:\n{r.stdout[-5000:]}\n{r.stderr}')
    log = (TMP / 'main.log').read_text()
    problems = [x for x in log.splitlines() if 'Overfull' in x or 'undefined' in x.lower()]
    if problems:
        print('Layout/reference diagnostics:', '\n'.join(problems))
    shutil.copy2(TMP / 'main.pdf', OUT / 'chapter4.pdf')
    print('Compiled', OUT / 'chapter4.pdf')


if __name__ == '__main__':
    main()
