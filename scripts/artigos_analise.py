#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrai e classifica os PDFs do acervo (artigos/). Grava logs_livro/artigos/analise.json (cache reaproveitável).

Para cada PDF: nº de páginas, título/autores/periódico/DOI (fichamento.xlsx, quando existe), resumo, palavras-chave,
métodos, domínio e desenho de estudo detectados, pontuação por eixo, eixo principal e relevância (1–5) para a pesquisa.
Tudo é heurístico (contagem de termos) e serve para organizar e priorizar; não substitui a leitura crítica.

Uso: .venv/bin/python scripts/artigos_analise.py [--forcar]
"""
from __future__ import annotations
import hashlib
import json
import math
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import artigos_lexico as L

SAIDA = ROOT / "logs_livro" / "artigos" / "analise.json"
MAX_CHARS = 60000


def _limpa(s: str) -> str:
    s = re.sub(r"-\n(?=[a-zà-ú])", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _resumo(txt_inicio: str) -> str:
    t = txt_inicio
    m = re.search(r"(?is)\b(?:abstract|resumo|summary)\b\s*[:.\-—–]?\s*(.{180,2600}?)(?=\b(?:keywords?|key words|index terms|palavras[- ]chave|1\.?\s*introduction|introduction|introdução)\b)", t)
    if m:
        return _limpa(m.group(1))
    return ""


def _palavras_chave(txt: str) -> str:
    m = re.search(r"(?is)\b(?:keywords?|key words|index terms|palavras[- ]chave)\b\s*[:\-—–]?\s*(.{8,260}?)(?:\n\s*\n|\b1\.?\s+introduction\b|\bintroduction\b|$)", txt)
    return _limpa(m.group(1))[:220] if m else ""


def _conclusao(texto: str) -> str:
    ms = list(re.finditer(r"(?i)\b(?:\d+\.?\s*)?(conclusions?|concluding remarks|conclusões|considerações finais)\b", texto))
    if not ms:
        return ""
    i = ms[-1].end()
    return _limpa(texto[i:i + 900])


def _titulo_primeira_pagina(doc) -> str:
    """Linhas de maior fonte no topo da primeira página (heurística de título)."""
    try:
        d = doc[0].get_text("dict")
        linhas = []
        for b in d["blocks"]:
            if b["type"] != 0:
                continue
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"]).strip()
                if len(t) >= 4 and l["bbox"][1] < d["height"] * 0.45:
                    linhas.append((max(s["size"] for s in l["spans"]), l["bbox"][1], t))
        if not linhas:
            return ""
        top = max(x[0] for x in linhas)
        sel = [x for x in linhas if x[0] >= top - 0.6]
        sel.sort(key=lambda x: x[1])
        return _limpa(" ".join(x[2] for x in sel))[:200]
    except Exception:
        return ""


def processar(arg):
    caminho, meta = arg
    p = Path(caminho)
    r = dict(arquivo=p.name, caminho=str(p.relative_to(ROOT)), tamanho=p.stat().st_size, status="ok")
    try:
        import pymupdf
        doc = pymupdf.open(p)
    except Exception as ex:
        r.update(status="corrompido", erro=type(ex).__name__)
        return r
    try:
        n = doc.page_count
        r["paginas"] = n
        partes = []
        for i in range(min(n, 12)):
            partes.append(doc[i].get_text())
            if sum(len(x) for x in partes) > MAX_CHARS:
                break
        texto = "\n".join(partes)[:MAX_CHARS]
        ultimas = "\n".join(doc[i].get_text() for i in range(max(0, n - 3), n))[:9000]
    except Exception as ex:
        r.update(status="erro_leitura", erro=type(ex).__name__)
        return r
    r["chars"] = len(texto)
    r["titulo_pdf"] = _titulo_primeira_pagina(doc)
    if len(texto.strip()) < 600:
        r["status"] = "sem_texto"
    baixo = texto.lower()
    inicio = texto[:7000]
    r["resumo"] = _resumo(inicio)[:1800]
    r["palavras_chave"] = _palavras_chave(inicio)
    r["conclusao"] = _conclusao(ultimas if len(ultimas) > 400 else texto)
    titulo = (meta.get("titulo") or "")
    alvo_titulo = titulo.lower()
    alvo_resumo = (r["resumo"] + " " + r["palavras_chave"]).lower()
    # pontuação por eixo: título ×5, resumo e palavras-chave ×3, corpo ×1 (com log para não privilegiar textos longos)
    pontos, ta = {}, {}
    for k, termos in L.TERMOS.items():
        s = 0.0
        ta[k] = sum((len(re.findall(t[3:], alvo_titulo)) + len(re.findall(t[3:], alvo_resumo))) if t.startswith('re:') else (alvo_titulo.count(t) + alvo_resumo.count(t)) for t in termos)
        for t in termos:
            if t.startswith("re:"):
                rx = re.compile(t[3:])
                nt, nr, nb = len(rx.findall(alvo_titulo)), len(rx.findall(alvo_resumo)), len(rx.findall(baixo))
            else:
                nt, nr, nb = alvo_titulo.count(t), alvo_resumo.count(t), baixo.count(t)
            s += 5 * min(nt, 2) + 3 * min(nr, 3) + math.log1p(nb)
        pontos[k] = round(s, 2)
    r["pontos"] = pontos
    r["ta"] = ta
    r["metodos"] = [m for m, rx in L.METODOS.items() if len(re.findall(rx, baixo)) >= 2]
    dom = {d: len(re.findall(rx, baixo)) for d, rx in L.DOMINIOS.items()}
    ordenado = sorted(dom.items(), key=lambda x: -x[1])
    r["dominio"] = ordenado[0][0] if ordenado and ordenado[0][1] >= 8 else "Geral / não especificado"
    cd = {d: len(re.findall(rx, baixo)) for d, rx in L.DESENHOS.items()}
    r["desenhos"] = [d for d, c in sorted(cd.items(), key=lambda x: -x[1]) if c >= 5][:2]
    r["codigo_aberto"] = bool(re.search(r"github\.com|code (is )?available|open[- ]source", baixo))
    r["doi_texto"] = (re.search(r"10\.\d{4,9}/[^\s\"<>]+", inicio) or [None])[0] if re.search(r"10\.\d{4,9}/", inicio) else ""
    return r


PESOS = {"04": 2.2, "03": 1.8, "07": 1.6, "08": 1.6, "09": 1.6, "06": 1.3, "02": 1.0, "05": 0.55, "01": 0.8, "10": 1.2}
ORDEM = ["04", "03", "07", "08", "09", "06", "02", "05", "01", "10"]


def eixo_principal(pontos: dict, status: str, ta: dict | None = None) -> str:
    """Eixo com maior pontuação ponderada; termos só no corpo valem 30% (exige sinal em título ou resumo)."""
    if status != "ok":
        return "11"
    ta = ta or {}
    aj = {k: v * PESOS[k] * (1.0 if ta.get(k, 0) > 0 else 0.3) for k, v in pontos.items()}
    melhor = max(aj.values()) if aj else 0
    if melhor < 8:
        return "11"
    emp = [k for k, v in aj.items() if v >= melhor * 0.92]
    return next(k for k in ORDEM if k in emp)


def relevancia(pontos: dict, metodos: list, r: dict) -> int:
    """1 a 5: aderência heurística à pesquisa (frotas, prescritiva, XAI avaliada, setor público)."""
    f = lambda k, lim: min(pontos.get(k, 0) / lim, 1.0)
    s = 2.0 * f("04", 25) + 1.0 * f("03", 25) + 1.0 * f("02", 30) * (1.0 if ("SHAP" in metodos or "LIME" in metodos) else 0.6)
    s += 1.0 * f("06", 20) + 0.4 * f("07", 25) + 0.3 * f("08", 25) + 0.3 * f("09", 25) + 0.3 * f("05", 25)
    return max(1, min(5, int(round(1 + s))))


def carregar_fichamento():
    import openpyxl
    wb = openpyxl.load_workbook(ROOT / "artigos" / "fichamento.xlsx", read_only=True)
    ws = wb["Fichamento"]
    linhas = ws.iter_rows(values_only=True)
    cab = [str(c) for c in next(linhas)]
    ix = {c: i for i, c in enumerate(cab)}
    por_arq = {}
    for l in linhas:
        arq = l[ix["Arquivo PDF Local"]]
        if not arq or str(arq) == "None":
            continue
        por_arq[str(arq)] = dict(id=l[ix["ID da Obra"]], ano=l[ix["Ano"]], autores=l[ix["Autores"]], titulo=l[ix["Título do Artigo"]],
                                 veiculo=l[ix["Periódico / Veículo"]], doi=l[ix["DOI"]], base=l[ix["Base de Origem"]],
                                 citacoes=l[ix["Citações"]], leitura=l[ix["Situação da Leitura"]])
    return por_arq


def meta_do_nome(nome: str) -> dict:
    m = re.match(r"(\d{4})_([^_]+)_(.+)\.pdf$", nome)
    if m:
        return dict(ano=m.group(1), autores=m.group(2).title(), titulo=m.group(3).replace("_", " "))
    return dict(titulo=Path(nome).stem.replace("_", " "))


def main():
    forcar = "--forcar" in sys.argv
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    ficha = carregar_fichamento()
    pdfs = [p for p in sorted((ROOT / "artigos").rglob("*.pdf")) if p.parent.name != "protocolo"]  # protocolos da revisão não são artigos
    # duplicatas por conteúdo
    vistos, unicos, duplicados = {}, [], []
    for p in pdfs:
        h = hashlib.md5(p.read_bytes()).hexdigest()
        if h in vistos:
            duplicados.append((str(p.relative_to(ROOT)), vistos[h]))
        else:
            vistos[h] = str(p.relative_to(ROOT)); unicos.append((p, h))
    print(f"{len(pdfs)} PDFs; {len(unicos)} únicos; {len(duplicados)} duplicados")
    tarefas = []
    for p, h in unicos:
        meta = dict(meta_do_nome(p.name)); meta.update({k: v for k, v in ficha.get(p.name, {}).items() if v not in (None, "None", "")})
        tarefas.append((str(p), meta))
    with Pool(max(2, (os.cpu_count() or 4) // 2)) as pool:
        brutos = pool.map(processar, tarefas, chunksize=8)
    saida = []
    for (p, h), (c, meta), r in zip(unicos, tarefas, brutos):
        r.update({k: meta.get(k) for k in ("id", "ano", "autores", "titulo", "veiculo", "doi", "base", "citacoes")})
        r["md5"] = h
        ruim = (not r.get("titulo")) or r["titulo"].lower().startswith("titulo") or len(r["titulo"]) < 14 or re.fullmatch(r"[\d\s_a-z]{0,24}", r["titulo"].lower() or "")
        if (ruim or r["arquivo"] not in ficha) and r.get("titulo_pdf") and len(r["titulo_pdf"]) >= 14:
            r["titulo"] = r["titulo_pdf"]
        if r["status"] == "ok":
            r["eixo"] = eixo_principal(r["pontos"], r["status"], r.get("ta"))
            r["relevancia"] = relevancia(r["pontos"], r["metodos"], r)
        else:
            r["eixo"], r["relevancia"] = "11", 1
        saida.append(r)
    SAIDA.write_text(json.dumps(dict(artigos=saida, duplicados=duplicados), ensure_ascii=False, indent=0), encoding="utf-8")
    from collections import Counter
    print("status:", Counter(a["status"] for a in saida))
    print("eixos:", sorted(Counter(a["eixo"] for a in saida).items()))
    print("relevância:", sorted(Counter(a["relevancia"] for a in saida).items()))


if __name__ == "__main__":
    main()
