#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corrige a autoria do projeto: um nome que não é o do autor ("Eduardo Henrique dos Santos") aparecia em scripts, JSONs de
resultado, README, LICENSE, CITATION.cff e textos do SIC, sozinho ou misturado ao nome correto. O autor é
Eduardo Lopes Jonker (commits do repositório e documentos oficiais do PPGCAP/UDESC).

Não altera backups, archives/, versao_final_congelada/, .git nem textos de terceiros. Uso: .venv/bin/python scripts/corrigir_autoria.py
"""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTOR = "Eduardo Lopes Jonker"
PULAR = ("./scripts/corrigir_autoria.py", "./.git", "./.venv", "./backup_", "./archives", "./versao_final_congelada", "./artigos", "./artigos_por_eixo",
         "./arquivos_traduzidos", "./biblio_now/repositorio", "./node_modules", "./logs_livro/artigos/txt_cache", "./revisao_sistematica/textos_completos")
EXT = (".py", ".json", ".md", ".tex", ".html", ".txt", ".yaml", ".yml", ".cff", ".csv", ".sh", ".bib", "")
ERRADO = "Eduardo " + "Henrique dos Santos"      # montado por partes para o script não se corrigir
TROCAS = [
    (rf"Eduardo Lopes Jonker \({ERRADO}\)", AUTOR),
    (rf"{ERRADO} \(Eduardo Lopes Jonker\)", AUTOR),
    (rf"{ERRADO} Lopes Jonker", AUTOR),
    (ERRADO, AUTOR),
]


def main():
    total, arquivos = 0, []
    for dp, dn, fn in os.walk("."):
        if dp.startswith(PULAR[1:]):
            dn[:] = []
            continue
        for f in fn:
            p = Path(dp) / f
            if p.as_posix() == PULAR[0][2:] or ("./" + p.as_posix()).startswith(PULAR[0]):
                continue
            if p.suffix not in EXT or p.stat().st_size > 20_000_000 or (p.suffix == "" and f != "LICENSE"):
                continue
            try:
                t = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if "Eduardo Henrique" not in t:
                continue
            n0, novo = 0, t
            for a, b in TROCAS:
                novo, k = re.subn(a, b, novo)
                n0 += k
            if f == "CITATION.cff":
                novo = re.sub(r'given-names:\s*"Eduardo Henrique"', 'given-names: "Eduardo"', novo)
                novo = re.sub(r'family-names:\s*"[^"]*dos Santos[^"]*"', 'family-names: "Lopes Jonker"', novo)
            if novo != t:
                p.write_text(novo, encoding="utf-8")
                total += n0 or 1
                arquivos.append(p.as_posix())
    print(f"{total} ocorrências corrigidas em {len(arquivos)} arquivos")
    for a in arquivos:
        print("  ", a)


if __name__ == "__main__":
    main()
