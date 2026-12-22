"""Regenerate the manuscript figures with the local nature-figure QA scripts."""
from __future__ import annotations

import argparse
import importlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MODULES = ('overview', 'methods', 'regulation', 'results', 'systems', 'support')
REQUIRED = ('validate_figure', 'audit_panel_alignment', 'audit_pdf_text',
            'audit_figure_collisions', 'audit_svg_schematic')


def tools_path():
    explicit = os.environ.get('FIGURE_TOOLS')
    if explicit:
        paths = [Path(explicit).expanduser().resolve()]
    else:
        home = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex'))
        cache = home / 'plugins' / 'cache' / 'nature-skills' / 'nature-skills'
        paths = [home / 'skills' / 'nature-figure' / 'scripts']
        paths += sorted(cache.glob('*/skills/nature-figure/scripts'),
                        key=lambda p: p.stat().st_mtime, reverse=True)
    for folder in paths:
        if all((folder / (name + '.py')).is_file() for name in REQUIRED):
            return folder
    raise SystemExit('找不到 nature-figure 的检查脚本。请将 FIGURE_TOOLS 指向该技能的 scripts 目录。')


def preflight(tools, out):
    # The source validator inspects a single file. Give it the complete
    # plotting source, including the shared save and alignment gates.
    source = '\n'.join((HERE / (name + '.py')).read_text(encoding='utf8')
                       .replace('from art import *', '') for name in ('art',) + MODULES)
    with tempfile.TemporaryDirectory() as temp:
        check = Path(temp) / 'figures.py'
        check.write_text(source, encoding='utf8')
        result = subprocess.run([sys.executable, str(tools / 'validate_figure.py'), str(check)],
                                capture_output=True, text=True, encoding='utf8',
                                env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        report = (result.stdout + result.stderr).replace(str(check), 'figures.py')
    (out / '检查').mkdir(parents=True, exist_ok=True)
    (out / '检查' / 'source-report.txt').write_text(report, encoding='utf8')
    for line in report.splitlines():
        if line.startswith(('[WARN]', '[FAIL]', 'summary:', 'verdict:')):
            print(line, flush=True)
    if result.returncode:
        raise SystemExit('绘图源文件未通过检查，见检查目录中的 source-report.txt。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('numbers', type=int, nargs='*', help='图号，不填则重绘全部图件')
    parser.add_argument('--out', type=Path, default=Path(os.environ.get(
        'FIGURE_REVIEW', HERE.parent.parent / 'figure-review')), help='导出目录')
    parser.add_argument('--publish', action='store_true',
                        help='全部选中图件通过检查后，复制 PDF 到本地 figures 供 LaTeX 引用')
    args = parser.parse_args()
    out = args.out.expanduser().resolve()
    tools = tools_path()
    sys.dont_write_bytecode = True
    os.environ.update(FIGURE_REVIEW=str(out), FIGURE_TOOLS=str(tools))
    preflight(tools, out)
    from art import FIGURES, IMAGE, export
    for module in MODULES:
        importlib.import_module(module)
    numbers = sorted(set(args.numbers or FIGURES))
    unknown = set(numbers).difference(FIGURES)
    if unknown:
        parser.error(f'没有重绘脚本的图号 {sorted(unknown)}。独立界面截图直接由 LaTeX 排版。')
    export(numbers)
    if args.publish:
        for n in numbers:
            key = FIGURES[n][0]
            source = out / '单图' / f'{n:02d}-{key}.pdf'
            dest = IMAGE / f'gyty-{key}.pdf'
            if not dest.exists() or dest.read_bytes() != source.read_bytes():
                shutil.copyfile(source, dest)
    print(f'已导出 {len(numbers)} 幅图，目录为 {out}')


if __name__ == '__main__':
    main()
