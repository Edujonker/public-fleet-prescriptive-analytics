#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adiciona ao artigo da PBS o Apêndice A (endereço do GitHub e trechos do código).

Os trechos são extraídos dos arquivos-fonte por intervalo de linhas, no momento
da execução, para que o apêndice reflita o código realmente versionado.
Idempotente: se o apêndice já existir, o script não duplica.
Faz backup do .docx antes de gravar e converte para PDF com o LibreOffice.

Uso: .venv/bin/python scripts/adicionar_apendice_codigo_pbs.py
"""
from __future__ import annotations
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import docx
from docx.enum.text import WD_BREAK
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "Metodologia de Pesquisa" / "artigo_pbs_prescritiva_xai_governanca.docx"
REPO_URL = "https://github.com/Edujonker/public-fleet-prescriptive-analytics"
MARCADOR = "Apêndice A"

# (legenda, arquivo, linha inicial, linha final, comentário)
TRECHOS = [
    ("Critérios de inclusão CI1–CI4 como expressões regulares",
     "scripts/rsl_prisma.py", 109, 131,
     "Cada critério do protocolo (seção 3.1) é um conjunto de padrões aplicados a título, resumo e palavras-chave."),
    ("Normalização de DOI e título para deduplicação",
     "scripts/rsl_prisma.py", 135, 144,
     "A chave de comparação usa o DOI normalizado e, na falta dele, o título sem acentos e pontuação."),
    ("Deduplicação entre bases e outros métodos",
     "scripts/rsl_prisma.py", 489, 527,
     "Registros de bases são processados primeiro; duplicatas herdam campos ausentes e ficam registradas em 03_duplicatas.csv."),
    ("Critérios objetivos CO2–CO4 (idioma, período e tipo de documento)",
     "scripts/rsl_prisma.py", 529, 569,
     "Cada exclusão grava o motivo no log, o que torna o funil PRISMA auditável."),
    ("Triagem por título, resumo e palavras-chave",
     "scripts/rsl_prisma.py", 571, 606,
     "Um registro segue para o texto completo quando atende CI1 e CI2 e também CI3 ou CI4."),
]


def _mono(par, texto: str, tam: float = 7.5):
    run = par.add_run(texto)
    run.font.name = "Courier New"
    run.font.size = Pt(tam)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.space_before = Pt(0)
    return run


def _trecho(arquivo: str, ini: int, fim: int) -> str:
    linhas = (ROOT / arquivo).read_text(encoding="utf-8").splitlines()
    return "\n".join(linhas[ini - 1:fim])


def main():
    d = docx.Document(str(ART))
    if any(MARCADOR in p.text for p in d.paragraphs):
        print("Apêndice já presente; nada a fazer.")
        return

    bak = ART.with_name(f"{ART.stem}_backup_{datetime.now():%Y%m%d_%H%M}.docx")
    shutil.copy2(ART, bak)
    print("Backup:", bak.name)

    d.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    d.add_heading("Apêndice A – Código-fonte e disponibilidade", level=1)
    d.add_paragraph(
        "O código do sistema, os scripts de análise, os testes e os resultados estão disponíveis no repositório "
        f"público do projeto: {REPO_URL}. Os trechos abaixo foram extraídos dos arquivos indicados e mostram a "
        "parte da PBS que automatiza critérios, deduplicação e triagem. Chaves de API e credenciais não são "
        "versionadas; os scripts as leem de variáveis de ambiente (por exemplo, OPENALEX_API_KEY).")

    for i, (leg, arq, ini, fim, com) in enumerate(TRECHOS, 1):
        d.add_heading(f"Listagem A.{i} – {leg}", level=2)
        d.add_paragraph(f"{com} Fonte: {arq}, linhas {ini} a {fim}.")
        for linha in _trecho(arq, ini, fim).splitlines():
            _mono(d.add_paragraph(), linha if linha else " ")

    d.save(str(ART))
    print("Salvo:", ART.name)
    subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf",
                    "--outdir", str(ART.parent), str(ART)], check=True)


if __name__ == "__main__":
    main()
