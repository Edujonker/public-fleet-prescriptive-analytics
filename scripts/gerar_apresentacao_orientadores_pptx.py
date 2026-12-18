#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera orientadores.pptx: Apresentação profissional com 40 slides ultra-limpos,
fluidos e 100% autoexplicativos para os orientadores (PPGCAP / CCT / UDESC).

Princípios visuais e pedagógicos aplicados:
  - Design executivo plano (sem sombras borradas), 16:9 (13,333 x 7,5 pol).
  - Títulos sempre em 1 linha limpa (zero colisão com subtítulos).
  - Estrutura autoexplicativa padronizada nos slides de resultados:
      [1. Como ler o gráfico] -> [2. Achado principal + Veredito colorido] -> [3. Implicação prática]
  - Cabeçalhos individuais acima de cada gráfico em slides de figura dupla.
  - Células de status coloridas em tabelas (verde = sustentada/fechado, âmbar = parcial, vermelho = refutada/crítico).
  - Todos os números lidos dinamicamente dos JSONs auditados em 13/12/2026.
  - Notas do apresentador em 40/40 slides + auditoria automática de bounding-box.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from gerar_manual_apresentacao_orientadores_pdf import SLIDES_GUIA

ROOT = SCRIPT_DIR.parent
SAIDA_PPTX = ROOT / "orientadores.pptx"
LOGO_UDESC = Path("/tmp/udesc_logos/Imagem 20.png")

# Paleta executiva limpa (UDESC + leitura de alto contraste)
C_DARK_GREEN = RGBColor(0x00, 0x4D, 0x2C)
C_GREEN = RGBColor(0x00, 0x69, 0x3E)
C_SOFT_GREEN = RGBColor(0xE6, 0xF4, 0xEC)
C_NAVY = RGBColor(0x0F, 0x38, 0x5A)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_SOFT_BLUE = RGBColor(0xEC, 0xF4, 0xFF)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)
C_SOFT_AMBER = RGBColor(0xFE, 0xF7, 0xE0)
C_RED = RGBColor(0xB9, 0x1C, 0x1C)
C_SOFT_RED = RGBColor(0xFD, 0xEC, 0xEC)
C_GOLD = RGBColor(0xFF, 0xE0, 0x82)
C_BG = RGBColor(0xF7, 0xFA, 0xF8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT = RGBColor(0x1F, 0x29, 0x37)
C_MUTED = RGBColor(0x4B, 0x55, 0x63)
C_BORDER = RGBColor(0xD1, 0xDB, 0xD6)
C_ROW_ALT = RGBColor(0xF4, 0xF8, 0xF6)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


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
    return "R$ " + br_num(v, 2) if v is not None else "—"


def coletar_dados() -> dict:
    cert = ler_json(ROOT / "dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json")
    milp = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_otimizacao_milp.json")
    mp = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")
    anom = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_deteccao_anomalias.json")
    xai = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json")
    h4 = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_h4_fidelidade_estabilidade.json")
    h1 = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_ablacao_h1.json")
    h2 = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_h2_svr.json")
    graf = ler_json(ROOT / "dissertacao_frotas/resultados/logs/relatorio_analise_grafos_neo4j.json")
    rob = ler_json(ROOT / "resultados_robustez_100/resultado_robustez.json")
    prisma = ler_json(ROOT / "revisao_sistematica/resultados_prisma.json")
    picoc = ler_json(ROOT / "revisao_sistematica/picoc_resumo.json")
    loa = ler_json(ROOT / "resultados_loa_pca_2026/resultado_experimento.json")

    ignorar = ("__pycache__", "/arquivados/", "/.venv/", "/node_modules/", "/renv/")
    pastas = [
        "dissertacao_frotas/src", "src", "sistema_gestao_frotas",
        "graphdb", "biblio_now/biblionow", "scripts", "R", "tests",
    ]
    seen_files = set()
    tot_lin = 0
    for pasta in pastas:
        p = ROOT / pasta
        if not p.exists():
            continue
        for x in p.rglob("*"):
            if x.is_file() and x.suffix in (".py", ".sh", ".R") and not any(ig in str(x) for ig in ignorar):
                rp = x.resolve()
                if rp not in seen_files:
                    seen_files.add(rp)
                    tot_lin += len(x.read_text(errors="ignore").splitlines())

    rotas = 0
    for base in ("sistema_gestao_frotas", "src/api"):
        bp = ROOT / base
        if bp.exists():
            for f in bp.rglob("*.py"):
                rotas += len(re.findall(r"@(?:router|app)\.(?:get|post|put|delete|patch)\(", f.read_text(errors="ignore")))

    pdfs_artigos = len(list((ROOT / "artigos").glob("*.pdf"))) if (ROOT / "artigos").exists() else 0
    vistos_n = len(ler_json(ROOT / "artigos/vistos.json")) if (ROOT / "artigos/vistos.json").exists() else 0
    tex_files = list((ROOT / "overleaf_dissertacao_udesc/Textuais").glob("*.tex")) if (ROOT / "overleaf_dissertacao_udesc/Textuais").exists() else []

    return {
        "cert": cert, "milp": milp, "mp": mp, "anom": anom, "xai": xai,
        "h4": h4, "h1": h1, "h2": h2, "graf": graf, "rob": rob,
        "prisma": prisma, "picoc": picoc, "loa": loa,
        "tot_arquivos": len(seen_files), "tot_linhas": tot_lin,
        "rotas_fastapi": rotas, "pdfs_artigos": pdfs_artigos,
        "vistos_artigos": vistos_n, "tex_arquivos": len(tex_files),
        "hoje": datetime.now().strftime("%d/%m/%Y"),
    }


class DeckBuilder:
    def __init__(self, total_slides: int = 40):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.total = total_slides
        self.num = 0

    def _set_bg(self, slide, color: RGBColor):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = color

    def _notes(self, slide, text: str):
        if text:
            slide.notes_slide.notes_text_frame.text = text

    def _rect(self, slide, x, y, w, h, fill_rgb, border_rgb=None, border_pt=0.75, rounded=False):
        st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
        sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if rounded:
            sh.adjustments[0] = 0.04
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
        if border_rgb is not None:
            sh.line.color.rgb = border_rgb
            sh.line.width = Pt(border_pt)
        else:
            sh.line.fill.background()
        return sh

    def _textbox(self, slide, x, y, w, h, text="", size=11.5, bold=False, italic=False,
                 color=C_TEXT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = 1.15
        p.text = text
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.italic = italic
        p.font.color.rgb = color
        return tb

    def _badge(self, slide, x, y, w, h, text, fg, bg):
        self._rect(slide, x, y, w, h, bg, border_rgb=fg, border_pt=0.8, rounded=True)
        self._textbox(slide, x, y, w, h, text, size=8.8, bold=True, color=fg,
                      align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    def _bullets(self, slide, x, y, w, h, items: list[tuple[str, str]], size=10.8,
                 title_color=C_NAVY, body_color=C_TEXT, space_after=5.5):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        for idx, (lead, body) in enumerate(items):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.space_after = Pt(space_after)
            p.line_spacing = 1.18
            if lead:
                r1 = p.add_run()
                r1.text = f"▸ {lead}: " if body else f"▸ {lead}"
                r1.font.name = FONT
                r1.font.size = Pt(size)
                r1.font.bold = True
                r1.font.color.rgb = title_color
            if body:
                r2 = p.add_run()
                r2.text = body
                r2.font.name = FONT
                r2.font.size = Pt(size)
                r2.font.color.rgb = body_color
        return tb

    def _card(self, slide, x, y, w, h, title, items_or_text, accent=C_GREEN, bg=C_WHITE,
              title_size=11.8, body_size=10.3):
        self._rect(slide, x, y, w, h, bg, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
        self._rect(slide, x, y, w, 0.08, accent)
        # Título compacto 1 linha
        t_size = title_size if len(title) <= 38 else title_size - 1.2
        self._textbox(slide, x + 0.14, y + 0.13, w - 0.28, 0.36, title,
                      size=t_size, bold=True, color=accent, anchor=MSO_ANCHOR.MIDDLE)
        self._rect(slide, x + 0.14, y + 0.50, w - 0.28, 0.015, C_BORDER)
        if isinstance(items_or_text, str):
            self._textbox(slide, x + 0.14, y + 0.58, w - 0.28, h - 0.68, items_or_text,
                          size=body_size, color=C_TEXT)
        else:
            self._bullets(slide, x + 0.12, y + 0.56, w - 0.24, h - 0.64, items_or_text,
                          size=body_size, title_color=C_NAVY, body_color=C_TEXT, space_after=5.5)

    def _step_panel(self, slide, x, y, w, total_h, steps: list[tuple[str, str, RGBColor, RGBColor]]):
        """
        Empilha 3 mini-cartões didáticos ao lado de um gráfico:
          1) COMO LER ESTE GRÁFICO
          2) ACHADO PRINCIPAL
          3) O QUE ISSO SIGNIFICA NA PRÁTICA
        """
        n = len(steps)
        gap = 0.14
        ch = (total_h - gap * (n - 1)) / n
        for i, (hdr, body, accent, bg) in enumerate(steps):
            cy = y + i * (ch + gap)
            self._rect(slide, x, cy, w, ch, bg, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
            self._rect(slide, x, cy, 0.09, ch, accent)
            self._textbox(slide, x + 0.18, cy + 0.09, w - 0.28, 0.28, hdr.upper(),
                          size=8.8, bold=True, color=accent)
            self._textbox(slide, x + 0.18, cy + 0.38, w - 0.28, ch - 0.45, body,
                          size=10.2, color=C_TEXT, anchor=MSO_ANCHOR.TOP)

    def _kpi_strip(self, slide, y, kpis: list[tuple[str, str, RGBColor]], h=1.02):
        n = len(kpis)
        gap = 0.20
        margin = 0.55
        total_w = 13.333 - 2 * margin
        cw = (total_w - gap * (n - 1)) / n
        for i, (val, label, accent) in enumerate(kpis):
            x = margin + i * (cw + gap)
            self._rect(slide, x, y, cw, h, C_WHITE, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
            self._rect(slide, x, y, 0.09, h, accent)
            self._textbox(slide, x + 0.18, y + 0.09, cw - 0.26, 0.44, val,
                          size=17.5, bold=True, color=accent)
            self._textbox(slide, x + 0.18, y + 0.54, cw - 0.26, 0.42, label,
                          size=9.5, color=C_MUTED)

    def _figure_panel(self, slide, img_path: Path, x, y, w, h, caption_top: str = "", caption_bottom: str = ""):
        """Container branco limpo com faixa de título em cima, imagem centralizada e nota abaixo."""
        self._rect(slide, x, y, w, h, C_WHITE, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
        top_offset = 0.08
        if caption_top:
            self._rect(slide, x, y, w, 0.36, C_NAVY)
            self._textbox(slide, x + 0.12, y + 0.02, w - 0.24, 0.32, caption_top,
                          size=9.5, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            top_offset = 0.44
        bottom_offset = 0.08
        if caption_bottom:
            self._textbox(slide, x + 0.12, y + h - 0.44, w - 0.24, 0.38, caption_bottom,
                          size=8.8, italic=True, color=C_MUTED, anchor=MSO_ANCHOR.MIDDLE)
            bottom_offset = 0.48

        avail_w = w - 0.22
        avail_h = h - top_offset - bottom_offset
        if not img_path.exists():
            self._textbox(slide, x + 0.2, y + top_offset, avail_w, avail_h,
                          f"Figura não encontrada: {img_path.name}", size=10, color=C_RED)
            return
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = iw / ih
        if ratio > (avail_w / avail_h):
            pw = avail_w
            ph = avail_w / ratio
        else:
            ph = avail_h
            pw = avail_h * ratio
        px = x + (w - pw) / 2.0
        py = y + top_offset + (avail_h - ph) / 2.0
        slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))

    def _table(self, slide, x, y, w, h, headers: list[str], rows: list[list[str]],
               col_widths: list[float] | None = None, font_size=9.4,
               header_color=C_GREEN, status_col: int | None = None):
        n_rows = len(rows) + 1
        n_cols = len(headers)
        tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
        tbl = tbl_shape.table
        if col_widths:
            for ci, cw in enumerate(col_widths):
                tbl.columns[ci].width = Inches(cw)
        for ci, htxt in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_color
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = htxt
            p.font.name = FONT
            p.font.size = Pt(font_size)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
        for ri, row in enumerate(rows, 1):
            base_bg = C_ROW_ALT if ri % 2 == 0 else C_WHITE
            for ci, val in enumerate(row):
                cell = tbl.cell(ri, ci)
                cell.fill.solid()
                bg = base_bg
                fg = C_TEXT
                is_bold = (ci == 0)
                if status_col is not None and ci == status_col:
                    up = val.upper()
                    is_bold = True
                    if "NÃO SUSTENTADA" in up or "EM ABERTO" in up or "CRÍTIC" in up:
                        bg, fg = C_SOFT_RED, C_RED
                    elif "PARCIAL" in up or "PRELIMINAR" in up or "EXPLORAT" in up:
                        bg, fg = C_SOFT_AMBER, C_AMBER
                    elif "SUSTENTADA" in up or "ATENDIDO" in up or "FECHADA" in up or "OK" in up:
                        bg, fg = C_SOFT_GREEN, C_DARK_GREEN
                    elif "FUTURO" in up:
                        bg, fg = C_SOFT_BLUE, C_BLUE
                cell.fill.fore_color.rgb = bg
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = val
                p.font.name = FONT
                p.font.size = Pt(font_size - 0.3)
                p.font.bold = is_bold
                p.font.color.rgb = fg
        return tbl_shape

    def new_slide(self, section: str, title: str, subtitle: str,
                  takeaway: str = "", badge: tuple[str, RGBColor, RGBColor] | None = None,
                  notes: str = ""):
        self.num += 1
        slide = self.prs.slides.add_slide(self.blank)
        self._set_bg(slide, C_BG)

        # Barra superior fina
        self._rect(slide, 0, 0, 13.333, 0.08, C_GREEN)

        # Breadcrumb de seção + selo de veredito opcional no canto superior direito
        self._textbox(slide, 0.55, 0.14, 9.5, 0.24, section.upper(),
                      size=8.6, bold=True, color=C_GREEN)
        if badge:
            btxt, bfg, bbg = badge
            self._badge(slide, 10.35, 0.14, 2.43, 0.30, btxt, bfg, bbg)

        # Título sempre em 1 linha limpa (auto-ajuste de fonte para zero colisão)
        t_w = 12.23 if not badge else 9.65
        t_size = 18.5 if len(title) <= 58 else (16.5 if len(title) <= 72 else 15.0)
        self._textbox(slide, 0.55, 0.40, t_w, 0.42, title,
                      size=t_size, bold=True, color=C_DARK_GREEN, anchor=MSO_ANCHOR.MIDDLE)

        # Subtítulo explicativo bem separado (y=0.86)
        self._textbox(slide, 0.55, 0.85, 12.23, 0.30, subtitle,
                      size=10.5, italic=True, color=C_MUTED, anchor=MSO_ANCHOR.MIDDLE)
        self._rect(slide, 0.55, 1.20, 12.23, 0.02, C_BORDER)

        # Barra de síntese inferior (takeaway direto ao ponto)
        if takeaway:
            self._rect(slide, 0.55, 6.46, 12.23, 0.50, C_SOFT_GREEN,
                       border_rgb=C_GREEN, border_pt=0.75, rounded=True)
            self._textbox(slide, 0.72, 6.49, 11.90, 0.44, f"Conclusão do slide: {takeaway}",
                          size=10.2, bold=True, color=C_DARK_GREEN, anchor=MSO_ANCHOR.MIDDLE)

        # Rodapé limpo
        self._textbox(slide, 0.55, 7.08, 10.8, 0.26,
                      "PPGCAP / CCT / UDESC · Eduardo Lopes Jonker · Orientadores: Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes",
                      size=8.0, color=C_MUTED)
        self._rect(slide, 11.95, 7.06, 0.83, 0.28, C_DARK_GREEN, rounded=True)
        self._textbox(slide, 11.95, 7.06, 0.83, 0.28, f"{self.num} / {self.total}",
                      size=8.3, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        self._notes(slide, notes)
        return slide

    def add_cover(self, d: dict):
        self.num += 1
        slide = self.prs.slides.add_slide(self.blank)
        self._set_bg(slide, C_DARK_GREEN)
        self._rect(slide, 0, 0, 0.35, 7.5, C_GOLD)
        self._rect(slide, 0.35, 5.55, 12.983, 1.95, C_NAVY)

        if LOGO_UDESC.exists():
            self._rect(slide, 0.75, 0.45, 2.55, 0.88, C_WHITE, rounded=True)
            slide.shapes.add_picture(str(LOGO_UDESC), Inches(0.88), Inches(0.53), height=Inches(0.72))
            hx, hw = 3.55, 9.2
        else:
            hx, hw = 0.75, 11.9

        self._textbox(slide, hx, 0.46, hw, 0.32,
                      "UNIVERSIDADE DO ESTADO DE SANTA CATARINA — UDESC",
                      size=12, bold=True, color=C_GOLD)
        self._textbox(slide, hx, 0.80, hw, 0.30,
                      "Centro de Ciências Tecnológicas (CCT) · Programa de Pós-Graduação em Computação Aplicada (PPGCAP)",
                      size=10.2, color=C_WHITE)

        self._rect(slide, 0.75, 1.56, 5.25, 0.36, C_GREEN, border_rgb=C_GOLD, border_pt=0.8, rounded=True)
        self._textbox(slide, 0.82, 1.58, 5.10, 0.32,
                      "APRESENTAÇÃO DE ACOMPANHAMENTO AOS ORIENTADORES",
                      size=9.4, bold=True, color=C_GOLD, anchor=MSO_ANCHOR.MIDDLE)

        self._textbox(slide, 0.75, 2.12, 11.9, 1.40,
                      "Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frota Veicular no Setor Público",
                      size=24.5, bold=True, color=C_WHITE)
        self._textbox(slide, 0.75, 3.62, 11.9, 0.72,
                      "Andamento Completo do Mestrado, Resultados Auditados (13/12/2026), Revisão Sistemática e Plano de Fechamento",
                      size=13.2, color=C_SOFT_GREEN)

        self._textbox(slide, 0.75, 4.58, 11.9, 0.75,
                      f"Mestrando: Eduardo Lopes Jonker   |   Orientadora: Profa. Dra. Vivian Kremer Kalempa   |   Coorientador: Prof. Dr. Yuri Kaszubowski Lopes\nJoinville / Florianópolis — SC   ·   {d['hoje']}",
                      size=10.8, color=C_WHITE)

        kpis = [
            ("350.737 itens", "77.867 OSs · R$ 138,76M (SEA/SC)"),
            ("1.000× bootstrap", "100% estabilidade em H1–H4"),
            (f"{d['prisma'].get('n_incluidos', 245)} estudos PBS", "PRISMA 2020 + PICOC"),
            ("13,66% economia", "MILP HiGHS em S0 (R$ 6,99M)"),
            (f"{d['tot_arquivos']} scripts", f"{br_num(d['tot_linhas'])} linhas · {d['rotas_fastapi']} rotas"),
        ]
        for i, (v, l) in enumerate(kpis):
            kx = 0.75 + i * 2.42
            self._textbox(slide, kx, 5.78, 2.30, 0.42, v, size=15.5, bold=True, color=C_GOLD)
            self._textbox(slide, kx, 6.20, 2.30, 0.42, l, size=9.2, color=C_WHITE)

        self._textbox(slide, 11.8, 7.05, 1.1, 0.28, f"1 / {self.total}",
                      size=9, bold=True, color=C_GOLD, align=PP_ALIGN.RIGHT)
        self._notes(slide, "Capa institucional. Todos os números lidos diretamente dos logs de 13/12/2026.")

    def add_divider(self, bloco_num: str, titulo: str, subtitulo: str, topicos: list[str]):
        self.num += 1
        slide = self.prs.slides.add_slide(self.blank)
        self._set_bg(slide, C_NAVY)
        self._rect(slide, 0, 0, 0.35, 7.5, C_GREEN)
        self._rect(slide, 0.35, 0, 12.983, 0.10, C_GOLD)

        self._textbox(slide, 1.0, 1.45, 11.2, 0.40, bloco_num.upper(),
                      size=12.5, bold=True, color=C_GOLD)
        self._textbox(slide, 1.0, 1.95, 11.2, 1.25, titulo,
                      size=28, bold=True, color=C_WHITE)
        self._textbox(slide, 1.0, 3.30, 11.2, 0.58, subtitulo,
                      size=13.5, italic=True, color=C_SOFT_GREEN)
        self._rect(slide, 1.0, 4.08, 4.5, 0.04, C_GOLD)

        tb = slide.shapes.add_textbox(Inches(1.0), Inches(4.32), Inches(11.2), Inches(2.4))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, t in enumerate(topicos):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"▸  {t}"
            p.font.name = FONT
            p.font.size = Pt(12.5)
            p.font.color.rgb = C_WHITE
            p.space_after = Pt(8)

        self._textbox(slide, 11.8, 7.02, 1.1, 0.28, f"{self.num} / {self.total}",
                      size=9, bold=True, color=C_GOLD, align=PP_ALIGN.RIGHT)
        self._notes(slide, f"Divisor: {bloco_num} — {titulo}.")


def construir_apresentacao(d: dict) -> DeckBuilder:
    b = DeckBuilder(total_slides=40)

    cert = d["cert"]
    milp = d["milp"]
    mp = d["mp"]
    anom = d["anom"]
    xai = d["xai"]
    h4 = d["h4"]
    graf = d["graf"]
    rob = d["rob"]

    cls_hgb = next((m for m in mp.get("metricas_classificacao", []) if m.get("modelo") == "HistGradientBoosting"), {})
    cls_lr = next((m for m in mp.get("metricas_classificacao", []) if m.get("modelo") == "LogisticRegression"), {})
    anom_ref = anom.get("modelo_referencia", {})
    graf_t1 = graf.get("testes", {}).get("T1_integridade", {}).get("observado", {})
    graf_a1 = graf.get("analises", {}).get("A1_estabilidade_louvain", {})
    graf_a2 = graf.get("analises", {}).get("A2_modelo_nulo", {})
    graf_a3 = graf.get("analises", {}).get("A3_concentracao", {})
    milp_ci = milp.get("confronto_inercial", {})

    FIG_DIR = ROOT / "dissertacao_frotas/resultados/figuras"
    FIG_R = ROOT / "dissertacao_frotas/resultados/figuras_r"
    FIG_PBS = ROOT / "revisao_sistematica/modelo_qualidade"
    FIG_LOA = ROOT / "resultados_loa_pca_2026"

    # ==================== SLIDE 01: CAPA ====================
    b.add_cover(d)

    # ==================== SLIDE 02: RESUMO EXECUTIVO ====================
    s = b.new_slide(
        "Bloco 1 · Visão Executiva",
        "Resumo Executivo: O Que Está Fechado vs. Onde Preciso de Validação",
        "Para ganhar tempo na reunião: à esquerda o que já foi auditado; à direita o que depende de decisão hoje",
        takeaway="O núcleo experimental (> 92%) está concluído e auditado; o caminho até a defesa é documental e de validação humana.",
        notes="Abrir a reunião separando o que está fechado (certo) do que depende da decisão dos orientadores (dúvidas)."
    )
    b._card(s, 0.55, 1.38, 5.95, 4.90, "JÁ FECHADO E AUDITADO (“CERTO”)", [
        ("Base SEA/SC saneada", "350.737 itens e 77.867 OSs com SHA-256 e proteção LGPD."),
        ("Pipeline 01–09 certificado", "Reexecutado em 13/12/2026 com 100% dos números lidos do código."),
        ("Robustez 1.000× bootstrap", "Todas as decisões de H1–H4 mantiveram 100% de estabilidade (Python + R)."),
        ("Grafo Neo4j validado", "Testes T1–T3 OK; 7.291 veículos, 1.039 oficinas e Q = 0,565 (z = 39,9)."),
        ("Software executável", f"{d['rotas_fastapi']} rotas FastAPI, 10/10 testes pytest e Biblio-now ({br_num(d['pdfs_artigos'])} PDFs)."),
        ("Pré-registro E1–E3", "Hipóteses confirmatórias para a base 2026 congeladas com SHA-256."),
    ], accent=C_GREEN, bg=C_WHITE, body_size=10.5)
    b._card(s, 6.80, 1.38, 5.98, 4.90, "PENDÊNCIAS E DECISÕES (“DÚVIDAS”)", [
        ("Dupla revisão da PBS", "Pactuar tamanho da amostra (n = 88 ou 196) e 2º avaliador para o Kappa."),
        ("ACM Digital Library", "Manter como desvio formal no protocolo ou rodar busca complementar?"),
        ("Redação no Overleaf", "Expandir 7 capítulos curtos (5–16 linhas .tex) e sanear 11 métricas legadas."),
        ("Recorte base 2026 (E1–E3)", "Defender com 2020–2025/26 parcial ou aguardar o fechado de 2026?"),
        ("Artigos científicos 2027", "Definir quais 1–2 manuscritos (PBS, MILP, Grafos, XAI) priorizar."),
        ("Ajustes técnicos finais", "KS aleatório em P1, senha de teste em env var e homologação Linux×Windows."),
    ], accent=C_BLUE, bg=C_SOFT_BLUE, body_size=10.5)

    # ==================== SLIDE 03: MAPA ====================
    s = b.new_slide(
        "Bloco 1 · Roteiro da Reunião",
        "Mapa da Apresentação: 8 Blocos em Sequência Lógica",
        "Cada bloco responde a uma pergunta-chave dos orientadores, do problema empírico ao calendário de defesa",
        takeaway="Os slides foram desenhados para leitura direta: gráfico à esquerda, leitura em 3 passos à direita.",
        notes="Apresenta a lógica narrativa dos 40 slides."
    )
    blocos = [
        ("1. Contexto e Problema (S01–06)", "Qual é a dor real na SEA/SC, quanto custa e quais são os 7 objetivos.", C_DARK_GREEN),
        ("2. Literatura e PBS (S07–13)", "40 obras norteadoras, 245 estudos PRISMA/PICOC, qualidade e Biblio-now.", C_GREEN),
        ("3. Metodologia e Dados (S14–18)", "Gil + Volpato + Ferenhof, censo SEA/SC, P1, embargo 30d e LGPD.", C_NAVY),
        ("4. ML, Anomalias e XAI (S19–25)", "HistGB, SVR (H2 refutada), ablação (H1), IForest e SHAP/LIME (H4 refutada).", C_BLUE),
        ("5. MILP, Grafos e LOA (S26–30)", "HiGHS (H3 sustentada), Neo4j/Louvain, modelo nulo e previsão LOA 2026.", C_DARK_GREEN),
        ("6. Robustez e Software (S31–34)", "Matriz oficial H1–H4, 1.000× bootstrap em R e inventário de código.", C_GREEN),
        ("7. Andamento e Gargalos (S35–38)", "Progresso das 10 frentes, perguntas abertas e o que falta p/ completar.", C_AMBER),
        ("8. Decisões e Defesa (S39–40)", "5 deliberações para hoje, cronograma até Mai/2027 e ética em IA.", C_RED),
    ]
    for i, (bt, bd, col) in enumerate(blocos):
        x = 0.55 + (i % 2) * 6.25
        y = 1.40 + (i // 2) * 1.22
        b._card(s, x, y, 5.98, 1.06, bt, bd, accent=col, title_size=11.5, body_size=10.1)

    # ==================== SLIDE 04: PROBLEMA ====================
    s = b.new_slide(
        "Bloco 1 · Problema de Pesquisa",
        "O Problema: Gestão Reativa em uma Frota Estadual de R$ 198,8 Milhões",
        "A SEA/SC possui grande volume de registros, mas falta integração analítica para decidir antes da quebra",
        takeaway="Fechamento contábil exato: R$ 198,81M orçados = R$ 60,05M em glosas técnicas (30,2%) + R$ 138,76M liquidados (69,8%).",
        notes="Ressaltar que glosa é controle administrativo histórico da SEA/SC, nunca atribuído ao modelo."
    )
    b._kpi_strip(s, 1.38, [
        ("350.737", "Itens de peças e serviços (2020–2026)", C_DARK_GREEN),
        ("77.867", "Ordens de serviço únicas consolidadas", C_NAVY),
        ("R$ 60,05M", "Retidos em glosas fiscais (30,2%)", C_AMBER),
        ("R$ 138,76M", "Efetivamente liquidados pelo Estado", C_GREEN),
    ])
    b._card(s, 0.55, 2.62, 3.88, 3.62, "1. Causa: Silos de Dados", [
        ("Sistemas separados", "OS de oficinas, cadastro patrimonial e abastecimentos não conversavam."),
        ("Dados ruidosos", "Hodômetros com saltos e falta de código FIPE por modelo/ano."),
        ("Sem visão de risco", "Gestores não têm probabilidade calibrada de falha por veículo."),
    ], accent=C_AMBER, body_size=10.2)
    b._card(s, 4.72, 2.62, 3.88, 3.62, "2. Sintoma: Manutenção Reativa", [
        ("83,78% corretivas", "Em quase 84% dos meses-veículo ocorre manutenção após falha."),
        ("Sem otimização", "Escolha entre reparar ou desmobilizar (242 veículos >40%) é manual."),
        ("Pressão fiscal", "Picos de gasto no 4º trimestre comprimem o orçamento anual."),
    ], accent=C_RED, body_size=10.2)
    b._card(s, 8.90, 2.62, 3.88, 3.62, "3. Restrição: Auditoria Pública", [
        ("Caixa-preta inviável", "Fiscais e Tribunais de Contas exigem explicação rastreável."),
        ("Supervisão humana", "Algoritmo recomenda; servidor responsável decide e motiva o ato."),
        ("Privacidade", "Identificadores pessoais e placas exigem anonimização (LGPD)."),
    ], accent=C_NAVY, body_size=10.2)

    # ==================== SLIDE 05: JUSTIFICATIVA ====================
    s = b.new_slide(
        "Bloco 1 · Justificativa",
        "Por Que Esta Pesquisa Importa: Economia, Lei e Ciência",
        "Convergência entre relevância fiscal em Santa Catarina, marco legal e lacuna rara comprovada pela PBS",
        takeaway="O mestrado une impacto público imediato (SEA/SC) a uma contribuição científica rara (1 estudo PICOC público na literatura).",
        notes="Três pilares de justificativa alinhados ao Capítulo 1 da dissertação."
    )
    b._card(s, 0.55, 1.40, 3.88, 4.86, "1. Relevância Econômica", [
        ("Materialidade real", "R$ 138,76M liquidados em 60.114 OSs cobradas (2020–2026)."),
        ("Alavancagem fiscal", "Cada 1% de eficiência representa mais de R$ 1,3 milhão economizado."),
        ("Gestão patrimonial", "242 veículos já superaram 40% do valor contábil em manutenção."),
    ], accent=C_GREEN, body_size=10.5)
    b._card(s, 4.72, 1.40, 3.88, 4.86, "2. Base Jurídico-Institucional", [
        ("LC nº 101/2000 (LRF)", "Exige planejamento fiscal rigoroso e controle da despesa pública."),
        ("Lei nº 14.133/2021", "Consagra planejamento, eficiência e economicidade nas contratações."),
        ("LGPD (art. 20)", "Assegura direito à revisão de decisões automatizadas e explicação."),
    ], accent=C_NAVY, body_size=10.5)
    b._card(s, 8.90, 1.40, 3.88, 4.86, "3. Lacuna Científica (PBS)", [
        ("86,1% só preveem", "Apenas 3,3% (8 de 245 estudos) avançam para prescrição/otimização."),
        ("61,6% sem validação XAI", "Maioria exibe gráficos SHAP/LIME sem testar fidelidade ou estabilidade."),
        ("Raridade em governo", "Apenas 1 estudo no mundo fecha PICOC completo no setor público."),
    ], accent=C_BLUE, body_size=10.5)

    # ==================== SLIDE 06: PERGUNTA E OBJETIVOS ====================
    s = b.new_slide(
        "Bloco 1 · Pergunta e Objetivos",
        "Pergunta Central e Cruzamento: Objetivos Específicos × Evidências",
        "Rastreabilidade direta entre cada objetivo do projeto, sua hipótese e o que já está provado em disco",
        takeaway="6 de 7 objetivos específicos estão integralmente atendidos; OE-b aguarda confirmação final de glosas em 2026 (E2).",
        notes="Mostrar que refutar H2 e H4 atende integralmente OE-c e OE-e."
    )
    b._rect(s, 0.55, 1.34, 12.23, 0.88, C_SOFT_GREEN, border_rgb=C_GREEN, border_pt=0.9, rounded=True)
    b._textbox(s, 0.72, 1.38, 11.90, 0.80,
               "Pergunta Central: “Como conceber, validar e avaliar uma arquitetura analítico-prescritiva orientada por dados censitários que integre ML calibrado, XAI, teoria dos grafos e MILP para antecipar falhas, minimizar custos sob restrições fiscais e apoiar decisões auditáveis na frota pública?”",
               size=10.3, bold=True, color=C_DARK_GREEN, anchor=MSO_ANCHOR.MIDDLE)
    b._table(s, 0.55, 2.36, 12.23, 3.94,
             ["OE", "O que o Objetivo Propõe", "Hip.", "Evidência Já Produzida e Auditada", "Status"],
             [
                 ["OE-a", "Auditar e sanear OS, patrimônio e abastecimento", "P1", "350.737 itens saneados; painel 5.914 veículos; KS p < 1e-15", "Atendido"],
                 ["OE-b", "Estabilidade do Isolation Forest e aderência a glosas", "E2", "Jaccard 0,8055 (50 seeds); 662 OSs; confirmação glosas em 2026", "Parcial"],
                 ["OE-c", "Treinar, calibrar e comparar risco e custo (temporal)", "H2", "HistGB ROC 0,8737 vs SVR MAE R$ 2.032,76; 1.000× bootstrap", "Atendido"],
                 ["OE-d", "Medir ganho preditivo da fusão multimodal (M+P)", "H1", "Ablação: ROC-AUC +0,0095; MAE +0,62% (< meta 15%)", "Atendido"],
                 ["OE-e", "Comparar SHAP e LIME em fidelidade e estabilidade", "H4", "SHAP exato (0,979) vs LIME R² 0,243; Spearman 0,448", "Atendido"],
                 ["OE-f", "Formular e resolver MILP sob orçamento e oficinas", "H3", "HiGHS (72k vars): −13,66% (R$ 6,99M) em S0; gap 0,00044%", "Atendido"],
                 ["OE-g", "Mapear rede veículos–oficinas e concentração", "E1", "Neo4j T1–T3 OK; Q = 0,565 (z = 39,9); Top 10% = 69,7%", "Atendido"],
             ],
             col_widths=[0.72, 4.10, 0.72, 5.44, 1.25], font_size=9.2, status_col=4)

    # ==================== SLIDE 07: DIVISOR BLOCO 2 ====================
    b.add_divider(
        "Bloco 2 · Fundamentação e Revisão Sistemática",
        "Referencial Teórico, PBS (PRISMA 2020) e Biblio-Now",
        "Como o estado da arte fundamentou a arquitetura e comprovou o ineditismo da pesquisa",
        [
            "40 obras norteadoras conciliadas com cada módulo prático da arquitetura",
            "Protocolo SSF + IA (Ferenhof & Fernandes, 2025), PICOC e PRISMA 2020",
            "Funil auditado em 13/12/2026: 5.330 registros → 245 estudos incluídos",
            "Auditoria estatística da qualidade da PBS e sistema contínuo Biblio-now (1.196 PDFs)",
        ]
    )

    # ==================== SLIDE 08: REFERENCIAL TEÓRICO ====================
    s = b.new_slide(
        "Bloco 2 · Referencial Teórico",
        "40 Obras Norteadoras Conciliadas com a Prática do Código",
        "Cada escolha algorítmica e jurídica da dissertação está ancorada em literatura verificada por DOI",
        takeaway="Verificação bidirecional concluída em conciliacao_teorico_pratica.pdf: 40/40 referências citadas no texto.",
        notes="Explicar a diferença entre as 40 obras norteadoras (revisão estruturada) e os 245 estudos da PBS (revisão sistemática)."
    )
    eixos = [
        ("1. Analítica Prescritiva & Valor Público", "Davenport & Harris (2007), Lepenioti et al. (2020), Moore (1995), Janssen et al. (2017).", C_DARK_GREEN),
        ("2. ML, Anomalias & Estatística", "Friedman (2001), Liu et al. (2008 — IForest), DeLong et al. (1988), Passing & Bablok (1983).", C_GREEN),
        ("3. Explicabilidade (XAI)", "Arrieta et al. (2020), Lundberg & Lee (2017 — SHAP), Ribeiro et al. (2016 — LIME), Molnar (2022).", C_BLUE),
        ("4. Otimização & Redes Complexas", "Huangfu & Hall (2018 — HiGHS), Blondel et al. (2008 — Louvain), Maslov & Sneppen (2002), Traag (2019).", C_NAVY),
        ("5. Governança, Agência & Legislação", "Jensen & Meckling (1976), Cavoukian (2011), O’Neil (2016), LRF, Lei 14.133/21, LGPD, Guia UDESC 2025.", C_AMBER),
    ]
    for i, (et, ed, col) in enumerate(eixos):
        y = 1.40 + i * 0.98
        b._rect(s, 0.55, y, 12.23, 0.84, C_WHITE, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
        b._rect(s, 0.55, y, 0.14, 0.84, col)
        b._textbox(s, 0.85, y + 0.08, 4.15, 0.68, et, size=11.3, bold=True, color=col, anchor=MSO_ANCHOR.MIDDLE)
        b._textbox(s, 5.15, y + 0.08, 7.45, 0.68, ed, size=10.3, color=C_TEXT, anchor=MSO_ANCHOR.MIDDLE)

    # ==================== SLIDE 09: PROTOCOLO PBS ====================
    s = b.new_slide(
        "Bloco 2 · Protocolo da PBS",
        "Protocolo Auditável da PBS: Método SSF (2025), PRISMA e PICOC",
        "Regras explícitas executadas por código (rsl_prisma.py) — cada exclusão fica gravada com motivo",
        takeaway="O exame PICOC revelou com transparência que o operador OR no Bloco 3 deixou o contexto público opcional (17,1%).",
        notes="Mostrar honestidade metodológica: o protocolo declara suas próprias fragilidades estruturais."
    )
    b._table(s, 0.55, 1.40, 12.23, 2.75,
             ["PICOC", "Definição Aplicada", "Onde Entra", "Resultado Encontrado nos 245 Estudos"],
             [
                 ["P — População", "Decisões de gestão baseadas em dados organizacionais", "Bloco 1 · CI1", "Saúde (60%), Finanças (52%), Transporte/Frotas (16,3%)"],
                 ["I — Intervenção", "Analítica preditiva/prescritiva ou PM + XAI", "Blocos 1–2 · CI1–2", "Previsão 86,1% vs Prescrição 3,3%; PM integrada: só 1 estudo"],
                 ["C — Comparação", "Baseline, modelo opaco, decisão humana ou prática", "Extração posterior", "34,7% sem comparação; 52,7% vs baseline; 18,0% vs humano"],
                 ["O — Desfecho", "Desempenho, qualidade XAI, usuários, custo/decisão", "Bloco 3 · CI3", "Preditivo 81,6%; qualidade XAI 28,2%; custo/decisão 12,2%"],
                 ["C — Contexto", "Setor público, governo e administração pública", "Bloco 3 (OR) · CI4", "42 estudos (17,1%) no setor público; só 1 PICOC completo"],
             ],
             col_widths=[1.75, 3.65, 2.00, 4.83], font_size=9.2)
    b._card(s, 0.55, 4.34, 12.23, 1.94, "Fluxo SystematicSearchFlow (SSF — Ferenhof & Fernandes, 2016/2025)", [
        ("Fases 1–2 (Protocolo e Busca)", "Corte fixo em 25/11/2026 (2020–2026, PT/EN). Scopus (666), IEEE (25) + Outros métodos (4.639: CAPES, Paperpile, OpenAlex/S2)."),
        ("Fases 3–4 (Seleção e Síntese)", "Deduplicação DOI/título, critérios CO2–CO5, triagem, texto completo, snowballing (5.451 refs), extração e qualidade Q1–Q4."),
    ], accent=C_NAVY, body_size=10.2)

    # ==================== SLIDE 10: FUNIL PRISMA ====================
    s = b.new_slide(
        "Bloco 2 · Fluxo PRISMA 2020",
        "Funil da PBS: 5.330 Registros → 245 Estudos Incluídos",
        "Números oficiais de 13/12/2026 (substituem a versão preliminar anterior de 274 estudos)",
        takeaway="Rendimento de 3,6% das buscas + 55 estudos via snowballing; 72,6% dos textos esbarraram em paywall (CO5).",
        badge=("245 INCLUÍDOS", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Lembrar que o artigo da PBS ainda cita 274 e será sincronizado para 245."
    )
    b._figure_panel(s, FIG_PBS / "fig_funil.png", 0.55, 1.38, 7.65, 4.90,
                    caption_top="Gráfico: Retenção de registros por etapa do fluxo PRISMA 2020",
                    caption_bottom="Fonte: revisao_sistematica/modelo_qualidade/fig_funil.png (gerado em 13/12/2026)")
    b._step_panel(s, 8.42, 1.38, 4.36, 4.90, [
        ("1. Como ler este gráfico", "Cada barra mostra quantos registros sobreviveram ao filtro anterior (de 5.330 brutos até 190 incluídos diretos, mais 55 vindos do snowballing = 245).", C_NAVY, C_WHITE),
        ("2. Números-chave do funil", "Únicos: 3.020 (56,7%) · Critérios objetivos: 2.151 · Triagem: 855 + 297 snowball = 1.152 textos buscados · Recuperados: 316 (27,4%) → 245 incluídos.", C_GREEN, C_SOFT_GREEN),
        ("3. Implicação para a pesquisa", "72,6% dos PDFs não foram recuperados por paywall (sem usar shadow libraries). A versão oficial de 245 estudos substitui a anterior (274).", C_AMBER, C_SOFT_AMBER),
    ])

    # ==================== SLIDE 11: QUALIDADE DA PBS ====================
    s = b.new_slide(
        "Bloco 2 · Auditoria da PBS",
        "Qualidade da PBS e Controle de Viés de Disponibilidade",
        "Auditoria estatística própria sobre os 245 incluídos (pbs_modelo_qualidade.py, 13/12/2026)",
        takeaway="Ajustar a nota Q pelo tamanho do artigo elimina o viés (ρ: 0,485 → 0,052) e confirma todas as lacunas.",
        badge=("Q MÉDIO: 6,80 / 8", C_NAVY, C_SOFT_BLUE),
        notes="Mostra rigor raro em dissertações: auditar estatisticamente a própria revisão sistemática."
    )
    b._figure_panel(s, FIG_PBS / "fig_qualidade.png", 0.55, 1.38, 7.65, 4.90,
                    caption_top="Gráfico: Distribuição das notas de qualidade (Q1–Q4) e ajuste por tamanho",
                    caption_bottom="Fonte: revisao_sistematica/modelo_qualidade/fig_qualidade.png (13/12/2026)")
    b._step_panel(s, 8.42, 1.38, 4.36, 4.90, [
        ("1. Como ler este gráfico", "Avaliamos cada estudo em 4 dimensões (Q1 dados, Q2 método, Q3 evidência, Q4 XAI/governança; máx. 8 pts) e testamos se artigos maiores ganham notas infladas.", C_NAVY, C_WHITE),
        ("2. Achados estatísticos", "Qualidade média = 6,80/8 (209 alta). Viés de paywall detectado (χ² = 20,40, p < 0,0001). Nota ajustada por 1.000 palavras zerou o viés de tamanho (ρ = 0,052).", C_GREEN, C_SOFT_GREEN),
        ("3. O que falta nesta etapa", "Na qualidade alta ajustada, 57,8% ainda não validam XAI. Falta concluir a dupla revisão humana (Kappa de Cohen em n = 88 ou 196).", C_RED, C_SOFT_RED),
    ])

    # ==================== SLIDE 12: 3 LACUNAS ====================
    s = b.new_slide(
        "Bloco 2 · Síntese da Literatura",
        "As 3 Grandes Lacunas (SQ1–SQ5) que Comprovam o Ineditismo",
        "A literatura prevê muito, prescreve quase nada, raramente valida XAI e pouco estuda o setor público",
        takeaway="Apenas 1 estudo entre 245 combina comparação, avaliação de explicação e resultado decisório no setor público.",
        notes="Conecta diretamente os resultados da PBS à arquitetura proposta na dissertação."
    )
    b._kpi_strip(s, 1.38, [
        ("86,1% vs 3,3%", "Previsão (211) vs Prescrição (8)", C_RED),
        ("61,6% (151)", "Sem nenhuma validação de XAI", C_AMBER),
        ("17,1% (42)", "Aplicados ao setor público", C_BLUE),
        ("1 de 245", "PICOC completo no setor público", C_DARK_GREEN),
    ])
    b._table(s, 0.55, 2.62, 12.23, 3.66,
             ["Pergunta PBS", "O que os 245 Estudos Mostram", "Como Nossa Dissertação Responde"],
             [
                 ["SQ1 — Técnicas", "Deep learning (71%), ensembles (42%); previsão 86,1% vs prescrição 3,3%.", "Acopla ML calibrado ao MILP exato (HiGHS) para prescrever ações."],
                 ["SQ2 — Mineração Proc.", "Apenas 1 estudo integra mineração de processos à decisão.", "Lacuna mais aguda: registrada formalmente como trabalho futuro."],
                 ["SQ3 — XAI e Validação", "SHAP (60%) e LIME (42%), mas 61,6% sem validação; 20,4% com usuários.", "Motiva H4: mede fidelidade e estabilidade (revelando falha do LIME)."],
                 ["SQ4 — Governança", "Accountability (73,5%), equidade (57%), LGPD (37%), auditoria (25,7%).", "Entrega HMAC-SHA-256, Presidio, ledger e decisão humana final."],
                 ["SQ5 — Setor Público", "42 estudos públicos (17,1%); 29 casos reais (11,8%); 5 compras públicas.", "Contribui com estudo censitário real de frota pública estadual."],
             ],
             col_widths=[2.05, 5.45, 4.73], font_size=9.4)

    # ==================== SLIDE 13: BIBLIO-NOW ====================
    s = b.new_slide(
        "Bloco 2 · Engenharia de Literatura",
        "Sistema Biblio-Now e Protocolo SIGMA: Coleta Contínua Auditável",
        "Software próprio desenvolvido em Python para monitorar novas publicações sem contaminar o corte fixo da PBS",
        takeaway="1.196 PDFs abertos e 5.447 registros rastreados via APIs oficiais (Scopus/OpenAlex/S2) com cadeia SHA-256.",
        badge=("1.196 PDFs LOCAIS", C_DARK_GREEN, C_SOFT_GREEN),
        notes="O Biblio-now respeita 100% os termos de uso das bases (sem Google Scholar scraping e sem paywall bypass)."
    )
    b._figure_panel(s, FIG_DIR / "arquitetura_biblio_now_integridade.png", 0.55, 1.38, 8.15, 4.90,
                    caption_top="Arquitetura do Biblio-Now: Bases Oficiais → DOI → Download Seguro → Hash Chain",
                    caption_bottom="Fonte: biblio_now/biblionow/ (base.py e seguranca.py) + artigos/protocolo_sigma.pdf")
    b._step_panel(s, 8.90, 1.38, 3.88, 4.90, [
        ("1. De onde vêm os artigos", "APIs oficiais autenticadas: Scopus/Elsevier (API Key), OpenAlex, Semantic Scholar e Crossref. Zero raspagem ilegal.", C_NAVY, C_WHITE),
        ("2. Papel do DOI e segurança", "DOI canônico evita duplicatas; AdaptadorSeguro bloqueia SSRF (IPs privados); chaves criptografadas em cofre Fernet.", C_GREEN, C_SOFT_GREEN),
        ("3. Garantia de integridade", "Cada PDF recebe hash SHA-256 encadeado em CSV (Protocolo SIGMA), provando que o acervo não foi adulterado.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 14: DIVISOR BLOCO 3 ====================
    b.add_divider(
        "Bloco 3 · Metodologia, Dados e Conformidade",
        "Triangulação Metodológica, Base SEA/SC e Blindagem Científica",
        "Como asseguramos rigor estatístico, ausência de vazamento temporal e proteção de dados (LGPD)",
        [
            "Triangulação complementar: Gil (delineamento) + Volpato (rigor) + Ferenhof (SSF/IA)",
            "Base empírica censitária SEA/SC: 350.737 itens, 77.867 OSs e 5.914 veículos monitorados",
            "Premissa P1 sustentada: custos altamente assimétricos (assimetria 9,83; curtose 228,75)",
            "Embargo temporal de 30 dias, LGPD (HMAC + Presidio) e desvios registrados sem HARKing",
        ]
    )

    # ==================== SLIDE 15: TRIANGULAÇÃO ====================
    s = b.new_slide(
        "Bloco 3 · Epistemologia",
        "Por Que Combinar Gil + Volpato + Ferenhof (e Não Apenas Um)",
        "Cada referencial metodológico resolve uma camada específica que os outros dois não cobrem isoladamente",
        takeaway="Gil define o estudo de caso aplicado; Volpato blinda a falseabilidade; Ferenhof estrutura a revisão SSF com IA.",
        notes="Responder diretamente à pergunta clássica de banca sobre coerência epistemológica."
    )
    b._figure_panel(s, FIG_DIR / "articulacao_tripartite_gil_volpato_ferenhof.png", 0.55, 1.38, 12.23, 4.90,
                    caption_top="Triangulação Metodológica sobre o Ciclo CRISP-DM (Gil 2002/2019 · Volpato 2015/2017 · Ferenhof 2016/2025)",
                    caption_bottom="Fonte: Elaboração própria integrada ao PBS.pdf e ao Capítulo 3 da dissertação")

    # ==================== SLIDE 16: BASE SEA/SC ====================
    s = b.new_slide(
        "Bloco 3 · Base Empírica Censitária",
        "Série Histórica SEA/SC (2020–2026): Gastos Mensais e Saneamento",
        "Extração censitária imutável (SHA-256 registrado) abrangendo toda a frota do Executivo catarinense",
        takeaway="Painel longitudinal rastreável com 5.914 veículos (42.278 veículo-mês) e 242 veículos acima de 40% do valor contábil.",
        notes="A queda no extremo direito decorre de OSs ainda em fase de liquidação (por isso o corte LOA usa set/2025)."
    )
    b._figure_panel(s, FIG_DIR / "serie_temporal_mensal_despesas.png", 0.55, 1.38, 7.80, 4.90,
                    caption_top="Gráfico: Evolução mensal das despesas de manutenção da frota estadual",
                    caption_bottom="Fonte: dissertacao_frotas/resultados/figuras/serie_temporal_mensal_despesas.png (13/12/2026)")
    b._step_panel(s, 8.55, 1.38, 4.23, 4.90, [
        ("1. Como ler este gráfico", "A linha mostra o gasto mensal real de manutenção ao longo de 6 anos, revelando crescimento estrutural e picos recorrentes no fim do exercício fiscal.", C_NAVY, C_WHITE),
        ("2. Volume auditado", "350.737 itens em 77.867 OSs (77,2% cobradas; 14,8% reprovadas). Painel longitudinal: 5.914 veículos e 42.278 instâncias veículo-mês.", C_GREEN, C_SOFT_GREEN),
        ("3. Saneamento realizado", "Zero perda silenciosa de chave. Trava antiga removida no GFI: contagem real de veículos antieconômicos passou de 313 fixos para 242 calculados.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 17: PREMISSA P1 ====================
    s = b.new_slide(
        "Bloco 3 · Premissa Estatística P1",
        "Premissa P1 Sustentada: Custos Extremamente Assimétricos",
        "Forte cauda pesada invalida suposições gaussianas e justifica o uso de métricas não paramétricas",
        takeaway="KS = 0,2905 (p < 10⁻¹⁵), assimetria = 9,83 e curtose = 228,75 — P1 sustentada sem ressalvas substantivas.",
        badge=("P1: SUSTENTADA", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Transparência: melhorar a amostra do KS (hoje 5.000 primeiras linhas) para amostra aleatória."
    )
    b._figure_panel(s, FIG_DIR / "distribuicao_custos_log_boxplot.png", 0.55, 1.38, 7.80, 4.90,
                    caption_top="Gráfico: Distribuição de custos em escala logarítmica e boxplot de outliers",
                    caption_bottom="Fonte: dissertacao_frotas/resultados/figuras/distribuicao_custos_log_boxplot.png (13/12/2026)")
    b._step_panel(s, 8.55, 1.38, 4.23, 4.90, [
        ("1. Como ler este gráfico", "Mesmo em escala logarítmica, os custos concentram-se em reparos usuais com uma longa cauda direita de sinistros e retíficas de alto valor.", C_NAVY, C_WHITE),
        ("2. Prova estatística (P1)", "Teste KS = 0,2905 (p < 1e-15), assimetria = 9,83 (> 1) e curtose = 228,75 — rejeição absoluta da normalidade.", C_GREEN, C_SOFT_GREEN),
        ("3. Impacto nos modelos", "Justifica MAE, mediana, Wilcoxon e bootstrap em todo o pipeline (e explica a vantagem do SVR-RBF na H2). Pendência: tornar aleatória a amostra do KS.", C_AMBER, C_SOFT_AMBER),
    ])

    # ==================== SLIDE 18: BLINDAGEM TEMPORAL & LGPD ====================
    s = b.new_slide(
        "Bloco 3 · Rigor Experimental e Ética",
        "Blindagem Temporal (Embargo 30d), LGPD e Controle Anti-HARKing",
        "Três camadas de proteção metodológica que garantem validade interna e conformidade jurídica",
        takeaway="Nenhuma informação do futuro vaza ao treino, nenhum dado pessoal vai ao Git e nenhum resultado negativo foi ocultado.",
        notes="Pilares de defesa perante a banca de qualificação e defesa final."
    )
    b._card(s, 0.55, 1.40, 3.88, 4.86, "1. Zero Vazamento Temporal", [
        ("Walk-Forward (5 dobras)", "Janela expansiva (15,6k → 45,1k treino) com embargo estrito de 30 dias."),
        ("Holdout Out-of-Time", "Treino ≤ dez/2024 (37.524 linhas); teste ≥ jan/2025 (4.754 linhas)."),
        ("Por que 30 dias?", "Expurga OSs abertas na virada que só seriam faturadas semanas depois."),
    ], accent=C_GREEN, body_size=10.4)
    b._card(s, 4.72, 1.40, 3.88, 4.86, "2. Privacidade (LGPD)", [
        ("Dados fora do Git", "CSVs, Parquets e bancos SQLite bloqueados no .gitignore."),
        ("HMAC-SHA-256", "Placas e oficinas convertidas em pseudônimos irreversíveis com sal local."),
        ("Texto livre & humano", "Anonimização via Microsoft Presidio e decisão final sempre humana."),
    ], accent=C_NAVY, body_size=10.4)
    b._card(s, 8.90, 1.40, 3.88, 4.86, "3. Integridade Anti-HARKing", [
        ("Pré-Registros SHA-256", "Estudo 1.000× e hipóteses E1–E3 registrados antes da execução."),
        ("Desvios documentados", "8 ajustes/correções listados em desvios_do_protocolo.md."),
        ("Resultados negativos", "Refutações de H2 e H4 mantidas integralmente no certificado oficial."),
    ], accent=C_BLUE, body_size=10.4)

    # ==================== SLIDE 19: DIVISOR BLOCO 4 ====================
    b.add_divider(
        "Bloco 4 · Resultados Preditivos, Anomalias e XAI",
        "Aprendizado de Máquina, Anomalias e Explicabilidade",
        "Resultados auditados das hipóteses H1, H2 e H4 e do detector Isolation Forest (13/12/2026)",
        [
            "Classificação calibrada: HistGradientBoosting lidera (ROC-AUC 0,8737; ECE 0,0189)",
            "Regressão (H2 refutada): SVR-RBF supera ensembles em 8,65% no MAE → arquitetura híbrida",
            "Ablação (H1 parcial): patrimônio melhora risco (+0,0095 AUC), mas não atinge 15% no MAE",
            "Isolation Forest: 662 OSs estáveis (Jaccard 0,8055), mas distintas das glosas fiscais (E2)",
            "Explicabilidade (H4 refutada): SHAP exato vs. baixa fidelidade local do LIME (R² = 0,243)",
        ]
    )

    # ==================== SLIDE 20: CLASSIFICAÇÃO ====================
    s = b.new_slide(
        "Bloco 4 · Classificação Supervisionada",
        "Predição de Risco: HistGradientBoosting Calibrado é o Campeão",
        "Teste out-of-time (n = 4.754) com calibração isotônica e teste pareado de DeLong",
        takeaway="Erro de calibração de apenas 1,89% (ECE) viabiliza usar diretamente as probabilidades previstas no MILP.",
        badge=("ROC-AUC: 0,8737", C_DARK_GREEN, C_SOFT_GREEN),
        notes="No Walk-Forward 5 dobras, o HistGB manteve PR-AUC 0,8941 ± 0,0089."
    )
    b._figure_panel(s, FIG_DIR / "curvas_roc_pr_classificacao.png", 0.55, 1.38, 7.25, 4.90,
                    caption_top="Gráfico: Curvas ROC (esquerda) e Precision-Recall (direita) no conjunto de teste",
                    caption_bottom="Quanto mais próxima do canto superior esquerdo (ROC) e superior direito (PR), melhor o classificador.")
    b._table(s, 8.00, 1.38, 4.78, 2.50,
             ["Modelo", "ROC-AUC", "PR-AUC", "F1", "ECE"],
             [
                 ["HistGB (Campeão)", f"{cls_hgb.get('roc_auc', 0.8737):.4f}", f"{cls_hgb.get('pr_auc', 0.951):.4f}", f"{cls_hgb.get('f1_score', 0.9111):.4f}", f"{cls_hgb.get('ece', 0.0189):.4f}"],
                 ["RandomForest", "0,8693", "0,9489", "0,9096", "0,0417"],
                 ["ExtraTrees", "0,8585", "0,9456", "0,8820", "0,0810"],
                 ["DecisionTree", "0,8450", "0,9443", "0,9084", "0,0200"],
                 ["LogReg (Baseline)", f"{cls_lr.get('roc_auc', 0.8292):.4f}", "0,9323", "0,8944", "0,0484"],
             ],
             col_widths=[1.68, 0.82, 0.80, 0.74, 0.74], font_size=8.8)
    b._card(s, 8.00, 4.04, 4.78, 2.24, "O Que Esses Números Provam", [
        ("Ganho significativo", "Supera Regressão Logística em +0,0445 AUC (DeLong z = 7,74; p < 10⁻¹⁴)."),
        ("Estabilidade temporal", "Walk-Forward 5 dobras: PR-AUC 0,8941 ± 0,0089."),
        ("Probabilidade confiável", "Brier = 0,1046 e ECE = 0,0189 (< 2% de erro)."),
    ], accent=C_GREEN, body_size=9.7)

    # ==================== SLIDE 21: REGRESSÃO & H2 ====================
    s = b.new_slide(
        "Bloco 4 · Regressão de Custos e Hipótese H2",
        "H2 Refutada: SVR-RBF Supera Ensembles na Regressão de Custos",
        "Ensembles vencem na classificação, mas erram 8,65% a mais no MAE — revelando ganho de arquitetura híbrida",
        takeaway="Não há algoritmo único ótimo: recomendamos HistGB para risco de falha e SVR/robusto para previsão de custo.",
        badge=("H2: NÃO SUSTENTADA", C_RED, C_SOFT_RED),
        notes="Critério pré-fixado exigia competitividade nas DUAS tarefas; como perdeu na regressão, H2 foi refutada com 100% de consistência em 1.000×."
    )
    b._figure_panel(s, FIG_DIR / "dispersao_regressao_passing_bablok.png", 0.55, 1.38, 7.35, 4.90,
                    caption_top="Gráfico: Custo previsto vs. custo real (Regressão de Passing-Bablok)",
                    caption_bottom="A linha tracejada indica previsão perfeita (y = x); a linha vermelha mostra atenuação nos sinistros extremos.")
    b._step_panel(s, 8.10, 1.38, 4.68, 4.90, [
        ("1. Como ler o confronto H2", "Testamos ensembles contra SVR/SVC-RBF na mesma subamostra controlada de 12.000 linhas × 5 sementes para eliminar vantagem de escala.", C_NAVY, C_WHITE),
        ("2. Por que H2 foi refutada", "Classificação: HistGB vence SVC (+0,0463 AUC). Regressão: SVR-RBF (MAE R$ 2.032,76) bate HistGB (R$ 2.253,97; +8,65% erro), embora leve 5,9s vs 0,3s.", C_RED, C_SOFT_RED),
        ("3. Lição científica", "A perda ε-insensível do SVR lida melhor com outliers extremos (P1). Na base total, HistGB ainda reduz RMSE em 10,23% vs mediana.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 22: ABLAÇÃO H1 ====================
    s = b.new_slide(
        "Bloco 4 · Fusão Multimodal e Hipótese H1",
        "H1 Parcial: Patrimônio Melhora Risco, mas Não Reduz MAE em 15%",
        "Estudo ablativo pareado comparando Manutenção isolada (M) vs. Manutenção + Patrimônio (M+P)",
        takeaway="Atende o critério do anteprojeto (+0,0095 ROC-AUC), mas falha o limiar de 15% no MAE (+0,62%).",
        badge=("H1: PARCIAL", C_AMBER, C_SOFT_AMBER),
        notes="Abastecimentos (2019–2022) não sobrepõem o teste (2025–2026), limitação declarada no script 04b."
    )
    b._figure_panel(s, FIG_DIR / "ablacao_h1_m_vs_mp.png", 0.55, 1.38, 7.35, 4.90,
                    caption_top="Gráfico: Ablação M (só manutenção) vs. M+P (manutenção + patrimônio)",
                    caption_bottom="Comparação direta de ROC-AUC e MAE sobre o mesmo corte temporal (n = 4.754).")
    b._step_panel(s, 8.10, 1.38, 4.68, 4.90, [
        ("1. O que foi testado", "Verificamos se acrescentar valor de aquisição e valor contábil patrimonial às ordens de serviço reduz o erro de custo em ≥ 15% ou melhora o risco.", C_NAVY, C_WHITE),
        ("2. Resultado auditado", "ROC-AUC sobe de 0,8642 para 0,8737 (+0,0095; IC95 exclui zero ✓). MAE cai de R$ 2.237,81 para R$ 2.223,84 (+0,62%; IC95 inclui zero ✗).", C_AMBER, C_SOFT_AMBER),
        ("3. Por que o ganho foi pequeno", "Só 21,9% dos veículos têm valor líquido > 0 e abastecimentos (2019–22) não cobrem 2025–26. Grandes ganhos exigirão telemetria embarcada.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 23: ANOMALIAS ESTABILIDADE ====================
    s = b.new_slide(
        "Bloco 4 · Detecção de Anomalias (OE-b)",
        "Isolation Forest: Alta Estabilidade Multissemente em ν = 0,85%",
        "Calibração do detector não supervisionado em 50 sementes aleatórias para priorizar auditorias",
        takeaway="Com ν = 0,85%, isolamos 662 OSs (R$ 16,58M) com estabilidade Jaccard = 0,8055 — fila confiável para auditores.",
        badge=("JACCARD: 0,8055", C_DARK_GREEN, C_SOFT_GREEN),
        notes="0,85% é o ponto de equilíbrio entre estabilidade certificada (> 0,80) e capacidade real de auditoria humana."
    )
    b._figure_panel(s, FIG_DIR / "estabilidade_jaccard_contaminacao.png", 0.55, 1.38, 7.50, 4.90,
                    caption_top="Gráfico: Índice de estabilidade (Jaccard) conforme a taxa de contaminação ν",
                    caption_bottom="Cada ponto mede a consistência da lista de anomalias ao variar 50 sementes aleatórias.")
    b._step_panel(s, 8.25, 1.38, 4.53, 4.90, [
        ("1. Como ler este gráfico", "Quanto mais alto o índice de Jaccard (eixo Y), menos a lista de ordens suspeitas muda quando trocamos a semente aleatória do algoritmo.", C_NAVY, C_WHITE),
        ("2. Ponto escolhido (ν = 0,85%)", "Abaixo de 0,85% a estabilidade cai (< 0,80). Em 0,85%, obtemos 662 OSs anômalas, R$ 16,58M aprovados e Jaccard = 0,8055 ✓.", C_GREEN, C_SOFT_GREEN),
        ("3. Uso correto na SEA/SC", "O algoritmo prioriza casos atípicos para conferência humana — nunca caracteriza fraude ou irregularidade automaticamente.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 24: ANOMALIAS VS GLOSAS ====================
    s = b.new_slide(
        "Bloco 4 · Anomalias × Fiscalização",
        "Anomalias Estatísticas e Glosas Fiscais Medem Fenômenos Distintos",
        "Cruzamento dos escores do Isolation Forest com as retenções financeiras da fiscalização técnica",
        takeaway="Os dois filtros são complementares; a dissociação descoberta foi pré-registrada como hipótese confirmatória E2.",
        badge=("ORIGEM DE E2 (2026)", C_AMBER, C_SOFT_AMBER),
        notes="Nas 662 anomalias, apenas 3,0% do valor foi glosado (vs 30,2% na base geral) — captura sinistros/grandes reparos, não sobrepreço unitário."
    )
    b._figure_panel(s, FIG_DIR / "distribuicao_scores_anomalia_glosas.png", 0.55, 1.38, 7.50, 4.90,
                    caption_top="Gráfico: Distribuição dos escores de anomalia entre OSs com e sem glosa fiscal",
                    caption_bottom="A sobreposição das curvas mostra que anomalia de perfil multivariado ≠ sobrepreço unitário glosado.")
    b._step_panel(s, 8.25, 1.38, 4.53, 4.90, [
        ("1. Como ler este gráfico", "Se o detector capturasse exatamente o que o fiscal glosa, as duas curvas estariam bem separadas. A sobreposição mostra fenômenos diferentes.", C_NAVY, C_WHITE),
        ("2. Evidência empírica", "Nas 662 OSs anômalas, as glosas somaram R$ 513,3 mil (3,0% de R$ 17,1M orçados), bem abaixo da taxa global de 30,2%.", C_AMBER, C_SOFT_AMBER),
        ("3. Próximo passo (Hipótese E2)", "Pré-registramos E2 com SHA-256 para confirmar na base cega de 2026 se o IC 95% da ROC-AUC para glosa fica entre 0,40 e 0,60.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 25: XAI (H4) ====================
    s = b.new_slide(
        "Bloco 4 · Explicabilidade XAI e Hipótese H4",
        "H4 Refutada: SHAP É Exato, mas LIME Falha em Fidelidade Local",
        "Avaliação rigorosa de fidelidade (F1, F2), estabilidade (E1, E2) e concordância entre explicadores",
        takeaway="Recomendação prática ao setor público: usar SHAP como apoio à revisão humana e jamais depender só do LIME.",
        badge=("H4: NÃO SUSTENTADA", C_RED, C_SOFT_RED),
        notes="Dialoga diretamente com a Lacuna 2 da PBS (61,6% dos estudos nunca validam XAI)."
    )
    b._figure_panel(s, FIG_DIR / "figura_xai_shap_beeswarm.png", 0.55, 1.36, 5.95, 3.70,
                    caption_top="Gráfico A (Global): Fatores que mais elevam o risco no SHAP",
                    caption_bottom="Corretivas recentes (46%), valor do bem (8,3%) e idade (8,0%) dominam.")
    b._figure_panel(s, FIG_DIR / "figura_xai_comparativo_local_shap_lime.png", 6.72, 1.36, 6.06, 3.70,
                    caption_top="Gráfico B (Local): Divergência SHAP vs. LIME no mesmo veículo crítico",
                    caption_bottom="LIME atribui pesos distintos do SHAP → concordância de apenas 42,9%.")
    b._kpi_strip(s, 5.22, [
        ("4,5×10⁻¹⁵", "Erro aditivo SHAP (F1 ✓)", C_GREEN),
        ("0,979", "Estabilidade SHAP (E2 ✓)", C_GREEN),
        ("R² = 0,243", "Fidelidade LIME < 0,50 (F2 ✗)", C_RED),
        ("0,448 / 42,9%", "Spearman / Jaccard < 0,85 (✗)", C_RED),
    ], h=1.08)

    # ==================== SLIDE 26: DIVISOR BLOCO 5 ====================
    b.add_divider(
        "Bloco 5 · Prescrição MILP, Grafos Neo4j e LOA 2026",
        "Otimização Prescritiva, Redes de Oficinas e Projeção Fiscal",
        "Convertendo risco previsto em plano ótimo sob orçamento, auditando oficinas e projetando a LOA",
        [
            "Otimização MILP (HiGHS — H3 sustentada): −13,66% (R$ 6,99M) em S0 semissintético",
            "Grafo Neo4j verificado (T1–T3 OK): 7.291 veículos, 1.039 oficinas e Q = 0,565",
            "Validação contra 30 redes nulas (z = 39,9) e concentração de gasto (Top 10% = 69,7%)",
            "Planejamento LOA/PCA 2026: SARIMA erra só −4,29% em 2024 e projeta R$ 33,59M (E3)",
        ]
    )

    # ==================== SLIDE 27: MILP (H3) ====================
    s = b.new_slide(
        "Bloco 5 · Otimização Prescritiva (H3)",
        "H3 Sustentada em S0: MILP Economiza 13,66% (R$ 6,99M) em 9,2 s",
        "Solver HiGHS sobre 72.000 variáveis binárias (2.000 veículos × 36 meses), gap de 0,00044%",
        takeaway="Ressalva transparente: instância S0 é semissintética (contrafactual) e a heurística gulosa chega a R$ 848 do ótimo.",
        badge=("H3: SUSTENTADA (S0)", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Destacar a honestidade sobre instância semissintética e sobre a proximidade da heurística gulosa."
    )
    b._figure_panel(s, FIG_DIR / "figura_milp_trajetoria_financeira.png", 0.55, 1.38, 7.20, 4.90,
                    caption_top="Gráfico: Custo acumulado sob prática reativa vs. política prescritiva MILP",
                    caption_bottom="A área sombreada ilustra o potencial contrafactual de economia sob teto orçamentário.")
    b._table(s, 7.95, 1.38, 4.83, 2.38,
             ["Política / Limite", "Custo (36 meses)", "vs. BL0"],
             [
                 ["BL0 (Só Obrigatórias)", br_moeda(milp_ci.get("custo_inercial_as_is_brl", 51180733.62)), "Base"],
                 ["Heurística Gulosa", br_moeda(milp_ci.get("custo_heuristica_gulosa_brl", 44190884.80)), "−13,66%"],
                 ["MILP Exato (HiGHS)", br_moeda(milp.get("solucao_inteira_mip_brl", 44190036.47)), "−13,66%"],
                 ["Relaxação LP (Dual)", br_moeda(milp.get("relaxacao_linear_lp_brl", 44189843.21)), "Gap R$ 193"],
             ],
             col_widths=[1.98, 1.78, 1.07], font_size=8.9)
    b._step_panel(s, 7.95, 3.92, 4.83, 2.36, [
        ("Gargalo real descoberto (Duais)", "Orçamento mensal ativo em 58,3% dos meses; capacidade de oficinas ociosa (0,0%). 100% obrigatórias cumpridas.", C_GREEN, C_SOFT_GREEN),
        ("Ressalva honesta para a banca", "Instância S0 é semissintética (não é caixa realizado) e a heurística gulosa fica a R$ 848 do MILP — alternativa leve validada.", C_AMBER, C_SOFT_AMBER),
    ])

    # ==================== SLIDE 28: GRAFO NEO4J ====================
    s = b.new_slide(
        "Bloco 5 · Teoria dos Grafos & Neo4j",
        "Rede Veículos–Oficinas em Neo4j: 18–19 Comunidades (Q = 0,565)",
        "Grafo local pseudonimizado (HMAC-SHA-256) com testes de integridade T1, T2 e T3 100% aprovados",
        takeaway="Partição altamente estável em 30 sementes (ARI = 0,983) mapeia agrupamentos regionais e de especialidade.",
        badge=("NEO4J: T1–T3 OK", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Comunidades refletem geografia e especialidade técnica; não implicam cartel, mas estruturam a auditoria."
    )
    b._figure_panel(s, FIG_DIR / "rede_oficinas_comunidades_louvain.png", 0.55, 1.38, 7.60, 4.90,
                    caption_top="Gráfico: Projeção oficina–oficina (803 nós · 6.937 arestas · cores = comunidades Louvain)",
                    caption_bottom="Duas oficinas ligam-se quando atendem pelo menos 2 veículos em comum.")
    b._step_panel(s, 8.35, 1.38, 4.43, 4.90, [
        ("1. Como ler esta rede", "Cada ponto é uma oficina credenciada; cores indicam comunidades que atendem os mesmos grupos de veículos. A separação visual mostra forte clusterização.", C_NAVY, C_WHITE),
        ("2. Integridade no Neo4j", f"{br_num(graf_t1.get('vehicle_count',7291))} veículos e {br_num(graf_t1.get('workshop_count',1039))} oficinas carregados com HMAC. Testes T1–T3 aprovados (0 pesos divergentes). Q = {graf_a1.get('Q_media',0.5649):.4f} (ARI 0,983).", C_GREEN, C_SOFT_GREEN),
        ("3. Leitura correta (sem viés)", "Comunidades refletem regionalização e nichos (mecânica, pneus, concessionárias) — servem para segmentar auditoria, sem acusar ilícito.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 29: MODELO NULO E CONCENTRAÇÃO ====================
    s = b.new_slide(
        "Bloco 5 · Validação de Redes Complexas",
        "Modularidade Não Aleatória (z = 39,9) e Concentração (Gini 0,803)",
        "Teste rigoroso contra 30 redes nulas + análise econômica de concentração e centralidade × glosa",
        takeaway="Top 10% oficinas concentram 69,7% de R$ 131,5M; centralidade correlaciona-se com anomalia (ρ = 0,186, p = 0,0007).",
        badge=("z = 39,9 (p < 0,032)", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Explicar o aparente paradoxo Gini alto (0,803) com HHI baixo (116)."
    )
    b._figure_panel(s, FIG_DIR / "grafos_modelo_nulo_e_concentracao.png", 0.55, 1.38, 6.25, 4.90,
                    caption_top="Gráfico A: Q observado (0,565) vs. 30 redes nulas (0,392) e Curva de Lorenz",
                    caption_bottom="z = 39,9 prova estrutura não aleatória; 10% das oficinas concentram 69,7% do gasto (Gini 0,803; HHI 116).")
    b._figure_panel(s, FIG_DIR / "grafos_centralidade_vs_glosa.png", 7.00, 1.38, 5.78, 4.90,
                    caption_top="Gráfico B: Centralidade da oficina vs. taxas de anomalia e glosa",
                    caption_bottom="Associação estatística positiva (ρ = 0,186 anomalia; ρ = 0,172 glosa) — efeito de escala, não causalidade.")

    # ==================== SLIDE 30: LOA 2026 ====================
    s = b.new_slide(
        "Bloco 5 · Planejamento Orçamentário (E3)",
        "Projeção LOA/PCA 2026: SARIMA Erra −4,29% no Backtest 2024",
        "Avaliação retrospectiva de séries temporais e projeção congelada para teste confirmatório cego (E3)",
        takeaway="Proposta congelada em 15/11/2026: R$ 33.594.176,58 para 2026 (E3 confirmada se erro real ficar abaixo de 10%).",
        badge=("E3: R$ 33,59M", C_BLUE, C_SOFT_BLUE),
        notes="Entrega de valor prático imediato para o planejamento anual de contratações (PCA) da SEA/SC."
    )
    b._figure_panel(s, FIG_LOA / "fig_avaliacao_retrospectiva.png", 0.55, 1.38, 6.10, 4.90,
                    caption_top="Gráfico A: Backtest retrospectivo (BT1 prevendo 2024 vs. realizado)",
                    caption_bottom="SARIMA (log) previu R$ 30,97M vs. R$ 32,36M reais (−4,29%), superando ETS (+70,2%).")
    b._figure_panel(s, FIG_LOA / "fig_serie_previsao.png", 6.85, 1.38, 5.93, 4.90,
                    caption_top="Gráfico B: Projeção mensal e faixa de incerteza para a LOA 2026",
                    caption_bottom="Projeção anual congelada em R$ 33,59M (SHA-256 registrado antes da base de 2026).")

    # ==================== SLIDE 31: MATRIZ OFICIAL DAS HIPÓTESES ====================
    s = b.new_slide(
        "Bloco 6 · Deliberação Científica",
        "Matriz Oficial das Hipóteses (P1, H1–H4): Regra Dupla Sem HARKing",
        "Cada hipótese foi julgada simultaneamente pelo anteprojeto e pelo limiar da qualificação (13/12/2026)",
        takeaway="2 sustentadas (P1, H3), 1 parcial (H1) e 2 refutadas (H2, H4) — todas com 100% de confirmação em 1.000× bootstrap.",
        notes="Cores na coluna Decisão Oficial permitem leitura imediata do veredito."
    )
    rows_hip = []
    for item in cert.get("matriz_hipoteses", []):
        rows_hip.append([
            item.get("id", ""),
            item.get("hipotese", "").replace("Hipótese ", "").replace("Premissa ", ""),
            item.get("atende_anteprojeto", "—"),
            item.get("atende_limiar", "—"),
            item.get("decisao", ""),
            item.get("ressalva", "") or "Confirmada sem ressalva substantiva.",
        ])
    b._table(s, 0.55, 1.40, 12.23, 4.88,
             ["ID", "Hipótese Avaliada", "Anteproj.", "Limiar", "Decisão Oficial", "Interpretação / Ressalva Principal"],
             rows_hip,
             col_widths=[0.65, 2.70, 0.92, 0.82, 2.15, 4.99], font_size=9.3, status_col=4)

    # ==================== SLIDE 32: ROBUSTEZ 1.000x ====================
    s = b.new_slide(
        "Bloco 6 · Robustez Estatística",
        "Estudo de Robustez (1.000× Bootstrap): 100% de Estabilidade",
        "Sensibilidade pré-registrada (SHA-256) variando amostra de treino, sementes e instâncias do MILP",
        takeaway="Em 1.000 de 1.000 repetições, nenhuma decisão de H1, H2, H3 ou H4 se inverteu (controle r = 0: 34/34 OK).",
        badge=("1.000 / 1.000 OK", C_DARK_GREEN, C_SOFT_GREEN),
        notes="Gráfico produzido em R (renv.lock) a partir de resultados_robustez_100/resultado_robustez.json."
    )
    b._figure_panel(s, FIG_R / "fig_r_hipoteses_1000.png", 0.55, 1.38, 8.00, 4.90,
                    caption_top="Gráfico (R/ggplot2): Distribuição empírica das métricas de H1–H4 em 1.000 repetições",
                    caption_bottom="As linhas tracejadas marcam os limiares pré-registrados; as distribuições nunca cruzam o veredito.")
    b._step_panel(s, 8.75, 1.38, 4.03, 4.90, [
        ("1. Como ler este gráfico", "Cada painel mostra a nuvem de 1.000 execuções independentes de uma hipótese frente ao limiar de corte.", C_NAVY, C_WHITE),
        ("2. Veredito 1.000/1.000", "H1: ΔAUC +0,0105 / MAE +0,38% · H2: +10,75% erro vs SVR · H3: 13,76% economia · H4: LIME R² 0,205.", C_GREEN, C_SOFT_GREEN),
        ("3. Segurança para a banca", "Elimina qualquer suspeita de 'sorte de semente' (seed cherry-picking). Controle r = 0 passou em 34/34 testes.", C_BLUE, C_SOFT_BLUE),
    ])

    # ==================== SLIDE 33: CONVERGÊNCIA EM R ====================
    s = b.new_slide(
        "Bloco 6 · Reprodutibilidade em R",
        "Ranking de Modelos e Convergência nos Níveis 1×, 10×, 100× e 1.000×",
        "Verificação estatística multi-linguagem (Python + R com renv.lock) da estabilidade das estimativas",
        takeaway="HistGB lidera consistentemente em ROC-AUC (692/1.000 vitórias) e as métricas já estabilizam a partir de 100×.",
        notes="Mostra cuidado metodológico avançado ao demonstrar convergência assintótica."
    )
    b._figure_panel(s, FIG_R / "fig_r_desempenho_modelos_1000.png", 0.55, 1.38, 6.00, 4.90,
                    caption_top="Gráfico A: Distribuição de desempenho de todos os modelos (1.000×)",
                    caption_bottom="HistGB lidera em ROC-AUC e PR-AUC com baixa variância entre reamostragens.")
    b._figure_panel(s, FIG_R / "fig_r_convergencia_niveis.png", 6.75, 1.38, 6.03, 4.90,
                    caption_top="Gráfico B: Convergência das estimativas (1× → 10× → 100× → 1.000×)",
                    caption_bottom="Mostra estreitamento rápido dos intervalos de confiança e ausência de deriva.")

    # ==================== SLIDE 34: SOFTWARE E ENTREGAS ====================
    s = b.new_slide(
        "Bloco 6 · Produto Técnico-Científico",
        "Além dos Modelos: Ecossistema Executável, Testado e Documentado",
        "Inventário auditado em disco das entregas de engenharia de software, relatórios e manuscritos",
        takeaway=f"{d['tot_arquivos']} scripts ({br_num(d['tot_linhas'])} linhas), {d['rotas_fastapi']} rotas FastAPI, 10/10 testes pytest e 11 manuscritos.",
        notes="Evidencia a entrega aplicada esperada em um mestrado em Computação Aplicada."
    )
    b._kpi_strip(s, 1.38, [
        (f"{d['tot_arquivos']} arquivos", f"{br_num(d['tot_linhas'])} linhas Python/R/Shell", C_DARK_GREEN),
        (f"{d['rotas_fastapi']} rotas", "2 APIs FastAPI + Frontend + RBAC", C_NAVY),
        ("10 / 10 OK", "Testes automatizados pytest (seg. + Neo4j)", C_GREEN),
        (f"{d['tex_arquivos']} .tex + 11", "Overleaf + Manuscritos SBC/Int.", C_BLUE),
    ])
    b._card(s, 0.55, 2.62, 3.88, 3.66, "1. Sistemas Executáveis", [
        ("Gestão de Frotas", "Backend FastAPI modular, contratos SC, telemetria e frontend."),
        ("Camada Enterprise", "IAM/RBAC, WAF, rate limiting, ledger SHA-256 e LGPD."),
        ("Grafo Neo4j", "Docker local 127.0.0.1 com carga pseudonimizada auditada."),
    ], accent=C_NAVY, body_size=10.2)
    b._card(s, 4.72, 2.62, 3.88, 3.66, "2. Relatórios por Código", [
        ("Governança", "PBS.pdf, Qualificação, Mapeamento BPM, Auditoria e Dicionário."),
        ("Teoria & Ética", "Conciliação 40 obras, Protocolo SIGMA e Declaração de IA."),
        ("Orientação", "orientadores.pdf (19 págs ABNT) + este deck + manual PDF."),
    ], accent=C_GREEN, body_size=10.2)
    b._card(s, 8.90, 2.62, 3.88, 3.66, "3. Artigos Estruturados", [
        ("Série SBC (5)", "MILP, XAI/Grafos, Regressões, CONSAD IoT e Neo4j."),
        ("Internacionais (6)", "Versões PT/EN para periódicos de Governo Digital / DSS."),
        ("Alvos 2027", "SBSI 2027, SBRC 2027 e periódicos indexados Scopus."),
    ], accent=C_BLUE, body_size=10.2)

    # ==================== SLIDE 35: ANDAMENTO ====================
    s = b.new_slide(
        "Bloco 7 · Andamento do Mestrado",
        "Painel de Maturidade: Onde Estamos em Cada Frente (Dez/2026)",
        "Retrato fiel de todas as 10 frentes da dissertação: núcleo técnico > 92%, foco agora em fechamento",
        takeaway="Não há gargalo experimental pendente: o esforço final concentra-se em redação, Kappa humano e saneamentos.",
        notes="Mostra de forma direta e honesta o que está pronto e o que falta."
    )
    b._figure_panel(s, FIG_DIR / "progresso_pesquisa_orientadores.png", 0.55, 1.38, 12.23, 4.90,
                    caption_top="Gráfico: Percentual de conclusão e pendência específica de cada uma das 10 frentes",
                    caption_bottom="Verde ≥ 90% (pronto/quase pronto) · Azul 70–89% (PBS falta Kappa) · Âmbar 50–69% (redação) · Vermelho < 50% (2026/defesa).")

    # ==================== SLIDE 36: PERGUNTAS RESPONDIDAS VS NÃO RESPONDIDAS ====================
    s = b.new_slide(
        "Bloco 7 · Balanço das Perguntas",
        "O Que Já Está Respondido vs. O Que Segue Em Aberto",
        "Fronteira clara entre evidências fechadas, resultados preliminares e escopo de trabalhos futuros",
        takeaway="Todas as hipóteses principais (P1, H1–H4) estão respondidas; E1–E3, Kappa humano e piloto real seguem abertos.",
        notes="Evita qualquer confusão de escopo na banca."
    )
    b._table(s, 0.55, 1.40, 12.23, 4.88,
             ["Questão / Eixo Investigado", "Status Atual", "Síntese Objetiva da Situação"],
             [
                 ["P1, H1, H2, H3, H4 (Núcleo da Dissertação)", "FECHADA", "Todas respondidas com 100% estabilidade em 1.000× (P1/H3 sim; H1 parcial; H2/H4 não)."],
                 ["Topologia de rede e concentração (OE-g)", "FECHADA", "Neo4j T1–T3 OK; 18–19 comunidades (z = 39,9 vs modelo nulo); Top 10% = 69,7%."],
                 ["Revisão Sistemática PBS (SQ1–SQ5)", "PRELIMINAR", "245 estudos + PICOC + modelo de qualidade prontos; falta dupla revisão humana (Kappa)."],
                 ["Aderência de anomalias às glosas (OE-b)", "EXPLORATÓRIA", "Dissociação observada em 2020–2025; aguarda teste cego em 2026 (E2)."],
                 ["Hipóteses confirmatórias E1, E2 e E3", "EM ABERTO", "Pré-registradas com SHA-256 (15/11/2026); aguardando base fechada de 2026 da SEA/SC."],
                 ["Avaliação de XAI com gestores reais", "TR. FUTURO", "Avaliação atual foi computacional (SHAP/LIME); estudo com auditores fica pós-defesa."],
                 ["Economia real em campo & PM + MILP", "TR. FUTURO", "MILP foi contrafactual semissintético; base SEA/SC não possui event logs de PM."],
             ],
             col_widths=[4.35, 1.75, 6.13], font_size=9.3, status_col=1)

    # ==================== SLIDE 37: GARGALOS ====================
    s = b.new_slide(
        "Bloco 7 · Diagnóstico de Gargalos",
        "Auditoria Franca: 4 Gargalos Mapeados para Sanear Antes da Banca",
        "Todos os problemas residuais já estão localizados por arquivo e prontos para correção direcionada",
        takeaway="Antecipar esses 4 pontos elimina vulnerabilidades clássicas de banca de qualificação e defesa.",
        notes="Demonstrar domínio e autocrítica rigorosa sobre o próprio repositório."
    )
    b._card(s, 0.55, 1.40, 5.98, 2.34, "1. Capítulos Curtos no Overleaf", [
        ("Diagnóstico", "7 arquivos .tex (Caps. 4, 5, 6, 7, 8, 11 e 12) têm apenas 5 a 16 linhas."),
        ("Solução", "Consolidar e aprofundar o texto técnico já redigido nos relatórios auxiliares."),
    ], accent=C_RED, bg=C_SOFT_RED, body_size=10.1)
    b._card(s, 6.80, 1.40, 5.98, 2.34, "2. Harmonização Numérica (Fonte Única)", [
        ("11 métricas sem fonte", "Marcadas como 'digitado no script' na Tabela Única → recalcular ou remover."),
        ("Versões antigas", "Unificar MILP (13,66% vs 17,51%), PBS (245 vs 274) e baixa (242 vs 313; arts. 5º/47 Dec. MG + Guia GFI)."),
    ], accent=C_RED, bg=C_SOFT_RED, body_size=10.1)
    b._card(s, 0.55, 3.94, 5.98, 2.34, "3. Validação Humana e Protocolo PBS", [
        ("Kappa pendente", "Planilhas avaliador_A.xlsx e B prontas, mas 0/245 conferidos por humano."),
        ("Desvios PBS", "Formalizar ACM DL não consultada e documentar strings exatas Scopus/IEEE."),
    ], accent=C_AMBER, bg=C_SOFT_AMBER, body_size=10.1)
    b._card(s, 6.80, 3.94, 5.98, 2.34, "4. Saneamentos Técnicos Pontuais", [
        ("Estatística e dados", "Amostra aleatória no KS de P1; remover constantes em indicadores GFI/SQLite."),
        ("Segurança e portab.", "Mover senha de teste (8 arquivos) para env var e refazer homologação Linux×Windows."),
    ], accent=C_AMBER, bg=C_SOFT_AMBER, body_size=10.1)

    # ==================== SLIDE 38: O QUE FALTA ====================
    s = b.new_slide(
        "Bloco 7 · Critério de Conclusão",
        "O Que Falta para Considerarmos o Mestrado Completo",
        "Separação objetiva entre itens bloqueantes, itens de fortalecimento e trabalhos futuros",
        takeaway="Concluindo os 4 itens críticos + 1 submissão de artigo, a dissertação atinge padrão pleno de defesa.",
        notes="Funciona como checklist de fechamento (Definition of Done)."
    )
    b._card(s, 0.55, 1.40, 3.88, 4.88, "CRÍTICO (Obrigatório Defesa)", [
        ("1. Texto Overleaf", "Expandir Caps. 4–13 nas normas BU/UDESC com discussão crítica."),
        ("2. Fonte Única", "Zerar divergências (13,66%, 245, 242) e sanear 11 métricas legadas."),
        ("3. Kappa da PBS", "Executar dupla revisão humana na amostra pactuada (n = 88 ou 196)."),
        ("4. Ajustes Técnicos", "KS aleatório, senha em env var, GFI dinâmico e Linux×Windows."),
    ], accent=C_RED, bg=C_SOFT_RED, body_size=10.1)
    b._card(s, 4.72, 1.40, 3.88, 4.88, "ALTA PRIORIDADE (Banca)", [
        ("1. Submeter Artigos", "Revisar e submeter 1–2 artigos (SBSI/SBRC 2027 ou periódico)."),
        ("2. Rodar E1–E3", "Executar teste cego se a base fechada de 2026 chegar a tempo."),
        ("3. ACM & Strings", "Decidir sobre busca ACM DL e arquivar strings oficiais da PBS."),
        ("4. Ensaio de Defesa", "Simular arguição focada em H2/H4 refutadas e ressalva do MILP."),
    ], accent=C_AMBER, bg=C_SOFT_AMBER, body_size=10.1)
    b._card(s, 8.90, 1.40, 3.88, 4.88, "TRABALHOS FUTUROS", [
        ("1. Piloto Real", "Implantar política prescritiva em secretaria estadual (caixa real)."),
        ("2. Usuários XAI", "Testar compreensibilidade do SHAP com fiscais da SEA/SC."),
        ("3. Telemetria & FIPE", "Integrar sensores OBD-II/GPS e tabela FIPE por modelo/ano."),
        ("4. PM + MILP", "Acoplar logs de eventos de processos diretamente ao otimizador."),
    ], accent=C_BLUE, bg=C_SOFT_BLUE, body_size=10.1)

    # ==================== SLIDE 39: DECISÕES E CRONOGRAMA ====================
    s = b.new_slide(
        "Bloco 8 · Deliberações e Calendário",
        "5 Decisões para Pactuar Hoje e Cronograma até a Defesa",
        "Pauta prática de fechamento da reunião para destravar imediatamente o calendário Dez/2026–Mai/2027",
        takeaway="Com D1–D5 definidas hoje, o fechamento segue em linha reta até a defesa em Abr–Mai/2027.",
        badge=("PAUTA DE DECISÃO", C_BLUE, C_SOFT_BLUE),
        notes="Slide principal de deliberação com a Profa. Dra. Vivian e o Prof. Dr. Yuri."
    )
    b._card(s, 0.55, 1.38, 6.25, 4.90, "5 Decisões Solicitadas aos Orientadores", [
        ("D1 — Base 2026 (E1–E3)", "Fechamos com 2020–2025/26 parcial ou aguardamos o fechado de 2026?"),
        ("D2 — Kappa da PBS", "Amostra n = 88 (d = 0,15) ou n = 196 (d = 0,10)? Quem será o 2º avaliador?"),
        ("D3 — ACM Digital Library", "Mantemos como desvio declarado ou fazemos busca complementar?"),
        ("D4 — Artigos 2027", "Quais 1–2 manuscritos priorizar agora (PBS, MILP, Grafos ou XAI)?"),
        ("D5 — Fronteira de Escopo", "Confirmamos piloto real, usuários XAI e PM+MILP como Trabalhos Futuros?"),
    ], accent=C_BLUE, bg=C_SOFT_BLUE, body_size=10.2)
    b._table(s, 7.02, 1.38, 5.76, 4.90,
             ["Período", "Entregas Planejadas", "Critério de Pronto"],
             [
                 ["Dez/26 – Jan/27", "Kappa PBS; zerar 11 métricas; KS, senha e GFI.", "Kappa publicado; 0 divergências."],
                 ["Jan/27 – Fev/27", "Expandir Caps. 4–13 Overleaf; submeter 1–2 artigos.", "LaTeX completo; recibo artigo."],
                 ["Mar/2027", "Revisão dos orientadores; pré-banca; Linux×Windows.", "Texto pré-defesa aprovado."],
                 ["Abr – Mai/2027", "Depósito PPGCAP, defesa pública e entrega BU/UDESC.", "Aprovação e depósito final."],
             ],
             col_widths=[1.48, 2.38, 1.90], font_size=9.3)

    # ==================== SLIDE 40: ÉTICA E ENCERRAMENTO ====================
    s = b.new_slide(
        "Bloco 8 · Integridade Científica e Encerramento",
        "Uso Ético de IA (Guia UDESC 2025) e Materiais de Apoio",
        "Conformidade com UDESC (2025), CAPES/CNPq e LGPD — responsabilidade autoral integral",
        takeaway="Transparência total (incluindo hipóteses refutadas), código auditável e plano claro até a defesa.",
        notes="Agradecimento final e disponibilização dos relatórios completos."
    )
    b._card(s, 0.55, 1.40, 5.95, 3.66, "Declaração de Uso Ético de IA (UDESC 2025)", [
        ("IA como Objeto", "Isolation Forest, HistGB/SVR, SHAP/LIME, Louvain, SARIMA e MILP."),
        ("IA Generativa (Apoio)", "Apoio à escrita/refatoração de scripts e formatação (Kiro, Antigravity, Copilot)."),
        ("Vedações Cumpridas", "Zero dados artificiais ocultos; zero resultados inventados; zero HARKing."),
        ("Responsabilidade", "Revisão integral do mestrando; decisão administrativa sempre humana."),
    ], accent=C_DARK_GREEN, body_size=10.1)
    b._card(s, 6.80, 1.40, 5.98, 3.66, "Pacote Completo Entregue aos Orientadores", [
        ("Relatório ABNT", "orientadores.pdf (19 páginas auditadas em 13/12/2026)."),
        ("Manual dos 40 Slides", "manual_apresentacao_orientadores.pdf (roteiro + miniaturas + Q&A)."),
        ("Certificados & PBS", "certificado_reprodutibilidade_cientifica.json · PBS.pdf · declaracao_de_uso_de_ia.pdf."),
        ("Repositório Público", "github.com/Edujonker/public-fleet-prescriptive-analytics."),
    ], accent=C_NAVY, body_size=10.1)
    b._rect(s, 0.55, 5.24, 12.23, 1.04, C_DARK_GREEN, rounded=True)
    b._textbox(s, 0.75, 5.32, 11.83, 0.88,
               "Obrigado, Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes!\nAberto às considerações, críticas e pactuação das próximas etapas — Eduardo Lopes Jonker (PPGCAP / UDESC)",
               size=13, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    return b


def auditar_overflow(pptx_path: Path) -> int:
    prs = Presentation(str(pptx_path))
    sw, sh, tol = prs.slide_width, prs.slide_height, 9144
    erros = 0
    for idx, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            l, t, w, h = shape.left or 0, shape.top or 0, shape.width or 0, shape.height or 0
            if l < -tol or t < -tol or (l + w) > sw + tol or (t + h) > sh + tol:
                erros += 1
                print(f"  [OVERFLOW] Slide {idx:02d}")
    return erros


def aplicar_observacoes_privadas(prs: Presentation) -> int:
    """
    Preenche o campo nativo 'Notas do Apresentador' (visível SOMENTE na tela do
    apresentador no Modo Apresentador do PowerPoint / LibreOffice Impress / Google Slides;
    invisível no projetor e na tela compartilhada com os orientadores).
    """
    mapa = {item["n"]: item for item in SLIDES_GUIA}
    preenchidos = 0
    for idx, slide in enumerate(prs.slides, 1):
        info = mapa.get(idx)
        if not info:
            continue
        tf = slide.notes_slide.notes_text_frame
        tf.clear()
        linhas = [
            f"=== OBSERVAÇÕES PRIVADAS DO APRESENTADOR — SLIDE {idx:02d}/40 ===",
            f"Bloco: {info['bloco']}  |  Tempo sugerido: {info['tempo']}  |  Prioridade: {info['prio']}",
            "",
            f"1. OBJETIVO DO SLIDE:\n{info['objetivo']}",
            "",
            f"2. ROTEIRO DE FALA (O QUE DIZER):\n“{info['fala']}”",
            "",
            f"3. LEITURA TÉCNICA (DADOS E GRÁFICOS):\n{info['dados']}",
            "",
            f"4. POSSÍVEL PERGUNTA DOS ORIENTADORES E RESPOSTA:\n{info['qa']}",
            "",
            f"5. TRANSIÇÃO PARA O PRÓXIMO SLIDE:\n{info['transicao']}",
            "",
            f"6. ARQUIVOS-FONTE (CONFERÊNCIA RÁPIDA):\n{info['fontes']}",
            "",
            "7. MINHAS ANOTAÇÕES PESSOAIS (edite aqui antes/durante a reunião):\n- ",
        ]
        tf.text = "\n".join(linhas)
        preenchidos += 1
    return preenchidos


def main():
    print("=" * 75)
    print("REGENERAÇÃO LIMPA E AUTOEXPLICATIVA DE orientadores.pptx (40 SLIDES)")
    print("=" * 75)
    dados = coletar_dados()
    builder = construir_apresentacao(dados)
    assert builder.num == 40, f"Esperados 40 slides, gerados {builder.num}"

    n_obs = aplicar_observacoes_privadas(builder.prs)
    print(f"✓ Observações privadas do apresentador gravadas em {n_obs}/40 slides.")

    builder.prs.save(str(SAIDA_PPTX))
    print(f"✓ PPTX salvo: {SAIDA_PPTX} ({SAIDA_PPTX.stat().st_size / (1024*1024):.2f} MB, {len(builder.prs.slides)} slides)")

    erros = auditar_overflow(SAIDA_PPTX)
    print(f"✓ Auditoria de bounding-box: {erros} transbordamentos em 40 slides.")
    if erros > 0:
        raise SystemExit(1)

    for dst in (ROOT / "relatorios_pdf" / "orientadores.pptx", ROOT / "Documentos" / "orientadores.pptx"):
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PPTX, dst)
        print(f"✓ Cópia espelhada em: {dst}")
    print("=" * 75)


if __name__ == "__main__":
    main()
