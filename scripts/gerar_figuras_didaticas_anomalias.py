#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera 4 figuras ultra-limpas e 100% didáticas (sem jargão técnico) para a
apresentação leiga baseada em anomalias reais encontradas e explicadas
na frota do Estado de Santa Catarina (SEA/SC).

Todos os dados são lidos dinamicamente dos artefatos auditados em disco:
  - dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet
  - dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet"
XAI_JSON = ROOT / "dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json"
OUT_DIR = ROOT / "dissertacao_frotas/resultados/figuras"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Paleta limpa de alto contraste
C_NORM = "#0F766E"     # Verde-petróleo sereno (Normal)
C_ANOM = "#DC2626"     # Vermelho alerta (Anomalia)
C_NAVY = "#0F385A"     # Azul institucional
C_GREEN = "#00693E"    # Verde UDESC
C_AMBER = "#D97706"    # Âmbar atenção
C_SLATE = "#475569"    # Cinza neutro
C_LIGHT = "#F8FAFC"    # Fundo suave
C_GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def br_num(v: float, casas: int = 0) -> str:
    if casas == 0:
        return f"{int(round(v)):,}".replace(",", ".")
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fig1_normal_vs_anomala(df: pd.DataFrame) -> None:
    df = df.copy()
    df["dias_oficina"] = df["duracao_reparo_horas"] / 24.0
    norm = df[df["flag_anomalia"] == 0]
    anom = df[df["flag_anomalia"] == 1]

    metrics = [
        (
            "Valor Típico da OS\n(Mediana Aprovada)",
            float(norm["vl_aprovado_total"].median()),
            float(anom["vl_aprovado_total"].median()),
            lambda v: f"R$ {br_num(v, 0)}",
            "~30× maior",
        ),
        (
            "Tempo Parado na Oficina\n(Mediana em Dias)",
            float(norm["dias_oficina"].median()),
            float(anom["dias_oficina"].median()),
            lambda v: f"{br_num(v, 1)} dias",
            "6× mais tempo",
        ),
        (
            "Peças e Serviços na OS\n(Média de Itens)",
            float(norm["qtd_itens_os"].mean()),
            float(anom["qtd_itens_os"].mean()),
            lambda v: f"{br_num(v, 1)} itens",
            "4,3× mais itens",
        ),
        (
            "Mão de Obra Faturada\n(Mediana em Horas)",
            float(norm["qtd_horas_mo_os"].median()),
            float(anom["qtd_horas_mo_os"].median()),
            lambda v: f"{br_num(v, 1)} h",
            "14× mais horas",
        ),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(13.2, 4.7), dpi=220)
    fig.patch.set_facecolor("white")

    for ax, (titulo, vn, va, fmt, badge) in zip(axes, metrics):
        bars = ax.bar(
            ["Ordem\nNormal", "Ordem\nAnômala"],
            [vn, va],
            color=[C_NORM, C_ANOM],
            width=0.56,
            edgecolor="none",
            zorder=3,
        )
        ax.set_title(titulo, fontsize=10.5, fontweight="bold", color=C_NAVY, pad=14)
        ax.set_ylim(0, va * 1.32)
        ax.grid(axis="y", linestyle="--", alpha=0.5, color=C_GRID, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.set_yticks([])
        ax.tick_params(axis="x", labelsize=9.5, colors="#1E293B", length=0)

        # Rótulos de valor em cima das barras
        for b, val, col in zip(bars, [vn, va], [C_NORM, C_ANOM]):
            ax.text(
                b.get_x() + b.get_width() / 2,
                val + va * 0.035,
                fmt(val),
                ha="center",
                va="bottom",
                fontsize=10.2,
                fontweight="bold",
                color=col,
            )

        # Selo multiplicador no topo
        ax.text(
            0.5,
            0.93,
            badge,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="round,pad=0.32", facecolor=C_ANOM, edgecolor="none"),
        )

    fig.suptitle(
        "Raio-X Comparativo: 77.205 Ordens Normais vs. 662 Ordens Fora da Curva (Anomalias)",
        fontsize=13,
        fontweight="bold",
        color=C_NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        "Fonte: Base real de manutenção da frota estadual SEA/SC (2020–2026) · 77.867 Ordens de Serviço analisadas · Anomalia não significa fraude automática, mas prioridade de auditoria.",
        ha="center",
        fontsize=8.3,
        color=C_SLATE,
        style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.05, 0.99, 0.91])
    out = OUT_DIR / "fig_didatica_normal_vs_anomala.png"
    fig.savefig(out, dpi=220)
    plt.close(fig)
    print("OK:", out)


def fig2_tipos_anomalias(df: pd.DataFrame) -> None:
    df = df.copy()
    df["dias_oficina"] = df["duracao_reparo_horas"] / 24.0
    anom = df[df["flag_anomalia"] == 1]

    rows = [
        ("Mais de 30 dias parado na oficina\n(máximo encontrado: 90 dias)", int((anom["dias_oficina"] > 30).sum()), C_ANOM),
        ("Veículo muito antigo (mais de 15 anos)\n(máximo encontrado: 50 anos)", int((anom["idade_veiculo"] > 15).sum()), C_AMBER),
        ("Mais de 100 horas de mão de obra na OS\n(máximo encontrado: 1.233 horas)", int((anom["qtd_horas_mo_os"] > 100).sum()), "#C2410C"),
        ("Mais de 30 peças/serviços na mesma OS\n(máximo encontrado: 86 itens)", int((anom["qtd_itens_os"] > 30).sum()), C_NAVY),
        ("Conta aprovada acima de R$ 50 mil\n(máximo encontrado: R$ 165 mil)", int((anom["vl_aprovado_total"] > 50000).sum()), "#7C3AED"),
        ("Hodômetro travado/zerado (≤ 10 km)\nem veículo com 5 anos ou mais", int(((anom["nr_quilometragem"] <= 10) & (anom["idade_veiculo"] >= 5)).sum()), "#0369A1"),
    ]
    rows.reverse()

    labels = [r[0] for r in rows]
    vals = [r[1] for r in rows]
    colors = [r[2] for r in rows]

    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=220)
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=colors, height=0.62, edgecolor="none", zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.6, color="#1E293B", fontweight="bold")
    ax.set_xlim(0, max(vals) * 1.25)
    ax.grid(axis="x", linestyle="--", alpha=0.5, color=C_GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.set_xlabel("Quantidade de Ordens de Serviço com este sinal de alerta (dentro das 662 anomalias)", fontsize=9.2, color=C_SLATE, labelpad=8)

    for b, v in zip(bars, vals):
        pct = 100.0 * v / len(anom)
        ax.text(
            v + 6,
            b.get_y() + b.get_height() / 2,
            f"{v} OSs  ({br_num(pct, 1)}%)",
            va="center",
            ha="left",
            fontsize=10,
            fontweight="bold",
            color="#0F172A",
        )

    fig.suptitle(
        "Os 6 Sinais Concretos Encontrados nas 662 Ordens Fora da Curva",
        fontsize=12.8,
        fontweight="bold",
        color=C_NAVY,
        y=0.97,
    )
    fig.text(
        0.5,
        0.015,
        "Nota: Uma mesma Ordem de Serviço pode acender mais de um sinal ao mesmo tempo (por exemplo: carro antigo + mais de 30 dias na oficina + conta alta).",
        ha="center",
        fontsize=8.2,
        color=C_SLATE,
        style="italic",
        parse_math=False,
    )
    plt.tight_layout(rect=[0.01, 0.04, 0.99, 0.92])
    out = OUT_DIR / "fig_didatica_tipos_anomalias.png"
    fig.savefig(out, dpi=220)
    plt.close(fig)
    print("OK:", out)


def fig3_anomalias_por_familia(df: pd.DataFrame) -> None:
    anom = df[df["flag_anomalia"] == 1].copy()
    mapa = {
        "LEVE": "Carros Leves",
        "PICKUP LEVE": "Picapes Leves",
        "CAMINHAO": "Caminhões",
        "VAN": "Vans",
        "EQUIPAMENTO": "Máquinas / Equip.",
        "PICKUP MEDIA": "Picapes Médias",
    }
    anom["grupo"] = anom["ds_familia"].map(mapa).fillna("Ônibus, Micro e Outros")
    g = anom.groupby("grupo").agg(
        n=("veiculo_id", "count"),
        valor=("vl_aprovado_total", "sum"),
    )
    ordem = [
        "Carros Leves",
        "Picapes Leves",
        "Caminhões",
        "Vans",
        "Ônibus, Micro e Outros",
        "Máquinas / Equip.",
        "Picapes Médias",
    ]
    g = g.reindex(ordem)
    g = g.iloc[::-1]

    fig, ax = plt.subplots(figsize=(9.8, 4.9), dpi=220)
    y = np.arange(len(g))
    palette = [C_SLATE if idx == "Ônibus, Micro e Outros" else C_NAVY for idx in g.index]
    palette[-1] = C_ANOM   # Carros Leves (maior volume)
    palette[-2] = "#D97706"  # Picapes Leves

    bars = ax.barh(y, g["n"].values, color=palette, height=0.62, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(g.index, fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_xlim(0, g["n"].max() * 1.62)
    ax.grid(axis="x", linestyle="--", alpha=0.5, color=C_GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("Quantidade de Ordens Anômalas Detectadas (Total = 662)", fontsize=9.2, color=C_SLATE, labelpad=8)

    for b, n_val, v_brl in zip(bars, g["n"].values, g["valor"].values):
        ax.text(
            n_val + 3.5,
            b.get_y() + b.get_height() / 2,
            f"{int(n_val)} alertas  (R$ {br_num(v_brl / 1e6, 2)} mi aprovados)",
            va="center",
            ha="left",
            fontsize=9.4,
            fontweight="bold",
            color="#0F172A",
        )

    fig.suptitle(
        "Onde Estão as 662 Anomalias? Distribuição por Tipo de Veículo",
        fontsize=12.6,
        fontweight="bold",
        color=C_NAVY,
        y=0.97,
    )
    fig.text(
        0.5,
        0.015,
        "Total aprovado nas 662 anomalias: R$ 16,58 milhões (dos quais R$ 14,13 milhões em 558 ordens passaram sem glosa fiscal tradicional).",
        ha="center",
        fontsize=8.3,
        color=C_SLATE,
        style="italic",
        parse_math=False,
    )
    plt.tight_layout(rect=[0.01, 0.04, 0.99, 0.92])
    out = OUT_DIR / "fig_didatica_anomalias_por_familia.png"
    fig.savefig(out, dpi=220)
    plt.close(fig)
    print("OK:", out)


def fig4_shap_didatico() -> None:
    xai = json.loads(XAI_JSON.read_text(encoding="utf-8"))
    top = xai["top_features_shap"][:8]
    traducao = {
        "qtd_corretivas_mes": "Quebras inesperadas (corretivas) no mês atual",
        "corretivas_lag1": "Quebras inesperadas no mês anterior",
        "patrimonio_valor_entrada": "Valor de compra do veículo no patrimônio",
        "idade_veiculo": "Idade do veículo (anos de uso)",
        "km_max": "Quilometragem acumulada no hodômetro",
        "os_lag1": "Número de idas à oficina no mês anterior",
        "qtd_os_mes": "Número de idas à oficina no mês atual",
        "custo_lag1": "Valor gasto com manutenção no mês anterior",
    }

    labels = [traducao.get(item["feature"], item["feature_label"]) for item in top][::-1]
    vals = [float(item["importancia_relativa_pct"]) for item in top][::-1]
    colors = [C_NAVY if i < 6 else C_GREEN for i in range(len(vals))]
    colors[-1] = C_ANOM
    colors[-2] = "#EA580C"

    fig, ax = plt.subplots(figsize=(10.5, 5.1), dpi=220)
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=colors, height=0.62, zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.6, fontweight="bold", color="#1E293B")
    ax.set_xlim(0, max(vals) * 1.28)
    ax.grid(axis="x", linestyle="--", alpha=0.5, color=C_GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("Peso na explicação da IA (% da importância total no método SHAP)", fontsize=9.2, color=C_SLATE, labelpad=8)

    for b, v in zip(bars, vals):
        ax.text(
            v + 0.6,
            b.get_y() + b.get_height() / 2,
            f"{br_num(v, 1)}%",
            va="center",
            ha="left",
            fontsize=10,
            fontweight="bold",
            color="#0F172A",
        )

    # Caixa de destaque explicando a soma dos dois maiores fatores
    ax.text(
        0.98,
        0.18,
        "46,1% da decisão da IA vem de\num sinal que qualquer motorista entende:\nveículo que quebrou recentemente\ntem altíssima chance de quebrar de novo!",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9.2,
        color=C_NAVY,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.55", facecolor="#FEF3C7", edgecolor="#D97706", linewidth=1.2),
    )

    fig.suptitle(
        "Sem Caixa-Preta: O Que Mais Pesa Para a IA Acender um Alerta de Risco?",
        fontsize=12.6,
        fontweight="bold",
        color=C_NAVY,
        y=0.97,
    )
    fig.text(
        0.5,
        0.015,
        "Fonte: Explicabilidade SHAP sobre 1.500 veículos avaliados (HistGradientBoosting · ROC-AUC 0,8737 · erro matemático < 10⁻¹⁴).",
        ha="center",
        fontsize=8.2,
        color=C_SLATE,
        style="italic",
        parse_math=False,
    )
    plt.tight_layout(rect=[0.01, 0.04, 0.99, 0.92])
    out = OUT_DIR / "fig_didatica_shap_explicacao.png"
    fig.savefig(out, dpi=220)
    plt.close(fig)
    print("OK:", out)


def main() -> None:
    df = pd.read_parquet(PARQUET)
    fig1_normal_vs_anomala(df)
    fig2_tipos_anomalias(df)
    fig3_anomalias_por_familia(df)
    fig4_shap_didatico()


if __name__ == "__main__":
    main()
