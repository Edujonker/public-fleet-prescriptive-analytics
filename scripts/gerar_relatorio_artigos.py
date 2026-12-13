#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera relatorioartigos.pdf e organiza os PDFs do acervo em artigos_por_eixo/.

Entradas: logs_livro/artigos/analise.json (scripts/artigos_analise.py) e scripts/artigos_criticas.py (leituras críticas).
Saídas:   relatorioartigos.pdf (e cópia em relatorios_pdf/) e artigos_por_eixo/<eixo>/[<domínio>/]arquivo.pdf (hardlinks),
          com INDICE.csv e LEIA-ME.md.

Há dois tipos de ficha, sempre identificados:
  Leitura crítica  escrita após leitura dirigida (resumo, estrutura, métricas, limitações).
  Ficha automática gerada por extração e classificação heurística; organiza e prioriza, e não substitui a leitura.

Uso: .venv/bin/python scripts/gerar_relatorio_artigos.py [--sem-pdf] [--sem-pastas]
"""
from __future__ import annotations
import csv
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import artigos_lexico as L
from artigos_criticas import CRITICAS

ANALISE = ROOT / "logs_livro" / "artigos" / "analise.json"
SAIDA_PDF = ROOT / "relatorios/principais/relatorioartigos.pdf"
PASTA = ROOT / "artigos_por_eixo"
e = html.escape


def sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", sem_acento(s)).strip("_")


def carregar():
    d = json.loads(ANALISE.read_text(encoding="utf-8"))
    arts = d["artigos"]
    for a in arts:
        k = a["eixo"]
        a["eixo_id"] = k
        a["autor_curto"] = autor_curto(a.get("autores"), a["arquivo"])
        a["titulo"] = (a.get("titulo") or a["arquivo"]).strip()
    return arts, d.get("duplicados", [])


def autor_curto(autores, arquivo):
    if autores and str(autores) != "None":
        partes = [x.strip() for x in str(autores).replace(" and ", ";").split(";") if x.strip()]
        if partes:
            sobrenome = partes[0].split()[-1] if partes[0] else ""
            return sobrenome + (" et al." if len(partes) > 1 else "")
    m = re.match(r"\d{4}_([^_]+)_", arquivo)
    return m.group(1).title() if m else "s.a."


def trecho_resumo(resumo: str, max_palavras=45) -> str:
    """Primeiras frases do resumo, limitadas a ~45 palavras (trecho do original, não paráfrase)."""
    if not resumo:
        return ""
    frases = re.split(r"(?<=[.!?])\s+", resumo)
    saida, n = [], 0
    for f in frases:
        w = f.split()
        if n + len(w) > max_palavras and saida:
            break
        saida.append(f)
        n += len(w)
        if n >= max_palavras:
            break
    t = " ".join(saida)
    ws = t.split()
    if len(ws) > max_palavras + 8:
        t = " ".join(ws[:max_palavras]) + " […]"
    return t


def nome_eixo(k):
    for pasta, titulo, desc in L.EIXOS:
        if pasta.startswith(k):
            return pasta, titulo, desc
    return L.EIXOS[-1]


def pontos_atencao(a) -> list[str]:
    out = []
    dom = a.get("dominio", "")
    if dom not in ("Setor público", "Manutenção e indústria", "Geral / não especificado", "Direito e regulação"):
        out.append(f"Domínio de aplicação detectado: {dom}. A transferência para frotas públicas exige cautela.")
    des, met = a.get("desenhos", []), a.get("metodos", [])
    if a["eixo_id"] == "02":
        out.append("Há indício de pesquisa com usuários (conferir no texto)." if "Estudo com usuários / entrevistas" in met
                   else "Não há indício de avaliação da explicação com usuários.")
    if "Revisão / mapeamento da literatura" in des:
        out.append("Revisão: serve de panorama; os estudos revisados não foram reanalisados.")
    if "Proposta de framework ou arquitetura" in des and "Estudo experimental com dados" not in des:
        out.append("Proposta de framework sem avaliação experimental detectada.")
    if a.get("codigo_aberto"):
        out.append("Menciona código ou dados abertos.")
    if a.get("paginas", 99) <= 5:
        out.append("Texto curto (até 5 páginas): pode ser resumo expandido ou editorial.")
    if not a.get("resumo"):
        out.append("Resumo não localizado automaticamente no PDF.")
    return out


def conexao(a) -> str:
    base = L.CONEXOES.get(a["eixo_id"], "Fora dos eixos centrais; leitura opcional.")
    extra = []
    met = a.get("metodos", [])
    if "SHAP" in met and "LIME" in met:
        extra.append("Usa SHAP e LIME, que são os dois explicadores comparados na pesquisa.")
    elif "SHAP" in met:
        extra.append("Usa SHAP.")
    elif "LIME" in met:
        extra.append("Usa LIME.")
    if "Otimização (MILP / programação matemática)" in met:
        extra.append("Usa programação matemática, como o MILP da pesquisa.")
    if "Isolation Forest / detecção de outliers" in met:
        extra.append("Trata de detecção de anomalias.")
    return base + (" " + " ".join(extra) if extra else "")


def ficha_auto(a) -> str:
    estrelas = "●" * a["relevancia"] + "○" * (5 - a["relevancia"])
    doi = (a.get("doi") or a.get("doi_texto") or "").strip()
    doi_h = f' · DOI: <span class="doi">{e(doi)}</span>' if doi and doi != "None" else ""
    meta = (f'{e(str(a.get("veiculo") or "veículo não informado"))}{doi_h} · {a.get("paginas", "?")} p. · '
            f'Domínio: {e(a.get("dominio", ""))} · Relevância: <span class="est">{estrelas}</span> {a["relevancia"]}/5')
    res = trecho_resumo(a.get("resumo", ""))
    res_h = (f'<p><strong>Trecho do resumo (original):</strong> “{e(res)}”</p>' if res
             else "<p><strong>Resumo:</strong> não localizado automaticamente; consultar o arquivo.</p>")
    des = ", ".join(a.get("desenhos") or []) or "não identificado"
    met = ", ".join(a.get("metodos") or []) or "nenhum método típico detectado"
    atenção = pontos_atencao(a)
    aten_h = ("<p><strong>Pontos de atenção (indícios automáticos):</strong> " + " ".join(e(x) for x in atenção) + "</p>") if atenção else ""
    crit = "★ leitura crítica nesta edição" if a["arquivo"] in CRITICAS else ""
    return (f'<div class="ficha" id="a{a["n"]}"><h4><span class="id">{a["n"]:04d}</span> {e(a["autor_curto"])} ({e(str(a.get("ano") or "s.d."))}). '
            f'{e(a["titulo"])} <span class="crit">{crit}</span></h4><p class="meta">{meta}</p>{res_h}'
            f'<p><strong>Desenho:</strong> {e(des)}. <strong>Métodos detectados:</strong> {e(met)}.</p>'
            f'<p><strong>Conexão com o trabalho:</strong> {e(conexao(a))}</p>{aten_h}'
            f'<p class="arq">Arquivo: <code>{e(a["caminho"])}</code></p></div>')


def leitura_critica(a, c) -> str:
    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    return (f'<section class="critica" id="c{a["n"]}"><h3>{e(a["autor_curto"])} ({e(str(a.get("ano") or ""))}). {e(a["titulo"])}</h3>'
            f'<p class="meta">{e(str(a.get("veiculo") or "—"))} · {a.get("paginas", "?")} p. · Eixo: {e(nome_eixo(a["eixo_id"])[1])} · '
            f'Relevância automática: {a["relevancia"]}/5 · Arquivo: <code>{e(a["caminho"])}</code></p>'
            f'<h4>Problema e objetivo</h4><p>{e(c["problema"])}</p><h4>Método</h4>{li(c["metodo"])}<h4>Resultados e contribuição</h4>{li(c["resultados"])}'
            f'<h4>Análise crítica</h4>{li(c["critica"])}<h4>Conexão com o trabalho</h4><p>{e(c["conexao"])}</p>'
            f'<h4>Como usar na escrita</h4><p>{e(c["uso"])}</p>'
            f'<p class="base">Base da leitura: leitura dirigida do resumo, da estrutura de seções, das métricas e das limitações extraídos do PDF.</p></section>')


def graficos(arts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = ROOT / "logs_livro" / "artigos"
    ordem = [x[0] for x in L.EIXOS]
    cont = Counter(a["eixo_id"] for a in arts)
    rot = [nome_eixo(p[:2])[1] for p in ordem]
    vals = [cont.get(p[:2], 0) for p in ordem]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(rot[::-1], vals[::-1], color="#0b4a8f")
    for i, v in enumerate(vals[::-1]):
        ax.text(v + 4, i, str(v), va="center", fontsize=8)
    ax.set_xlabel("Artigos"); ax.set_title("Artigos por eixo temático")
    plt.tight_layout(); fig.savefig(out / "g_eixos.png", dpi=150); plt.close(fig)
    anos = Counter(str(a.get("ano")) for a in arts if str(a.get("ano")).isdigit())
    xs = sorted(anos)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.bar(xs, [anos[x] for x in xs], color="#17406f")
    for i, x in enumerate(xs):
        ax.text(i, anos[x] + 5, str(anos[x]), ha="center", fontsize=8)
    ax.set_title("Artigos por ano de publicação"); plt.tight_layout(); fig.savefig(out / "g_anos.png", dpi=150); plt.close(fig)
    return (out / "g_eixos.png").resolve().as_uri(), (out / "g_anos.png").resolve().as_uri()


CSS = """
@page { size: A4; margin: 20mm 17mm 20mm 17mm;
  @bottom-center { content: counter(page); font: 8.5pt 'Liberation Serif', serif; color:#555; }
  @top-center { content: string(sec); font: italic 8pt 'Liberation Serif', serif; color:#777; } }
html { font-family: 'Liberation Serif','DejaVu Serif',serif; font-size: 9.6pt; line-height: 1.38; color:#111; }
h1 { string-set: sec content(); font-size: 18pt; color:#0b3a6e; border-bottom: 2px solid #0b3a6e; padding-bottom: 3pt; margin: 0 0 8pt; page-break-before: always; }
h2 { string-set: sec content(); font-size: 14pt; color:#0b3a6e; margin: 0 0 6pt; page-break-before: always; }
h3 { font-size: 11.5pt; color:#17406f; margin: 0 0 4pt; } h4 { font-size: 9.6pt; margin: 6pt 0 2pt; }
p { margin: 0 0 4pt; text-align: justify; } ul { margin: 0 0 4pt 12pt; padding: 0; } li { margin-bottom: 1.5pt; text-align: justify; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 7.4pt; word-break: break-all; }
a { color:#0b4a8f; text-decoration:none; }
.capa { page-break-after: always; text-align:center; padding-top: 70mm; } .capa h1 { border:none; page-break-before: avoid; font-size: 26pt; }
.capa .sub { font-size: 12pt; color:#444; } .capa .aut { margin-top: 30mm; font-size: 13pt; }
.ficha { border-top: 0.6pt solid #bbb; padding: 4pt 0 3pt; page-break-inside: avoid; font-size: 8.7pt; line-height: 1.32; }
.ficha h4 { font-size: 9.2pt; margin: 0 0 2pt; color:#0b3a6e; } .id { font-family: monospace; color:#777; }
.crit { color:#b45309; font-size: 8pt; } .meta { font-size: 8pt; color:#444; text-align:left; } .est { color:#b45309; letter-spacing: 1pt; }
.doi, .arq { font-size: 7.6pt; color:#555; } .arq { margin-bottom: 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 4pt 0 8pt; }
th { background:#0b3a6e; color:#fff; text-align:left; padding: 2pt 4pt; } td { border-bottom: 0.5pt solid #ccc; padding: 2pt 4pt; vertical-align: top; }
.box { background:#eef5fc; border-left: 3pt solid #0b4a8f; padding: 4pt 8pt; margin: 6pt 0; }
.alerta { background:#fff3e0; border-left: 3pt solid #e08600; padding: 4pt 8pt; margin: 6pt 0; }
section.critica { page-break-before: always; } section.critica h4 { color:#0b3a6e; } .base { font-size: 8pt; color:#555; border-top: 0.5pt solid #ccc; padding-top: 3pt; }
img.g { width: 100%; max-width: 150mm; display:block; margin: 4pt auto; }
.idx { columns: 2; column-gap: 8mm; font-size: 7.4pt; line-height: 1.25; } .idx div { margin-bottom: 1pt; break-inside: avoid; }
.idx a::after { content: leader('.') target-counter(attr(href), page); }
.toc a::after { content: leader('.') target-counter(attr(href), page); } .toc li { list-style: none; margin: 0 0 2pt; } .toc ul { margin-left: 0; }
"""


def documento(arts, duplicados):
    for i, a in enumerate(sorted(arts, key=lambda x: (x["eixo_id"], -x["relevancia"], -(int(x["ano"]) if str(x.get("ano")).isdigit() else 0), x["arquivo"])), 1):
        a["n"] = i
    por_eixo = defaultdict(list)
    for a in sorted(arts, key=lambda x: x["n"]):
        por_eixo[a["eixo_id"]].append(a)
    g_eixos, g_anos = graficos(arts)
    n = len(arts)
    crit_arts = [a for a in arts if a["arquivo"] in CRITICAS]
    sem_resumo = sum(1 for a in arts if not a.get("resumo"))
    H = [f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Relatório de artigos</title><style>{CSS}</style></head><body>']
    H.append(f'<div class="capa"><h1>Relatório de artigos</h1><p class="sub">Resumo, análise crítica e conexão com a pesquisa<br>organizados por eixo temático</p>'
             f'<p class="aut">Eduardo Lopes Jonker<br><span class="sub">PPGCAP / UDESC · {date.today():%d/%m/%Y}</span></p></div>')
    # sumário
    toc = ['<h1>Sumário</h1><div class="toc"><ul><li><a href="#sec-intro">Como ler este relatório e limites</a></li>'
           '<li><a href="#sec-painel">Panorama do acervo</a></li><li><a href="#sec-criticas">Parte I – Leituras críticas</a></li>']
    for pasta, titulo, _ in L.EIXOS:
        toc.append(f'<li><a href="#eixo{pasta[:2]}">Parte II – Eixo {pasta[:2]}: {e(titulo)} ({len(por_eixo.get(pasta[:2], []))})</a></li>')
    toc.append('<li><a href="#sec-anexo">Anexo – metodologia de classificação, duplicados e arquivos sem texto</a></li>'
               '<li><a href="#sec-indice">Índice de artigos</a></li></ul></div>')
    H.append("".join(toc))
    H.append(f"""<h1 id="sec-intro">Como ler este relatório e limites</h1>
<p>Este relatório documenta os {n} artigos do acervo da pesquisa (pasta <code>artigos/</code>, incluindo subpastas), para estudo e referência. Cada artigo recebe uma ficha com
identificação, trecho do resumo, desenho de estudo, métodos detectados, conexão com o trabalho e pontos de atenção. Os artigos estão agrupados em {len(L.EIXOS) - 1} eixos temáticos mais um grupo de arquivos sem texto legível ou fora dos eixos.</p>
<div class="alerta"><strong>Limite importante.</strong> Um resumo crítico de duas páginas para cada um dos {n} artigos exigiria a leitura integral de cada texto. Esta edição entrega dois tipos de ficha, sempre identificados:
<ul><li><strong>Leitura crítica ({len(crit_arts)} artigos, Parte I):</strong> escrita após leitura dirigida do resumo, da estrutura de seções, das métricas, dos dados e das limitações. Cada uma ocupa até uma página e meia e segue o roteiro: problema, método, resultados, análise crítica, conexão com o trabalho e como usar na escrita.</li>
<li><strong>Ficha automática (todos os {n} artigos, Parte II):</strong> gerada por extração de texto e classificação heurística. O “resumo” é um trecho do original (até cerca de 45 palavras), e não uma paráfrase; “métodos”, “desenho”, “domínio”, “eixo” e “relevância” são estimados por contagem de termos e podem errar. {sem_resumo} artigos ({sem_resumo * 100 // n}%) não tiveram o resumo localizado.</li></ul>
Use a relevância (1 a 5) e o eixo para decidir o que ler primeiro. As leituras críticas podem ser ampliadas por eixo em novas rodadas.</div>
<h3>Roteiro de cada leitura crítica</h3><p>Problema e objetivo; método; resultados e contribuição; análise crítica (forças e limites, com atenção a dados, validação, baselines e generalização); conexão com o trabalho (capítulo ou hipótese); como usar na escrita (como citar e o que não afirmar com base no artigo).</p>
<h3>Como a relevância é calculada</h3><p>A pontuação de 1 a 5 combina, com pesos, a presença de termos de manutenção e frotas (peso maior), otimização e decisão, explicabilidade com SHAP ou LIME, setor público, anomalias, grafos, séries temporais e governança, no título, no resumo e no corpo do texto. Ela mede aderência temática e não qualidade do artigo.</p>""")
    # painel
    linhas = []
    for pasta, titulo, desc in L.EIXOS:
        xs = por_eixo.get(pasta[:2], [])
        rm = sum(a["relevancia"] for a in xs) / len(xs) if xs else 0
        linhas.append(f"<tr><td>{pasta[:2]}</td><td><strong>{e(titulo)}</strong><br>{e(desc)}</td><td>{len(xs)}</td><td>{rm:.2f}</td></tr>")
    H.append(f'<h1 id="sec-painel">Panorama do acervo</h1><table><tr><th>Eixo</th><th>Descrição e ligação com a pesquisa</th><th>Artigos</th><th>Relevância média</th></tr>{"".join(linhas)}</table>'
             f'<img class="g" src="{g_eixos}" alt=""><img class="g" src="{g_anos}" alt="">')
    met = Counter(m for a in arts for m in a.get("metodos", []))
    dom = Counter(a.get("dominio") for a in arts)
    des = Counter(d for a in arts for d in a.get("desenhos", []))
    t = lambda c, k=12: "<table><tr><th>Item</th><th>Artigos</th></tr>" + "".join(f"<tr><td>{e(str(x))}</td><td>{v}</td></tr>" for x, v in c.most_common(k)) + "</table>"
    H.append(f'<h3>Métodos mais frequentes (detectados no texto)</h3>{t(met)}<h3>Domínios de aplicação</h3>{t(dom, 10)}<h3>Desenhos de estudo</h3>{t(des, 8)}')
    # Parte I
    H.append('<h1 id="sec-criticas">Parte I – Leituras críticas</h1><p>Artigos escolhidos pela maior aderência ao problema (manutenção e frotas, apoio à decisão, XAI avaliada e orçamento público). '
             'Cada leitura indica a base usada e deve ser lida como análise dirigida, e não como substituta da leitura integral.</p>')
    ord_c = sorted(crit_arts, key=lambda a: (a["eixo_id"], -a["relevancia"]))
    H.append("<table><tr><th>Artigo</th><th>Eixo</th><th>Uso principal</th></tr>" + "".join(
        f'<tr><td><a href="#c{a["n"]}">{e(a["autor_curto"])} ({e(str(a.get("ano")))}). {e(a["titulo"][:90])}</a></td><td>{a["eixo_id"]}</td><td>{e(CRITICAS[a["arquivo"]]["uso"][:110])}</td></tr>' for a in ord_c) + "</table>")
    for a in ord_c:
        H.append(leitura_critica(a, CRITICAS[a["arquivo"]]))
    # Parte II
    for pasta, titulo, desc in L.EIXOS:
        xs = por_eixo.get(pasta[:2], [])
        if not xs:
            continue
        mm = Counter(m for a in xs for m in a.get("metodos", []))
        dd = Counter(a.get("dominio") for a in xs)
        top = sorted(xs, key=lambda a: -a["relevancia"])[:5]
        H.append(f'<h2 id="eixo{pasta[:2]}">Parte II – Eixo {pasta[:2]}: {e(titulo)}</h2><p>{e(desc)}</p>'
                 f'<div class="box"><strong>{len(xs)} artigos.</strong> Conexão com o trabalho: {e(L.CONEXOES.get(pasta[:2], "—"))}</div>'
                 f'<p><strong>Métodos mais frequentes neste eixo:</strong> {e(", ".join(f"{m} ({v})" for m, v in mm.most_common(6)) or "—")}.</p>'
                 f'<p><strong>Domínios:</strong> {e(", ".join(f"{m} ({v})" for m, v in dd.most_common(5)))}.</p>'
                 f'<p><strong>Leitura prioritária sugerida:</strong> ' + "; ".join(f'<a href="#a{a["n"]}">{e(a["autor_curto"])} ({e(str(a.get("ano")))})</a>' for a in top) + ".</p>")
        H.extend(ficha_auto(a) for a in xs)
    # anexo
    sem_texto = [a for a in arts if a["status"] != "ok"]
    H.append(f'<h1 id="sec-anexo">Anexo – metodologia de classificação, duplicados e arquivos sem texto</h1>'
             '<h3>Classificação por eixo</h3><p>Cada artigo recebe uma pontuação por eixo: termos no título valem 5 pontos (até 2 ocorrências por termo), no resumo e nas palavras-chave 3 pontos (até 3), e no corpo (até as primeiras 12 páginas) o logaritmo da contagem. '
             'A pontuação é multiplicada por um peso de especificidade (manutenção 2,2; otimização 1,8; anomalias, grafos e séries 1,6; setor público 1,3; metodologia 1,2; XAI 1,0; aprendizado de máquina 0,8; governança 0,55) e reduzida a 30% quando o eixo só aparece no corpo. '
             'Vence o eixo de maior pontuação; em empates próximos (92%), o mais específico. Abaixo de uma pontuação mínima, o artigo vai para “Outros”. Os termos estão em <code>scripts/artigos_lexico.py</code>.</p>'
             f'<h3>Duplicados (mesmo conteúdo) ignorados</h3><p>{len(duplicados)} arquivos tinham conteúdo idêntico a outro e não foram contados duas vezes.</p>'
             f'<h3>Arquivos sem texto legível</h3><p>{len(sem_texto)} arquivos. {"; ".join(e(a["arquivo"][:60]) for a in sem_texto[:30]) or "Nenhum."}</p>'
             '<h3>Fontes dos metadados</h3><p>Título, autores, veículo, DOI e base vêm do <code>artigos/fichamento.xlsx</code> (sistema Biblio-now) quando o arquivo consta nele; caso contrário, do nome do arquivo e da primeira página do PDF.</p>')
    idx = ["<h1 id='sec-indice'>Índice de artigos</h1><div class='idx'>"]
    for a in sorted(arts, key=lambda x: sem_acento(x["titulo"]).lower()):
        idx.append(f'<div><a href="#a{a["n"]}">{a["n"]:04d} {e(a["titulo"][:78])}</a></div>')
    idx.append("</div>")
    H.append("".join(idx))
    H.append("</body></html>")
    return "".join(H)


def organizar_pastas(arts):
    if PASTA.exists():
        shutil.rmtree(PASTA)
    PASTA.mkdir()
    cont = Counter(a["eixo_id"] for a in arts)
    linhas, n_link, n_copia = [], 0, 0
    for a in arts:
        pasta_eixo, titulo, _ = nome_eixo(a["eixo_id"])
        destino_dir = PASTA / pasta_eixo
        if cont[a["eixo_id"]] > 120:
            destino_dir = destino_dir / slug(a.get("dominio") or "Geral")
        destino_dir.mkdir(parents=True, exist_ok=True)
        src = ROOT / a["caminho"]
        dst = destino_dir / a["arquivo"]
        try:
            os.link(src, dst); n_link += 1
        except OSError:
            shutil.copy2(src, dst); n_copia += 1
        linhas.append([a["n"], pasta_eixo, a.get("dominio", ""), a["relevancia"], a.get("ano", ""), a["autor_curto"], a["titulo"], a.get("doi") or "",
                       "sim" if a["arquivo"] in CRITICAS else "", str(dst.relative_to(ROOT))])
    with open(PASTA / "INDICE.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["n", "eixo", "dominio", "relevancia", "ano", "autor", "titulo", "doi", "leitura_critica", "arquivo"])
        w.writerows(linhas)
    (PASTA / "LEIA-ME.md").write_text(
        "# Artigos por eixo temático\n\nOs PDFs são **hardlinks** dos arquivos de `artigos/` (mesmo conteúdo, sem ocupar espaço duas vezes). "
        "Apagar um item daqui não apaga o original; renomear ou apagar o original não afeta o link.\n\n"
        "Eixos (a classificação é heurística; ver `relatorioartigos.pdf`, anexo):\n\n"
        + "\n".join(f"- `{p}`: {t} ({cont.get(p[:2], 0)} artigos)" for p, t, _ in L.EIXOS)
        + "\n\nEixos com mais de 120 artigos têm subpastas por domínio de aplicação. `INDICE.csv` lista todos os artigos com eixo, relevância e caminho.\n",
        encoding="utf-8")
    print(f"pastas: {n_link} hardlinks, {n_copia} cópias")


def main():
    arts, duplicados = carregar()
    doc = documento(arts, duplicados)
    (ROOT / "logs_livro" / "artigos" / "relatorio.html").write_text(doc, encoding="utf-8")
    if "--sem-pdf" not in sys.argv:
        import weasyprint
        import uso_etico_ia
        uso_etico_ia.ativar()
        pdf = weasyprint.HTML(string=doc, base_url=str(ROOT)).write_pdf()
        SAIDA_PDF.write_bytes(pdf)
        shutil.copy2(SAIDA_PDF, ROOT / "relatorios_pdf" / SAIDA_PDF.name)
        import pymupdf
        print("OK:", SAIDA_PDF.name, pymupdf.open(SAIDA_PDF).page_count, "páginas,", round(SAIDA_PDF.stat().st_size / 1e6, 1), "MB")
    if "--sem-pastas" not in sys.argv:
        organizar_pastas(arts)


if __name__ == "__main__":
    main()
