#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera 4 painéis gráficos vibrantes em estilo revista em quadrinhos (bordas nanquim,
cores chapadas de alto contraste, zero texto cortado) para complementar as 12 artes
ilustradas e os diagramas reais do projeto nas 3 novas revistas em quadrinhos:
  - hq_bn_05_traducao.png  (Edição 02: Biblio-Now — Tradução Local & Rotina Diária)
  - hq_pbs_04_picoc.png    (Edição 03: PBS — A Lacuna PICOC em Números)
  - hq_pbs_05_nist.png     (Edição 03: PBS — Qualidade Q1–Q4 & Vieses NIST SP 1270)
  - hq_sys_05_cross.png    (Edição 04: Sistema de Frotas — Homologação Linux × Windows)
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dissertacao_frotas/resultados/figuras/hq"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans"})


def _comic_box(ax, x, y, w, h, fc, ec="#111827", lw=2.4):
    ax.add_patch(patches.FancyBboxPatch((x + 0.012, y - 0.015), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc="#111827", ec="none", zorder=2))
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc=fc, ec=ec, lw=lw, zorder=3))


def make_bn_05():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#EFF6FF")
    ax.set_facecolor("#EFF6FF")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # Halftone-style subtle dots
    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#BFDBFE", alpha=0.55, zorder=1)

    ax.text(0.50, 0.92, "PIPELINE DE TRADUÇÃO LOCAL PT-BR & ROTINA DIÁRIA", ha="center", va="center",
            fontsize=13.5, fontweight="bold", color="#0F3052",
            bbox=dict(boxstyle="round,pad=0.35", fc="#FEF08A", ec="#111827", lw=2.2), zorder=5)

    stages = [
        (0.04, 0.44, 0.20, 0.34, "#DBEAFE", "#1D4ED8", "1. ENTRADA\n1.159 PDFs", "Artigos em EN/ES\nbaixados via\nBiblio-Now\n(taxa 99,1%)"),
        (0.29, 0.44, 0.21, 0.34, "#FEF3C7", "#B45309", "2. SUBPROCESSO\nISOLADO", "1 PDF por processo!\nSe find_tables falhar,\no lote NÃO cai!"),
        (0.55, 0.44, 0.20, 0.34, "#DCFCE7", "#00693E", "3. SAÍDA DUPLA\nPT-BR", "Cópias limpas em:\n• pdf/ (por eixo)\n• epub/ (leitura móvel)"),
        (0.80, 0.44, 0.16, 0.34, "#FEE2E2", "#DC2626", "4. ROTINA\nDIÁRIA", "atualizacao_\ndiaria.sh\n+ selo SHA-256\ncontínuo!"),
    ]
    for x, y, w, h, bg, hdr, tit, body in stages:
        _comic_box(ax, x, y, w, h, bg)
        ax.add_patch(patches.Rectangle((x, y + h - 0.105), w, 0.105, fc=hdr, ec="#111827", lw=1.8, zorder=4))
        ax.text(x + w/2, y + h - 0.052, tit, ha="center", va="center", fontsize=8.8, fontweight="bold", color="white", zorder=5)
        ax.text(x + w/2, y + 0.115, body, ha="center", va="center", fontsize=8.6, fontweight="bold", color="#1E293B", zorder=5)

    for ax_x in [0.245, 0.505, 0.755]:
        ax.annotate("", xy=(ax_x + 0.042, 0.61), xytext=(ax_x, 0.61),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.55", color="#111827", lw=3.0), zorder=6)

    # Bottom banner with real numbers
    _comic_box(ax, 0.06, 0.10, 0.88, 0.22, "#FFFFFF")
    ax.text(0.50, 0.21,
            "ZERO NUVEM EXTERNA COM DADOS SENSÍVEIS  ★  MODELOS LOCAIS (EN→PT / ES→PT)\n"
            "Organizado por Eixo Temático: arquivos_traduzidos/pdf/  +  arquivos_traduzidos/epub/  +  Livro de Frotas EPUB!",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="#0F3052", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_bn_05_traducao.png", dpi=200)
    plt.close(fig)


def make_pbs_04():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#FEFCE8")
    ax.set_facecolor("#FEFCE8")

    cats = [
        "Apenas preveem falhas\n(sem otimizar decisão)",
        "Avaliam explicações XAI\ncom usuários ou métricas",
        "Atuam no Setor Público\n(sob restrições fiscais)",
        "Prescrevem ações com\notimização matemática",
        "FECHAM O PICOC COMPLETO\nNO SETOR PÚBLICO!",
    ][::-1]
    vals = [86.1, 20.4, 17.1, 3.3, 0.4][::-1]
    cols = ["#DC2626", "#D97706", "#1D4ED8", "#0F766E", "#64748B"]
    y = np.arange(len(cats))
    bars = ax.barh(y, vals, color=cols, height=0.60, edgecolor="#111827", linewidth=2.2, zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=9.8, fontweight="bold", color="#111827")
    ax.set_xlim(0, 108)
    ax.grid(axis="x", linestyle="--", alpha=0.5, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(2.0)
    ax.spines["bottom"].set_linewidth(2.0)
    ax.set_xlabel("% dos 245 estudos incluídos na Revisão Sistemática (PRISMA 2020 + PICOC)", fontsize=9.2, fontweight="bold", color="#0F3052")

    labels_txt = [
        "1 único estudo! (0,4%) ← NOSSA ILHA!",
        "3,3% (raríssimos!)",
        "17,1%",
        "20,4%",
        "86,1% (quase todos param aqui!)",
    ]
    for b, v, txt in zip(bars, vals, labels_txt):
        ax.text(v + 2.0, b.get_y() + b.get_height()/2, txt, va="center", ha="left",
                fontsize=9.6, fontweight="bold", color="#991B1B" if "ILHA" in txt else "#0F172A")

    fig.suptitle("A LUPA PICOC: ONDE ESTÁ A LACUNA MUNDIAL DA LITERATURA? (N = 245)",
                 fontsize=12.2, fontweight="bold", color="#0F3052", y=0.96)
    plt.tight_layout(rect=[0.01, 0.02, 0.99, 0.92])
    fig.savefig(OUT / "hq_pbs_04_picoc.png", dpi=200)
    plt.close(fig)


def make_pbs_05():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#F0FDF4")
    ax.set_facecolor("#F0FDF4")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#BBF7D0", alpha=0.65, zorder=1)

    ax.text(0.50, 0.91, "CAÇA AOS VIESES & QUALIDADE CIENTÍFICA (NIST SP 1270 + Q1–Q4)", ha="center", va="center",
            fontsize=12.6, fontweight="bold", color="#0F3052",
            bbox=dict(boxstyle="round,pad=0.35", fc="#FEF08A", ec="#111827", lw=2.2), zorder=5)

    cards = [
        (0.04, 0.48, 0.43, 0.32, "#FFFFFF", "#0F3052", "MODELO MATEMÁTICO DA PBS (Q1–Q4)",
         "• Índice ponderado de qualidade nos 245 estudos\n• Análise de sensibilidade dos pesos\n• Viés de disponibilidade medido (CO5)\n• Plano de dupla revisão humana (Kappa de Cohen)"),
        (0.53, 0.48, 0.43, 0.32, "#FEE2E2", "#B91C1C", "AUDITORIA DE VIESES (vieses.pdf)",
         "• 1.304 artigos mapeados pela taxonomia NIST SP 1270\n• Classificação por etapa, tratamento e prova/página\n• Autoavaliação honesta de 14 vieses da dissertação\n• Correção real: DeLong exato + imputação limpa"),
        (0.04, 0.09, 0.92, 0.30, "#DBEAFE", "#1D4ED8", "ESCUDO ANTI-VIÉS EM TODA A PESQUISA (SEM HARKING!)",
         "★ Critérios de P1 e H1–H4 registrados ANTES da execução · ★ 1.000 repetições bootstrap (SHA-256)\n"
         "★ Resultados negativos (H2 e H4 refutadas; LIME R² = 0,243) publicados com transparência total!"),
    ]
    for x, y, w, h, bg, hdr, tit, body in cards:
        _comic_box(ax, x, y, w, h, bg)
        ax.add_patch(patches.Rectangle((x, y + h - 0.085), w, 0.085, fc=hdr, ec="#111827", lw=1.8, zorder=4))
        ax.text(x + w/2, y + h - 0.042, tit, ha="center", va="center", fontsize=9.2, fontweight="bold", color="white", zorder=5)
        ax.text(x + 0.025, y + (h - 0.085)/2, body, ha="left", va="center", fontsize=9.0, fontweight="bold", color="#1E293B", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_pbs_05_nist.png", dpi=200)
    plt.close(fig)


def make_sys_05():
    fig, ax = plt.subplots(figsize=(10.5, 5.9), dpi=200)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#F8FAFC")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 34), np.linspace(0.05, 0.95, 20))
    ax.scatter(gx, gy, s=7, color="#CBD5E1", alpha=0.5, zorder=1)

    ax.text(0.50, 0.91, "TESTE DE FOGO MULTIPLATAFORMA: LINUX UBUNTU × WINDOWS 11 PRO", ha="center", va="center",
            fontsize=12.6, fontweight="bold", color="#0F3052",
            bbox=dict(boxstyle="round,pad=0.35", fc="#FEF08A", ec="#111827", lw=2.2), zorder=5)

    _comic_box(ax, 0.04, 0.40, 0.39, 0.40, "#DCFCE7")
    ax.add_patch(patches.Rectangle((0.04, 0.71), 0.39, 0.09, fc="#00693E", ec="#111827", lw=1.8, zorder=4))
    ax.text(0.235, 0.755, "LINUX UBUNTU (Python 3.14)", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", zorder=5)
    ax.text(0.06, 0.555, "• Economia MILP S0: R$ 6.990.697,14\n• Percentual: 13,66% · Gap: 0,0000%\n• HistGB ROC-AUC: 0,8737 | PR: 0,9510\n• Louvain Q: 0,5646 (18 comunidades)\n• Checkpoints: 20/20 PASS", ha="left", va="center", fontsize=8.8, fontweight="bold", color="#0F172A", zorder=5)

    _comic_box(ax, 0.57, 0.40, 0.39, 0.40, "#DBEAFE")
    ax.add_patch(patches.Rectangle((0.57, 0.71), 0.39, 0.09, fc="#1D4ED8", ec="#111827", lw=1.8, zorder=4))
    ax.text(0.765, 0.755, "WINDOWS 11 PRO (Máq. Externa)", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", zorder=5)
    ax.text(0.59, 0.555, "• Economia MILP S0: R$ 6.990.697,14\n• Percentual: 13,66% · Gap: 0,0000%\n• HistGB ROC-AUC: 0,8737 | PR: 0,9510\n• Louvain Q: 0,5646 (18 comunidades)\n• Checkpoints: 20/20 PASS", ha="left", va="center", fontsize=8.8, fontweight="bold", color="#0F172A", zorder=5)

    # Center badge
    ax.text(0.50, 0.60, "DRIFT:\nR$ 0,00!\nEXATO!", ha="center", va="center", fontsize=11.0, fontweight="bold", color="#FEF08A",
            bbox=dict(boxstyle="circle,pad=0.45", fc="#DC2626", ec="#111827", lw=2.5), zorder=6)

    # Bottom verification bar
    _comic_box(ax, 0.04, 0.09, 0.92, 0.22, "#FFFFFF")
    ax.text(0.50, 0.20,
            "PYTEST 20/20 APROVADO  ★  ESTUDO DE ROBUSTEZ 1.000× BOOTSTRAP (100% ESTÁVEL)\n"
            "216 scripts (.py / .R / .sh) · 81.573 linhas de código · 112 rotas FastAPI · 100% Reprodutível!",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="#0F3052", zorder=5)

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT / "hq_sys_05_cross.png", dpi=200)
    plt.close(fig)


def main():
    make_bn_05()
    make_pbs_04()
    make_pbs_05()
    make_sys_05()
    print("OK: 4 painéis HQ gerados em", OUT)


if __name__ == "__main__":
    main()
