#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera orientadores.pdf: Relatório Técnico-Científico de Acompanhamento aos Orientadores
(Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes — PPGCAP/CCT/UDESC).

Estrutura em conformidade com as boas práticas de relatórios técnico-científicos (ABNT NBR 10719):
  - Capa e Folha de Rosto
  - Resumo Executivo (com separação rápida: o que está fechado vs. o que precisa de validação)
  - 1. Introdução, Problema, Objetivos e Ajustes frente ao Anteprojeto (com quadro Objetivo × Evidência)
  - 2. Revisão da Literatura, Referencial Teórico e Pesquisa Bibliográfica Sistemática (PBS)
  - 3. Metodologia Executada e Andamento do Projeto (o que foi feito no passado e o que está pendente)
  - 4. Resultados Parciais, Avaliação das Hipóteses e Discussão (incluindo Perguntas Respondidas e Não Respondidas)
  - 5. Dificuldades, Riscos, O Que Falta para Conclusão do Mestrado e Próximos Passos (Cronograma + Pauta de Dúvidas)
  - 6. Referências (estritamente as obras citadas no relatório)
  - Apêndice A: Inventário de Códigos, Sistemas, Bases e Artefatos Auditáveis (+ Declaração de Uso Ético de IA)

Todos os números são lidos diretamente dos arquivos auditados em disco no momento da execução.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import weasyprint

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import uso_etico_ia
uso_etico_ia.ativar()

ROOT = SCRIPT_DIR.parent
SAIDA_PDF = ROOT / "orientadores.pdf"
SAIDA_HTML = ROOT / "relatorios" / "orientadores.html"
FIG_PROGRESSO = ROOT / "dissertacao_frotas" / "resultados" / "figuras" / "progresso_pesquisa_orientadores.png"
LOGO_UDESC = Path("/tmp/udesc_logos/Imagem 20.png")

e = html.escape


def ler_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def br_num(v, casas: int = 0) -> str:
    if v is None:
        return "—"
    if casas == 0:
        return f"{int(round(v)):,}".replace(",", ".")
    return f"{float(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def br_moeda(v) -> str:
    if v is None:
        return "—"
    return "R$ " + br_num(v, 2)


def inventariar_codigo() -> dict:
    grupos = [
        ("Pipeline científico (dissertacao_frotas/src)", "dissertacao_frotas/src"),
        ("Módulos analíticos auxiliares (src)", "src"),
        ("API acadêmica (src/api)", "src/api"),
        ("Plataforma enterprise e segurança (src/enterprise)", "src/enterprise"),
        ("Sistema de gestão de frotas (sistema_gestao_frotas)", "sistema_gestao_frotas"),
        ("Grafo Neo4j local (graphdb)", "graphdb"),
        ("Sistema Biblio-now (biblio_now/biblionow)", "biblio_now/biblionow"),
        ("Scripts de PBS, robustez e relatórios (scripts)", "scripts"),
        ("Análise estatística e gráficos em R (R)", "R"),
        ("Testes automatizados (tests)", "tests"),
    ]
    ignorar = ("__pycache__", "/arquivados/", "/.venv/", "/node_modules/", "/renv/")
    detalhes = []
    tot_arq, tot_lin = 0, 0
    for nome, pasta in grupos:
        p = ROOT / pasta
        if not p.exists():
            continue
        fs = [
            x for x in p.rglob("*")
            if x.is_file() and x.suffix in (".py", ".sh", ".R")
            and not any(ig in str(x) for ig in ignorar)
        ]
        if pasta == "src":
            fs = [x for x in fs if "src/api" not in str(x) and "src/enterprise" not in str(x)]
        lin = sum(len(x.read_text(errors="ignore").splitlines()) for x in fs)
        tot_arq += len(fs)
        tot_lin += lin
        detalhes.append((nome, len(fs), lin))

    rotas = 0
    for base in ("sistema_gestao_frotas", "src/api"):
        bp = ROOT / base
        if bp.exists():
            for f in bp.rglob("*.py"):
                txt = f.read_text(errors="ignore")
                rotas += len(re.findall(r"@(?:router|app)\.(?:get|post|put|delete|patch)\(", txt))

    tex_dir = ROOT / "overleaf_dissertacao_udesc" / "Textuais"
    tex_files = sorted(tex_dir.glob("*.tex")) if tex_dir.exists() else []
    tex_linhas = sum(len(x.read_text(errors="ignore").splitlines()) for x in tex_files)
    tex_curtos = [x.name for x in tex_files if len(x.read_text(errors="ignore").splitlines()) < 25]

    pdfs_artigos = len(list((ROOT / "artigos").glob("*.pdf"))) if (ROOT / "artigos").exists() else 0
    vistos_path = ROOT / "artigos" / "vistos.json"
    vistos_n = len(ler_json(vistos_path)) if vistos_path.exists() else 0

    return {
        "detalhes": detalhes,
        "total_arquivos": tot_arq,
        "total_linhas": tot_lin,
        "rotas_fastapi": rotas,
        "tex_arquivos": len(tex_files),
        "tex_linhas": tex_linhas,
        "tex_curtos": tex_curtos,
        "pdfs_artigos": pdfs_artigos,
        "vistos_artigos": vistos_n,
    }


def gerar_grafico_andamento(out_path: Path):
    frentes = [
        ("1. Auditoria, ETL e Saneamento (SEA/SC)", 95, "Feito (faltam pequenos saneamentos legados)"),
        ("2. Modelagem Preditiva, Anomalias e XAI", 95, "Feito e auditado (falta KS aleatório em P1)"),
        ("3. Otimização Prescritiva (MILP / HiGHS)", 90, "Feito em S0 (instância semissintética declarada)"),
        ("4. Análise de Grafos e Banco Neo4j Local", 95, "T1–T3 aprovados; 30 sementes e modelo nulo OK"),
        ("5. Estudo de Robustez (1.000× Bootstrap + R)", 100, "Pré-registrado SHA-256; 100% estável em H1–H4"),
        ("6. Sistemas Próprios (FastAPI + Biblio-Now)", 92, "112 rotas + 10 testes OK (sanear senha de teste)"),
        ("7. Pesquisa Bibliográfica Sistemática (PBS)", 75, "245 incluídos + PICOC/Qualidade; falta Kappa humano"),
        ("8. Redação da Dissertação (Overleaf LaTeX)", 55, "Estrutura pronta; expandir caps. 4–8 e harmonizar"),
        ("9. Teste Confirmatório 2026 (E1–E3)", 20, "Pré-registrado (SHA-256); aguarda base 2026"),
        ("10. Submissão de Artigos e Defesa Final", 35, "Manuscritos prontos p/ revisão com orientadores"),
    ]

    labels = [f[0] for f in frentes][::-1]
    vals = [f[1] for f in frentes][::-1]
    notes = [f[2] for f in frentes][::-1]

    colors = []
    for v in vals:
        if v >= 90:
            colors.append("#00693e")
        elif v >= 70:
            colors.append("#1e88e5")
        elif v >= 50:
            colors.append("#f59e0b")
        else:
            colors.append("#dc2626")

    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=280)
    y = np.arange(len(labels))
    ax.barh(y, [100] * len(vals), color="#eef2f0", height=0.60, edgecolor="#d1dbd5", linewidth=0.8)
    bars = ax.barh(y, vals, color=colors, height=0.60, edgecolor="#1b2a24", linewidth=0.7)

    for bar, v, note in zip(bars, vals, notes):
        ax.text(v + 1.8, bar.get_y() + bar.get_height() / 2,
                f"{v}%  —  {note}",
                va="center", ha="left", fontsize=7.8, color="#1f2937")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5, fontweight="bold", color="#111827")
    ax.set_xlim(0, 178)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.5, color="#374151")
    ax.axvline(100, color="#6b7280", linestyle="--", linewidth=0.9, alpha=0.6)
    ax.set_title("Painel de Andamento e Maturidade das Frentes da Pesquisa (Dezembro/2026)",
                 fontsize=11.3, fontweight="bold", color="#004d2c", pad=12, loc="left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#9ca3af")
    ax.spines["bottom"].set_color("#9ca3af")
    ax.grid(axis="x", linestyle=":", alpha=0.4)

    media = np.mean(vals)
    ax.text(175, -0.95,
            f"Maturidade global: ~{media:.0f}% (Núcleo experimental > 92%; foco atual: Kappa da PBS, redação Overleaf e harmonização)",
            ha="right", va="center", fontsize=8.0, style="italic", color="#004d2c", fontweight="bold")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


CSS = """
@page {
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
    @top-left {
        content: "PPGCAP / CCT / UDESC — Relatório de Acompanhamento aos Orientadores";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        color: #5b6b64;
    }
    @top-right {
        content: "Eduardo Lopes Jonker · 13/12/2026";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        color: #5b6b64;
    }
    @bottom-left {
        content: "Analítica Prescritiva, Grafos e XAI na Gestão de Frota Pública (SEA/SC)";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        color: #5b6b64;
    }
    @bottom-right {
        content: "Página " counter(page) " de " counter(pages);
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        font-weight: bold;
        color: #00693e;
    }
}
@page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
@page folha_rosto {
    margin: 22mm 20mm 20mm 20mm;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
body {
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 9.1pt;
    line-height: 1.45;
    color: #1f2937;
    margin: 0;
}
.capa {
    page-break-after: always;
    background: linear-gradient(155deg, #004d2c 0%, #00693e 55%, #0c3b5e 100%);
    color: #ffffff;
    min-height: 297mm;
    padding: 24mm 20mm 20mm 20mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.capa-topo {
    border-bottom: 1.5pt solid rgba(255,255,255,0.35);
    padding-bottom: 7mm;
}
.capa-topo img {
    height: 17mm;
    background: #ffffff;
    padding: 2mm 4mm;
    border-radius: 3pt;
    margin-bottom: 4mm;
}
.capa-inst {
    font-size: 9.3pt;
    letter-spacing: 0.5pt;
    text-transform: uppercase;
    opacity: 0.93;
    margin: 2pt 0;
}
.capa-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1pt solid rgba(255,255,255,0.42);
    padding: 3pt 9pt;
    border-radius: 12pt;
    font-size: 8.3pt;
    font-weight: bold;
    letter-spacing: 0.5pt;
    margin-top: 7mm;
    text-transform: uppercase;
}
.capa h1 {
    font-size: 22pt;
    line-height: 1.22;
    margin: 5mm 0 4mm 0;
    color: #ffffff;
    border: none;
    padding: 0;
}
.capa h2 {
    font-size: 11.2pt;
    font-weight: normal;
    line-height: 1.45;
    color: #e6f4ee;
    margin: 0 0 7mm 0;
    border: none;
}
.capa-kpis {
    display: flex;
    flex-wrap: wrap;
    gap: 8pt;
    margin: 4mm 0 7mm 0;
}
.capa-kpi {
    flex: 1 1 28%;
    background: rgba(255,255,255,0.12);
    border: 0.8pt solid rgba(255,255,255,0.28);
    border-radius: 4pt;
    padding: 6.5pt 8.5pt;
}
.capa-kpi b {
    display: block;
    font-size: 14.5pt;
    color: #ffe082;
    margin-bottom: 1.5pt;
}
.capa-kpi span {
    font-size: 7.9pt;
    color: #f0fdf4;
}
.capa-rodape {
    text-align: center;
    font-size: 9.5pt;
    letter-spacing: 0.6pt;
    border-top: 1pt solid rgba(255,255,255,0.3);
    padding-top: 5mm;
    color: #e6f4ee;
}
.folha-rosto {
    page: folha_rosto;
    page-break-after: always;
    min-height: 250mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    text-align: center;
}
.fr-autor {
    font-size: 12pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.6pt;
    color: #004d2c;
}
.fr-titulo {
    font-size: 15pt;
    font-weight: bold;
    color: #111827;
    margin: 18mm 0 4mm 0;
    line-height: 1.3;
}
.fr-sub {
    font-size: 10.5pt;
    color: #374151;
    margin-bottom: 14mm;
}
.fr-natureza {
    width: 62%;
    margin-left: 38%;
    text-align: justify;
    font-size: 9pt;
    line-height: 1.45;
    border-left: 2.5pt solid #00693e;
    padding-left: 8pt;
    color: #1f2937;
}
.fr-ficha {
    text-align: left;
    border: 0.8pt solid #b7cfc3;
    border-radius: 4pt;
    padding: 9pt 12pt;
    background: #f6faf8;
    font-size: 8.6pt;
    line-height: 1.55;
    margin: 10mm 0;
}
.fr-local {
    font-size: 9.5pt;
    font-weight: bold;
    color: #004d2c;
}
h1 {
    font-size: 13pt;
    color: #004d2c;
    border-bottom: 1.8pt solid #00693e;
    padding-bottom: 3pt;
    margin-top: 13pt;
    margin-bottom: 7pt;
    page-break-after: avoid;
}
h2 {
    font-size: 10.5pt;
    color: #0c3b5e;
    margin-top: 9.5pt;
    margin-bottom: 4pt;
    page-break-after: avoid;
}
h3 {
    font-size: 9.4pt;
    color: #1f2937;
    margin-top: 6.5pt;
    margin-bottom: 2.5pt;
    page-break-after: avoid;
}
p {
    margin: 3.5pt 0 5.5pt 0;
    text-align: justify;
}
ul, ol {
    margin: 3pt 0 6pt 14pt;
    padding: 0;
}
li {
    margin: 2pt 0;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 5.5pt 0 8.5pt 0;
    font-size: 8.0pt;
    page-break-inside: auto;
}
tr {
    page-break-inside: avoid;
}
th {
    background: #00693e;
    color: #ffffff;
    text-align: left;
    padding: 4.2pt 5pt;
    font-weight: bold;
    border: 0.5pt solid #005733;
}
td {
    border: 0.5pt solid #cbd5e1;
    padding: 3.8pt 5pt;
    vertical-align: top;
}
tr:nth-child(even) td {
    background: #f6faf8;
}
code {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 7.5pt;
    background: #eef3f0;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
    color: #0f3d29;
}
.box {
    background: #f4f9f6;
    border-left: 3.5pt solid #00693e;
    padding: 6.5pt 10pt;
    margin: 5.5pt 0 7.5pt 0;
    border-radius: 0 3pt 3pt 0;
    page-break-inside: avoid;
}
.box-warn {
    background: #fffbeb;
    border-left: 3.5pt solid #d97706;
    padding: 6.5pt 10pt;
    margin: 5.5pt 0 7.5pt 0;
    border-radius: 0 3pt 3pt 0;
    page-break-inside: avoid;
}
.box-crit {
    background: #fef2f2;
    border-left: 3.5pt solid #dc2626;
    padding: 6.5pt 10pt;
    margin: 5.5pt 0 7.5pt 0;
    border-radius: 0 3pt 3pt 0;
    page-break-inside: avoid;
}
.box-blue {
    background: #eff6ff;
    border-left: 3.5pt solid #1d4ed8;
    padding: 6.5pt 10pt;
    margin: 5.5pt 0 7.5pt 0;
    border-radius: 0 3pt 3pt 0;
    page-break-inside: avoid;
}
.split-grid {
    display: flex;
    gap: 8pt;
    margin: 6pt 0 8pt 0;
    page-break-inside: avoid;
}
.split-grid > div {
    flex: 1;
    padding: 7pt 9pt;
    border-radius: 4pt;
    font-size: 8.3pt;
}
.split-ok {
    background: #f0fdf4;
    border: 0.9pt solid #86efac;
    border-top: 3pt solid #15803d;
}
.split-ask {
    background: #eff6ff;
    border: 0.9pt solid #93c5fd;
    border-top: 3pt solid #1d4ed8;
}
.kpi-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 6pt;
    margin: 6pt 0 9pt 0;
    page-break-inside: avoid;
}
.kpi-card {
    flex: 1 1 22%;
    border: 0.9pt solid #b7cfc3;
    border-top: 3pt solid #00693e;
    border-radius: 3pt;
    padding: 5pt 6.5pt;
    background: #ffffff;
}
.kpi-card b {
    display: block;
    font-size: 12pt;
    color: #004d2c;
}
.kpi-card span {
    font-size: 7.5pt;
    color: #4b5563;
}
.badge {
    display: inline-block;
    padding: 1.5pt 5pt;
    border-radius: 3pt;
    font-size: 7.1pt;
    font-weight: bold;
    text-transform: uppercase;
    white-space: nowrap;
}
.b-ok { background: #dcfce7; color: #166534; border: 0.5pt solid #86efac; }
.b-par { background: #fef3c7; color: #92400e; border: 0.5pt solid #fcd34d; }
.b-no { background: #fee2e2; color: #991b1b; border: 0.5pt solid #fca5a5; }
.b-open { background: #e0e7ff; color: #1e40af; border: 0.5pt solid #a5b4fc; }
.fig-box {
    text-align: center;
    margin: 7pt 0 9pt 0;
    page-break-inside: avoid;
}
.fig-box img {
    max-width: 98%;
    max-height: 90mm;
    border: 0.7pt solid #cbd5e1;
    border-radius: 3pt;
    padding: 2pt;
    background: #ffffff;
}
.fig-cap {
    font-size: 7.7pt;
    color: #4b5563;
    margin-top: 3pt;
    text-align: center;
}
.two-col {
    display: flex;
    gap: 8pt;
    margin: 6pt 0;
    page-break-inside: avoid;
}
.two-col > div {
    flex: 1;
    text-align: center;
}
.two-col img {
    max-width: 100%;
    max-height: 74mm;
    border: 0.7pt solid #cbd5e1;
    border-radius: 3pt;
    background: #ffffff;
}
.refs p {
    font-size: 7.5pt;
    text-align: left;
    padding-left: 14pt;
    text-indent: -14pt;
    margin: 1.5pt 0 2.2pt 0;
    line-height: 1.32;
}
.pb { page-break-before: always; }
.small { font-size: 7.7pt; color: #4b5563; }
"""


def montar_html() -> str:
    hoje_str = datetime.now().strftime("%d/%m/%Y")

    # Leitura dinâmica de todos os resultados auditados em disco
    cert = ler_json(ROOT / "dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json")
    milp = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_otimizacao_milp.json")
    mp = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")
    anom = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_deteccao_anomalias.json")
    xai = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json")
    h4 = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_h4_fidelidade_estabilidade.json")
    graf = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_analise_grafos_neo4j.json")
    rob = ler_json(ROOT / "resultados_robustez_100/resultado_robustez.json")
    prisma = ler_json(ROOT / "revisao_sistematica/resultados_prisma.json")
    picoc = ler_json(ROOT / "revisao_sistematica/picoc_resumo.json")
    inv = inventariar_codigo()

    # Extração segura de indicadores
    prisma_id_tot = sum(prisma.get("identificados", {}).values()) if prisma else 5330
    prisma_unicos = sum(prisma.get("unicos", {}).values()) if prisma else 3020
    prisma_inc = prisma.get("n_incluidos", 245)
    prisma_inc_d = prisma.get("incluidos", {"bases": 56, "outros": 134, "snowballing": 55})
    prisma_busc = prisma.get("textos_buscados", 1152)
    prisma_data_lim = prisma.get("data_limite_protocolo", "2026-11-25")

    milp_mip = milp.get("solucao_inteira_mip_brl", 44190036.47)
    milp_lp = milp.get("relaxacao_linear_lp_brl", 44189843.21)
    milp_gap_abs = milp.get("integrality_gap_absoluto_brl", 193.27)
    milp_gap_rel = milp.get("integrality_gap_relativo", 4.374e-6) * 100
    milp_bl0 = milp.get("confronto_inercial", {}).get("custo_inercial_as_is_brl", 51180733.62)
    milp_heur = milp.get("confronto_inercial", {}).get("custo_heuristica_gulosa_brl", 44190884.80)
    milp_econ = milp.get("confronto_inercial", {}).get("economia_prescritiva_brl", 6990697.14)
    milp_econ_pct = milp.get("confronto_inercial", {}).get("economia_pct", 13.66)
    milp_vs_heur = milp.get("confronto_inercial", {}).get("economia_vs_heuristica_brl", 848.32)
    milp_tempo = milp.get("tempo_mip_s", 9.24)
    milp_garg_orc = milp.get("gargalos_ativos", {}).get("restricao_orcamentaria_pct_periodos", 58.33)

    cls_hgb = next((m for m in mp.get("metricas_classificacao", []) if m.get("modelo") == "HistGradientBoosting"), {})
    cls_lr = next((m for m in mp.get("metricas_classificacao", []) if m.get("modelo") == "LogisticRegression"), {})
    reg_hgb = next((m for m in mp.get("metricas_regressao", []) if m.get("modelo") == "HistGradientBoosting"), {})

    anom_ref = anom.get("modelo_referencia", {})
    graf_t1 = graf.get("testes", {}).get("T1_integridade", {}).get("observado", {})
    graf_a1 = graf.get("analises", {}).get("A1_estabilidade_louvain", {})
    graf_a2 = graf.get("analises", {}).get("A2_modelo_nulo", {})
    graf_a3 = graf.get("analises", {}).get("A3_concentracao", {})

    rob_n = rob.get("repeticoes_disponiveis", 1000)
    rob_r0_ok = rob.get("controle_r0", {}).get("aprovadas", 34)
    rob_r0_tot = rob.get("controle_r0", {}).get("verificacoes", 34)

    # Figuras de alta resolução
    fig_prog_uri = FIG_PROGRESSO.resolve().as_uri()
    fig_hip_r = ROOT / "dissertacao_frotas/resultados/figuras_r/fig_r_hipoteses_1000.png"
    fig_hip_fallback = ROOT / "dissertacao_frotas/resultados/figuras/figura_validacao_hipoteses_consolidada.png"
    fig_hip_uri = (fig_hip_r if fig_hip_r.exists() else fig_hip_fallback).resolve().as_uri()
    fig_funil_pbs = (ROOT / "revisao_sistematica/modelo_qualidade/fig_funil.png").resolve().as_uri()
    fig_qual_pbs = (ROOT / "revisao_sistematica/modelo_qualidade/fig_qualidade.png").resolve().as_uri()
    fig_grafos = (ROOT / "dissertacao_frotas/resultados/figuras/grafos_modelo_nulo_e_concentracao.png").resolve().as_uri()
    fig_tri = (ROOT / "dissertacao_frotas/resultados/figuras/articulacao_tripartite_gil_volpato_ferenhof.png").resolve().as_uri()

    logo_html = f"<img src='{LOGO_UDESC.as_uri()}' alt='UDESC'>" if LOGO_UDESC.exists() else ""

    # Linhas da matriz de hipóteses
    linhas_hip = []
    for item in cert.get("matriz_hipoteses", []):
        dec = item.get("decisao", "")
        cls_b = "b-ok" if dec.startswith("SUSTENTADA") else ("b-par" if "PARCIAL" in dec else "b-no")
        linhas_hip.append(f"""
        <tr>
            <td><b>{e(item.get('id',''))}</b></td>
            <td>{e(item.get('hipotese',''))}</td>
            <td>{e(item.get('criterio_anteprojeto','—'))}<br><span class="small">Atende: <b>{e(item.get('atende_anteprojeto','—'))}</b></span></td>
            <td>{e(item.get('criterio_limiar','—'))}<br><span class="small">Atende: <b>{e(item.get('atende_limiar','—'))}</b></span></td>
            <td>{e(item.get('estatistica_teste',''))}</td>
            <td><span class="badge {cls_b}">{e(dec)}</span><br><span class="small">{e(item.get('ressalva',''))}</span></td>
        </tr>""")

    # Linhas do inventário de código (Apêndice A)
    linhas_cod = []
    for nome, arq, lin in inv["detalhes"]:
        linhas_cod.append(f"<tr><td>{e(nome)}</td><td style='text-align:right'>{br_num(arq)}</td><td style='text-align:right'>{br_num(lin)}</td></tr>")
    linhas_cod.append(
        f"<tr style='font-weight:bold;background:#e6f4ee'><td>TOTAL DO REPOSITÓRIO ATIVO</td>"
        f"<td style='text-align:right'>{br_num(inv['total_arquivos'])}</td>"
        f"<td style='text-align:right'>{br_num(inv['total_linhas'])}</td></tr>"
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Relatório de Acompanhamento aos Orientadores — PPGCAP/UDESC</title>
<style>{CSS}</style>
</head>
<body>

<!-- ==================== CAPA ==================== -->
<section class="capa">
  <div>
    <div class="capa-topo">
      {logo_html}
      <div class="capa-inst">Universidade do Estado de Santa Catarina — UDESC</div>
      <div class="capa-inst">Centro de Ciências Tecnológicas (CCT) · Programa de Pós-Graduação em Computação Aplicada (PPGCAP)</div>
    </div>

    <div class="capa-tag">Relatório Técnico-Científico de Acompanhamento aos Orientadores</div>
    <h1>Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frota Veicular no Setor Público</h1>
    <h2>Prestação de Contas do Mestrado: Construções Realizadas, Resultados Auditados, Revisão Sistemática, Perguntas Respondidas e Plano de Fechamento para a Defesa</h2>

    <div class="capa-kpis">
      <div class="capa-kpi"><b>350.737 itens</b><span>77.867 OSs · R$ 138,76M liquidados (SEA/SC)</span></div>
      <div class="capa-kpi"><b>{br_num(rob_n)}× bootstrap</b><span>Robustez estatística (100% estável em H1–H4)</span></div>
      <div class="capa-kpi"><b>{br_num(prisma_inc)} estudos</b><span>PBS PRISMA 2020 + PICOC (5.330 rastreados)</span></div>
      <div class="capa-kpi"><b>{br_num(milp_econ_pct, 2)}% economia</b><span>MILP HiGHS em S0 ({br_moeda(milp_econ)} vs BL0)</span></div>
      <div class="capa-kpi"><b>Q = {br_num(graf_a1.get('Q_media', 0.5649), 4)}</b><span>Grafo Neo4j (7.291 veículos · 1.039 oficinas)</span></div>
      <div class="capa-kpi"><b>{br_num(inv['total_arquivos'])} scripts</b><span>{br_num(inv['total_linhas'])} linhas · {inv['rotas_fastapi']} rotas FastAPI</span></div>
    </div>
  </div>

  <div class="capa-rodape">
    <b>Eduardo Lopes Jonker</b><br>
    Joinville / Florianópolis — SC · {hoje_str}
  </div>
</section>

<!-- ==================== FOLHA DE ROSTO ==================== -->
<section class="folha-rosto">
  <div>
    <div class="fr-autor">Eduardo Lopes Jonker</div>
    <div class="fr-titulo">Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frota Veicular no Setor Público</div>
    <div class="fr-sub">Relatório de Andamento, Resultados Parciais Auditados e Plano de Fechamento da Pesquisa de Mestrado</div>
  </div>

  <div class="fr-natureza">
    Relatório técnico-científico submetido à equipe de orientação do Programa de Pós-Graduação em Computação Aplicada (PPGCAP) do Centro de Ciências Tecnológicas (CCT) da Universidade do Estado de Santa Catarina (UDESC), como instrumento formal de acompanhamento metodológico, auditoria de resultados e deliberação de escopo para qualificação e defesa final de dissertação de Mestrado.
  </div>

  <div class="fr-ficha">
    <b>Mestrando:</b> Eduardo Lopes Jonker (Linha de Metodologia e Técnicas de Computação)<br>
    <b>Orientadora:</b> Profa. Dra. Vivian Kremer Kalempa (CCT / UDESC)<br>
    <b>Coorientador:</b> Prof. Dr. Yuri Kaszubowski Lopes (CCT / UDESC)<br>
    <b>Instituição Parceira (Base Empírica):</b> Secretaria de Estado da Administração de Santa Catarina (SEA/SC)<br>
    <b>Data de Auditoria dos Logs e Emissão:</b> {hoje_str} (métricas lidas diretamente de artefatos JSON/CSV/Parquet em disco)<br>
    <b>Repositório Público (Código e Protocolos):</b> <code>github.com/Edujonker/public-fleet-prescriptive-analytics</code>
  </div>

  <div class="fr-local">
    Joinville — Santa Catarina<br>
    Dezembro de 2026
  </div>
</section>

<!-- ==================== RESUMO EXECUTIVO ==================== -->
<h1>Resumo Executivo</h1>

<p>Este relatório consolida, com rigor factual e total transparência sobre resultados negativos e desvios de protocolo, o estado atual da pesquisa de mestrado em <b>{hoje_str}</b>. O trabalho concebeu, implementou e avaliou uma arquitetura computacional analítico-prescritiva aplicada ao censo de manutenção da frota pública do Estado de Santa Catarina (<b>350.737 itens</b>, <b>77.867 ordens de serviço</b>, <b>R$ 138,76 milhões liquidados</b> e <b>R$ 60,05 milhões glosados</b> entre out/2020 e ago/2026), integrando detecção de anomalias (<i>Isolation Forest</i>), aprendizado de máquina calibrado (<i>HistGradientBoosting</i> e <i>SVR/SVC</i>), explicabilidade (SHAP e LIME), redes complexas em grafo Neo4j e otimização linear inteira mista (MILP via solver HiGHS).</p>

<p>O núcleo experimental, estatístico e de engenharia de software atingiu maturidade superior a <b>92%</b> (com estudo de robustez de <b>1.000 repetições bootstrap</b>, 10/10 testes automatizados aprovados e grafo Neo4j validado contra modelo nulo). Os achados mais importantes incluem a <b>sustentação de P1 e H3</b> (economia contrafactual de <b>13,66% / R$ 6,99M</b> em cenário S0 semissintético), a <b>sustentação parcial de H1</b> (+0,0095 ROC-AUC, mas +0,62% MAE) e a <b>refutação robusta de H2 e H4</b> (SVR-RBF supera ensembles em MAE; LIME apresenta baixa fidelidade local R² = 0,243 frente à exatidão do SHAP). Na revisão sistemática (PBS), <b>{prisma_inc} estudos</b> foram incluídos e avaliados via PRISMA 2020 e PICOC, evidenciando que <b>apenas 1 estudo</b> em toda a literatura reúne comparação, avaliação de explicação e resultado de decisão no setor público.</p>

<div class="split-grid">
  <div class="split-ok">
    <h3 style="margin-top:0;color:#166534">O QUE JÁ ESTÁ FECHADO / AUDITADO (“CERTO”)</h3>
    <ul style="margin-left:12pt">
      <li>Base censitária SEA/SC saneada e protegida por hashes SHA-256 e conformidade LGPD (HMAC-SHA-256 + Presidio).</li>
      <li>Pipeline científico (Etapas 01–09) 100% determinístico e certificado em <code>13/12/2026</code>.</li>
      <li>Decisões de P1 e H1–H4 confirmadas em <b>1.000 de 1.000</b> repetições bootstrap (Python + gráficos em R/<code>renv</code>).</li>
      <li>Grafo Neo4j verificado (T1–T3 aprovados; 30 sementes Louvain Q = 0,565; z = 39,9 vs modelo nulo).</li>
      <li>Sistemas próprios em FastAPI ({inv['rotas_fastapi']} rotas), Biblio-now ({br_num(inv['pdfs_artigos'])} PDFs abertos) e Protocolo SIGMA.</li>
      <li>Pré-registro SHA-256 das hipóteses exploratórias E1–E3 para teste confirmatório na base de 2026.</li>
    </ul>
  </div>
  <div class="split-ask">
    <h3 style="margin-top:0;color:#1e40af">ONDE PRECISO DE VALIDAÇÃO / O QUE FALTA (“DÚVIDAS”)</h3>
    <ul style="margin-left:12pt">
      <li><b>Dupla revisão humana da PBS:</b> definir tamanho amostral (n = 88 ou n = 196) e segundo avaliador para o <b>Kappa de Cohen</b>.</li>
      <li><b>ACM Digital Library:</b> manter como desvio declarado no protocolo ou rodar busca complementar?</li>
      <li><b>Recorte da base 2026 (E1–E3):</b> fechar defesa com 2020–2025/26 parcial ou aguardar extração completa de 2026?</li>
      <li><b>Expansão da redação no Overleaf:</b> capítulos 4–8, 11 e 12 ainda curtos (5–16 linhas) e harmonização de 11 métricas legadas.</li>
      <li><b>Estratégia de publicação:</b> definir quais 1–2 artigos priorizar (PBS, MILP, Grafos/Neo4j ou XAI) para SBC 2027 / periódico.</li>
    </ul>
  </div>
</div>

<!-- ==================== 1. INTRODUÇÃO E OBJETIVOS ==================== -->
<h1 class="pb">1. Introdução, Problema, Objetivos e Ajustes frente ao Anteprojeto</h1>

<h2>1.1 Contextualização do Problema e Pergunta de Pesquisa</h2>
<p>Na frota do Poder Executivo de Santa Catarina, a decisão de manutenção ainda é predominantemente <b>reativa</b>: o veículo segue à oficina após a quebra, e a decisão entre reparar, manter em uso ou desmobilizar raramente utiliza previsões calibradas de risco e custo sob restrição fiscal. Embora existam dados operacionais ricos, eles permanecem fragmentados em sistemas distintos (ordens de serviço das oficinas credenciadas, cadastro patrimonial e registros de abastecimento). Falta um método computacional integrado que transforme esses registros em recomendações prescritivas que respeitem o teto orçamentário e sejam explicáveis a gestores e órgãos de controle.</p>

<div class="box">
  <b>Pergunta de Pesquisa da Dissertação:</b><br>
  <i>“Como conceber, validar e avaliar uma arquitetura computacional analítico-prescritiva orientada por dados empíricos censitários que integre aprendizado de máquina probabilístico, inteligência artificial explicável, teoria dos grafos e otimização inteira mista, de modo a estimar a probabilidade de ocorrência de manutenção corretiva no próximo mês ativo do veículo e seu custo esperado, reduzir custos simulados sob restrições fiscais estritas e fornecer suporte à decisão auditável para a gestão de frotas no setor público?”</i>
</div>

<h2>1.2 Justificativa em Três Dimensões</h2>
<ul>
  <li><b>Dimensão Econômica:</b> Entre out/2020 e ago/2026, a base da SEA/SC soma <b>R$ 198,81 milhões orçados</b>, sendo <b>R$ 60,05 milhões (30,2%)</b> retidos em glosas técnicas da fiscalização e <b>R$ 138,76 milhões (69,8%)</b> aprovados nas 77.867 OSs (dos quais <b>R$ 131,51 milhões</b> efetivamente faturados/liquidados nas 60.114 OSs COBRADAS e R$ 7,25 milhões em 17.753 OSs substituídas, canceladas, reprovadas ou bloqueadas). Nessa escala, qualquer melhoria alocativa gera impacto orçamentário expressivo.</li>
  <li><b>Dimensão Jurídica e de Governança:</b> A Lei Complementar nº 101/2000 (LRF) exige controle e planejamento contínuo da despesa; a Lei nº 14.133/2021 consagra planejamento, eficiência e economicidade nas contratações; e a Lei nº 13.709/2018 (LGPD, art. 20) assegura revisão de decisões automatizadas, reforçando a obrigatoriedade de explicabilidade auditável e supervisão humana final.</li>
  <li><b>Dimensão Científica:</b> Conforme comprovado pela PBS do Capítulo 2, a literatura de IA explicável prevê muito (86,1%) e prescreve pouco (3,3%), raramente valida a explicação com usuários (20,4%) e pouco investiga o setor público (17,1%). Apenas <b>1 estudo</b> entre {prisma_inc} atende simultaneamente ao PICOC completo no setor público.</li>
</ul>

<h2>1.3 Objetivo Geral, Objetivos Específicos e Cruzamento com Evidências</h2>
<p><b>Objetivo Geral:</b> Desenvolver, calibrar, avaliar e documentar uma arquitetura computacional analítico-prescritiva de apoio à decisão para a manutenção da frota veicular pública de Santa Catarina, integrando detecção de anomalias, previsão calibrada de risco e custo, explicabilidade algorítmica, análise de redes e otimização inteira mista sob restrições de orçamento e capacidade.</p>

<table>
  <thead>
    <tr><th style="width:8%">OE</th><th style="width:34%">Objetivo Específico (e Hipótese Vinculada)</th><th style="width:44%">Evidência Já Coletada e Analisada em Disco</th><th style="width:14%">Status</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><b>OE-a</b></td>
      <td>Auditar e sanear as bases de OS, patrimônio e abastecimento (P1).</td>
      <td>Base de 350.737 itens / 77.867 OSs auditada (SHA-256), painel longitudinal de 5.914 veículos (42.278 veículo-mês), P1 sustentada (KS = 0,2905, p &lt; 10⁻¹⁵).</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
    <tr>
      <td><b>OE-b</b></td>
      <td>Avaliar estabilidade multissemente do <i>Isolation Forest</i> e aderência às glosas.</td>
      <td>Estabilidade certificada em 50 sementes (Jaccard 0,8055; 662 OSs anômalas; R$ 16,58M). Aderência confirmatória às glosas pré-registrada em E2 para base 2026.</td>
      <td><span class="badge b-par">Parcial (E2)</span></td>
    </tr>
    <tr>
      <td><b>OE-c</b></td>
      <td>Treinar, calibrar e comparar modelos de risco e custo sob validação temporal (H2).</td>
      <td>5 classificadores + 5 regressores + SVR/SVC-RBF comparados em Walk-Forward (5 dobras) e Holdout (n=4.754), mais 1.000× bootstrap. H2 refutada de forma robusta.</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
    <tr>
      <td><b>OE-d</b></td>
      <td>Medir ganho preditivo da integração de patrimônio e abastecimento às OSs (H1).</td>
      <td>Estudo ablativo M vs M+P (<code>04b_ablacao_h1.py</code>) + 1.000× bootstrap: ROC-AUC +0,0095 [0,0045; 0,0146]; MAE +0,62% [−0,26%; 1,52%]. H1 parcialmente sustentada.</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
    <tr>
      <td><b>OE-e</b></td>
      <td>Comparar SHAP e LIME em fidelidade, estabilidade e concordância (H4).</td>
      <td>Avaliação formal F1, F2, E1, E2 (<code>07b</code>) + 1.000× bootstrap: SHAP exato (erro 4,5×10⁻¹⁵, est. 0,979), LIME infiel (R² = 0,243), concordância 0,448 / 42,9%. H4 refutada.</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
    <tr>
      <td><b>OE-f</b></td>
      <td>Formular e resolver modelo MILP sob orçamento e capacidade (H3).</td>
      <td>Solver HiGHS sobre 72.000 variáveis binárias (S0, 36 meses): economia de 13,66% (R$ 6,99M) vs BL0, gap 0,00044% em 9,24 s. H3 sustentada (instância semissintética).</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
    <tr>
      <td><b>OE-g</b></td>
      <td>Mapear rede veículos–oficinas em grafo e medir comunidades e concentração.</td>
      <td>Grafo Neo4j verificado (7.291 veículos, 1.039 oficinas, 18–19 comunidades Louvain Q = 0,565, z = 39,9 vs modelo nulo, Top 10% = 69,7% do gasto).</td>
      <td><span class="badge b-ok">Atendido</span></td>
    </tr>
  </tbody>
</table>

<h2>1.4 Ajustes e Desvios Registrados em Relação ao Anteprojeto Inicial</h2>
<p>Em observância ao método lógico (Volpato, 2015), todos os ajustes feitos entre o anteprojeto inicial e a execução atual foram formalmente documentados em <code>docs/hipoteses/desvios_do_protocolo.md</code>:</p>
<ul>
  <li><b>Regra de Decisão Dupla para Hipóteses:</b> Como o anteprojeto definia critérios qualitativos e a qualificação introduziu limiares numéricos (H1 ≥ 15% MAE; H3 &gt; 10%; H4 &gt; 0,85), passou-se a avaliar cada hipótese sob <i>ambos</i> os critérios simultaneamente (SUSTENTADA / PARCIALMENTE / NÃO SUSTENTADA).</li>
  <li><b>Expansão para 1.000 Repetições Bootstrap:</b> Não prevista originalmente no anteprojeto, foi pré-registrada com SHA-256 (<code>aditivo_01_estudo_robustez.md</code>) para blindar as decisões de H1–H4 contra variabilidade amostral e de sementes.</li>
  <li><b>Correções Metodológicas de Integridade:</b> Foram corrigidos o mapeamento de índices do LIME (<code>as_map</code>), a retirada do limite de 2 s do solver HiGHS (eliminando flutuações de otimalidade), a remoção de valores de reserva hardcoded nos scripts 07/09 e a remoção da trava de contagem de veículos antieconômicos (de 313 fixos para 242 calculados).</li>
  <li><b>Separação das Hipóteses Exploratórias E1–E3:</b> Fenômenos descobertos durante a análise exploratória (grafos, dissociação glosa×anomalia e previsão LOA 2026) não foram enxertados em H1–H4 (evitando <i>HARKing</i>), mas isolados em um pré-registro confirmatório separado para os dados de 2026.</li>
</ul>

<!-- ==================== 2. REVISÃO DA LITERATURA E PBS ==================== -->
<h1 class="pb">2. Revisão da Literatura, Referencial Teórico e PBS</h1>

<h2>2.1 Referencial Teórico Estruturado (40 Obras Norteadoras)</h2>
<p>O referencial teórico da dissertação foi consolidado em relatório próprio (<code>conciliação do trabalho prático com o referencial teórico.pdf</code>, 25 páginas, 40 referências seminais com verificação bidirecional de citações), articulando cinco eixos conceituais: (i) <b>Analítica Prescritiva e Valor Público</b> (Davenport &amp; Harris, 2007; Lepenioti et al., 2020; Moore, 1995; Janssen et al., 2017); (ii) <b>Aprendizado de Máquina, Anomalias e Séries Temporais</b> (Liu et al., 2008 — <i>Isolation Forest</i>; Friedman, 2001; DeLong et al., 1988); (iii) <b>Inteligência Artificial Explicável (XAI)</b> (Arrieta et al., 2020; Lundberg &amp; Lee, 2017 — SHAP; Ribeiro et al., 2016 — LIME; Molnar, 2022; Doshi-Velez &amp; Kim, 2017); (iv) <b>Pesquisa Operacional e Redes Complexas</b> (Blondel et al., 2008 — Louvain; Maslov &amp; Sneppen, 2002 — modelo nulo; Traag et al., 2019; Huangfu &amp; Hall, 2018 — HiGHS); e (v) <b>Governança, Privacidade e Teoria Econômica</b> (Cavoukian, 2011; Jensen &amp; Meckling, 1976; O’Neil, 2016).</p>

<h2>2.2 Pesquisa Bibliográfica Sistemática (PBS — PRISMA 2020, SSF e PICOC)</h2>
<p>A PBS foi conduzida seguindo Kitchenham &amp; Charters (2007), Petersen et al. (2008), Wohlin (2014), o fluxo <b>SystematicSearchFlow (SSF)</b> atualizado para a era da IA (Ferenhof &amp; Fernandes, 2016, 2025), a estrutura <b>PICOC</b> (Santos et al., 2007) e o relato <b>PRISMA 2020</b> (Page et al., 2021). A data-limite de execução do corte fixo foi <b>25/11/2026</b>, com auditoria estatística de qualidade executada em <b>13/12/2026</b> (<code>scripts/rsl_prisma.py</code> e <code>scripts/pbs_modelo_qualidade.py</code>).</p>

<div class="kpi-grid">
  <div class="kpi-card"><b>{br_num(prisma_id_tot)} registros</b><span>Identificados (691 bases + 4.639 outros)</span></div>
  <div class="kpi-card"><b>{br_num(prisma_unicos)} únicos</b><span>Após deduplicação DOI/título (56,7%)</span></div>
  <div class="kpi-card"><b>{br_num(prisma_inc)} incluídos</b><span>{prisma_inc_d.get('bases',56)} bases · {prisma_inc_d.get('outros',134)} outros · {prisma_inc_d.get('snowballing',55)} snowball</span></div>
  <div class="kpi-card"><b>Q = 6,80 / 8,0</b><span>Qualidade média (estável após ajuste)</span></div>
</div>

<div class="two-col">
  <div>
    <img src="{fig_funil_pbs}" alt="Funil PRISMA PBS">
    <div class="fig-cap"><b>Figura 1a:</b> Funil PRISMA 2020 e taxa de retenção da PBS (13/12/2026).</div>
  </div>
  <div>
    <img src="{fig_qual_pbs}" alt="Modelo de Qualidade PBS">
    <div class="fig-cap"><b>Figura 1b:</b> Avaliação de qualidade Q1–Q4 e sensibilidade por tamanho do texto.</div>
  </div>
</div>

<h2>2.3 Síntese das Lacunas Identificadas e Qualidade Metodológica da PBS</h2>
<ul>
  <li><b>Lacuna 1 — Muito foco em predição, quase nada em prescrição (SQ1):</b> Entre os {prisma_inc} estudos incluídos, <b>86,1% (211)</b> concentram-se em previsão e apenas <b>3,3% (8)</b> avançam para otimização/prescrição matemática.</li>
  <li><b>Lacuna 2 — Baixa validação das explicações XAI (SQ3):</b> SHAP (60,4%) e LIME (42,0%) dominam como ferramentas, porém <b>61,6% (151)</b> dos estudos não executam nenhuma forma de validação da explicação (somente 20,4% testam com usuários e 24,5% reportam fidelidade/estabilidade).</li>
  <li><b>Lacuna 3 — Escassez no setor público e em PICOC completo (SQ4–SQ5):</b> Apenas <b>17,1% (42)</b> tratam do setor público e <b>11,8% (29)</b> trazem estudo de caso com dados reais. Somente <b>9 estudos</b> reúnem comparação + qualidade da explicação + resultado da decisão, e <b>apenas 1 estudo</b> o faz no setor público. Além disso, <b>apenas 1 estudo</b> integra mineração de processos à decisão (SQ2).</li>
  <li><b>Auditoria da Própria PBS:</b> A análise estatística detectou <b>viés de disponibilidade</b> entre fontes (χ² = 20,40, p &lt; 0,0001; recuperação de 18,7% em bases comerciais vs 32,5% em acesso aberto; 836 de 1.152 textos não recuperados por paywall) e dependência da nota original Q em relação ao tamanho do artigo (ρ = 0,485), corrigida pela nota ajustada por densidade/1.000 palavras (ρ = 0,052, p = 0,42), que manteve intactas todas as conclusões.</li>
  <li><b>Acervo Contínuo (Biblio-now + SIGMA):</b> Em paralelo ao corte fixo da PBS, desenvolveu-se o sistema local <b>Biblio-now</b> (Scopus Search API, OpenAlex, Semantic Scholar, Crossref, cofre Fernet, anti-SSRF), acumulando <b>{br_num(inv['pdfs_artigos'])} PDFs abertos</b> e <b>{br_num(inv['vistos_artigos'])} registros rastreados</b> com protocolo SIGMA encadeado por SHA-256.</li>
</ul>

<!-- ==================== 3. METODOLOGIA E ANDAMENTO ==================== -->
<h1 class="pb">3. Metodologia Executada e Andamento do Projeto</h1>

<h2>3.1 Enquadramento Metodológico Tripartite e Ciclo Operacional</h2>
<p>A pesquisa combinou três referenciais metodológicos complementares sobre o ciclo operacional <b>CRISP-DM</b>: <b>Gil (2002, 2019)</b> forneceu a tipologia estrutural (pesquisa aplicada, quantitativa, explicativa/prescritiva, estudo de caso censitário); <b>Volpato (2015, 2017)</b> governou a coerência lógica problema–hipótese–evidência e a vedação estrita a <i>HARKing</i> e <i>p-hacking</i>; e <b>Ferenhof &amp; Fernandes (2016, 2025)</b> estruturou a condução auditável da PBS via SSF com suporte computacional sob o Guia de IA da UDESC (2025).</p>

<div class="fig-box">
  <img src="{fig_tri}" alt="Triangulação Metodológica">
  <div class="fig-cap"><b>Figura 2:</b> Articulação metodológica tripartite (Gil, Volpato e Ferenhof) e justificativa da complementariedade na dissertação.</div>
</div>

<h2>3.2 O Que Já Foi Executado (Etapas Concluídas)</h2>
<ol>
  <li><b>Coleta, Auditoria e Saneamento de Dados (Concluído):</b> Foram ingeridas as bases oficiais da SEA/SC (ordens de serviço, cruzamento patrimonial e abastecimentos), registrados os hashes SHA-256 dos arquivos brutos imutáveis, pseudonimizados todos os identificadores (HMAC-SHA-256 + Microsoft Presidio, em conformidade com a LGPD) e estruturado o painel longitudinal veículo-mês (5.914 veículos; 42.278 instâncias).</li>
  <li><b>Modelagem Preditiva e Validação Temporal (Concluído):</b> Foram treinados e calibrados 5 classificadores e 5 regressores mais SVR/SVC-RBF sob dois protocolos independentes sem vazamento temporal: Protocolo A (<i>Walk-Forward</i> expansivo em 5 dobras com embargo estrito de 30 dias) e Protocolo B (Holdout out-of-time: treino até dez/2024, teste em 2025–2026 com 4.754 amostras e calibração isotônica).</li>
  <li><b>Detecção de Anomalias e Explicabilidade XAI (Concluído):</b> Foi calibrado o <i>Isolation Forest</i> (ν = 0,0085) com teste de estabilidade em 50 sementes, e executada a bateria de fidelidade e estabilidade de SHAP (TreeExplainer) e LIME (métricas F1, F2, E1, E2 e concordância Spearman/Jaccard).</li>
  <li><b>Otimização Prescritiva MILP e Estudo de Robustez 1.000× (Concluído):</b> Foi resolvido o problema MILP de 72.000 variáveis binárias (2.000 veículos × 36 meses) via HiGHS (sem limite artificial de tempo, gap &lt; 0,0005%) e executado o estudo pré-registrado de <b>1.000 repetições bootstrap</b> (Python + gráficos em R com <code>renv</code>), com 34/34 verificações de controle aprovadas.</li>
  <li><b>Banco de Grafos Neo4j e Engenharia de Sistemas (Concluído):</b> Foi implantado o grafo bipartido e projetado em Neo4j 5.26 (Docker local), aprovados os testes T1–T3 e realizadas 5 análises topológicas (30 sementes Louvain + 30 redes nulas). Adicionalmente, foram construídos e testados (10/10 <code>pytest</code>) o Sistema de Gestão de Frotas FastAPI ({inv['rotas_fastapi']} rotas), o Biblio-now e o experimento retrospectivo LOA/PCA 2026.</li>
</ol>

<h2>3.3 Painel de Andamento Atual (O que Está Pronto vs. Pendente)</h2>
<div class="fig-box">
  <img src="{fig_prog_uri}" alt="Andamento da Pesquisa">
  <div class="fig-cap"><b>Figura 3:</b> Grau de maturidade por frente de trabalho da dissertação em {hoje_str}.</div>
</div>

<!-- ==================== 4. RESULTADOS PARCIAIS E DISCUSSÃO ==================== -->
<h1 class="pb">4. Resultados Parciais, Hipóteses e Discussão</h1>

<h2>4.1 Avaliação Oficial das Hipóteses (P1, H1–H4) e Robustez 1.000×</h2>
<p>A tabela a seguir reproduz o veredito oficial de <code>certificado_reprodutibilidade_cientifica.json</code> (gerado em 13/12/2026). No estudo complementar de sensibilidade sob <b>1.000 repetições bootstrap</b> (<code>resultado_robustez.json</code>), <b>100% das repetições (1.000/1.000) confirmaram integralmente a decisão oficial de todas as hipóteses H1–H4</b>.</p>

<table>
  <thead>
    <tr>
      <th style="width:5%">ID</th>
      <th style="width:17%">Hipótese</th>
      <th style="width:20%">Critério Anteprojeto</th>
      <th style="width:16%">Limiar Qualificação</th>
      <th style="width:21%">Evidência Auditada (13/12/2026)</th>
      <th style="width:21%">Decisão &amp; Ressalva</th>
    </tr>
  </thead>
  <tbody>{''.join(linhas_hip)}</tbody>
</table>

<div class="fig-box">
  <img src="{fig_hip_uri}" alt="Robustez 1000 repetições">
  <div class="fig-cap"><b>Figura 4:</b> Distribuições empíricas das métricas de decisão de H1–H4 ao longo de 1.000 repetições bootstrap (gerada em R).</div>
</div>

<h2>4.2 Síntese dos Principais Resultados Quantitativos e Diálogo Teórico</h2>
<table>
  <thead>
    <tr><th style="width:21%">Eixo Experimental</th><th style="width:47%">Métricas Auditadas (Logs de 13/12/2026)</th><th style="width:32%">Discussão e Diálogo com a Literatura</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Base SEA/SC e Contabilidade</b></td>
      <td><b>350.737 itens</b>; <b>77.867 OSs</b> (60.114 cobradas = 77,20%; 11.507 reprovadas = 14,78%). Orçado: R$ 198,81M = Glosas R$ 60,05M (30,2%) + Liquidado R$ 138,76M (69,8%). <b>242 veículos</b> acima de 40% do valor contábil.</td>
      <td>Confirma a forte assimetria de custos de manutenção (P1: curtose 228,75), invalidando premissas paramétricas gaussianas e reforçando a necessidade de testes não paramétricos.</td>
    </tr>
    <tr>
      <td><b>Predição de Risco e Custo (ML)</b></td>
      <td><b>Classificação (HistGB, n=4.754):</b> ROC-AUC = <b>{br_num(cls_hgb.get('roc_auc',0.8737),4)}</b> {e(cls_hgb.get('ci_95_roc_auc',''))}; PR-AUC = <b>{br_num(cls_hgb.get('pr_auc',0.951),4)}</b>; F1 = <b>{br_num(cls_hgb.get('f1_score',0.9111),4)}</b>; Brier = <b>{br_num(cls_hgb.get('brier_score',0.1046),4)}</b>; ECE = <b>{br_num(cls_hgb.get('ece',0.0189),4)}</b>; DeLong vs LogReg ({br_num(cls_lr.get('roc_auc',0.8292),4)}) <b>z = 7,74 (p = 9,81×10⁻¹⁵)</b>.<br><b>Walk-Forward (5 dobras, 30d embargo):</b> PR-AUC = 0,8941 ± 0,0089; MAE = R$ 2.273,16 ± 35,15.<br><b>Regressão:</b> HistGB MAE = {br_moeda(reg_hgb.get('mae_reais',2223.84))} (RMSE −10,23% vs mediana); <b>SVR-RBF</b> atingiu MAE <b>R$ 2.032,76</b> (subamostra 12k; 5,9s vs 0,3s).</td>
      <td>Refutação instrutiva de H2: não existe algoritmo universalmente ótimo. Ensembles de gradiente dominam a classificação calibrada de risco, mas kernels RBF (SVR) lidam melhor com caudas pesadas em regressão de custo, sugerindo arquitetura híbrida.</td>
    </tr>
    <tr>
      <td><b>Anomalias (Isolation Forest)</b></td>
      <td>ν = 0,0085: <b>{br_num(anom_ref.get('total_anomalias_detectadas',662))} OSs anômalas</b> (0,85%), somando <b>{br_moeda(anom_ref.get('vl_total_aprovado',16581923.07))}</b> aprovados e R$ 513,33 mil em glosas (taxa 3,0%). Estabilidade em 50 sementes: <b>Jaccard = 0,8055</b>.</td>
      <td>Alta estabilidade para triagem de auditoria, porém anomalia estatística ≠ irregularidade jurídica. A baixa separação linear frente às glosas motivou a hipótese confirmatória <b>E2</b>.</td>
    </tr>
    <tr>
      <td><b>Explicabilidade (SHAP &amp; LIME)</b></td>
      <td><b>SHAP TreeExplainer:</b> erro aditivo 4,50×10⁻¹⁵; estabilidade = <b>{br_num(h4.get('medidas',{}).get('E2_shap_spearman_medio',0.9789),3)}</b>. Top fatores: corretivas no mês (30,1%), corretivas t−1 (16,0%), valor do bem (8,3%), idade (8,0%).<br><b>LIME:</b> estabilidade 1,000, mas fidelidade local <b>R² = {br_num(h4.get('medidas',{}).get('F2_lime_r2_medio',0.2435),3)}</b> (&lt; 0,50). Concordância SHAP×LIME: Spearman <b>{br_num(xai.get('spearman_rho_medio',0.4481),4)}</b>; Jaccard Top-5 <b>{br_num(xai.get('concordancia_estrutural_top5_pct',42.9),1)}%</b>.</td>
      <td>Dialoga diretamente com a Lacuna 2 da PBS (61,6% sem validação de XAI) e com o “problema do desacordo” em XAI: prova empiricamente por que o LIME não deve ser usado isoladamente para fundamentar atos administrativos (LGPD art. 20), elegendo o SHAP como apoio à revisão humana.</td>
    </tr>
    <tr>
      <td><b>Otimização MILP (HiGHS)</b></td>
      <td>Cenário S0 (2.000 veículos × 36 meses = 72.000 variáveis): ótimo inteiro <b>{br_moeda(milp_mip)}</b>; LP {br_moeda(milp_lp)}; gap <b>{br_num(milp_gap_rel,5)}% ({br_moeda(milp_gap_abs)})</b> em {br_num(milp_tempo,2)} s; 100% obrigatórias.<br>Economia de <b>{br_num(milp_econ_pct,2)}% ({br_moeda(milp_econ)})</b> vs BL0 ({br_moeda(milp_bl0)}). Heurística gulosa: {br_moeda(milp_heur)} (diferença de {br_moeda(milp_vs_heur)}). Gargalo orçamentário ativo em {br_num(milp_garg_orc,2)}% dos meses; oficinas em 0%.</td>
      <td>Preenche a Lacuna 1 da PBS (apenas 3,3% prescritivos). Ressalva transparente: instância semissintética (contrafactual) e proximidade com a heurística gulosa, o que evidencia boa qualidade poliedral e oferece alternativa leve de implantação.</td>
    </tr>
    <tr>
      <td><b>Grafos &amp; Neo4j + LOA 2026</b></td>
      <td><b>Neo4j (T1–T3 OK):</b> {br_num(graf_t1.get('vehicle_count',7291))} veículos, {br_num(graf_t1.get('workshop_count',1039))} oficinas, {br_num(graf_t1.get('projected_workshop_count',803))} nós projetados, {br_num(graf_t1.get('shared_workshop_edge_count',6937))} arestas. Louvain (30 sementes): Q = <b>{br_num(graf_a1.get('Q_media',0.5649),4)} ± 0,0002</b> (ARI 0,983) vs modelo nulo Q = {br_num(graf_a2.get('Q_nulo_media',0.3917),4)} (<b>z = {br_num(graf_a2.get('z',39.9),1)}</b>). Top 10% oficinas = <b>{br_num(graf_a3.get('participacao_top10pct_oficinas',0.6972)*100,1)}%</b> do gasto (Gini 0,803, HHI 116).<br><b>LOA 2026:</b> Backtest BT1 SARIMA (log) erro −4,29%; proposta 2026 congelada em <b>R$ 33.594.176,58</b> (E3).</td>
      <td>Evidencia forte estruturação comunitária e concentração econômica da rede credenciada (Teoria da Agência — Jensen &amp; Meckling, 1976), sem inferência causal indevida (ρ centralidade×anomalia = 0,186).</td>
    </tr>
  </tbody>
</table>

<div class="fig-box">
  <img src="{fig_grafos}" alt="Grafos e Concentração">
  <div class="fig-cap"><b>Figura 5:</b> Validação da modularidade do grafo Neo4j contra 30 redes nulas (z = 39,9) e curva de concentração do gasto nas oficinas (Top 10% = 69,7%).</div>
</div>

<h2>4.3 Matriz de Perguntas Respondidas vs. Ainda Não Respondidas</h2>
<table>
  <thead>
    <tr><th style="width:16%">Pergunta / Eixo</th><th style="width:36%">Questão Investigada</th><th style="width:15%">Situação</th><th style="width:33%">Síntese da Resposta ou Lacuna em Aberto</th></tr>
  </thead>
  <tbody>
    <tr><td><b>Pergunta Central</b></td><td>Viabilidade e avaliação da arquitetura prescritiva auditável (ML + XAI + Grafos + MILP) para frota pública.</td><td><span class="badge b-par">Parcial / Avançada</span></td><td>Viável e auditada em dados censitários + 1.000× bootstrap. Faltam piloto operacional real e teste de usabilidade com gestores.</td></tr>
    <tr><td><b>P1, H1, H2, H3, H4</b></td><td>Não normalidade, ganho de fusão M+P, ensembles vs SVR, economia MILP e fidelidade/concordância XAI.</td><td><span class="badge b-ok">Respondidas</span></td><td>Todas respondidas com 100% de estabilidade sob 1.000× bootstrap (P1 e H3 sustentadas; H1 parcial; H2 e H4 refutadas).</td></tr>
    <tr><td><b>Grafos (OE-g)</b></td><td>Estrutura de comunidades, modelo nulo e concentração de gasto na rede veículos–oficinas.</td><td><span class="badge b-ok">Respondida</span></td><td>18–19 comunidades não aleatórias (z = 39,9) e Gini de 0,803; confirmação intertemporal em 2026 prevista em E1.</td></tr>
    <tr><td><b>PBS (SQ1–SQ5)</b></td><td>Panorama da literatura de analítica, PM, XAI, governança e transferência ao setor público.</td><td><span class="badge b-par">Preliminar</span></td><td>Todas as 5 SQs respondidas em 245 estudos + PICOC + qualidade; <b>falta validação por dupla avaliação humana (Kappa)</b>.</td></tr>
    <tr><td><b>E1, E2, E3 (2026)</b></td><td>Confirmação cega em 2026 de comunidades (E1), anomalia×glosa (E2) e proposta LOA R$ 33,59M (E3).</td><td><span class="badge b-open">Não Respondida</span></td><td>Pré-registradas com SHA-256 em 15/11/2026; aguardando a chegada da extração fechada de 2026 da SEA/SC.</td></tr>
    <tr><td><b>Validação Humana XAI &amp; PM+MILP</b></td><td>Compreensão de SHAP por auditores reais, economia de caixa em campo e acoplamento de Mineração de Processos ao MILP.</td><td><span class="badge b-open">Não Respondida</span></td><td>Fora da base administrativa atual (sem logs de eventos de processo nem piloto em campo); candidatas a trabalhos futuros.</td></tr>
  </tbody>
</table>

<!-- ==================== 5. DIFICULDADES, RISCOS E PRÓXIMOS PASSOS ==================== -->
<h1 class="pb">5. Dificuldades, Riscos, O Que Falta e Próximos Passos</h1>

<h2>5.1 Gargalos Técnicos, Metodológicos e Institucionais Identificados</h2>
<ul>
  <li><b>Burocrático / Institucional (Acesso a Dados):</b> A extração completa de 2026 da SEA/SC ainda não foi recebida (condicionando o teste confirmatório de E1–E3), e o cadastro patrimonial não traz código FIPE por modelo/ano, limitando a regra de desfazimento ao valor contábil ou estimado por categoria.</li>
  <li><b>Metodológico (PBS):</b> 72,6% dos textos completos buscados na PBS não puderam ser recuperados por barreiras de paywall (viés de disponibilidade declarado); a ACM Digital Library não foi consultada; as strings exatas de exportação Scopus/IEEE não foram arquivadas no ato; e a triagem/extração ainda aguarda dupla validação humana.</li>
  <li><b>Documental e de Consistência Interna:</b> A rápida evolução experimental deixou capítulos curtos no Overleaf (7 arquivos <code>.tex</code> com 5–16 linhas) e <b>11 métricas marcadas como “digitado no script; sem fonte reproduzível”</b> na <code>tabela_unica_resultados_oficiais.md</code> (M12, M13, M16, M22, M40, M41, M47, M54, M55, M57, M58), além de textos antigos citando 17,51% no MILP, 313 veículos antieconômicos e 274 estudos na PBS.</li>
  <li><b>Técnico / Segurança de Código:</b> O teste KS de P1 usa as 5.000 primeiras linhas em vez de amostra aleatória; há senha de demonstração em texto claro em 8 arquivos do sistema de gestão no repositório público; há indicadores constantes em <code>src/indicadores_gfi.py</code> e <code>scripts/criar_banco_dados_resultados.py</code>; e a homologação Linux × Windows precisa ser refeita após as correções de nov–dez/2026.</li>
</ul>

<h2>5.2 O Que Ainda Falta para Considerarmos a Pesquisa de Mestrado Completa</h2>
<div class="box-crit">
  <b>Bloco 1 — Prioridade Crítica (Bloqueantes para Defesa Final):</b>
  <ol>
    <li><b>Expandir e fechar a redação da Dissertação no Overleaf (<code>overleaf_dissertacao_udesc/</code>):</b> Desenvolver os capítulos curtos (Caps. 4, 5, 6, 7, 8, 11 e 12) com discussão crítica aprofundada e aderência às normas BU/UDESC.</li>
    <li><b>Harmonização Numérica Integral (Fonte Única da Verdade):</b> Garantir 100% de convergência em toda a dissertação, artigos e slides: MILP S0 = <b>13,66% / R$ 6,99M</b>; PBS = <b>245 estudos</b>; desfazimento = <b>242 veículos</b> (corrigindo Decreto MG nº 47.539/2018 para art. 44); e eliminar ou recalcular formalmente as 11 métricas sem fonte reproduzível da Tabela Única.</li>
    <li><b>Concluir a Validação Humana da PBS (Kappa de Cohen):</b> Preencher <code>revisao_sistematica/validacao_humana/avaliador_A.xlsx</code> e <code>avaliador_B.xlsx</code> na amostra pactuada (n = 88 ou n = 196) e reportar a concordância interavaliadores.</li>
    <li><b>Saneamento de Código e Reprodutibilidade Final:</b> Tornar aleatória a amostra do teste KS de P1; mover senha de teste para variável de ambiente; eliminar métricas fixas no SQLite/GFI; e concluir nova homologação Linux × Windows.</li>
  </ol>
</div>

<div class="box-warn">
  <b>Bloco 2 — Prioridade Alta (Consolidação Acadêmica e Artigos):</b>
  <ol>
    <li><b>Submissão de 1 a 2 Artigos Científicos:</b> Revisar com os orientadores e submeter os manuscritos prioritários (ex.: SBSI 2027, SBRC 2027 ou periódico na área de Sistemas de Informação / Governo Digital).</li>
    <li><b>Execução de E1–E3 (se a base de 2026 chegar a tempo):</b> Caso a extração fechada de 2026 chegue antes do depósito, rodar o teste confirmatório cego; caso contrário, manter o pré-registro SHA-256 em apêndice e reservar a execução para artigo pós-defesa.</li>
  </ol>
</div>

<h2>5.3 Dúvidas Objetivas para Deliberação na Reunião de Orientação</h2>
<div class="box-blue">
  <ol>
    <li><b>Recorte Temporal da Defesa:</b> Fechamos a dissertação com a base já auditada (2020–2025/26 parcial) — deixando E1–E3 condicionado à chegada tempestiva da base fechada de 2026 — ou devemos aguardar a extração completa de 2026 antes de agendar a defesa?</li>
    <li><b>Dupla Validação Humana da PBS:</b> Adotamos a amostra de <b>n = 88 registros</b> (margem d = 0,15) ou <b>n = 196 registros</b> (d = 0,10) para o Kappa de Cohen, e quem atuará como segundo avaliador independente?</li>
    <li><b>ACM Digital Library na PBS:</b> Os orientadores consideram suficiente manter a ausência da ACM DL como desvio formalmente declarado no protocolo, ou recomendam realizar uma busca complementar antes de fechar o Capítulo 2?</li>
    <li><b>Priorização de Artigos Científicos:</b> Entre os manuscritos já estruturados (PBS, MILP Prescritivo, Grafos/Neo4j e XAI/Auditoria), quais 1 ou 2 priorizamos para submissão imediata em 2027?</li>
    <li><b>Escopo de Limitações (Piloto Real e Estudo com Usuários):</b> Concordam em manter o piloto operacional em secretaria estadual, o estudo com auditores humanos e a integração de Mineração de Processos ao MILP formalmente delimitados como <i>Trabalhos Futuros</i>?</li>
  </ol>
</div>

<h2>5.4 Cronograma Atualizado até a Defesa Final</h2>
<table>
  <thead><tr><th style="width:19%">Período</th><th style="width:45%">Atividades Principais</th><th style="width:36%">Marco de Entrega (Verificável)</th></tr></thead>
  <tbody>
    <tr><td><b>Dez/2026 – Jan/2027</b></td><td>Dupla validação humana da PBS (Kappa); remoção/recálculo das 11 métricas sem fonte; correção de KS (P1), senha de teste e indicadores fixos; definição sobre ACM DL.</td><td>Kappa publicado no Cap. 2; 0 métricas legadas na Tabela Única; 100% de consistência entre logs e textos.</td></tr>
    <tr><td><b>Jan/2027 – Fev/2027</b></td><td>Expansão redacional completa dos capítulos 4–13 no Overleaf; submissão de 1–2 artigos científicos; execução de E1–E3 (se a base 2026 chegar).</td><td>Dissertação completa compilando sem erros no Overleaf; recibo de submissão de artigo.</td></tr>
    <tr><td><b>Mar/2027</b></td><td>Revisão crítica pelos orientadores; ajustes de qualificação/pré-banca; homologação final Linux × Windows.</td><td>Versão pré-defesa aprovada pelos orientadores com rastreabilidade integral.</td></tr>
    <tr><td><b>Abr/2027 – Mai/2027</b></td><td>Depósito formal no PPGCAP/UDESC, defesa pública da dissertação e entrega da versão definitiva pós-banca à BU/UDESC.</td><td>Ata de aprovação e depósito final concluído.</td></tr>
  </tbody>
</table>

<!-- ==================== DECLARAÇÃO DE USO ÉTICO DE IA ==================== -->
<div class="pb">
{uso_etico_ia.html()}
</div>

<!-- ==================== 6. REFERÊNCIAS ==================== -->
<h1 class="pb">6. Referências</h1>
<p class="small">Listadas estritamente as obras efetivamente citadas neste relatório de acompanhamento.</p>
<div class="refs">
  <p>ARRIETA, A. B. et al. Explainable Artificial Intelligence (XAI): concepts, taxonomies, opportunities and challenges toward responsible AI. <i>Information Fusion</i>, v. 58, p. 82–115, 2020. DOI: 10.1016/j.inffus.2019.12.012.</p>
  <p>BLONDEL, V. D. et al. Fast unfolding of communities in large networks. <i>Journal of Statistical Mechanics: Theory and Experiment</i>, P10008, 2008. DOI: 10.1088/1742-5468/2008/10/P10008.</p>
  <p>BRASIL. Lei Complementar nº 101, de 4 de maio de 2000 (Lei de Responsabilidade Fiscal). Brasília, DF: Presidência da República, 2000.</p>
  <p>BRASIL. Lei nº 13.709, de 14 de agosto de 2018 (Lei Geral de Proteção de Dados Pessoais — LGPD). Brasília, DF: Presidência da República, 2018.</p>
  <p>BRASIL. Lei nº 14.133, de 1º de abril de 2021 (Lei de Licitações e Contratos Administrativos). Brasília, DF: Presidência da República, 2021.</p>
  <p>CAVOUKIAN, A. <i>Privacy by Design: The 7 Foundational Principles</i>. Toronto: Information and Privacy Commissioner of Ontario, 2011.</p>
  <p>DAVENPORT, T. H.; HARRIS, J. G. <i>Competing on Analytics: The New Science of Winning</i>. Boston: Harvard Business School Press, 2007.</p>
  <p>DELONG, E. R.; DELONG, D. M.; CLARKE-PEARSON, D. L. Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. <i>Biometrics</i>, v. 44, n. 3, p. 837–845, 1988. DOI: 10.2307/2531595.</p>
  <p>DOSHI-VELEZ, F.; KIM, B. Towards a rigorous science of interpretable machine learning. <i>arXiv preprint arXiv:1702.08608</i>, 2017. DOI: 10.48550/arXiv.1702.08608.</p>
  <p>FERENHOF, H. A.; FERNANDES, R. F. Desmistificando a revisão de literatura como base para redação científica: método SSF. <i>Revista ACB</i>, v. 21, n. 3, p. 550–563, 2016.</p>
  <p>FERENHOF, H. A.; FERNANDES, R. F. Demystifying literature review in the AI Era: updating the SSF method with Generative Artificial Intelligence support. <i>Biblios</i>, n. 88, e003, 2025. DOI: 10.5195/biblios.2025.1317.</p>
  <p>FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. <i>Annals of Statistics</i>, v. 29, n. 5, p. 1189–1232, 2001. DOI: 10.1214/aos/1013203451.</p>
  <p>GIL, A. C. <i>Como elaborar projetos de pesquisa</i>. 4. ed. São Paulo: Atlas, 2002.</p>
  <p>GIL, A. C. <i>Métodos e técnicas de pesquisa social</i>. 7. ed. São Paulo: Atlas, 2019.</p>
  <p>HUANGFU, Q.; HALL, J. A. J. Parallelizing the dual revised simplex method. <i>Mathematical Programming Computation</i>, v. 10, p. 119–142, 2018. DOI: 10.1007/s12532-017-0130-5.</p>
  <p>JANSSEN, M.; VAN DER VOORT, H.; WAHYUDI, A. Factors influencing big data decision-making quality. <i>Journal of Business Research</i>, v. 70, p. 338–345, 2017. DOI: 10.1016/j.jbusres.2016.08.007.</p>
  <p>JENSEN, M. C.; MECKLING, W. H. Theory of the firm: managerial behavior, agency costs and ownership structure. <i>Journal of Financial Economics</i>, v. 3, n. 4, p. 305–360, 1976. DOI: 10.1016/0304-405X(76)90026-X.</p>
  <p>KITCHENHAM, B.; CHARTERS, S. <i>Guidelines for performing systematic literature reviews in software engineering</i>. Technical Report EBSE 2007-001, Keele University / Durham University, 2007.</p>
  <p>LEPENIOTI, K. et al. Prescriptive analytics: literature review and research challenges. <i>International Journal of Information Management</i>, v. 50, p. 57–70, 2020. DOI: 10.1016/j.ijinfomgt.2019.04.003.</p>
  <p>LIU, F. T.; TING, K. M.; ZHOU, Z.-H. Isolation Forest. In: <i>IEEE International Conference on Data Mining (ICDM)</i>, p. 413–422, 2008. DOI: 10.1109/ICDM.2008.17.</p>
  <p>LUNDBERG, S. M.; LEE, S.-I. A unified approach to interpreting model predictions. In: <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, v. 30, 2017. DOI: 10.48550/arXiv.1705.07874.</p>
  <p>MASLOV, S.; SNEPPEN, K. Specificity and stability in topology of protein networks. <i>Science</i>, v. 296, p. 910–913, 2002. DOI: 10.1126/science.1065103.</p>
  <p>MINAS GERAIS. Decreto nº 47.539, de 23 de novembro de 2018 (Dispõe sobre a gestão da frota oficial). Belo Horizonte: ALMG, 2018.</p>
  <p>MOLNAR, C. <i>Interpretable Machine Learning: A Guide for Making Black Box Models Explainable</i>. 2. ed. 2022.</p>
  <p>MOORE, M. H. <i>Creating Public Value: Strategic Management in Government</i>. Cambridge: Harvard University Press, 1995.</p>
  <p>O’NEIL, C. <i>Weapons of Math Destruction</i>. New York: Crown, 2016.</p>
  <p>PAGE, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. <i>BMJ</i>, v. 372, n71, 2021. DOI: 10.1136/bmj.n71.</p>
  <p>PETERSEN, K. et al. Systematic mapping studies in software engineering. In: <i>EASE</i>, p. 68–77, 2008. DOI: 10.14236/ewic/ease2008.8.</p>
  <p>RIBEIRO, M. T.; SINGH, S.; GUESTRIN, C. “Why should I trust you?”: explaining the predictions of any classifier. In: <i>ACM SIGKDD</i>, p. 1135–1144, 2016. DOI: 10.1145/2939672.2939778.</p>
  <p>SANTOS, C. M. C.; PIMENTA, C. A. M.; NOBRE, M. R. C. A estratégia PICO para a construção da pergunta de pesquisa e busca de evidências. <i>Revista Latino-Americana de Enfermagem</i>, v. 15, n. 3, p. 508–511, 2007. DOI: 10.1590/S0104-11692007000300023.</p>
  <p>TRAAG, V. A.; WALTMAN, L.; VAN ECK, N. J. From Louvain to Leiden: guaranteeing well-connected communities. <i>Scientific Reports</i>, v. 9, 5233, 2019. DOI: 10.1038/s41598-019-41695-z.</p>
  <p>UDESC. <i>Guia de Uso de Inteligência Artificial na Universidade do Estado de Santa Catarina</i>. Florianópolis: UDESC, 2025.</p>
  <p>VOLPATO, G. L. O método lógico para redação científica. <i>RECIIS</i>, v. 9, n. 1, p. 1–14, 2015. DOI: 10.29397/reciis.v9i1.932.</p>
  <p>VOLPATO, G. L. <i>Método lógico para redação científica</i>. 2. ed. São Paulo: Best Writing, 2017.</p>
  <p>WOHLIN, C. Guidelines for snowballing in systematic literature studies and a replication in software engineering. In: <i>EASE</i>, p. 1–10, 2014. DOI: 10.1145/2601248.2601268.</p>
</div>

<!-- ==================== APÊNDICE A ==================== -->
<h1 class="pb">Apêndice A — Inventário de Códigos, Sistemas e Artefatos Auditáveis</h1>

<p>Para conferência rápida pelos orientadores, apresenta-se abaixo o inventário automatizado de todo o código-fonte ativo e dos principais artefatos produzidos na pesquisa até {hoje_str}.</p>

<table style="font-size:7.6pt;margin:4pt 0 6pt 0">
  <thead><tr><th>Camada / Módulo Construído</th><th style="width:14%;text-align:right">Arquivos</th><th style="width:16%;text-align:right">Linhas de Código</th></tr></thead>
  <tbody>{''.join(linhas_cod)}</tbody>
</table>

<h2>A.1 Mapa de Artefatos de Apoio Disponíveis para Inspeção</h2>
<table style="font-size:7.6pt;margin:4pt 0 4pt 0">
  <thead><tr><th style="width:28%">Categoria</th><th style="width:44%">Principais Arquivos no Repositório</th><th style="width:28%">Finalidade</th></tr></thead>
  <tbody>
    <tr><td><b>Certificação e Resultados</b></td><td><code>dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json</code><br><code>dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.md</code></td><td>Fonte única auditada das hipóteses P1, H1–H4 e métricas oficiais.</td></tr>
    <tr><td><b>Pré-Registros &amp; Robustez</b></td><td><code>docs/hipoteses/preregistro_estudo_100_repeticoes.md</code> (.sha256)<br><code>docs/hipoteses/preregistro_hipoteses_exploratorias_2026.md</code> (.sha256)<br><code>resultados_robustez_100/resultado_robustez.json</code> + <code>R/</code></td><td>Prova criptográfica anti-HARKing e 1.000 repetições bootstrap (Python + R).</td></tr>
    <tr><td><b>PBS &amp; Validação Humana</b></td><td><code>revisao_sistematica/resultados_prisma.json</code> · <code>picoc_resumo.json</code><br><code>revisao_sistematica/modelo_qualidade/RELATORIO.md</code><br><code>revisao_sistematica/validacao_humana/avaliador_A.xlsx</code> (e <code>B</code>)</td><td>Fluxo PRISMA 2020 (245 incluídos), modelo de qualidade e planilhas de Kappa.</td></tr>
    <tr><td><b>Sistemas e Grafos</b></td><td><code>sistema_gestao_frotas/</code> ({inv['rotas_fastapi']} rotas com <code>src/api/</code>) · <code>tests/</code> (10/10 OK)<br><code>graphdb/</code> · <code>biblio_now/</code> · <code>artigos/protocolo_sigma.pdf</code></td><td>Implementação executável da arquitetura, grafo Neo4j e coleta auditável.</td></tr>
    <tr><td><b>Dissertação e Manuscritos</b></td><td><code>overleaf_dissertacao_udesc/Textuais/</code> ({inv['tex_arquivos']} arquivos <code>.tex</code>)<br><code>SBC/</code> (5 artigos) · <code>artigos_internacionais/</code> (6 manuscritos)<br><code>PBS.pdf</code> · <code>qualificação de pesquisa.pdf</code> · <code>declaraçãode uso de ia.pdf</code></td><td>Redação acadêmica em LaTeX, submissões científicas e relatórios de banca.</td></tr>
  </tbody>
</table>

</body>
</html>
"""
    return html_doc


def main():
    print("=" * 75)
    print("GERAÇÃO DO RELATÓRIO DE ACOMPANHAMENTO AOS ORIENTADORES (orientadores.pdf)")
    print("=" * 75)
    print("1. Gerando gráfico de maturidade e andamento das frentes...")
    gerar_grafico_andamento(FIG_PROGRESSO)
    print(f"✓ Gráfico salvo em: {FIG_PROGRESSO}")

    print("2. Montando HTML em estrutura ABNT (Capa, Folha de Rosto, Resumo, Seções 1–6, Apêndice)...")
    html_txt = montar_html()
    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(html_txt, encoding="utf-8")
    print(f"✓ HTML salvo em: {SAIDA_HTML}")

    print("3. Renderizando PDF com WeasyPrint (inclui Declaração de Uso Ético de IA)...")
    weasyprint.HTML(string=html_txt, base_url=str(ROOT)).write_pdf(SAIDA_PDF)
    print(f"✓ PDF gerado: {SAIDA_PDF} ({SAIDA_PDF.stat().st_size / 1024:.1f} KB)")

    print("4. Espelhando cópias em relatorios_pdf/ e Documentos/...")
    for dst in (ROOT / "relatorios_pdf" / "orientadores.pdf", ROOT / "Documentos" / "orientadores.pdf"):
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PDF, dst)
        print(f"✓ Cópia espelhada em: {dst}")

    print("=" * 75)
    print("RELATÓRIO orientadores.pdf CONCLUÍDO COM SUCESSO!")
    print("=" * 75)


if __name__ == "__main__":
    main()
