#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Arquiva versões antigas dos relatórios, deixando no lugar só as versões atuais.

Uma versão é "atual" quando foi gravada pela última atualização completa (scripts/atualizar_tudo.sh), isto é, tem data de
modificação igual ou posterior ao início dessa execução (--desde, em segundos desde 1970).
Um arquivo é "versão antiga" quando:
  1. tem o mesmo nome de um relatório atual, mas não foi regravado (cópia velha em outra pasta); ou
  2. é variante datada ou de backup do nome de um relatório atual (por exemplo, nome_backup_20261128.docx,
     nome_v2.pdf, nome (1).pdf, nome_20261125_0648.pdf).
Arquivos que nenhuma rotina gera (documentos recebidos, leis, editais, PDFs de artigos) não são tocados.

Nada é apagado: os arquivos vão para backup_arquivos_desatualizados/arquivados_AAAAMMDD/versoes_antigas/, com o caminho
original, e um LEIA-ME.md lista cada um com o motivo. Arquivos versionados no Git são movidos com git mv.
Uso: .venv/bin/python scripts/arquivar_versoes_antigas.py --desde SEGUNDOS [--aplicar]
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = {".pdf", ".docx", ".odt", ".pptx", ".html", ".epub", ".xlsx", ".md", ".csv", ".json", ".png"}
PULAR = ("backup_arquivos_desatualizados", "archives", ".git", ".venv", "node_modules", "artigos", "artigos_por_eixo",
         "arquivos_traduzidos", "biblio_now", "revisao_sistematica/textos_completos", "logs_livro/img_cache", "logs_livro/artigos/txt_cache",
         "versao_final_congelada", "dados", "dissertacao_frotas/dados", "leis_e_normativas", "R", "logs_atualizacao_noturna",
         "logs_atualizacao_completa", "Metodologia de Pesquisa/exportacoes_capes", "Metodologia de Pesquisa/buscas",
         "Mestrado_2026_2028")
# extensões em que o nome repetido em pastas diferentes é comum e legítimo (dados de entrada, figuras de pacotes)
SO_VARIANTE = {".json", ".csv", ".md", ".png"}
VARIANTE = re.compile(r"^(?P<base>.+?)(?:[ _-]+(?:backup|bkp|antigo|old|copia|cópia|anterior)(?:[ _-]?\d[\d_-]*)?|[ _-]v\d+|[ _-]\d{8}(?:[ _-]\d{4,6})?| \(\d+\))$", re.I)


def arquivos():
    for dp, dn, fn in os.walk(ROOT):
        rel = Path(dp).relative_to(ROOT).as_posix()
        if rel != "." and (rel.startswith(PULAR) or any(part.startswith(".") for part in Path(rel).parts)):
            dn[:] = []
            continue
        for f in fn:
            p = Path(dp) / f
            if p.suffix.lower() in EXT and not p.is_symlink() and p.is_file():
                yield p


def rastreados() -> set:
    r = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True)
    return {x for x in r.stdout.decode("utf-8", "ignore").split("\0") if x}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=float, required=True)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args()
    todos = list(arquivos())
    atuais = [p for p in todos if p.stat().st_mtime >= a.desde]
    nomes_atuais = defaultdict(list)
    for p in atuais:
        nomes_atuais[p.name.lower()].append(p)
    bases_atuais = {}
    for p in sorted(atuais, key=lambda x: x.suffix.lower() != ".pdf"):      # prefere PDF quando há várias extensões
        bases_atuais.setdefault(p.stem.lower(), p)
    mesma_ext = {(p.stem.lower(), p.suffix.lower()): p for p in atuais}
    mover = []
    for p in todos:
        if p.stat().st_mtime >= a.desde:
            continue
        ext = p.suffix.lower()
        if ext not in SO_VARIANTE and p.name.lower() in nomes_atuais:
            mover.append((p, f"cópia antiga de {nomes_atuais[p.name.lower()][0].relative_to(ROOT).as_posix()}"))
            continue
        m = VARIANTE.match(p.stem)
        if m and m.group("base").lower() in bases_atuais and ext not in {".json", ".csv"}:
            ref = mesma_ext.get((m.group("base").lower(), ext)) or bases_atuais[m.group("base").lower()]
            mover.append((p, f"versão anterior de {ref.relative_to(ROOT).as_posix()}"))
    dest = ROOT / "backup_arquivos_desatualizados" / f"arquivados_{date.today():%Y%m%d}" / "versoes_antigas"
    git = rastreados()
    tam = sum(p.stat().st_size for p, _ in mover)
    print(f"{len(atuais)} arquivos atuais (gravados desde {datetime.fromtimestamp(a.desde):%d/%m/%Y %H:%M}); "
          f"{len(mover)} versões antigas ({tam / 1e6:.1f} MB) {'movidas' if a.aplicar else 'a mover (simulação)'}")
    por_pasta = defaultdict(int)
    for p, _ in mover:
        por_pasta[p.parent.relative_to(ROOT).as_posix()] += 1
    for k, v in sorted(por_pasta.items(), key=lambda x: -x[1]):
        print(f"  {v:4d}  {k}")
    if not a.aplicar:
        for p, motivo in mover[:400]:
            print("   -", p.relative_to(ROOT).as_posix(), "|", motivo)
        return
    linhas = ["# Versões antigas arquivadas", "", f"Arquivadas por `scripts/arquivar_versoes_antigas.py` em {date.today():%d/%m/%Y}. "
              f"Versão atual é a gravada desde {datetime.fromtimestamp(a.desde):%d/%m/%Y %H:%M}, na atualização completa.", "",
              "| Caminho original | Motivo | Data do arquivo |", "|---|---|---|"]
    for p, motivo in mover:
        rel = p.relative_to(ROOT).as_posix()
        alvo = dest / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        mtime = datetime.fromtimestamp(p.stat().st_mtime)
        if rel in git:
            subprocess.run(["git", "mv", "-k", rel, str(alvo.relative_to(ROOT))], cwd=ROOT, check=False)
        if p.exists():
            os.replace(p, alvo)
        linhas.append(f"| `{rel}` | {motivo} | {mtime:%d/%m/%Y %H:%M} |")
    (dest / "LEIA-ME.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Lista em {(dest / 'LEIA-ME.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
