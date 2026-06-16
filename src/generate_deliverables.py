#!/usr/bin/env python3
"""
generate_deliverables.py — T03 CPS833 Data Mining
===================================================
Gera e empacota os entregáveis do Trabalho 3.

Entregáveis (seção 10 do enunciado):
  1. main.ipynb  — notebook executado end-to-end, saídas visíveis
  2. main.html   — exportado via nbconvert
  3. Gráficos e tabelas comparativas (embutidos no notebook/HTML)
  4. Conclusão final (embutida no notebook)

Limite: ZIP ≤ 10 MB (requisito de submissão).

Uso:
    cd trabalhos/t03_clusterizacao-movielens/
    python src/generate_deliverables.py

Flags:
    --skip-execute    Pula a re-execução do notebook
    --zip-only        Apenas cria o ZIP
    --no-html         Pula a exportação HTML (inclui só o .ipynb no ZIP)
"""

import argparse
import subprocess
import sys
import zipfile
import shutil
from datetime import datetime
from pathlib import Path

# ─── Configuração ────────────────────────────────────────────────────────────
WORK_DIR   = Path(__file__).parent.parent.resolve()
ENTREGAS   = WORK_DIR.parent.parent / 'entregas'
NOTEBOOK   = WORK_DIR / 'main.ipynb'
HTML_OUT   = WORK_DIR / 'main.html'
FIGURES    = WORK_DIR / 'figures'
RESULTS    = WORK_DIR / 'results'

MAX_ZIP_MB = 10.0   # limite imposto pelo professor

# Artefatos obrigatórios gerados pelo notebook
REQUIRED_FIGURES = [
    'fig_svd-valores-singulares.pdf',
    'fig_kmeans-elbow-silhouette.pdf',
    'fig_hierarquico-dendrograma.pdf',
    'fig_dbscan-clusters-2d.pdf',
    'fig_heatmap-generos-cluster.pdf',
    'fig_comparacao-metodos.pdf',
]
REQUIRED_RESULTS = [
    'comparacao_metodos.csv',
]

# O que NUNCA entra no ZIP (reduz tamanho)
EXCLUDE_PATTERNS = [
    'data/',          # datasets brutos e processados (podem ser gigabytes)
    '__pycache__/',
    '.ipynb_checkpoints/',
    '*.pyc',
    '*.zip',
    '*.parquet',
    '*.h5',
    '*.pt',           # pesos PyTorch
    '*.pth',
    '*.pkl',
    '.DS_Store',
]

# ─── Helpers ─────────────────────────────────────────────────────────────────
GREEN  = '\033[92m'
RED    = '\033[91m'
YELLOW = '\033[93m'
BOLD   = '\033[1m'
RESET  = '\033[0m'

def ok(msg):   print(f'{GREEN}  ✓ {msg}{RESET}')
def err(msg):  print(f'{RED}  ✗ {msg}{RESET}')
def warn(msg): print(f'{YELLOW}  ⚠ {msg}{RESET}')
def info(msg): print(f'  → {msg}')
def head(msg): print(f'\n{BOLD}{msg}{RESET}')

def fmt_mb(path: Path) -> str:
    return f'{path.stat().st_size / (1024*1024):.2f} MB'

def fmt_kb(path: Path) -> str:
    return f'{path.stat().st_size / 1024:.0f} KB'

def run(cmd, cwd=None) -> int:
    print(f'\n$ {" ".join(str(c) for c in cmd)}')
    return subprocess.run(cmd, cwd=cwd or WORK_DIR).returncode

def is_excluded(path: Path) -> bool:
    """Retorna True se o caminho deve ser excluído do ZIP."""
    rel = str(path.relative_to(WORK_DIR))
    for pat in EXCLUDE_PATTERNS:
        if pat.endswith('/') and rel.startswith(pat):
            return True
        if path.match(pat):
            return True
    return False

# ─── Etapas ──────────────────────────────────────────────────────────────────
def step_execute_notebook():
    head('ETAPA 1 — Executando notebook')
    rc = run([
        'jupyter', 'nbconvert',
        '--to', 'notebook',
        '--execute',
        '--ExecutePreprocessor.timeout=3600',
        '--inplace',
        str(NOTEBOOK),
    ])
    if rc != 0:
        err(f'Execução falhou (exit code {rc}). Notebook com erro não é avaliado.')
        sys.exit(1)
    ok(f'Notebook executado  ({fmt_kb(NOTEBOOK)})')


def step_export_html(include_html: bool):
    if not include_html:
        warn('--no-html: exportação HTML pulada.')
        return
    head('ETAPA 2 — Exportando HTML')
    rc = run([
        'jupyter', 'nbconvert',
        '--to', 'html',
        str(NOTEBOOK),
        '--output', str(HTML_OUT),
    ])
    if rc != 0:
        err(f'Export HTML falhou (exit code {rc}).')
        sys.exit(1)
    ok(f'HTML gerado  ({fmt_kb(HTML_OUT)})')


def step_check_artifacts(include_html: bool) -> bool:
    head('ETAPA 3 — Verificando artefatos')
    failures = 0

    for label, path in [('main.ipynb', NOTEBOOK), ('main.html', HTML_OUT)]:
        if label == 'main.html' and not include_html:
            continue
        if path.exists():
            ok(f'{label}  ({fmt_kb(path)})')
        else:
            err(f'{label} NÃO encontrado!')
            failures += 1

    for fig in REQUIRED_FIGURES:
        p = FIGURES / fig
        ok(f'figures/{fig}') if p.exists() else warn(f'figures/{fig} ausente (gerado ao executar o notebook)')

    for res in REQUIRED_RESULTS:
        p = RESULTS / res
        ok(f'results/{res}') if p.exists() else warn(f'results/{res} ausente')

    if failures:
        err('Corrija as falhas antes de empacotar.')
        sys.exit(1)
    return True


def _collect_files(include_html: bool) -> list[tuple[Path, str]]:
    """Retorna lista de (caminho_absoluto, nome_no_zip) para incluir."""
    files = []

    # Núcleo obrigatório
    if NOTEBOOK.exists():
        files.append((NOTEBOOK, 'main.ipynb'))
    if include_html and HTML_OUT.exists():
        files.append((HTML_OUT, 'main.html'))

    # Figuras
    if FIGURES.exists():
        for p in sorted(FIGURES.iterdir()):
            if p.suffix in ('.pdf', '.png', '.svg') and not is_excluded(p):
                files.append((p, f'figures/{p.name}'))

    # Resultados (CSVs pequenos)
    if RESULTS.exists():
        for p in sorted(RESULTS.iterdir()):
            if p.suffix == '.csv' and not is_excluded(p):
                files.append((p, f'results/{p.name}'))

    # Código fonte (src/)
    src_dir = WORK_DIR / 'src'
    if src_dir.exists():
        for p in sorted(src_dir.rglob('*.py')):
            if not is_excluded(p):
                files.append((p, f'src/{p.name}'))

    # requirements.txt e README.md
    for fname in ('requirements.txt', 'README.md', 'CLAUDE.md'):
        p = WORK_DIR / fname
        if p.exists():
            files.append((p, fname))

    return files


def step_create_zip(include_html: bool) -> Path:
    head('ETAPA 4 — Criando ZIP')
    ENTREGAS.mkdir(parents=True, exist_ok=True)

    ts       = datetime.now().strftime('%Y-%m-%d')
    zip_name = f't03_clusterizacao-movielens_entrega_{ts}.zip'
    zip_path = ENTREGAS / zip_name

    # Remover ZIP anterior do mesmo dia se existir
    if zip_path.exists():
        zip_path.unlink()
        warn(f'ZIP anterior do dia removido: {zip_name}')

    files = _collect_files(include_html)
    total_raw = sum(p.stat().st_size for p, _ in files if p.exists())

    info(f'Arquivos a compactar: {len(files)}  '
         f'(tamanho bruto: {total_raw/1024/1024:.2f} MB)')

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as zf:
        for src, arcname in files:
            if src.exists():
                zf.write(src, arcname)
                info(f'  + {arcname}  ({src.stat().st_size/1024:.0f} KB)')
            else:
                warn(f'  ! {arcname} não encontrado — ignorado')

    zip_size_mb = zip_path.stat().st_size / (1024 * 1024)
    print()

    if zip_size_mb <= MAX_ZIP_MB:
        ok(f'ZIP criado: {zip_path.name}  ({zip_size_mb:.2f} MB  ≤  {MAX_ZIP_MB} MB ✓)')
    else:
        err(f'ZIP muito grande: {zip_size_mb:.2f} MB  >  {MAX_ZIP_MB} MB')
        print()
        _diagnose_zip(zip_path, zip_size_mb)
        sys.exit(1)

    return zip_path


def _diagnose_zip(zip_path: Path, size_mb: float):
    """Exibe os maiores arquivos no ZIP e sugere ações para reduzir o tamanho."""
    warn('Diagnóstico — maiores arquivos no ZIP:')
    with zipfile.ZipFile(zip_path) as zf:
        infos = sorted(zf.infolist(), key=lambda x: x.file_size, reverse=True)
        for zi in infos[:8]:
            print(f'    {zi.filename:<50}  {zi.file_size/1024:.0f} KB')

    print()
    warn('Sugestões para reduzir o tamanho:')
    if size_mb > 10:
        diff = size_mb - MAX_ZIP_MB
        print(f'    Precisa reduzir ~{diff:.1f} MB.')
    print('    1. Execute com --no-html para excluir o arquivo HTML (pode ser grande).')
    print('    2. Verifique se figuras .pdf estão com resolução excessiva.')
    print('    3. Limpe as saídas de células grandes antes de exportar:')
    print('       jupyter nbconvert --clear-output --inplace main.ipynb')
    print('       (atenção: isso remove as saídas do notebook — só faça se necessário)')


def step_checklist(zip_path: Path, include_html: bool):
    head('CHECKLIST DE SUBMISSÃO — T03 CPS833')
    items = [
        ('main.ipynb executado, todas as saídas visíveis',
         NOTEBOOK.exists()),
        ('main.html gerado via nbconvert',
         HTML_OUT.exists() if include_html else None),
        ('fig_svd-valores-singulares.pdf (obrigatório pelo professor)',
         (FIGURES / 'fig_svd-valores-singulares.pdf').exists()),
        ('fig_hierarquico-dendrograma.pdf presente',
         (FIGURES / 'fig_hierarquico-dendrograma.pdf').exists()),
        ('results/comparacao_metodos.csv presente',
         (RESULTS / 'comparacao_metodos.csv').exists()),
        (f'ZIP ≤ {MAX_ZIP_MB} MB criado em entregas/',
         zip_path.exists() and zip_path.stat().st_size / (1024*1024) <= MAX_ZIP_MB),
    ]
    for desc, status in items:
        if status is None:
            warn(f'{desc}  [pulado com --no-html]')
        elif status:
            ok(desc)
        else:
            err(desc)


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description='Gera e empacota entregáveis do T03 — CPS833 Data Mining'
    )
    parser.add_argument('--skip-execute', action='store_true',
                        help='Pula a re-execução do notebook')
    parser.add_argument('--zip-only', action='store_true',
                        help='Apenas cria o ZIP (pula execução e export HTML)')
    parser.add_argument('--no-html', action='store_true',
                        help='Exclui main.html do ZIP (economiza espaço)')
    args = parser.parse_args()

    include_html = not args.no_html

    print('\n' + '='*60)
    print('  generate_deliverables.py — T03 CPS833')
    print(f'  Diretório : {WORK_DIR}')
    print(f'  Limite ZIP: {MAX_ZIP_MB} MB')
    print('='*60)

    if not args.zip_only:
        if not args.skip_execute:
            step_execute_notebook()
        else:
            warn('--skip-execute: re-execução pulada.')
        step_export_html(include_html)

    step_check_artifacts(include_html)
    zip_path = step_create_zip(include_html)
    step_checklist(zip_path, include_html)

    print(f'\n{GREEN}{BOLD}Entregável pronto:{RESET} {zip_path}\n')


if __name__ == '__main__':
    main()
