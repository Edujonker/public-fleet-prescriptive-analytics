#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Obras seminais dos autores mais citados por eixo temático: confere cada uma no OpenAlex, verifica se já está no acervo,
baixa as de acesso aberto e lista as demais para download manual pelo CAFe.

Nenhuma referência é aceita sem conferência: a obra só entra como "confirmada" quando o OpenAlex devolve um registro
cujo título coincide com o procurado (similaridade >= 0,90) e cujo primeiro autor tem o sobrenome esperado.
Livros e obras sem correspondência ficam marcados como "não confirmada" e não recebem DOI.

O script não faz login em nenhum serviço. O acesso CAFe é pessoal: os links da lista são abertos pelo pesquisador,
no navegador, já autenticado, e o PDF é salvo em artigos/seminais/CAFe/.

Saídas: artigos/seminais/<eixo>/*.pdf (fora do Git), artigos/seminais/obras_seminais.csv e obras_seminais_CAFe.html.
Uso: .venv/bin/python scripts/buscar_obras_seminais.py
"""
from __future__ import annotations

import csv
import difflib
import html
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import buscar_artigos as B  # noqa: E402

DEST = ROOT / "artigos" / "seminais"
OPENALEX = "https://api.openalex.org/works"

# eixo: [(sobrenome do primeiro autor, título, ano)]
OBRAS = {
    "01_Aprendizado_de_Maquina_e_Analitica_Preditiva": [
        ("LeCun", "Deep learning", 2015),
        ("Krizhevsky", "ImageNet classification with deep convolutional neural networks", 2012),
        ("He", "Deep residual learning for image recognition", 2016),
        ("Breiman", "Random forests", 2001),
    ],
    "02_Explicabilidade_XAI": [
        ("Lundberg", "A unified approach to interpreting model predictions", 2017),
        ("Ribeiro", "\"Why should I trust you?\": Explaining the predictions of any classifier", 2016),
        ("Barredo Arrieta", "Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI", 2020),
        ("Rudin", "Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead", 2019),
        ("Lundberg", "From local explanations to global understanding with explainable AI for trees", 2020),
    ],
    "03_Analitica_Prescritiva_e_Otimizacao": [
        ("Bertsimas", "From predictive to prescriptive analytics", 2020),
        ("Bertsimas", "The price of robustness", 2004),
        ("Bertsimas", "Theory and applications of robust optimization", 2011),
        ("Boyd", "Convex optimization", 2004),
    ],
    "04_Manutencao_Confiabilidade_e_Frotas": [
        ("Jardine", "A review on machinery diagnostics and prognostics implementing condition-based maintenance", 2006),
        ("Lei", "Machinery health prognostics: A systematic review from data acquisition to RUL prediction", 2018),
        ("Lee", "Prognostics and health management design for rotary machinery systems—Reviews, methodology and applications", 2014),
        ("Zio", "Prognostics and Health Management (PHM): Where are we and where do we (need to) go in theory and practice", 2022),
    ],
    "05_Governanca_Etica_e_Privacidade_de_IA": [
        ("Jobin", "The global landscape of AI ethics guidelines", 2019),
        ("Floridi", "AI4People—An ethical framework for a good AI society: Opportunities, risks, principles, and recommendations", 2018),
        ("Gebru", "Datasheets for datasets", 2021),
        ("Dwork", "Calibrating noise to sensitivity in private data analysis", 2006),
        ("Dwork", "The algorithmic foundations of differential privacy", 2014),
    ],
    "06_Setor_Publico_e_Governo_Digital": [
        ("Layne", "Developing fully functional E-government: A four stage model", 2001),
        ("Janowski", "Digital government evolution: From transformation to contextualization", 2015),
        ("Janssen", "Benefits, adoption barriers and myths of open data and open government", 2012),
        ("Gil-Garcia", "Digital government and public management research: finding the crossroads", 2018),
    ],
    "07_Anomalias_Fraude_e_Auditoria": [
        ("Chandola", "Anomaly detection: A survey", 2009),
        ("Liu", "Isolation forest", 2008),
        ("Vasarhelyi", "The continuous audit of online systems", 1991),
    ],
    "08_Grafos_e_Redes_Complexas": [
        ("Kipf", "Semi-supervised classification with graph convolutional networks", 2017),
        ("Hamilton", "Inductive representation learning on large graphs", 2017),
        ("Barabási", "Emergence of scaling in random networks", 1999),
        ("Newman", "The structure and function of complex networks", 2003),
    ],
    "09_Series_Temporais_e_Previsao": [
        ("Box", "Time series analysis: forecasting and control", 1970),
        ("Hyndman", "Automatic time series forecasting: the forecast package for R", 2008),
        ("Makridakis", "The M4 Competition: 100,000 time series and 61 forecasting methods", 2020),
        ("Hochreiter", "Long short-term memory", 1997),
    ],
    "10_Metodologia_e_Revisoes_de_Literatura": [
        ("Moher", "Preferred reporting items for systematic reviews and meta-analyses: the PRISMA statement", 2009),
        ("Page", "The PRISMA 2020 statement: an updated guideline for reporting systematic reviews", 2021),
        ("Kitchenham", "Procedures for performing systematic reviews", 2004),
        ("Higgins", "The Cochrane Collaboration's tool for assessing risk of bias in randomised trials", 2011),
    ],
}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", " ", re.sub(r"\s+", " ", t)).strip()


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def buscar(sessao, sobrenome, titulo, ano):
    """Melhor registro do OpenAlex para o título, conferindo título e sobrenome do primeiro autor."""
    params = {"search": titulo, "per-page": 10, "select": "id,doi,display_name,publication_year,authorships,open_access,best_oa_location,primary_location,type,cited_by_count"}
    email = B._valor_chave("OPENALEX_EMAIL")
    if email:
        params["mailto"] = email
    for k in range(4):
        r = sessao.get(OPENALEX, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(2 * (k + 1)); continue
        r.raise_for_status()
        break
    cands = []
    for w in r.json().get("results", []):
        s = sim(titulo, w.get("display_name") or "")
        autores = [a.get("author", {}).get("display_name") or "" for a in w.get("authorships") or []]
        ok_autor = any(norm(sobrenome).split()[-1] in norm(a).split() for a in autores[:3])
        cands.append((s + 0.05 * ok_autor + 1e-9 * (w.get("cited_by_count") or 0), s, ok_autor, autores, w))
    if not cands:
        return None
    _, s, ok_autor, autores, w = max(cands, key=lambda c: c[0])
    return dict(w=w, sim=s, ok_autor=ok_autor, autores=autores)


def acervo():
    A = json.loads((ROOT / "logs_livro/artigos/analise.json").read_text(encoding="utf-8"))["artigos"]
    nd = lambda d: re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", str(d or "").strip().lower())
    dois = {nd(a.get("doi")) for a in A if a.get("doi")}
    tit = {norm(a.get("titulo") or "")[:80]: a["caminho"] for a in A if a.get("titulo")}
    locais = {p.name: p for p in DEST.rglob("*.pdf")} if DEST.exists() else {}
    return dois, tit, locais


def main():
    sessao = requests.Session()
    sessao.headers["User-Agent"] = "buscar_obras_seminais/1.0 (pesquisa de mestrado PPGCAP/UDESC)"
    dois, tit, _ = acervo()
    linhas = []
    for eixo, obras in OBRAS.items():
        for sobrenome, titulo, ano in obras:
            r = buscar(sessao, sobrenome, titulo, ano)
            time.sleep(0.15)
            lin = dict(eixo=eixo, autor_procurado=sobrenome, titulo_procurado=titulo, ano_procurado=ano)
            if not r or r["sim"] < 0.90 or not r["ok_autor"]:
                lin.update(situacao="não confirmada", motivo=("sem resultado" if not r else f"melhor título com similaridade {r['sim']:.2f}; autor {'confere' if r['ok_autor'] else 'não confere'}"),
                           titulo_openalex=(r["w"]["display_name"] if r else ""), doi="", ano="", autores="", acesso="", arquivo="")
                linhas.append(lin); print("✗", sobrenome, "|", titulo[:60], "|", lin["motivo"]); continue
            w = r["w"]
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            oa = (w.get("open_access") or {})
            urls = [u for u in [((w.get("best_oa_location") or {}).get("pdf_url")), oa.get("oa_url")] if u]
            ja = (doi and doi in dois) or (norm(w["display_name"])[:80] in tit)
            reg = dict(titulo=w["display_name"], ano=w.get("publication_year"), doi=doi, autores="; ".join(r["autores"][:6]))
            destino = DEST / eixo / B.nome_arquivo(dict(titulo=reg["titulo"], ano=reg["ano"], doi=doi, autores=r["autores"] or [sobrenome]))
            situacao, arquivo = "", ""
            if ja:
                situacao = "já no acervo"
            elif destino.exists():
                situacao, arquivo = "baixada (acesso aberto)", destino.relative_to(ROOT).as_posix()
            elif oa.get("is_oa") and urls:
                destino.parent.mkdir(parents=True, exist_ok=True)
                ok, info = B.baixar_pdf(sessao, urls, destino)
                situacao, arquivo = ("baixada (acesso aberto)", destino.relative_to(ROOT).as_posix()) if ok else ("acesso aberto sem PDF baixável; usar CAFe", "")
            else:
                situacao = "acesso fechado; baixar pelo CAFe"
            lin.update(situacao=situacao, motivo="", titulo_openalex=reg["titulo"], doi=doi, ano=reg["ano"], autores=reg["autores"],
                       acesso="aberto" if oa.get("is_oa") else "fechado", arquivo=arquivo, nome_sugerido=destino.name, tipo=w.get("type"), citacoes=w.get("cited_by_count"))
            linhas.append(lin)
            print("✓" if situacao.startswith(("já", "baixada")) else "→", sobrenome, "|", reg["titulo"][:60], "|", situacao)
    DEST.mkdir(parents=True, exist_ok=True)
    campos = ["eixo", "autor_procurado", "titulo_procurado", "ano_procurado", "situacao", "motivo", "titulo_openalex", "ano", "autores", "doi", "tipo", "citacoes", "acesso", "arquivo", "nome_sugerido"]
    with open(DEST / "obras_seminais.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";", extrasaction="ignore")
        w.writeheader(); w.writerows(linhas)
    pend = [l for l in linhas if "CAFe" in l["situacao"] or l["situacao"] == "não confirmada"]
    h = ["<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Obras seminais para baixar pelo CAFe</title>",
         "<style>body{font-family:sans-serif;max-width:1100px;margin:auto;font-size:14px}td,th{border-bottom:1px solid #ddd;padding:5px;vertical-align:top;text-align:left}code{font-size:12px}</style></head><body>",
         "<h1>Obras seminais para baixar pelo CAFe</h1>",
         "<p>Entre no <a href='https://www-periodicos-capes-gov-br.ez1.periodicos.capes.gov.br/'>Portal de Periódicos CAPES</a> pelo CAFe (UDESC) e abra cada link. "
         f"Salve o PDF em <code>artigos/seminais/CAFe/</code> com o nome sugerido. Obras sem DOI são livros ou não foram confirmadas no OpenAlex: procure pelo título na biblioteca.</p>",
         "<table><tr><th>Eixo</th><th>Obra</th><th>Link</th><th>Nome sugerido</th></tr>"]
    for l in pend:
        link = f"<a href='https://doi.org/{html.escape(l['doi'])}'>doi.org/{html.escape(l['doi'])}</a>" if l.get("doi") else "<em>sem DOI confirmado</em>"
        h.append(f"<tr><td>{html.escape(l['eixo'][:2])}</td><td>{html.escape(l.get('titulo_openalex') or l['titulo_procurado'])} ({html.escape(str(l.get('ano') or l['ano_procurado']))})<br><small>{html.escape(l.get('autores') or l['autor_procurado'])}</small></td>"
                 f"<td>{link}</td><td><code>{html.escape(l.get('nome_sugerido', ''))}</code></td></tr>")
    h.append("</table></body></html>")
    (DEST / "obras_seminais_CAFe.html").write_text("\n".join(h), encoding="utf-8")
    from collections import Counter
    print("\nResumo:", dict(Counter(l["situacao"] for l in linhas)))
    print(f"Lista: {(DEST / 'obras_seminais.csv').relative_to(ROOT)}; página CAFe: {(DEST / 'obras_seminais_CAFe.html').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
