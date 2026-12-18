#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera resumo.pdf: uma ficha de até duas páginas para cada artigo traduzido, organizada pelos eixos temáticos.

Cada ficha é um resumo extrativo automático: identificação do artigo, resumo, seções, e as frases mais
representativas de objetivo, método, resultados, conclusão e limitações, todas tiradas do texto traduzido
(arquivos_traduzidos/pdf/), mais a ligação com a pesquisa e os caminhos das cópias. O limite de duas páginas
é conferido no PDF gerado: a ficha que passar é encurtada e refeita.

Entradas: arquivos_traduzidos/manifesto.json, arquivos_traduzidos/pdf/, logs_livro/artigos/analise.json (metadados e eixo).
Saída:    resumo.pdf na raiz do projeto (fora do Git: contém trechos de textos de terceiros).

Uso: .venv/bin/python traducao/gerar_resumo.py [--eixo 04] [--limite N]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import defaultdict
from datetime import date
from multiprocessing import Pool
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
sys.path.insert(0, str(RAIZ / "scripts"))
SAIDA = RAIZ / "resumo.pdf"
TRAD = RAIZ / "arquivos_traduzidos"
e = html.escape

LIM = dict(resumo=230, objetivo=70, metodo=130, resultados=150, conclusao=120, limitacoes=70)  # palavras por campo
SECOES = [
    ("resumo", r"^(resumo|abstract|sum[aá]rio executivo)\b"),
    ("intro", r"^(\d+[.\s]*)?(introdu[cç][aã]o|contexto|motiva[cç][aã]o)\b"),
    ("relacionados", r"^(\d+[.\s]*)?(trabalhos relacionados|revis[aã]o (da|de) literatura|estado da arte|referencial)"),
    ("metodo", r"^(\d+[.\s]*)?(metodologia|m[eé]todos?|materiais e m[eé]todos|abordagem proposta|m[eé]todo proposto|framework proposto|arquitetura proposta|procedimentos?|desenho (da pesquisa|do estudo)|configura[cç][aã]o experimental)"),
    ("resultados", r"^(\d+[.\s]*)?(resultados|avalia[cç][aã]o|experimentos?|an[aá]lise dos resultados|resultados e discuss[aã]o|desempenho)"),
    ("discussao", r"^(\d+[.\s]*)?(discuss[aã]o|implica[cç][oõ]es)"),
    ("conclusao", r"^(\d+[.\s]*)?(conclus[aã]o|conclus[oõ]es|considera[cç][oõ]es finais|observa[cç][oõ]es finais|trabalhos? futuros?)"),
    ("referencias", r"^(\d+[.\s]*)?(refer[eê]ncias|bibliografia)\b"),
]
P_OBJ = re.compile(r"\b(objetivo|prop[oõ]e|propomos|propor|este (artigo|estudo|trabalho|documento)|neste (artigo|estudo|trabalho)|o presente (artigo|estudo|trabalho)|investiga|examina|analisa)\b", re.I)
P_MET = re.compile(r"\b(utiliz|aplic|empreg|adot|base(ad|ia)|conjunto de dados|dados de|modelo|algoritmo|framework|arquitetura|experiment|simula|entrevista|question[aá]rio|revis[aã]o sistem)", re.I)
P_RES = re.compile(r"(\d+[.,]?\d*\s*%|\b(acur[aá]cia|precis[aã]o|revoca[cç][aã]o|F1|AUC|RMSE|MAE|R2|R²|redu[cç][aã]o|aumento|melhor|superou|supera|alcan[cç]ou|obteve|demonstr|mostr|indic)\w*)", re.I)
P_LIM = re.compile(r"\blimita[cç][aã]o|\blimita[cç][oõ]es|\blimitad|\btrabalhos? futuros?\b|\bpesquisas? futuras?\b", re.I)


def frases(t: str) -> list[str]:
    t = re.sub(r"\s+", " ", t).strip()
    return [f.strip() for f in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú0-9\"(])", t) if len(f.strip()) > 25]


def cortar(fs: list[str], max_pal: int) -> str:
    out, n = [], 0
    for f in fs:
        w = len(f.split())
        if n + w > max_pal:
            if not out:
                out.append(" ".join(f.split()[:max_pal]) + " […]")
            break
        out.append(f); n += w
    return " ".join(out)


def ler_traducao(pdf: Path) -> dict:
    """Lê o PDF traduzido em blocos e separa por seção."""
    import pymupdf
    doc = pymupdf.open(pdf)
    blocos = []
    for pg in doc:
        for b in pg.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            linhas, tam = [], 0.0
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"])
                if l["spans"]:
                    tam = max(tam, max(s["size"] for s in l["spans"]))
                if linhas and re.search(r"[\u2010-]$", linhas[-1]) and t[:1].islower():
                    linhas[-1] = linhas[-1][:-1] + t
                else:
                    linhas.append(t)
            txt = re.sub(r"\s+", " ", " ".join(linhas)).strip()
            if not txt or txt.startswith("Tradução automática para o português") or re.match(r"^página \d+ do original$", txt) \
                    or txt.startswith("Tradução automática, não revisada"):
                continue
            blocos.append((tam, txt))
    titulo = next((t for s, t in blocos if s >= 14 and len(t) < 260), "")
    sec, atual, cabecalhos, kws = defaultdict(list), "inicio", [], ""
    for s, t in blocos:
        rotulo = None
        curto = len(t) < 110
        if curto:
            for nome, rx in SECOES:
                if re.match(rx, t, re.I):
                    rotulo = nome; break
        if s >= 11.5 or (rotulo and curto):
            if s >= 11.5 and not rotulo:
                for nome, rx in SECOES:
                    if re.match(rx, t, re.I):
                        rotulo = nome; break
            if len(cabecalhos) < 40 and 3 < len(t) < 120:
                cabecalhos.append(t)
            if rotulo:
                atual = rotulo
            continue
        m = re.match(r"^(resumo|abstract)\s*[:.\-—–]?\s*(.{120,})", t, re.I)   # "Resumo" no início do parágrafo
        if m and not sec["resumo"]:
            sec["resumo"].append(m.group(2)); continue
        if re.match(r"^(palavras[- ]chave|palavras-chaves|termos de [ií]ndice)\s*[:.\-—–]", t, re.I):
            kws = re.sub(r"^[^:.\-—–]+[:.\-—–]\s*", "", t)[:240]; continue
        if atual == "referencias":
            continue
        sec[atual].append(t)
    corpo = [t for k, v in sec.items() if k != "referencias" for t in v]
    return dict(titulo=titulo, secoes={k: " ".join(v) for k, v in sec.items()}, cabecalhos=cabecalhos, kws=kws, n_paginas=doc.page_count,
                texto=" ".join(corpo))


def resumir(d: dict, escala: float = 1.0) -> dict:
    S = d["secoes"]
    L = {k: max(25, int(v * escala)) for k, v in LIM.items()}
    todas = frases(d["texto"])
    # resumo: seção "Resumo"; senão, o primeiro parágrafo longo antes da introdução
    res = S.get("resumo") or ""
    if not res:
        cand = [t for t in re.split(r"(?<=[.!?])\s{2,}", S.get("inicio", "")) if len(t) > 400]
        res = cand[0] if cand else " ".join(frases(S.get("inicio", ""))[:6])
    inicio = frases(S.get("resumo", "") + " " + S.get("inicio", "") + " " + S.get("intro", ""))
    objetivo = [f for f in inicio if P_OBJ.search(f)][:3]
    met_src = frases(S.get("metodo", "")) or [f for f in todas if P_MET.search(f)]
    metodo = met_src[:4]
    res_src = frases(S.get("resultados", "") + " " + S.get("discussao", "")) or todas
    resultados = [f for f in res_src if P_RES.search(f)][:5] or res_src[:3]
    conc_src = frases(S.get("conclusao", ""))
    conclusao = conc_src[:4] if conc_src else todas[-3:]
    limit = [f for f in todas if P_LIM.search(f)][:3]
    return dict(resumo=cortar(frases(res), L["resumo"]), objetivo=cortar(objetivo, L["objetivo"]), metodo=cortar(metodo, L["metodo"]),
                resultados=cortar(resultados, L["resultados"]), conclusao=cortar(conclusao, L["conclusao"]), limitacoes=cortar(limit, L["limitacoes"]),
                fonte_conclusao="seção de conclusão" if conc_src else "frases finais do texto",
                fonte_metodo="seção de método" if S.get("metodo") else "frases do texto que descrevem procedimento")


def _ler(arg):
    chave, saida = arg
    try:
        return chave, ler_traducao(RAIZ / saida), None
    except Exception as ex:
        return chave, None, f"{type(ex).__name__}: {ex}"


CSS = """
@page { size: A4; margin: 16mm 16mm 15mm 16mm;
  @bottom-center { content: "Resumo extrativo automático · p. " counter(page) " de " counter(pages); font: 7.5pt 'DejaVu Sans', sans-serif; color: #777; }
  @top-right { content: string(eixo); font: italic 7.5pt 'DejaVu Sans', sans-serif; color: #777; } }
html { font-family: 'Liberation Serif', 'DejaVu Serif', serif; font-size: 9.6pt; line-height: 1.34; color: #111; }
h1.eixo { string-set: eixo content(); page-break-before: always; font-size: 18pt; color: #0b3a6e; border-bottom: 2px solid #0b3a6e; padding-bottom: 3pt; }
section.ficha { page-break-before: always; } h2 { font-size: 12.5pt; color: #0b3a6e; margin: 0 0 3pt; line-height: 1.2; }
.orig { font-size: 8.6pt; color: #444; margin: 0 0 4pt; } table.meta { width: 100%; border-collapse: collapse; font-size: 8pt; margin: 3pt 0 6pt; }
table.meta td { border-bottom: 0.4pt solid #ccd; padding: 1.5pt 3pt; vertical-align: top; } table.meta td:first-child { width: 22%; color: #555; }
h3 { font-size: 9.8pt; color: #17406f; margin: 6pt 0 1.5pt; } p { margin: 0 0 3pt; text-align: justify; hyphens: auto; }
.secs { font-size: 8pt; color: #444; } .vazio { color: #888; font-style: italic; } .ponte { background: #eef5fc; border-left: 3pt solid #0b4a8f; padding: 3pt 6pt; margin-top: 6pt; font-size: 8.8pt; }
.capa { text-align: center; padding-top: 60mm; } .capa h1 { font-size: 24pt; color: #0b3a6e; } .capa p { text-align: center; }
.intro p { font-size: 9.6pt; } .toc a { color: #0b3a6e; text-decoration: none; } .toc a::after { content: leader('.') target-counter(attr(href), page); }
.toc li { list-style: none; margin: 0 0 2pt; } .alerta { border: 1px solid #c98a00; background: #fff7e0; padding: 5pt 8pt; margin: 6pt 0; }
"""


def ficha_html(i: int, info: dict, d: dict, r: dict, crit: bool) -> str:
    import artigos_lexico as L
    import gerar_relatorio_artigos as G
    a = info["meta"]
    tit_pt = d["titulo"] or a.get("titulo") or Path(info["chave"]).stem
    meta = [("Título original", a.get("titulo") or "—"), ("Autoria e ano", f"{G.autor_curto(a.get('autores'), a.get('arquivo', ''))} ({a.get('ano') or 's.d.'})"),
            ("Veículo", a.get("veiculo") or "não informado"), ("DOI", a.get("doi") or a.get("doi_texto") or "—"),
            ("Eixo e domínio", f"{G.nome_eixo(a['eixo'])[1]} · {a.get('dominio') or '—'}"), ("Métodos detectados", ", ".join(a.get("metodos") or []) or "—"),
            ("Relevância para a pesquisa", f"{a.get('relevancia', '—')}/5 (heurística)"), ("Original", info["chave"]),
            ("Tradução", f"{info['saida']} · {info.get('saida_epub', '')}"), ("Páginas", f"{a.get('paginas', '—')} no original")]
    campo = lambda rot, t, nota="": f"<h3>{rot}{(' <span class=\"secs\">(' + e(nota) + ')</span>') if nota else ''}</h3>" + (f"<p>{e(t)}</p>" if t else '<p class="vazio">Não identificado automaticamente no texto.</p>')
    secs = " · ".join(e(h) for h in d["cabecalhos"][:14]) or "não identificadas"
    ponte = G.conexao(a) + (" Há leitura crítica deste artigo no relatorioartigos.pdf." if crit else "")
    return (f'<section class="ficha" id="f{i}"><h2>{i}. {e(tit_pt)}</h2><table class="meta">' + "".join(f"<tr><td>{e(k)}</td><td>{e(str(v))}</td></tr>" for k, v in meta) + "</table>"
            + campo("Resumo do artigo", r["resumo"]) + (f'<p class="secs"><strong>Palavras-chave:</strong> {e(d["kws"])}</p>' if d["kws"] else "")
            + campo("Objetivo", r["objetivo"]) + campo("Método", r["metodo"], r["fonte_metodo"]) + campo("Resultados", r["resultados"])
            + campo("Conclusão", r["conclusao"], r["fonte_conclusao"]) + campo("Limitações relatadas", r["limitacoes"])
            + f'<p class="secs"><strong>Seções do artigo:</strong> {secs}</p><div class="ponte"><strong>Ligação com a pesquisa.</strong> {e(ponte)}</div></section>')


def montar(grupos, dados, resumos, crits, ordem_eixos):
    import artigos_lexico as L
    H = [f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Resumos dos artigos traduzidos</title><style>{CSS}</style></head><body>',
         f'<div class="capa"><h1>Resumos dos artigos traduzidos</h1><p>Uma ficha de até duas páginas por artigo, organizada por eixo temático</p>'
         f'<p>{sum(len(v) for v in grupos.values())} artigos · gerado em {date.today():%d/%m/%Y}</p><p>Eduardo Lopes Jonker · PPGCAP/UDESC</p></div>',
         '<section class="intro" style="page-break-before: always"><h2>Como ler estas fichas</h2>'
         '<p>Cada ficha é um <strong>resumo extrativo automático</strong>: os campos reúnem frases tiradas do próprio artigo, já traduzido para o português por máquina. '
         'Nenhuma frase foi escrita ou interpretada por pessoa. Os campos são localizados por títulos de seção (Introdução, Metodologia, Resultados, Conclusão) e por expressões típicas '
         '("este estudo propõe", "limitações", resultados com números). Quando o artigo não tem uma seção reconhecível, a ficha indica de onde veio o trecho ou informa que não o encontrou.</p>'
         '<div class="alerta"><strong>Limites.</strong> A tradução é automática e não revisada, e a seleção de frases pode perder o contexto. Os eixos, os métodos detectados e a relevância vêm de classificação '
         'por palavras-chave. Para citar, conferir sempre o original. As leituras críticas, feitas com análise dirigida, estão no relatorioartigos.pdf.</div>'
         '<h3>Sumário</h3><ul class="toc">' + "".join(f'<li><a href="#e{k}">{e(L.EIXOS[[p[0][:2] for p in L.EIXOS].index(k)][1])} ({len(grupos[k])})</a></li>' for k in ordem_eixos if grupos.get(k)) + "</ul></section>"]
    for k in ordem_eixos:
        if not grupos.get(k):
            continue
        pasta, tit, desc = next(x for x in L.EIXOS if x[0].startswith(k))
        H.append(f'<h1 class="eixo" id="e{k}">Eixo {k}: {e(tit)}</h1><p>{e(desc)}</p><p class="secs">{len(grupos[k])} artigos, ordenados por relevância para a pesquisa e ano.</p>')
        for i, info in grupos[k]:
            H.append(ficha_html(i, info, dados[info["chave"]], resumos[info["chave"]], info["meta"]["arquivo"] in crits))
    import uso_etico_ia
    H.append(uso_etico_ia.html("h1").replace("<h1>", '<h1 class="eixo">', 1))
    return "".join(H) + "</body></html>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eixo", help="gera só um eixo (01 a 11), para teste")
    ap.add_argument("--limite", type=int)
    ap.add_argument("--saida", default=str(SAIDA))
    a = ap.parse_args()
    import weasyprint
    import artigos_lexico as L
    from artigos_criticas import CRITICAS
    man = json.loads((TRAD / "manifesto.json").read_text(encoding="utf-8"))
    meta = {x["arquivo"]: x for x in json.loads((RAIZ / "logs_livro/artigos/analise.json").read_text(encoding="utf-8"))["artigos"]}
    vistos, itens = set(), []
    for chave, reg in sorted(man.items()):
        if reg.get("status") != "traduzido" or not reg.get("saida") or reg["saida"] in vistos or not (RAIZ / reg["saida"]).exists():
            continue
        vistos.add(reg["saida"])
        m = meta.get(Path(chave).name) or dict(arquivo=Path(chave).name, eixo="11", relevancia=1)
        itens.append(dict(chave=chave, saida=reg["saida"], saida_epub=reg.get("saida_epub", ""), meta=m))
    if a.eixo:
        itens = [x for x in itens if x["meta"]["eixo"] == a.eixo]
    ano = lambda x: int(x["meta"]["ano"]) if str(x["meta"].get("ano")).isdigit() else 0
    itens.sort(key=lambda x: (x["meta"]["eixo"], -x["meta"].get("relevancia", 1), -ano(x), x["chave"]))
    if a.limite:
        itens = itens[:a.limite]
    print(f"{len(itens)} artigos traduzidos", flush=True)
    with Pool(8) as pool:
        lidos = pool.map(_ler, [(x["chave"], x["saida"]) for x in itens], chunksize=8)
    dados = {c: d for c, d, err in lidos if d}
    falhas = [(c, err) for c, d, err in lidos if err]
    itens = [x for x in itens if x["chave"] in dados]
    grupos = defaultdict(list)
    for i, x in enumerate(itens, 1):
        grupos[x["meta"]["eixo"]].append((i, x))
    ordem = [p[0][:2] for p in L.EIXOS]
    escala = {x["chave"]: 1.0 for x in itens}
    for rodada in range(4):
        resumos = {c: resumir(dados[c], escala[c]) for c in dados}
        doc = weasyprint.HTML(string=montar(grupos, dados, resumos, CRITICAS, ordem), base_url=str(RAIZ)).render()
        inicio = {}
        for np_, pg in enumerate(doc.pages):
            for anc in pg.anchors:
                if anc.startswith("f"):
                    inicio.setdefault(int(anc[1:]), np_)
        pos = sorted(inicio.items())
        longas = []
        for j, (n, p0) in enumerate(pos):
            p1 = pos[j + 1][1] if j + 1 < len(pos) else next((q for q in range(p0, len(doc.pages)) if any(an.startswith("e") or an == "uso-etico" for an in doc.pages[q].anchors) and q > p0), len(doc.pages))
            # a ficha termina antes da próxima ficha ou do próximo título de eixo
            prox_eixo = next((q for q in range(p0 + 1, p1) if any(an.startswith("e") and an[1:].isdigit() for an in doc.pages[q].anchors)), p1)
            if prox_eixo - p0 > 2:
                longas.append(n)
        print(f"rodada {rodada + 1}: {len(doc.pages)} páginas; fichas com mais de 2 páginas: {len(longas)}", flush=True)
        if not longas:
            break
        por_n = {i: x["chave"] for i, x in enumerate(itens, 1)}
        for n in longas:
            escala[por_n[n]] *= 0.7
    doc.write_pdf(a.saida)
    print(f"OK: {Path(a.saida).name}, {len(doc.pages)} páginas, {len(itens)} fichas; falhas de leitura: {len(falhas)}")
    for c, err in falhas[:10]:
        print("  falha:", c, err)


if __name__ == "__main__":
    main()
