#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera 4 painéis gráficos em estilo revista em quadrinhos (100% dados reais de
relatorios/vieses_resumo.json — auditado em 13/12/2026) para a Edição Nº 05:
  "CAÇADORES DE VIESES: A AUDITORIA NIST SP 1270 NAS PESQUISAS BIBLIOGRÁFICAS SISTEMÁTICAS"
"""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dissertacao_frotas/resultados/figuras/hq"
OUT.mkdir(parents=True, exist_ok=True)
VIESES_JSON = ROOT / "relatorios/vieses_resumo.json"

plt.rcParams.update({"font.family": "DejaVu Sans"})


def _cbox(ax, x, y, w, h, fc, ec="#111827", lw=2.3):
    ax.add_patch(patches.FancyBboxPatch((x + 0.011, y - 0.014), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc="#111827", ec="none", zorder=2))
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc=fc, ec=ec, lw=lw, zorder=3))


def make_vies_02_nist3():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#FAF5FF")
    ax.set_facecolor("#FAF5FF")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#E9D5FF", alpha=0.65, zorder=1)

    ax.text(0.41, 0.91, "AS 3 FAMÍLIAS DE VILÕES — NIST SP 1270 (1.304 ARTIGOS)", ha="center", va="center",
            fontsize=11.4, fontweight="bold", color="#0F3052",
            bbox=dict(boxstyle="round,pad=0.35", fc="#FEF08A", ec="#111827", lw=2.2), zorder=5)

    cols = [
        (0.035, 0.25, 0.29, 0.56, "#DBEAFE", "#1D4ED8", "1. ESTATÍSTICOS\n571 artigos",
         "Nascem nos dados,\namostras e modelos!\n\n• Algorítmico/equidade: 528\n• Seleção/amostragem: 71\n• Representação: 66\n• Variável omitida: 18\n• Rótulo/medição: 22"),
        (0.355, 0.25, 0.29, 0.56, "#FFEDD5", "#C2410C", "2. HUMANOS\n226 artigos",
         "Nascem na mente de\nquem usa ou decide!\n\n• Excesso de confiança\n  na automação: 134\n• Cognitivo/implícito: 54\n• Confirmação: 20\n• Ancoragem: 7"),
        (0.675, 0.25, 0.29, 0.56, "#F3E8FF", "#7E22CE", "3. SISTÊMICOS\n150 artigos",
         "Vêm de instituições\ne da história social!\n\n• Institucional e social: 104\n• Histórico: 71\n• Implantação e\n  retroalimentação: 35"),
    ]
    for x, y, w, h, bg, hdr, tit, body in cols:
        _cbox(ax, x, y, w, h, bg)
        ax.add_patch(patches.Rectangle((x, y + h - 0.13), w, 0.13, fc=hdr, ec="#111827", lw=1.8, zorder=4))
        ax.text(x + w/2, y + h - 0.065, tit, ha="center", va="center", fontsize=10.0, fontweight="bold", color="white", zorder=5)
        ax.text(x + 0.022, y + (h - 0.13)/2, body, ha="left", va="center", fontsize=8.7, fontweight="bold", color="#1E293B", zorder=5)

    _cbox(ax, 0.035, 0.06, 0.93, 0.13, "#FEF08A")
    ax.text(0.50, 0.125,
            "RESULTADO DO VARREDOR: Em 645 de 1.304 artigos (49,5% — quase METADE!) há ao menos 1 viés identificado!\n"
            "Referencial: NIST SP 1270 (Schwartz et al., 2022) + Suresh & Guttag (2021) + Mehrabi et al. (2021).",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color="#0F3052", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_vies_02_nist3.png", dpi=200)
    plt.close(fig)


def make_vies_04_tratamento(data: dict):
    t = data["tratamento"]
    cats = [
        "SÓ MENCIONA o viés\n(sem medir nem corrigir)",
        "DISCUTE medida ou correção\n(só na teoria, sem aplicar)",
        "APLICA CORREÇÃO real\n(técnica de mitigação)",
        "MEDE o viés de fato\n(métricas de equidade)",
    ][::-1]
    vals = [t["só menciona"], t["discute medida ou correção"], t["aplica correção"], t["mede"]][::-1]
    tot = sum(vals)
    cols = ["#16A34A", "#00693E", "#EA580C", "#DC2626"]

    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#FFF1F2")
    ax.set_facecolor("#FFF1F2")
    y = np.arange(len(cats))
    bars = ax.barh(y, vals, color=cols, height=0.58, edgecolor="#111827", linewidth=2.2, zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=10.0, fontweight="bold", color="#111827")
    ax.set_xlim(0, max(vals) * 1.42)
    ax.grid(axis="x", linestyle="--", alpha=0.5, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(2.0)
    ax.spines["bottom"].set_linewidth(2.0)
    ax.set_xlabel("Quantidade de artigos (dentre os 645 que citam algum viés no acervo de 1.304)", fontsize=9.2, fontweight="bold", color="#0F3052")

    for b, v in zip(bars, vals):
        pct = 100.0 * v / tot
        ax.text(v + 6, b.get_y() + b.get_height()/2, f"{v} artigos ({pct:.1f}%)".replace(".", ","),
                va="center", ha="left", fontsize=10.2, fontweight="bold", color="#0F172A")

    ax.text(0.97, 0.14,
            "CHOQUE NA LITERATURA:\n96,9% (625 de 645 artigos)\nFALAM de viés, mas NÃO medem\nnem aplicam correção nenhuma!\nSó 3,1% (20 artigos) agem!",
            transform=ax.transAxes, ha="right", va="bottom",
            fontsize=9.8, fontweight="bold", color="#991B1B",
            bbox=dict(boxstyle="round,pad=0.50", fc="#FEF08A", ec="#111827", lw=2.2))

    fig.suptitle("O QUE OS 645 ARTIGOS REALMENTE FAZEM COM OS VIESES?", fontsize=13.0, fontweight="bold", color="#0F3052", y=0.96)
    plt.tight_layout(rect=[0.01, 0.02, 0.99, 0.92])
    fig.savefig(OUT / "hq_vies_04_tratamento.png", dpi=200)
    plt.close(fig)


def make_vies_05_pbs5():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#FEFCE8")
    ax.set_facecolor("#FEFCE8")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#FDE68A", alpha=0.55, zorder=1)

    ax.text(0.41, 0.92, "OS 5 VIESES ENCONTRADOS NA NOSSA PRÓPRIA PBS!", ha="center", va="center",
            fontsize=11.4, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.35", fc="#B91C1C", ec="#111827", lw=2.2), zorder=5)

    pbs5 = [
        (0.03, 0.50, 0.30, 0.34, "#DBEAFE", "#1D4ED8", "1. DISPONIBILIDADE (DECLARADO)",
         "Texto completo recuperado:\n18,7% bases vs. 32,5% outros\n(χ² = 20,40 · p < 0,001)\nFavorece acesso aberto.\n→ Lista CAFe preparada!"),
        (0.35, 0.50, 0.30, 0.34, "#FFEDD5", "#C2410C", "2. COBERTURA / OR (DECLARADO)",
         "Unir governança OR setor\npúblico deixou público opcional:\nsó 42/245 (17,1%) são públicos!\n→ Desvio declarado + string\nrevisada documentada!"),
        (0.67, 0.50, 0.30, 0.34, "#F3E8FF", "#7E22CE", "3. IDIOMA (DECLARADO)",
         "Apenas inglês e português:\n90,7% dos aprovados estão\nem inglês (sub-representa\nestudos locais).\n→ Snowballing + bases BR!"),
        (0.08, 0.08, 0.40, 0.35, "#FEE2E2", "#B91C1C", "4. MEDIÇÃO Q1–Q4 (PENDENTE)",
         "Nota por contagem de termos correlaciona\ncom tamanho do artigo (ρ = 0,48; α = 0,41):\ntextos longos pontuam mais!\n→ Usada só p/ caracterizar + dupla revisão\nhumana de 30 estudos preparada!"),
        (0.52, 0.08, 0.40, 0.35, "#FEE2E2", "#991B1B", "5. AVALIADOR ÚNICO (PENDENTE)",
         "0 das 245 inclusões conferidas por 2\nhumanos ainda — erros sistemáticos das\nregras podem escapar!\n→ Amostra estratificada + Kappa de Cohen\nprontos em validacao_humana/!"),
    ]
    for x, y, w, h, bg, hdr, tit, body in pbs5:
        _cbox(ax, x, y, w, h, bg)
        ax.add_patch(patches.Rectangle((x, y + h - 0.082), w, 0.082, fc=hdr, ec="#111827", lw=1.8, zorder=4))
        ax.text(x + w/2, y + h - 0.041, tit, ha="center", va="center", fontsize=8.3, fontweight="bold", color="white", zorder=5)
        ax.text(x + 0.018, y + (h - 0.082)/2, body, ha="left", va="center", fontsize=8.2, fontweight="bold", color="#1E293B", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_vies_05_pbs5.png", dpi=200)
    plt.close(fig)


def make_vies_06_14vieses(data: dict):
    pesq = data["pesquisa"]
    mit = [v["tipo"] for v in pesq if v["situacao"] == "mitigado"]
    dec = [v["tipo"] for v in pesq if v["situacao"] == "declarado"]
    pen = [v["tipo"] for v in pesq if v["situacao"] == "pendente"]

    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#F0FDF4")
    ax.set_facecolor("#F0FDF4")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#BBF7D0", alpha=0.6, zorder=1)

    ax.text(0.41, 0.91, "AUTOAVALIAÇÃO DOS 14 VIESES DA PESQUISA COMPLETA", ha="center", va="center",
            fontsize=11.4, fontweight="bold", color="#0F3052",
            bbox=dict(boxstyle="round,pad=0.35", fc="#FEF08A", ec="#111827", lw=2.2), zorder=5)

    cols = [
        (0.035, 0.24, 0.29, 0.58, "#DCFCE7", "#00693E", f"MITIGADOS ({len(mit)})\nRESOLVIDOS NO MÉTODO",
         "\n".join(f"✓ {x}" for x in mit) + "\n\n(Expanding-Window,\nembargo 30d, DeLong,\nSHAP e zero HARKing!)"),
        (0.355, 0.24, 0.29, 0.58, "#DBEAFE", "#1D4ED8", f"DECLARADOS ({len(dec)})\nTRANSPARÊNCIA TOTAL",
         "\n".join(f"• {x}" for x in dec)),
        (0.675, 0.24, 0.29, 0.58, "#FEE2E2", "#B91C1C", f"PENDENTES ({len(pen)})\nPLANO DE AÇÃO PRONTO",
         "\n".join(f"! {x}" for x in pen) + "\n\n(Dupla revisão Kappa\n+ tabela FIPE real\njá mapeados!)"),
    ]
    for x, y, w, h, bg, hdr, tit, body in cols:
        _cbox(ax, x, y, w, h, bg)
        ax.add_patch(patches.Rectangle((x, y + h - 0.13), w, 0.13, fc=hdr, ec="#111827", lw=1.8, zorder=4))
        ax.text(x + w/2, y + h - 0.065, tit, ha="center", va="center", fontsize=9.0, fontweight="bold", color="white", zorder=5)
        ax.text(x + 0.018, y + (h - 0.13)/2, body, ha="left", va="center", fontsize=8.4, fontweight="bold", color="#1E293B", zorder=5)

    _cbox(ax, 0.035, 0.06, 0.93, 0.12, "#FFFFFF")
    ax.text(0.50, 0.12,
            "DIFERENCIAL DA DISSERTAÇÃO: Em vez de varrer vieses para baixo do tapete, cada um dos 14 vieses tem prova,\n"
            "arquivo-fonte, efeito provável e plano de mitigação auditável em relatorios/principais/vieses.pdf!",
            ha="center", va="center", fontsize=8.9, fontweight="bold", color="#0F3052", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_vies_06_14vieses.png", dpi=200)
    plt.close(fig)


def main():
    data = json.loads(VIESES_JSON.read_text(encoding="utf-8"))
    make_vies_02_nist3()
    make_vies_04_tratamento(data)
    make_vies_05_pbs5()
    make_vies_06_14vieses(data)
    print("OK: 4 painéis HQ da Edição 05 gerados em", OUT)


if __name__ == "__main__":
    main()
