#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Funções comuns aos relatórios regressao.pdf (scripts/gerar_relatorio_regressao.py) e ensemble.pdf
(scripts/gerar_relatorio_ensemble.py): carga do painel com o mesmo recorte e os mesmos atributos de
dissertacao_frotas/src/04_modelos_preditivos.py, formatação em português e montagem do PDF.
"""
from __future__ import annotations

import html as _html
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PAINEL = ROOT / "dissertacao_frotas" / "dados" / "processados" / "painel_veiculo_mes_longitudinal.parquet"
LOGS = ROOT / "dissertacao_frotas" / "resultados" / "logs"
TABELAS = ROOT / "dissertacao_frotas" / "resultados" / "tabelas"
MES_CORTE = "2024-12"
SEMENTE = 42
ATRIBUTOS = ["custo_mes", "vl_pecas_mes", "vl_mo_mes", "qtd_os_mes", "qtd_corretivas_mes", "qtd_preventivas_mes", "km_max",
             "idade_veiculo", "custo_lag1", "custo_lag2", "os_lag1", "corretivas_lag1", "km_diff",
             "patrimonio_valor_entrada", "patrimonio_valor_liquido"]
NOMES = {"custo_mes": "Custo no mês", "vl_pecas_mes": "Valor de peças no mês", "vl_mo_mes": "Valor de mão de obra no mês",
         "qtd_os_mes": "Ordens de serviço no mês", "qtd_corretivas_mes": "Corretivas no mês", "qtd_preventivas_mes": "Preventivas no mês",
         "km_max": "Quilometragem máxima", "idade_veiculo": "Idade do veículo", "custo_lag1": "Custo no mês anterior",
         "custo_lag2": "Custo dois meses antes", "os_lag1": "Ordens no mês anterior", "corretivas_lag1": "Corretivas no mês anterior",
         "km_diff": "Quilômetros rodados no mês", "patrimonio_valor_entrada": "Valor de aquisição", "patrimonio_valor_liquido": "Valor líquido contábil"}


def carregar():
    """Treino até 2024-12 e teste a partir de 2025-01, como no script 04."""
    df = pd.read_parquet(PAINEL)
    tr, te = df["ano_mes"] <= MES_CORTE, df["ano_mes"] > MES_CORTE
    X_tr, X_te = df.loc[tr, ATRIBUTOS].fillna(0.0), df.loc[te, ATRIBUTOS].fillna(0.0)
    return dict(df=df, X_tr=X_tr, X_te=X_te,
                y_tr=df.loc[tr, "target_reg_custo_t1"].values, y_te=df.loc[te, "target_reg_custo_t1"].values,
                c_tr=df.loc[tr, "target_class_corretiva_t1"].values, c_te=df.loc[te, "target_class_corretiva_t1"].values,
                periodo_treino=(df.loc[tr, "ano_mes"].min(), df.loc[tr, "ano_mes"].max()),
                periodo_teste=(df.loc[te, "ano_mes"].min(), df.loc[te, "ano_mes"].max()))


def ic_mae(y, p, n_boot=1000, semente=SEMENTE):
    rng = np.random.default_rng(semente)
    e = np.abs(y - p)
    b = [e[rng.integers(0, len(e), len(e))].mean() for _ in range(n_boot)]
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def br(x, d=2):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "–"
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def rs(x, d=2):
    return "R$ " + br(x, d)


def pct(x, d=1):
    return br(100 * x, d) + "%"


def p_fmt(p):
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "–"
    return "< 0,001" if p < 0.001 else br(p, 3)


def esc(t) -> str:
    return _html.escape(str(t), quote=False)


def tabela(cab, linhas, legenda: str | None = None, fonte: str | None = None, num: str | None = None, larguras: list | None = None) -> str:
    h = []
    if legenda:
        h.append(f'<p class="leg">Tabela{" " + num if num else ""} – {esc(legenda)}</p>')
    col = "<colgroup>" + "".join(f'<col style="width:{w}%">' for w in larguras) + "</colgroup>" if larguras else ""
    longa = ' class="longa"' if len(linhas) > 12 else ""
    h.append(f"<table{longa}>{col}<thead><tr>" + "".join(f"<th>{esc(c)}</th>" for c in cab) + "</tr></thead><tbody>"
             + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas) + "</tbody></table>")
    if fonte:
        h.append(f'<p class="fonte">Fonte: {fonte}</p>')
    return "\n".join(h)


def figura(caminho: Path, legenda: str, num: str, fonte: str) -> str:
    return (f'<div class="fig"><p class="leg">Figura {num} – {esc(legenda)}</p><img src="file://{caminho.resolve()}">'
            f'<p class="fonte">Fonte: {fonte}</p></div>')


CSS = """
@page { size: A4; margin: 25mm 20mm 20mm 25mm; @bottom-right { content: counter(page); font-size: 9pt; } }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; text-align: justify; }
h1 { font-size: 15pt; margin: 0 0 6pt; color: #12355b; } h2 { font-size: 12.5pt; margin: 16pt 0 5pt; color: #12355b; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 11pt 0 4pt; page-break-after: avoid; }
p { margin: 0 0 6pt; } .capa p { text-align: left; } .sub { color: #444; font-size: 10pt; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 3pt 0; page-break-inside: avoid; table-layout: fixed; }
table.longa { page-break-inside: auto; } tr { page-break-inside: avoid; } thead { display: table-header-group; } th { hyphens: none; overflow-wrap: normal; } td, th { overflow-wrap: anywhere; } td code { word-break: break-all; }
th { background: #e6edf5; text-align: left; padding: 3pt 4pt; border-bottom: 1px solid #889; }
td { padding: 2.5pt 4pt; border-bottom: 1px solid #dde; text-align: left; vertical-align: top; }
.leg { font-size: 9pt; font-weight: bold; margin: 9pt 0 2pt; text-align: left; page-break-after: avoid; } .fonte { font-size: 8pt; color: #444; margin-bottom: 9pt; text-align: left; }
.fig { text-align: center; page-break-inside: avoid; } .fig img { max-width: 100%; max-height: 105mm; }
.nota { background: #f4f6fa; border-left: 3px solid #6a8db5; padding: 5pt 7pt; font-size: 9.5pt; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.5pt; }
"""


def capa(titulo: str, subtitulo: str, gerador: str) -> str:
    return (f'<div class="capa"><h1>{esc(titulo)}</h1><p class="sub">{esc(subtitulo)}</p>'
            "<p class=\"sub\">Universidade do Estado de Santa Catarina (UDESC), Programa de Pós-Graduação em Computação Aplicada (PPGCAP). "
            f"Mestrando: Eduardo Lopes Jonker. Gerado por <code>{esc(gerador)}</code> em {date.today():%d/%m/%Y}.</p></div>")


def gravar_pdf(corpo: str, titulo: str, saida: Path):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import weasyprint
    try:
        import uso_etico_ia
        uso_etico_ia.ativar()          # mesma seção de uso ético de IA dos demais PDFs do projeto
    except Exception:
        pass
    doc = f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>{esc(titulo)}</title><style>{CSS}</style></head><body>{corpo}</body></html>"
    weasyprint.HTML(string=doc, base_url=str(ROOT)).write_pdf(str(saida))
    return saida
