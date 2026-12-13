#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atualiza o artigo da PBS (artigo_pbs_prescritiva_xai_governanca.docx):
- Inclui Wazlawick como 4º pilar metodológico (Quadripartite)
- Atualiza números PRISMA para o corpus atual (cutoff 2026-11-25)
- Adiciona referência [28] Wazlawick
Gera DOCX atualizado e converte para PDF via LibreOffice.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import docx
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "Metodologia de Pesquisa" / "artigo_pbs_prescritiva_xai_governanca.docx"
PRISMA = ROOT / "revisao_sistematica" / "resultados_prisma.json"


def _p(doc, idx: int) -> str:
    return doc.paragraphs[idx].text


def _set_text(paragraph, new_text: str):
    """Substitui o texto de um parágrafo preservando o estilo do primeiro run."""
    if not paragraph.runs:
        paragraph.text = new_text
        return
    paragraph.runs[0].text = new_text
    for r in paragraph.runs[1:]:
        r.text = ""


def main():
    d = json.loads(PRISMA.read_text(encoding="utf-8"))
    inc = d["n_incluidos"]
    inc_d = d["incluidos"]
    ident = sum(d["identificados"].values())
    bases_id = sum(v for k, v in d["identificados"].items() if k.startswith("bases|"))
    outros_id = ident - bases_id
    unicos = d["unicos"]["bases"] + d["unicos"]["outros"]
    textos = d.get("textos_buscados", 0)
    sb = d["snowball_identificados"]
    sb_total = sum(sb.values())

    doc = docx.Document(str(ART))

    # ---- 1. Heading 2.1: incluir Wazlawick ----
    _set_text(doc.paragraphs[13],
              "2.1 Comparação entre Gil, Volpato, Ferenhof e Wazlawick")

    # ---- 2. Novo parágrafo Wazlawick após P16 (Ferenhof) ----
    # Localiza o parágrafo de Ferenhof (contém "SystematicSearchFlow")
    idx_ferenhof = None
    for i, p in enumerate(doc.paragraphs):
        if "SystematicSearchFlow" in p.text and "quatro fases e oito atividades" in p.text:
            idx_ferenhof = i
            break
    waz_text = (
        "Raul Sidnei Wazlawick [28] complementa os três pilares anteriores com a metodologia "
        "específica de pesquisa em Ciência da Computação. Sua contribuição estrutura o projeto de "
        "pesquisa (problema, hipóteses, objetivos e justificativa), exige revisão bibliográfica "
        "sistemática como fundamentação teórica obrigatória, orienta a formulação de hipóteses "
        "falseáveis e seu teste empírico via experimentação computacional, recomenda validação por "
        "métricas padronizadas e comparação com baselines, e vincula a publicação a veículos "
        "Qualis-CC (periódicos e eventos A/B/C indexados no JCR/CiteSeer e patrocinados por "
        "IEEE/ACM/IFIP/SIAM). Wazlawick responde “a contribuição é original, relevante, útil, "
        "correta e publicável na área de Computação?”, assegurando conformidade com as exigências "
        "da CAPES/CNPq para programas stricto sensu em CC."
    )
    if idx_ferenhof is not None:
        new_p = doc.paragraphs[idx_ferenhof].insert_paragraph_before(waz_text)
        # copia estilo do parágrafo de Ferenhof
        new_p.style = doc.paragraphs[idx_ferenhof].style

    # ---- 3. P17: três -> quatro abordagens ----
    for p in doc.paragraphs:
        if p.text.startswith("As três abordagens não são equivalentes"):
            _set_text(p,
                "As quatro abordagens não são equivalentes nem concorrentes. Gil fornece o quadro "
                "geral de classificação e procedimentos; Volpato fornece a arquitetura lógica e o "
                "rigor do argumento; Ferenhof e Fernandes fornecem o fluxo operacional para localizar "
                "e sistematizar literatura; Wazlawick fornece os requisitos específicos da área de "
                "Computação (experimentação, métricas, Qualis-CC e integridade editorial). PRISMA "
                "2020 atua como padrão complementar de reporte do fluxo, enquanto a validação humana "
                "preserva o controle metodológico das decisões.")
            break

    # ---- 4. Figura 1 caption: Tripartite -> Quadripartite ----
    for p in doc.paragraphs:
        if "Articulação Metodológica Tripartite" in p.text:
            _set_text(p,
                "Figura 1 – Articulação Metodológica Quadripartite na Dissertação: Delineamento "
                "(Gil), Lógica Dedutiva (Volpato), Revisão SSF com IA (Ferenhof) e Metodologia de "
                "Pesquisa em Ciência da Computação (Wazlawick).")
            break

    # ---- 5. Tabela 0: adicionar coluna Wazlawick ----
    t0 = doc.tables[0]
    # adiciona uma coluna
    t0.add_column(Pt(0.1))
    waz_col = len(t0.columns) - 1
    waz_rows = [
        "Wazlawick / Metodologia CC",
        "Requisitos de projeto, experimentação, validação e publicação em CC",
        "A contribuição é original, relevante, útil e correta?",
        "Hipóteses, experimentação computacional, métricas e Qualis-CC",
        "Projeto, revisão, teste empírico, métricas, baseline e integridade",
        "Foco em CC; requer complemento de Gil e Volpato",
        "Contribuição publicável e conforme CAPES/CNPq",
    ]
    for ri, val in enumerate(waz_rows):
        t0.cell(ri, waz_col).text = val

    # ---- 6. Resumo (P2): atualizar números ----
    for p in doc.paragraphs:
        if p.text.startswith("Resumo. Este artigo apresenta"):
            txt = p.text
            txt = txt.replace("5.198 registros", f"{ident} registros")
            txt = txt.replace("Foram identificados 5.198", f"Foram identificados {ident}")
            txt = txt.replace("incluídos 274 estudos", f"incluídos {inc} estudos")
            _set_text(p, txt)
            break

    # ---- 7. P51: fluxo de seleção ----
    for p in doc.paragraphs:
        if p.text.startswith("A busca identificou 5.198 registros"):
            _set_text(p,
                f"A busca identificou {ident} registros. Desse total, {bases_id} vieram de bases de "
                f"dados e {outros_id} de outros métodos. Após remoção de duplicidades dentro e entre "
                f"grupos, restaram {unicos} registros únicos. A triagem de critérios objetivos e a "
                f"triagem por título e resumo reduziram o conjunto, e foram buscados {textos} textos "
                f"completos. O snowballing identificou {sb_total} novos registros "
                f"({sb.get('Snowballing regressivo', 0)} regressivos e "
                f"{sb.get('Snowballing progressivo', 0)} progressivos). Ao final, {inc} estudos "
                f"compunham a revisão: {inc_d.get('bases', 0)} de bases, {inc_d.get('outros', 0)} de "
                f"outros métodos e {inc_d.get('snowballing', 0)} de snowballing.")
            break

    # ---- 8. Figura 3 caption ----
    for p in doc.paragraphs:
        if "Funil Metodológico de Seleção" in p.text:
            _set_text(p,
                f"Figura 3 – Funil Metodológico de Seleção e Exclusão de Artigos: Rastreabilidade das "
                f"Causas de Descarte e Inclusão (dos {ident} brutos aos {inc} estudos finais).")
            break

    # ---- 9. Limitações (P86, P87) e conclusão (P121): 274 -> inc ----
    for p in doc.paragraphs:
        if "Zero das 274 inclusões" in p.text:
            _set_text(p, p.text.replace("Zero das 274 inclusões", f"Zero das {inc} inclusões"))
        if "Esta revisão sistemática identificou 274 estudos" in p.text:
            _set_text(p, p.text.replace("identificou 274 estudos", f"identificou {inc} estudos"))

    # ---- 10. Tabela 3 (fluxo PRISMA): atualizar números ----
    t3 = doc.tables[3]
    updates = {
        "Registros identificados": str(ident),
        "Registros únicos": str(unicos),
        "Textos completos buscados": str(textos),
        "Incluídos por snowballing": str(inc_d.get("snowballing", 0)),
        "Incluídos da busca principal": str(inc_d.get("bases", 0) + inc_d.get("outros", 0)),
        "Total incluído": str(inc),
    }
    for row in t3.rows:
        label = row.cells[0].text.strip()
        if label in updates:
            row.cells[1].text = updates[label]

    # ---- 11. Referência [28] Wazlawick ----
    # localiza a última referência [27]
    last_ref_idx = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().startswith("[27]"):
            last_ref_idx = i
    if last_ref_idx is not None:
        ref = doc.paragraphs[last_ref_idx].insert_paragraph_before(
            "[28] Wazlawick, R.S. Metodologia de Pesquisa em Ciência da Computação. Rio de Janeiro: "
            "Campus/Elsevier, 2017. ISBN 9788535286311.")
        ref.style = doc.paragraphs[last_ref_idx].style

    doc.save(str(ART))
    print(f"✓ DOCX atualizado: {ART}")

    # ---- 12. Converter para PDF via LibreOffice ----
    outdir = ART.parent
    subprocess.run(
        ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(ART)],
        check=True, capture_output=True, timeout=180,
    )
    pdf = outdir / (ART.stem + ".pdf")
    print(f"✓ PDF gerado: {pdf} ({pdf.stat().st_size/1024:.1f} kB)")


if __name__ == "__main__":
    main()