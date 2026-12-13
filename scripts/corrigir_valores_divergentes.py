#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corrige, nos geradores e documentos do projeto, valores de resultado que divergem dos arquivos oficiais do pipeline
(viés de confirmação apontado em vieses.pdf). Só troca valores inequívocos, cujo significado é único no projeto;
afirmações que dependem de contexto ("H2 parcialmente sustentada", "superaram o SVR") são listadas para revisão manual.

Fonte de cada valor correto:
  relatorio_modelagem_preditiva.json / metricas_regressao_temporal.csv  (MAE, RMSE, IC, DeLong exato)
  relatorio_otimizacao_milp.json                                        (custo do MILP, economia, gap)
  relatorio_explicabilidade_xai.json                                    (Jaccard e Spearman SHAP × LIME)
Não altera versao_final_congelada/, backups nem archives/. Grava logs_livro/auditoria_estilo/correcoes_valores.json.
Uso: .venv/bin/python scripts/corrigir_valores_divergentes.py [--aplicar]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALVOS = ["scripts/*.py", "src/*.py", "overleaf_dissertacao_udesc/**/*.tex", "artigos_internacionais/*/*.tex", "artigos_internacionais/*/*.md",
         "SBC/*.tex", "SBC/*.md", "SIC/*.tex", "SIC/*.md", "SIC/*.html", "relatorios/*.html", "*.md", "dissertacao_frotas/README.md"]
IGNORAR = ("corrigir_valores_divergentes.py", "gerar_relatorio_vieses.py", "tcc_resultados.py")

# (antigo, novo, o que é) — pt-BR e en
TROCAS = [
    ("R$ 2.236,06", "R$ 2.223,84", "MAE do HistGB"), ("2,236.06", "2,223.84", "MAE do HistGB (en)"),
    ("R$ 3.780,20", "R$ 3.769,31", "RMSE do HistGB"), ("3,780.20", "3,769.31", "RMSE do HistGB (en)"),
    ("6.990.613,11", "6.990.697,14", "economia do MILP"), ("6,990,613.11", "6,990,697.14", "economia do MILP (en)"),
    ("44.190.120,51", "44.190.036,47", "custo do MILP"), ("44,190,120.51", "44,190,036.47", "custo do MILP (en)"),
    ("45,48%", "42,86%", "Jaccard SHAP × LIME"), ("45.48%", "42.86%", "Jaccard SHAP × LIME (en)"),
    ("0,2869", "0,4481", "Spearman SHAP × LIME"), ("0.2869", "0.4481", "Spearman SHAP × LIME (en)"),
    ("0,00063%", "0,00044%", "gap de integralidade"), ("0.00063%", "0.00044%", "gap de integralidade (en)"),
    ("R$ 277,30", "R$ 193,27", "gap absoluto"), ("BRL 277.30", "BRL 193.27", "gap absoluto (en)"),
    ("0,8617; 0,8878", "0,8613; 0,8871", "IC da ROC-AUC"), ("0.8617, 0.8878", "0.8613, 0.8871", "IC da ROC-AUC (en)"),
    ("2.146,76; 2.321,17", "2.135,07; 2.307,34", "IC do MAE"),
    ("(Bootstrap BCa 10k)", "(bootstrap percentil, 1.000 reamostragens)", "método do IC"),
    ("Z = 16,39", "z = 7,74", "DeLong exato"), ("Z = 16.39", "z = 7.74", "DeLong exato (en)"),
    ("p &lt; 10^-50", "p &lt; 10^-14", "DeLong exato"), ("p < 10^-50", "p < 10^-14", "DeLong exato"), ("p < 10^{-50}", "p < 10^{-14}", "DeLong exato (LaTeX)"),
    ("redução de 9,97%", "redução de 10,23%", "redução do RMSE frente à mediana"), ("9.97% reduction", "10.23% reduction", "redução do RMSE (en)"),
]
# afirmações que exigem revisão manual (não trocadas automaticamente)
REVISAR = [r"superaram categoricamente", r"H2[^.]{0,20}parcialmente sustentada", r"H2[^.]{0,20}PARCIALMENTE", r"H1[^.]{0,40}n[ãa]o sustentada",
           r"2\.569,20|2,569\.20", r"40\.088\.374|40,088,374", r"95,26%|95\.26%", r"calibra[çc][ãa]o isot[ôo]nica|isotonic calibration", r"Holm",
           r"1,13%|1\.13%", r"BCa"]


def arquivos():
    vistos = set()
    for padrao in ALVOS:
        for p in ROOT.glob(padrao):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_file() and p.name not in IGNORAR and not rel.startswith(("versao_final_congelada", "backup_", "archives")) and p not in vistos:
                vistos.add(p)
                yield p


def main(aplicar: bool):
    rel, revisar = {}, {}
    for p in arquivos():
        try:
            t = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        novo, mud = t, {}
        for a, b, o in TROCAS:
            n = novo.count(a)
            if n:
                novo = novo.replace(a, b)
                mud[f"{a} → {b} ({o})"] = n
        if mud:
            rel[p.relative_to(ROOT).as_posix()] = mud
            if aplicar:
                p.write_text(novo, encoding="utf-8")
        achados = {rx: len(re.findall(rx, novo)) for rx in REVISAR if re.search(rx, novo)}
        if achados:
            revisar[p.relative_to(ROOT).as_posix()] = achados
    saida = ROOT / "logs_livro" / "auditoria_estilo" / "correcoes_valores.json"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(dict(aplicado=aplicar, trocas=rel, revisao_manual=revisar), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'aplicadas' if aplicar else 'simuladas'} trocas em {len(rel)} arquivos ({sum(sum(v.values()) for v in rel.values())} ocorrências); "
          f"{len(revisar)} arquivos com afirmações para revisão manual; detalhes em {saida.relative_to(ROOT)}")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
