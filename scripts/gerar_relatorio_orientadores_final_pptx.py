#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera relatorio_orientadores_final.pptx:
Apresentação em 14 slides (16:9), em linguagem clara e acessível para leigos
e orientadores, espelhando 100% o conteúdo de `relatorio_orientadores_final.pdf`:
todas as 8 fases do andamento (v1.0 → v6.0), 6 casos reais anonimizados (LGPD),
gráficos didáticos, resultados positivos e negativos (sem HARKing), software
entregue e as 4 decisões finais para a defesa.

Autor: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)
Orientadores: Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes

Saídas:
  - relatorio_orientadores_final.pptx (raiz)
  - relatorios_pdf/relatorio_orientadores_final.pptx
  - Documentos/relatorio_orientadores_final.pptx
  - relatorio_orientadores/relatorio_orientadores_final.pptx
"""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "dissertacao_frotas/resultados/figuras"
SAIDA_PPTX = ROOT / "relatorio_orientadores_final.pptx"

# Paleta executiva limpa (alto contraste)
C_DARK_GREEN = RGBColor(0x00, 0x4D, 0x2C)
C_GREEN = RGBColor(0x00, 0x69, 0x3E)
C_SOFT_GREEN = RGBColor(0xE8, 0xF5, 0xEE)
C_NAVY = RGBColor(0x0F, 0x30, 0x52)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_SOFT_BLUE = RGBColor(0xED, 0xF4, 0xFF)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_SOFT_TEAL = RGBColor(0xE6, 0xF7, 0xF5)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)
C_SOFT_AMBER = RGBColor(0xFE, 0xF7, 0xE0)
C_RED = RGBColor(0xB9, 0x1C, 0x1C)
C_SOFT_RED = RGBColor(0xFD, 0xEC, 0xEC)
C_PURPLE = RGBColor(0x6D, 0x28, 0xD9)
C_SOFT_PURPLE = RGBColor(0xF3, 0xE8, 0xFF)
C_GOLD = RGBColor(0xFF, 0xE0, 0x82)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_ROW_ALT = RGBColor(0xF4, 0xF7, 0xFA)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def make_notes(fala: str, foco_orientadores: str) -> str:
    return (
        "=== OBSERVAÇÕES PRIVADAS DO APRESENTADOR (VISÍVEL APENAS NO MODO APRESENTADOR) ===\n\n"
        f"1. COMO EXPLICAR EM LINGUAGEM SIMPLES:\n{fala}\n\n"
        f"2. DETALHE DE RESPALDO PARA ORIENTADORES / BANCA:\n{foco_orientadores}\n\n"
        "3. MINHAS ANOTAÇÕES PESSOAIS:\n"
        "[Espaço livre para Eduardo Lopes Jonker]"
    )


class FinalReportDeck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.total = 14
        self.num = 0

    def _bg(self, slide, color: RGBColor):
        f = slide.background.fill
        f.solid()
        f.fore_color.rgb = color

    def _notes(self, slide, txt: str):
        if txt:
            slide.notes_slide.notes_text_frame.text = txt

    def _rect(self, slide, x, y, w, h, fill_rgb, border_rgb=None, border_pt=0.85, rounded=False):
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

    def _textbox(
        self,
        slide,
        x,
        y,
        w,
        h,
        text="",
        size=11.0,
        bold=False,
        italic=False,
        color=C_TEXT,
        align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP,
    ):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        if text:
            for idx, line in enumerate(text.split("\n")):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                p.alignment = align
                r = p.add_run()
                r.text = line
                r.font.name = FONT
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.italic = italic
                r.font.color.rgb = color
        return tb

    def _bullets(self, slide, x, y, w, h, items, size=10.2, color=C_TEXT, space_after=4.5, bullet="• "):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        for idx, item in enumerate(items):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.space_after = Pt(space_after)
            if isinstance(item, tuple):
                lead, body = item
                r0 = p.add_run()
                r0.text = bullet + lead + " "
                r0.font.name = FONT
                r0.font.size = Pt(size)
                r0.font.bold = True
                r0.font.color.rgb = C_NAVY
                r1 = p.add_run()
                r1.text = body
                r1.font.name = FONT
                r1.font.size = Pt(size)
                r1.font.color.rgb = color
            else:
                r = p.add_run()
                r.text = bullet + str(item)
                r.font.name = FONT
                r.font.size = Pt(size)
                r.font.color.rgb = color
        return tb

    def _badge(self, slide, x, y, w, h, text, bg_rgb, fg_rgb=C_WHITE, size=8.2):
        sh = self._rect(slide, x, y, w, h, bg_rgb, rounded=True)
        tf = sh.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.04)
        tf.margin_right = Inches(0.04)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = fg_rgb
        return sh

    def _header(self, slide, tag: str, title: str, subtitle: str = "", accent=C_GREEN):
        self._rect(slide, 0, 0, 13.333, 0.09, accent)
        pw = max(3.20, min(5.80, len(tag) * 0.105 + 0.45))
        self._badge(slide, 0.50, 0.20, pw, 0.27, tag.upper(), accent, C_WHITE, size=8.0)
        self._textbox(
            slide, 10.6, 0.18, 2.23, 0.28,
            f"Slide {self.num:02d} / {self.total:02d}  ·  v6.0",
            size=8.8, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT,
        )
        tsize = 19.2 if len(title) <= 56 else (17.2 if len(title) <= 70 else 15.5)
        self._textbox(slide, 0.50, 0.52, 12.33, 0.42, title, size=tsize, bold=True, color=C_NAVY)
        if subtitle:
            self._textbox(slide, 0.50, 0.94, 12.33, 0.30, subtitle, size=10.3, color=C_MUTED)
            self._rect(slide, 0.50, 1.28, 12.33, 0.016, C_BORDER)
        else:
            self._rect(slide, 0.50, 0.99, 12.33, 0.016, C_BORDER)

    def _footer(self, slide):
        self._rect(slide, 0, 7.14, 13.333, 0.36, C_WHITE)
        self._rect(slide, 0, 7.13, 13.333, 0.014, C_BORDER)
        self._textbox(
            slide, 0.50, 7.19, 10.5, 0.24,
            "Relatório Final de Andamento (Linguagem Clara) · Eduardo Lopes Jonker · PPGCAP / CCT / UDESC · SEA/SC (100% LGPD)",
            size=8.1, color=C_MUTED,
        )
        self._textbox(
            slide, 11.3, 7.19, 1.53, 0.24,
            f"{self.num:02d} / {self.total:02d}",
            size=8.3, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT,
        )

    def _card(self, slide, x, y, w, h, title: str, items, accent=C_NAVY, bg=C_WHITE, size=10.1, space_after=4.5):
        self._rect(slide, x, y, w, h, bg, border_rgb=C_BORDER, border_pt=0.85, rounded=True)
        self._rect(slide, x, y, w, 0.36, accent)
        self._textbox(slide, x + 0.12, y + 0.03, w - 0.24, 0.30, title, size=10.4, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
        if isinstance(items, str):
            self._textbox(slide, x + 0.12, y + 0.44, w - 0.24, h - 0.50, items, size=size, color=C_TEXT)
        else:
            self._bullets(slide, x + 0.10, y + 0.43, w - 0.20, h - 0.49, items, size=size, space_after=space_after)

    def _callout(self, slide, x, y, w, h, label: str, text: str, bg=C_SOFT_GREEN, accent=C_GREEN, size=9.8):
        self._rect(slide, x, y, w, h, bg, border_rgb=accent, border_pt=0.95, rounded=True)
        self._rect(slide, x, y, 0.11, h, accent)
        tb = slide.shapes.add_textbox(Inches(x + 0.20), Inches(y + 0.04), Inches(w - 0.28), Inches(h - 0.08))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        r0 = p.add_run()
        r0.text = label + " "
        r0.font.name = FONT; r0.font.size = Pt(size); r0.font.bold = True; r0.font.color.rgb = accent
        r1 = p.add_run()
        r1.text = text
        r1.font.name = FONT; r1.font.size = Pt(size); r1.font.color.rgb = C_TEXT

    def _fit_fig(self, slide, img_path: Path, x, y, w, h, caption: str = ""):
        assert img_path.exists(), f"Figura não encontrada: {img_path}"
        self._rect(slide, x, y, w, h, C_WHITE, border_rgb=C_BORDER, border_pt=0.85, rounded=True)
        top_pad = 0.27 if caption else 0.06
        if caption:
            self._rect(slide, x, y, w, 0.25, C_ROW_ALT)
            self._textbox(slide, x + 0.08, y + 0.02, w - 0.16, 0.21, caption, size=8.1, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        avail_w = w - 0.14
        avail_h = h - top_pad - 0.08
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = iw / ih
        pw, ph = avail_w, avail_w / ratio
        if ph > avail_h:
            ph = avail_h
            pw = ph * ratio
        px = x + (w - pw) / 2
        py = y + top_pad + (avail_h - ph) / 2
        slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))

    def new_slide(self, bg=C_BG):
        self.num += 1
        s = self.prs.slides.add_slide(self.blank)
        self._bg(s, bg)
        return s

    def build_all(self):
        hoje = datetime.now().strftime("%d/%m/%Y")

        # ---------------------------------------------------------------------
        # SLIDE 1 — CAPA
        # ---------------------------------------------------------------------
        s = self.new_slide(bg=C_DARK_GREEN)
        self._rect(s, 0, 0, 13.333, 0.12, C_GOLD)
        self._rect(s, 9.55, 0.12, 3.783, 7.38, C_NAVY)
        self._rect(s, 9.45, 0.12, 0.10, 7.38, C_GOLD)

        self._badge(s, 0.65, 0.58, 6.20, 0.34, "RELATÓRIO FINAL CONSOLIDADO · LINGUAGEM CLARA · v6.0", C_GREEN, C_GOLD, size=8.8)
        self._textbox(
            s, 0.65, 1.22, 8.45, 1.80,
            "Gestão Inteligente e Transparente\nda Frota Pública de\nSanta Catarina",
            size=29.0, bold=True, color=C_WHITE,
        )
        self._textbox(
            s, 0.65, 3.22, 8.40, 1.12,
            "Toda a história da pesquisa de mestrado explicada em português simples — cobrindo "
            "todas as 8 fases do andamento, os casos reais (100% LGPD), o que funcionou, "
            "o que não funcionou e as 4 decisões finais para a defesa.",
            size=12.2, color=RGBColor(0xE2, 0xF1, 0xE8),
        )
        self._rect(s, 0.65, 4.56, 8.20, 0.025, C_GOLD)
        self._textbox(
            s, 0.65, 4.78, 8.40, 2.00,
            "Mestrando / Autor: Eduardo Lopes Jonker\n"
            "Orientadora: Profa. Dra. Vivian Kremer Kalempa\n"
            "Coorientador: Prof. Dr. Yuri Kaszubowski Lopes\n"
            "Programa: PPGCAP / CCT / UDESC · Base SEA/SC (2020–2026) · " + hoje,
            size=11.0, color=C_WHITE,
        )

        # 4 KPI boxes na coluna direita
        kpis_c = [
            ("8 Fases", "6 concluídas (100%)\n2 em fechamento final"),
            ("77.867 OSs", "R$ 198,81 milhões auditados\nna frota estadual SEA/SC"),
            ("662 Alertas", "~30× mais caros na mediana\n84,3% sem glosa fiscal"),
            ("100% LGPD", "Zero placas expostas\nDecisão sempre humana"),
        ]
        for idx, (val, desc) in enumerate(kpis_c):
            ky = 0.72 + idx * 1.56
            self._rect(s, 9.90, ky, 3.05, 1.30, RGBColor(0x16, 0x45, 0x6E), border_rgb=C_GOLD, border_pt=0.85, rounded=True)
            self._textbox(s, 10.00, ky + 0.12, 2.85, 0.44, val, size=22.0, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER)
            self._textbox(s, 10.00, ky + 0.62, 2.85, 0.56, desc, size=9.6, color=C_WHITE, align=PP_ALIGN.CENTER)

        self._notes(s, make_notes(
            "Apresente esta versão como o retrato completo do mestrado em português acessível: qualquer leigo acompanha sem barreiras, e os orientadores visualizam todas as 8 fases do andamento até a defesa.",
            "Espelho visual completo de relatorio_orientadores_final.pdf (v6.0, auditado em 13–14/12/2026)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 2 — A HISTÓRIA TODA EM 1 MINUTO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 1 · Resumo em 1 Minuto",
            "A História Toda em 1 Minuto (Sem Jargão Técnico)",
            "De 1 carro particular para 7.291 veículos públicos, 1.039 oficinas e 77.867 Ordens de Serviço (35/dia útil há 6 anos).",
            accent=C_NAVY,
        )

        self._textbox(s, 0.50, 1.38, 12.33, 0.26, "FECHAMENTO CONTÁBIL REAL DA FROTA ESTADUAL (2020–2026):  R$ 198,81 MILHÕES ORÇADOS (100%)", size=10.8, bold=True, color=C_NAVY)
        b1 = self._rect(s, 0.50, 1.70, 8.60, 0.78, C_NAVY)
        b1.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, l in enumerate(["R$ 138,76 MILHÕES PAGOS ÀS OFICINAS (69,8%)", "Onde 77,1% das idas à oficina ainda são corretivas (após o carro quebrar)"]):
            p = b1.text_frame.paragraphs[0] if i == 0 else b1.text_frame.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = l; r.font.name = FONT; r.font.size = Pt(11.5 if i == 0 else 9.2); r.font.bold = (i == 0); r.font.color.rgb = C_WHITE

        b2 = self._rect(s, 9.10, 1.70, 3.73, 0.78, C_GREEN)
        b2.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, l in enumerate(["R$ 60,05 MILHÕES (30,2%)", "Glosas fiscais (mérito SEA/SC)"]):
            p = b2.text_frame.paragraphs[0] if i == 0 else b2.text_frame.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = l; r.font.name = FONT; r.font.size = Pt(11.0 if i == 0 else 9.2); r.font.bold = (i == 0); r.font.color.rgb = C_WHITE

        self._card(
            s, 0.50, 2.66, 6.02, 3.44,
            "O que já construímos na prática",
            [
                ("Ecossistema de software completo:", "216 scripts (81.573 linhas), API FastAPI (112 rotas), painel visual, app desktop PyQt6 e grafo Neo4j."),
                ("Revisão científica blindada:", "5.330 artigos filtrados até 245 estudos + ferramenta Biblio-Now + auditoria de vieses em 1.304 artigos."),
                ("Comunicação para todos os públicos:", "dissertação, livro (+ EPUB), artigos, manuais, apresentações e 5 revistas em quadrinhos."),
                ("Proteção total (LGPD):", "zero placas ou nomes expostos; decisão final sempre humana."),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=10.1, space_after=5.0,
        )
        self._card(
            s, 6.80, 2.66, 6.03, 3.44,
            "Os 4 grandes achados da pesquisa",
            [
                ("Ponto cego de R$ 14,13 milhões:", "84,3% das 662 ordens mais anômalas passaram sem nenhuma glosa fiscal tradicional."),
                ("Sem caixa-preta:", "aprovamos o explicador SHAP (erro praticamente zero) e reprovamos o LIME (só explicou 24,3%)."),
                ("Foco nas oficinas:", "apenas 10% das 1.039 oficinas concentram 69,7% de todo o dinheiro pago."),
                ("Planejamento e renovação:", "agenda preventiva simulou 13,66% de economia (R$ 6,99 mi) e radar apontou 242 carros para leilão."),
            ],
            accent=C_NAVY, bg=C_SOFT_BLUE, size=10.1, space_after=5.0,
        )

        self._callout(
            s, 0.50, 6.26, 12.33, 0.72,
            "HONESTIDADE EM PRIMEIRO LUGAR:",
            "Os R$ 60,05 milhões de glosas fiscais são mérito exclusivo dos servidores atuais da SEA/SC — NÃO foram economizados pela IA. Nossa ferramenta atua como copiloto preventivo e de auditoria.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Dê a visão panorâmica em 60 segundos: reconheça o mérito das glosas atuais da SEA/SC e mostre os 4 grandes achados da pesquisa.",
            "Fechamento contábil exato: R$ 198.806.964,49 = R$ 60.047.310,67 glosas + R$ 138.759.653,82 liquidados."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 3 — MAPA COMPLETO DAS 8 FASES DO ANDAMENTO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 2 · Andamento Integral",
            "Mapa Completo do Andamento: Todas as 8 Fases do Projeto",
            "6 fases estão concluídas (95–100%) e apenas 2 estão em fechamento final para a Qualificação e Defesa.",
            accent=C_GREEN,
        )

        fases = [
            ("Fase 1", "Coleta, Auditoria e Limpeza", 100, "CONCLUÍDA", C_GREEN, "350.737 itens (77.867 OSs), 8.816 hodômetros corrigidos, 100% LGPD."),
            ("Fase 2", "Literatura (PBS + Biblio-Now)", 90, "QUASE FECHADA", C_AMBER, "Biblio-Now + Scopus + SIGMA + funil 5.330→245 + PICOC. Falta Kappa."),
            ("Fase 3", "Auditoria de Vieses (NIST 1270)", 95, "CONCLUÍDA", C_GREEN, "1.304 artigos lidos (96,9% não corrigem) + 14 vieses autoavaliados."),
            ("Fase 4", "Detecção de Anomalias (IForest)", 100, "CONCLUÍDA", C_GREEN, "662 OSs (~30× mais caras; 84,3% sem glosa) + 13.936 em combustíveis."),
            ("Fase 5", "Previsão & XAI (SHAP vs. LIME)", 100, "CONCLUÍDA", C_GREEN, "HistGB 87,4% AUC; SHAP aprovado (<10⁻¹⁴); LIME reprovado (24,3%)."),
            ("Fase 6", "MILP, Oficinas Neo4j & GFI", 100, "CONCLUÍDA", C_GREEN, "MILP -13,66% simulado (S0); 10% oficinas = 69,7%; 38 GFI + 242 carros."),
            ("Fase 7", "Engenharia, Robustez & Testes", 100, "CONCLUÍDA", C_GREEN, "216 scripts, 112 rotas FastAPI, PyQt6, 1.000× bootstrap, Linux×Win R$ 0,00."),
            ("Fase 8", "Redação Final & Comunicação", 75, "EM ANDAMENTO", C_AMBER, "Relatórios, apresentações, livro e 5 HQs prontos. Fechar Overleaf e datas."),
        ]

        y0 = 1.40
        rh = 0.62
        gap = 0.08
        for fnum, fnome, pct, st_txt, col, resumo in fases:
            self._rect(s, 0.50, y0, 12.33, rh, C_WHITE, border_rgb=C_BORDER, border_pt=0.75, rounded=True)
            self._rect(s, 0.50, y0, 0.10, rh, col)
            self._textbox(s, 0.68, y0 + 0.08, 0.85, 0.44, fnum, size=10.2, bold=True, color=C_NAVY, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, 1.55, y0 + 0.08, 3.00, 0.44, fnome, size=9.8, bold=True, color=C_TEXT, anchor=MSO_ANCHOR.MIDDLE)
            # Barra de progresso desenhada
            bx, bw = 4.62, 1.55
            self._rect(s, bx, y0 + 0.24, bw, 0.14, C_BORDER, rounded=True)
            self._rect(s, bx, y0 + 0.24, bw * (pct / 100.0), 0.14, col, rounded=True)
            self._textbox(s, bx + bw + 0.08, y0 + 0.08, 0.62, 0.44, f"{pct}%", size=9.4, bold=True, color=col, anchor=MSO_ANCHOR.MIDDLE)
            self._badge(s, 6.92, y0 + 0.16, 1.42, 0.30, st_txt, col, C_WHITE, size=7.4)
            self._textbox(s, 8.46, y0 + 0.06, 4.28, 0.50, resumo, size=8.8, color=C_MUTED, anchor=MSO_ANCHOR.MIDDLE)
            y0 += rh + gap

        self._footer(s)
        self._notes(s, make_notes(
            "Percorra as 8 barras de progresso de cima para baixo: fica visualmente evidente que todo o motor científico e de software está 100% fechado, restando apenas acabamentos acadêmicos (Kappa da PBS e fechamento de texto/datas).",
            "Média global de maturidade do projeto: ~95% no núcleo experimental/software e ~75% na redação final."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 4 — LINHA DO TEMPO DAS VERSÕES (v1.0 → v6.0)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 2 · Linha do Tempo",
            "Evolução do Programa Desde o Início: Versões v1.0 a v6.0",
            "26 commits rastreados no Git (01/11/2026 a 14/12/2026) — histórico completo de marcos e entregas.",
            accent=C_NAVY,
        )

        versoes = [
            ("v1.0 · 01/11/2026", C_NAVY, C_SOFT_BLUE,
             "Fundação Científica",
             "Auditoria dos 350.737 registros SEA/SC, pipeline 01–09, 4 artigos SBC (PDF/DOCX/LaTeX), API FastAPI e homologação Linux × Windows 11."),
            ("v2.0 · 14–18/11/2026", C_TEAL, C_SOFT_TEAL,
             "PRISMA, Neo4j & Biblio-Now",
             "Revisão PRISMA 2020, grafo Neo4j, hipóteses pré-registradas, robustez 1.000×, criação do Biblio-Now, Protocolo SIGMA (SHA-256) e uso ético de IA."),
            ("v3.0 · 23–25/11/2026", C_GREEN, C_SOFT_GREEN,
             "TCO, BPM & API Scopus",
             "Relatórios Biblio-Now, TCO quinquenal, análise orçamentária PCA 2025/2026, Qualificação, mapeamento 100% BPM e integração da API Scopus/Elsevier."),
            ("v4.0 · 03–07/12/2026", C_AMBER, C_SOFT_AMBER,
             "Livro, Tradução PT-BR & NIST",
             "Livro sobre gestão de frotas (+ EPUB), tradução local PT-BR com isolamento de processo, modelo Q1–Q4 + PICOC e auditoria de vieses NIST SP 1270."),
            ("v5.0 · 12–13/12/2026", C_PURPLE, C_SOFT_PURPLE,
             "DeLong, Raiz & Orientadores",
             "41 obras seminais OpenAlex, correção de vieses (DeLong exato), PRISMA 5.330→245, Pytest 20/20 e Pacote dos Orientadores (relatório + 40 slides + manual)."),
            ("v6.0 · 13–14/12/2026", C_RED, C_SOFT_RED,
             "Comunicação Clara & 5 HQs",
             "Apresentação técnica 14 slides, apresentação didática de anomalias (22 slides + manual), Coleção de 5 HQs, README.pdf e este Relatório Final."),
        ]

        vw, vh = 3.94, 2.24
        for idx, (vtag, col, bg, sub, desc) in enumerate(versoes):
            r_i = idx // 3
            c_i = idx % 3
            vx = 0.50 + c_i * (vw + 0.255)
            vy = 1.44 + r_i * (vh + 0.24)
            self._rect(s, vx, vy, vw, vh, bg, border_rgb=col, border_pt=1.1, rounded=True)
            self._rect(s, vx, vy, vw, 0.36, col)
            self._textbox(s, vx + 0.12, vy + 0.03, vw - 0.24, 0.30, vtag, size=9.8, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, vx + 0.12, vy + 0.44, vw - 0.24, 0.32, sub, size=11.0, bold=True, color=C_NAVY)
            self._textbox(s, vx + 0.12, vy + 0.80, vw - 0.24, 1.36, desc, size=9.5, color=C_TEXT)

        self._callout(
            s, 0.50, 6.26, 12.33, 0.72,
            "RASTREABILIDADE TOTAL:",
            "Cada versão está documentada em README.md e README.pdf com hash de commit, data e arquivos gerados — garantindo memória institucional completa do mestrado.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Mostre o ritmo contínuo e disciplinado de evolução ao longo de 6 ciclos completos (v1.0 a v6.0), sempre auditando os números antes de avançar.",
            "Todos os 26 commits cronológicos estão listados em README.pdf (Págs. 3–4)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 5 — COMO A IA ENCONTRA A AGULHA NO PALHEIRO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 3 · Detecção de Anomalias (Fase 4)",
            "Como a IA Encontra a 'Agulha no Palheiro' (Sem Complicar)",
            "Analogia da mesa com 1.000 notas: ordens fora do padrão ficam isoladas logo nas primeiras perguntas (80,6% de estabilidade em 50 testes).",
            accent=C_RED,
        )
        self._fit_fig(s, FIG_DIR / "fig_didatica_normal_vs_anomala.png", 0.50, 1.40, 12.33, 4.54)
        self._callout(
            s, 0.50, 6.08, 12.33, 0.88,
            "O PONTO CEGO DESCOBERTO PELA IA:",
            "Das 662 ordens fora da curva (0,85% do total; R$ 16,58M aprovados), 558 ordens (84,3%, somando R$ 14,13 milhões) passaram SEM nenhuma glosa fiscal tradicional — pois cada peça estava na tabela, mas o conjunto inteiro era atípico!",
            bg=C_SOFT_RED, accent=C_RED, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Deixe os 4 selos vermelhos falarem por si: ~30× mais cara na mediana, 6× mais tempo parada, 4,3× mais itens e 14× mais horas de mão de obra. E destaque os R$ 14,13 milhões sem glosa.",
            "Isolation Forest calibrado em ν = 0,0085 (662/77.867 OSs), estabilidade Jaccard = 0,8055 em 50 sementes."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 6 — OS 6 SINAIS CONCRETOS & REGRA DE OURO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 3 · Sinais Reais & Ética",
            "Os 6 Sinais Encontrados e a Regra de Ouro: Anomalia ≠ Fraude",
            "Quase metade das 662 anomalias envolve mais de 30 dias parado na oficina — mas todo alerta passa por auditor humano.",
            accent=C_AMBER,
        )
        self._fit_fig(s, FIG_DIR / "fig_didatica_tipos_anomalias.png", 0.50, 1.40, 7.95, 4.62)
        self._card(
            s, 8.65, 1.40, 4.18, 4.62,
            "O que um alerta pode significar?",
            [
                ("1. Caso LEGÍTIMO:", "evento raro e autorizado (ex.: colisão grave com laudo de sinistro ou reforma aprovada de motor)."),
                ("2. ERRO DE CADASTRO:", "sensor quebrado ou lançamento retroativo (30 casos com hodômetro ≤ 10 km em veículos ≥ 5 anos!)."),
                ("3. GASTO ANTIECONÔMICO:", "reparo caro demais para veículo esgotado ou demora abusiva na oficina."),
                ("Palavra final humana:", "a IA é uma lanterna de prioridade — nunca acusa nem pune sozinha!"),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=9.9, space_after=5.0,
        )
        self._callout(
            s, 0.50, 6.18, 12.33, 0.78,
            "PRINCÍPIO DO DEVIDO PROCESSO ALGORÍTMICO (ART. 20 LGPD):",
            "Separar os 0,85% mais fora da curva permite que o servidor público audite quase 12% de todo o orçamento liquidado começando pelos casos de maior impacto.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Reforce a Regra de Ouro antes de mostrar os 6 casos reais no slide seguinte: anomalia pode ser caso legítimo, erro de cadastro ou gasto antieconômico. O servidor decide sempre.",
            "Contagens exatas sobre N=662 de os_anomalias_detectadas.parquet."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 7 — 6 CASOS REAIS EXPLICADOS (100% LGPD)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 4 · Casos Reais Anonimizados (LGPD)",
            "Na Prática: 6 Casos Reais Encontrados e Explicados em SC",
            "Todos os números são reais da base SEA/SC (placas substituídas por códigos LGPD). Cada caso gera uma ação gerencial clara.",
            accent=C_RED,
        )

        casos = [
            ("CASO 1 · #b21ebf (Caminhão, 13a)", C_RED, C_SOFT_RED,
             "“Megarreparo de 90 Dias”",
             "R$ 165.000 aprovados (226× a mediana!), 90 dias parado, 63 itens e 350,6 h de MO.\n→ Ação: comparar conserto vs. leilão/substituição."),
            ("CASO 2 · #7c5af2 (Leve, 1a / 4.090 km)", C_AMBER, C_SOFT_AMBER,
             "“Carro Novo, Conta de Caminhão”",
             "R$ 54.328 aprovados SEM glosa, 75,8 dias parado e 114 h de MO num carro quase zero km.\n→ Ação: checar garantia de fábrica, seguro ou terceiro."),
            ("CASO 3 · #8e44e2 (Picape, 919.004 km)", C_GREEN, C_SOFT_GREEN,
             "“A Trava Fiscal de R$ 78 Mil”",
             "R$ 78.208 orçados → R$ 0,00 pago (100% BLOQUEADA!). A IA acendeu o mesmo alarme.\n→ Ação: replicar esse acerto humano em escala."),
            ("CASO 4 · #0c3e24 (Equipamento, 16a)", C_PURPLE, C_SOFT_PURPLE,
             "“Hodômetro Travado em 10 km”",
             "R$ 129.999 sem glosa, apenas 10 km no painel e 201 h de MO com duração < 1 hora!\n→ Ação: exigir foto do horímetro e datas reais."),
            ("CASO 5 · #605e3e (Ônibus, 16a / 532k km)", C_NAVY, C_SOFT_BLUE,
             "“O Ônibus dos 86 Itens”",
             "Recorde de 86 peças/serviços na mesma OS (20× a média normal), R$ 46.536 sem glosa.\n→ Ação: auditar duplicidades e planejar preventiva."),
            ("CASO 6 · #8d1f44 & #58b691 (Leves, 3–4a)", C_BLUE, C_SOFT_BLUE,
             "“Carros Presos 3 Meses na Oficina”",
             "90 dias parados cada um (R$ 29 mil e R$ 21 mil; até 229,5 h de MO), 0% glosa.\n→ Ação: disparar alerta automático no Dia 15 (SLA)."),
        ]

        cw, ch = 3.94, 2.26
        for idx, (tag, col, bg, apelido, corpo) in enumerate(casos):
            r_i = idx // 3
            c_i = idx % 3
            cx = 0.50 + c_i * (cw + 0.255)
            cy = 1.42 + r_i * (ch + 0.22)
            self._rect(s, cx, cy, cw, ch, bg, border_rgb=col, border_pt=1.05, rounded=True)
            self._rect(s, cx, cy, cw, 0.34, col)
            self._textbox(s, cx + 0.10, cy + 0.03, cw - 0.20, 0.28, tag, size=8.6, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, cx + 0.12, cy + 0.40, cw - 0.24, 0.32, apelido, size=10.6, bold=True, color=C_NAVY)
            self._textbox(s, cx + 0.12, cy + 0.76, cw - 0.24, 1.42, corpo, size=9.3, color=C_TEXT)

        self._callout(
            s, 0.50, 6.26, 12.33, 0.72,
            "PROTEÇÃO LGPD:",
            "Placas, nomes de motoristas e estabelecimentos foram ocultados em todo o relatório. O foco é 100% institucional: aprimorar controles preventivos e econômicos do Estado.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.6,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Este slide gera empatia imediata em qualquer plateia! Escolha 2 ou 3 casos favoritos (ex.: Carro Novo de R$ 54 mil, Hodômetro de 10 km e a Trava Heroica de R$ 78 mil) para comentar em 1 minuto.",
            "Todos os 6 casos têm registro exato verificável em dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 8 — SEM CAIXA-PRETA (SHAP APROVADO VS LIME REPROVADO)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 5 · IA Explicável (Fase 5)",
            "Sem Caixa-Preta: Por Que Aprovamos o SHAP e Reprovamos o LIME",
            "O modelo prevê risco de quebra no mês seguinte (87,4% de discriminação) e entrega um 'recibo detalhado' de cada motivo.",
            accent=C_GREEN,
        )
        self._fit_fig(s, FIG_DIR / "fig_didatica_shap_explicacao.png", 0.50, 1.40, 8.15, 4.60)
        self._card(
            s, 8.85, 1.40, 3.98, 2.24,
            "SHAP — APROVADO (Explicador Oficial)",
            [
                ("Conta matemática exata:", "erro praticamente zero (4,5 × 10⁻¹⁵)."),
                ("Alta estabilidade:", "97,9% de consistência ao repetir o teste."),
                ("Sentido mecânico claro:", "46,1% vem de quebras corretivas recentes."),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=9.5, space_after=3.5,
        )
        self._card(
            s, 8.85, 3.78, 3.98, 2.22,
            "LIME — REPROVADO Como Único",
            [
                ("Baixa fidelidade local:", "só explicou 24,3% da decisão real (R² = 0,243 < 50%)."),
                ("Divergência alta:", "concordou com SHAP em apenas 42,9% do Top-5."),
                ("Benefício público:", "evita justificativas artificiais perante o TCE-SC!"),
            ],
            accent=C_RED, bg=C_SOFT_RED, size=9.5, space_after=3.5,
        )
        self._callout(
            s, 0.50, 6.18, 12.33, 0.78,
            "MORAL DA EXPLICABILIDADE:",
            "Em dinheiro público, não basta a IA acertar o alerta — precisamos provar matematicamente que a explicação dada ao auditor humano é fiel e verdadeira!",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Explique o SHAP como um recibo detalhado e valorize a honestidade de ter testado e reprovado o LIME quando ele só explicou 24,3%.",
            "HistGradientBoosting ROC-AUC 0,8737, PR-AUC 0,9510, ECE 0,0189; Protocolo H4 pré-registrado em 15/11/2026."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 9 — MAPA DAS OFICINAS, ECONOMIA MILP E RADAR DE LEILÃO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 5 · Da Previsão à Ação (Fase 6)",
            "Oficinas, Agenda Preventiva (MILP) e Radar de 242 Carros",
            "Conectamos grafos de oficinas, otimização matemática e critério objetivo de leilão num ciclo completo de gestão.",
            accent=C_TEAL,
        )
        self._fit_fig(s, FIG_DIR / "grafos_modelo_nulo_e_concentracao.png", 0.50, 1.40, 6.04, 3.55, "Rede Neo4j: 18 Polos Regionais · Top 10% Oficinas = 69,7% do Gasto")
        self._fit_fig(s, FIG_DIR / "fig92_antieconomicidade_lgpd.png", 6.79, 1.40, 6.04, 3.55, "Radar de Leilão (100% LGPD): Top 10 Carros Acima de 40% do Valor")

        # 3 cards inferiores resumindo os 3 ganhos práticos (y = 5.10 .. 6.94)
        b_cards = [
            ("1. REDE DE OFICINAS (NEO4J)", C_TEAL, C_SOFT_TEAL,
             "7.291 veículos × 1.039 oficinas.\nApenas 10% recebem 69,7% do gasto — foco inteligente para vistorias (sem acusar no escuro)."),
            ("2. AGENDA PREVENTIVA (MILP)", C_GREEN, C_SOFT_GREEN,
             "Simulação S0 (2.000 carros, 36 meses):\neconomia simulada de 13,66% (R$ 6,99M) e 100% das obrigatórias! (Contrafactual.)"),
            ("3. RADAR DE LEILÃO (> 40%)", C_AMBER, C_SOFT_AMBER,
             "242 veículos já superaram 40% do valor contábil (R$ 11,69M históricos) — fila objetiva para renovação da frota."),
        ]
        bw = 3.94
        for i, (tit, col, bg, txt) in enumerate(b_cards):
            bx = 0.50 + i * (bw + 0.255)
            self._card(s, bx, 5.10, bw, 1.84, tit, txt, accent=col, bg=bg, size=9.3)

        self._footer(s)
        self._notes(s, make_notes(
            "Mostre os três braços práticos da Fase 6: onde fiscalizar (10% das oficinas), como planejar preventivas (13,66% simulado em S0 — sempre ressaltando que é simulação contrafactual) e quais 242 carros avaliar para leilão.",
            "Gráfico da direita 100% pseudonimizado via SHA-256 (LGPD). Critério de 40% baseado no benchmarking do Decreto MG 47.539/2018."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 10 — HONESTIDADE CIENTÍFICA (P1 E H1–H4 EM PORTUGUÊS CLARO)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 6 · Honestidade Científica",
            "O Que Confirmamos e O Que Refutamos (Sem Maquiar Resultados)",
            "Regras definidas antes dos testes e validadas em 1.000 repetições: publicar resultados negativos fortalece a ciência.",
            accent=C_NAVY,
        )

        tbl_sh = s.shapes.add_table(6, 4, Inches(0.50), Inches(1.42), Inches(12.33), Inches(4.56))
        tbl = tbl_sh.table
        for i, w_i in enumerate([Inches(0.85), Inches(3.25), Inches(1.85), Inches(6.38)]):
            tbl.columns[i].width = w_i

        headers = ["Teste", "O Que Queríamos Saber", "Veredito", "Tradução Prática em Português Claro"]
        rows_data = [
            ("P1", "Os custos da frota seguem uma 'curva normal' simples?", "CONFIRMADA", C_GREEN, C_SOFT_GREEN,
             "Não seguem! A cauda pesada é extrema (curtose 228,75) — médias simples enganam e exigem modelos robustos."),
            ("H1", "Juntar Patrimônio com Manutenção reduz o erro (MAE*) em 15%?", "PARCIAL", C_AMBER, C_SOFT_AMBER,
             "Ajudou um pouco a prever quebra, mas reduziu o erro em reais (MAE) em só 0,62% (R$ 13,97/mês). Histórico de OS já carrega quase todo o sinal!"),
            ("H2", "Um único modelo (HistGB) vence todos em risco e em custo?", "NÃO CONFIRMADA", C_RED, C_SOFT_RED,
             "Vence em risco (87,4%) e orçamento total, mas para OS individual sob cauda pesada a mediana e o SVR erram menos no MAE."),
            ("H3", "Otimizar revisões economiza ≥ 10% cumprindo as leis?", "CONFIRMADA (S0)", C_GREEN, C_SOFT_GREEN,
             "Na simulação S0 economizou 13,66% (R$ 6,99M) com 100% das obrigatórias (regras sem trava violavam 34,5%!)."),
            ("H4", "SHAP e LIME são ambos fiéis e concordam > 85%?", "NÃO CONFIRMADA", C_RED, C_SOFT_RED,
             "SHAP foi fiel (<10⁻¹⁴), mas LIME só explicou 24,3% e concordaram em só 42,9% — nunca usar LIME isolado em auditoria pública!"),
        ]
        for c_i, htxt in enumerate(headers):
            cell = tbl.cell(0, c_i)
            cell.fill.solid(); cell.fill.fore_color.rgb = C_NAVY
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_i in (0, 2) else PP_ALIGN.LEFT
            r = p.add_run(); r.text = htxt; r.font.name = FONT; r.font.size = Pt(9.8); r.font.bold = True; r.font.color.rgb = C_WHITE

        for r_i, (t_id, perg, verd, vcol, vbg, trad) in enumerate(rows_data, 1):
            rbg = C_WHITE if r_i % 2 == 1 else C_ROW_ALT
            for c_i, val in enumerate([t_id, perg, verd, trad]):
                cell = tbl.cell(r_i, c_i)
                cell.fill.solid(); cell.fill.fore_color.rgb = vbg if c_i == 2 else rbg
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.text_frame.word_wrap = True
                p = cell.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER if c_i in (0, 2) else PP_ALIGN.LEFT
                r = p.add_run(); r.text = val; r.font.name = FONT
                r.font.size = Pt(10.0 if c_i == 0 else (8.8 if c_i == 2 else 9.2))
                r.font.bold = c_i in (0, 2)
                r.font.color.rgb = vcol if c_i == 2 else (C_NAVY if c_i == 0 else C_TEXT)

        self._callout(
            s, 0.50, 6.16, 12.33, 0.80,
            "*O QUE É MAE (ERRO MÉDIO ABSOLUTO)?",
            "É simplesmente quanto o modelo erra, em reais, em média, ao estimar o gasto mensal de um veículo. Quanto menor o MAE, mais certeiro é o palpite!",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Destaque a caixa do MAE no rodapé: traduz em 1 frase um conceito que muita gente tem vergonha de perguntar. E valorize a coragem de publicar H2 e H4 como não confirmadas.",
            "Todas as decisões têm 100% de estabilidade no estudo de robustez pré-registrado (1.000 repetições bootstrap)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 11 — LITERATURA MUNDIAL, BIBLIO-NOW E AUDITORIA DE VIESES
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 7 · Literatura & Vieses (Fases 2 e 3)",
            "O Que Diz a Ciência Mundial: PBS, Biblio-Now e Vieses (NIST)",
            "Provamos com números exatos a lacuna mundial da pesquisa e auditamos 1.304 artigos — além da nossa própria PBS!",
            accent=C_PURPLE,
        )
        self._card(
            s, 0.50, 1.44, 6.02, 4.62,
            "PBS PRISMA 2020 + Biblio-Now + Protocolo SIGMA",
            [
                ("Ferramenta própria (Biblio-Now):", "busca integrada na API Scopus/Elsevier, OpenAlex, Crossref e arXiv + tradução local PT-BR (PDF e EPUB)."),
                ("Cartório digital (SIGMA SHA-256):", "2.452 obras únicas e 1.159 PDFs com selo criptográfico (99,1% sucesso de download)."),
                ("Funil PRISMA 2020 (Gil + Volpato + Ferenhof):", "5.330 artigos filtrados até 245 estudos incluídos finais."),
                ("A ilha quase vazia (PICOC):", "86,1% só preveem; 3,3% prescrevem; 20,4% avaliam XAI; apenas 1 estudo no mundo fecha tudo no setor público!"),
            ],
            accent=C_TEAL, bg=C_SOFT_TEAL, size=10.0, space_after=5.5,
        )
        self._card(
            s, 6.80, 1.44, 6.03, 4.62,
            "Auditoria de Vieses — Taxonomia NIST SP 1270",
            [
                ("Varredura de 1.304 artigos:", "quase metade (645 = 49,5%) cita algum viés (Estatísticos: 571; Humanos: 226; Sistêmicos: 150)."),
                ("Choque da literatura:", "96,9% só mencionam ou discutem na teoria — apenas 3,1% (20 artigos) medem ou aplicam correção de fato!"),
                ("Olhando no espelho (5 vieses da nossa PBS):", "disponibilidade Open Access (p < 0,001), operador OR (17,1% público), inglês (90,7%), Q1–Q4 (ρ = 0,48) e Kappa humano."),
                ("Placar total dos 14 vieses da tese:", "4 mitigados no código, 7 declarados e 3 pendentes com plano pronto."),
            ],
            accent=C_PURPLE, bg=C_SOFT_PURPLE, size=10.0, space_after=5.5,
        )
        self._callout(
            s, 0.50, 6.24, 12.33, 0.72,
            "FORÇA ACADÊMICA:",
            "Declarar e medir os próprios vieses antes da banca transforma possíveis críticas em demonstração inequívoca de rigor metodológico.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Sintetize as Fases 2 e 3: o Biblio-Now + SIGMA garantem zero alucinação bibliográfica; o PICOC prova que só há 1 estudo no mundo no setor público; e a auditoria NIST SP 1270 mostra que 96,9% da literatura só fala de viés sem agir.",
            "Fontes auditadas: resultados_prisma.json (13/12/2026), relatorios/vieses_resumo.json e relatorios/principais/vieses.pdf."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 12 — O SOFTWARE ENTREGUE E A PROTEÇÃO LGPD (FASE 7)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 8 · Engenharia & Segurança (Fase 7)",
            "O Software Real Construído e a Proteção LGPD (Security-by-Design)",
            "A pesquisa não ficou no papel: entregou um ecossistema completo, seguro e certificado em Linux e Windows 11.",
            accent=C_NAVY,
        )
        pilares = [
            ("1. Motor em 4 Camadas", C_NAVY, C_SOFT_BLUE,
             "• 216 scripts (.py / .R / .sh) e 81.573 linhas de código.\n• API FastAPI assíncrona com 112 rotas ativas.\n• Bancos SQLite analíticos, Parquet colunar e grafo Neo4j."),
            ("2. Ferramentas para o Gestor", C_GREEN, C_SOFT_GREEN,
             "• Painel Web com os 38 Indicadores GFI da Cartilha SEA/SC.\n• Aplicativo Desktop nativo em PyQt6.\n• Copiloto de IA via API/CLI com explicações SHAP."),
            ("3. Fortaleza Digital & LGPD", C_PURPLE, C_SOFT_PURPLE,
             "• Senhas Argon2id, tokens JWT, perfis RBAC e cabeçalhos OWASP.\n• Microsoft Presidio + HMAC-SHA256 (zero placas ou CPFs expostos).\n• Cofre de senhas + Ledger imutável de auditoria."),
            ("4. Homologação & Robustez", C_AMBER, C_SOFT_AMBER,
             "• Executado em Linux Ubuntu e Windows 11 Pro: diferença R$ 0,00!\n• Pytest 20/20 testes automatizados aprovados.\n• Estudo de robustez com 1.000 repetições bootstrap (SHA-256)."),
        ]
        pw, ph = 6.02, 2.22
        for idx, (tit, col, bg, body) in enumerate(pilares):
            r_i = idx // 2
            c_i = idx % 2
            px = 0.50 + c_i * (pw + 0.29)
            py = 1.44 + r_i * (ph + 0.22)
            self._card(s, px, py, pw, ph, tit, body, accent=col, bg=bg, size=10.1)

        self._callout(
            s, 0.50, 6.24, 12.33, 0.72,
            "CONFORMIDADE ÉTICA (UDESC 2025):",
            "100% alinhado à Lei 14.133/2021, ao Art. 20 da LGPD e ao Guia de Uso Ético de IA da UDESC (2025) — auditável pelo Tribunal de Contas (TCE/SC).",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Destaque o nível profissional do software: roda em Linux e Windows sem variar 1 centavo, protege dados desde o desenho e já entrega painel web e aplicativo desktop.",
            "Documentação técnica completa em README.pdf (v6.0) e relatorios_pdf/relatorio_consistencia_seguranca_normas_e_patches.pdf."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 13 — BIBLIOTECA COMPLETA DE MATERIAIS ENTREGUES
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 8 · Inventário de Entregas",
            "Tudo o Que Já Foi Produzido: Materiais para Cada Público",
            "Uma pesquisa completa que conversa tanto com a banca de Computação Aplicada quanto com gestores públicos e cidadãos.",
            accent=C_GREEN,
        )
        grupos = [
            ("Orientadores & Banca Técnica", C_NAVY, C_SOFT_BLUE,
             [
                 ("Relatórios técnicos:", "orientadores.pdf (ABNT 19 págs.), relatorio_dissertacao_completo.pdf e auditoria.pdf."),
                 ("Apresentações técnicas:", "apresentacao_orientadores_14_slides_v6.pptx (35 min) e orientadores.pptx (40 slides + manual 30 págs.)."),
             ]),
            ("Gestores Públicos & Plateia Leiga", C_GREEN, C_SOFT_GREEN,
             [
                 ("Relatório & Slides claros:", "relatorio_orientadores_final.pdf + este PPTX e apresentacao_anomalias_didatica.pptx (22 slides + manual 19 págs.)."),
                 ("Livro autoral:", "livro de frotas.pdf + versão EPUB para leitura móvel."),
             ]),
            ("Coleção de 5 Revistas em Quadrinhos (PPTX + PDF)", C_RED, C_SOFT_RED,
             [
                 ("Ed. 01 e 02:", "Frota Pública SC (10 págs.) e Biblio-Now & Protocolo SIGMA (6 págs.)."),
                 ("Ed. 03, 04 e 05:", "Missão PBS (6 págs.), Sistema FDPA (6 págs.) e Caçadores de Vieses NIST (7 págs.)."),
             ]),
            ("Literatura, Vieses, Artigos & Ética", C_PURPLE, C_SOFT_PURPLE,
             [
                 ("PBS & Artigos:", "PBS.pdf, artigo_pbs_prescritiva_xai_governanca.pdf (100% DOIs) e 4 artigos SBC (PT/EN/LaTeX)."),
                 ("Governança & Memória:", "vieses.pdf, protocolo_sigma_base_artigos.pdf, declaracao_de_uso_de_ia.pdf e README.pdf (v1.0→v6.0)."),
             ]),
        ]
        gw, gh = 6.02, 2.22
        for idx, (tit, col, bg, items) in enumerate(grupos):
            r_i = idx // 2
            c_i = idx % 2
            gx = 0.50 + c_i * (gw + 0.29)
            gy = 1.44 + r_i * (gh + 0.22)
            self._card(s, gx, gy, gw, gh, tit, items, accent=col, bg=bg, size=9.8, space_after=5.0)

        self._callout(
            s, 0.50, 6.24, 12.33, 0.72,
            "ACESSO RÁPIDO:",
            "Todos os PDFs e apresentações estão espelhados na raiz do projeto, em relatorios_pdf/ e em Documentos/, gerados por scripts 100% reprodutíveis.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.8,
        )
        self._footer(s)
        self._notes(s, make_notes(
            "Mostre a riqueza do acervo construído: a mesma base científica auditada desdobrou-se em materiais técnicos para a banca, relatórios claros para gestores, livro e até uma coleção de 5 revistas em quadrinhos.",
            "Todos revisados com autoria de Eduardo Lopes Jonker e conformidade ética UDESC (2025)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 14 — O QUE FALTA? 4 DECISÕES FINAIS PARA OS ORIENTADORES
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Seção 8 · Fechamento & Próximos Passos",
            "O Que Falta para 100%? 4 Decisões Objetivas com os Orientadores",
            "Com o núcleo experimental e o software fechados, estas 4 definições concluem a rota até a Qualificação e Defesa.",
            accent=C_GREEN,
        )

        decs = [
            ("DECISÃO 1 · DUPLA CONFERÊNCIA NA PBS (KAPPA)", C_NAVY, C_SOFT_BLUE,
             "Realizar a dupla revisão humana em amostra estratificada (30 estudos) das 245 inclusões para calcular o Kappa de Cohen antes da qualificação?\n(Planilhas já prontas em revisao_sistematica/validacao_humana/.)"),
            ("DECISÃO 2 · FECHAMENTO DO CENÁRIO MILP (S0)", C_GREEN, C_SOFT_GREEN,
             "O enquadramento atual da instância semissintética S0 (2.000 veículos reais, 36 meses, 13,66% de economia simulada como prova de conceito) está fechado ou requer experimento adicional?"),
            ("DECISÃO 3 · ENXUGAMENTO NO OVERLEAF", C_AMBER, C_SOFT_AMBER,
             "Mover parte das 97–101 figuras do Capítulo 12 para Apêndices e expandir os capítulos curtos no Overleaf, deixando a dissertação mais enxuta e fluida para a banca?"),
            ("DECISÃO 4 · ARTIGOS & CALENDÁRIO 2026", C_RED, C_SOFT_RED,
             "Definir a ordem de submissão dos artigos (ex.: artigo da PBS com 100% DOIs + artigo técnico FDPA/XAI) e fechar as datas-alvo de Qualificação e Defesa Final."),
        ]
        dw, dh = 6.02, 2.20
        for idx, (tit, col, bg, body) in enumerate(decs):
            r_i = idx // 2
            c_i = idx % 2
            dx = 0.50 + c_i * (dw + 0.29)
            dy = 1.44 + r_i * (dh + 0.22)
            self._card(s, dx, dy, dw, dh, tit, body, accent=col, bg=bg, size=10.0)

        self._callout(
            s, 0.50, 6.22, 12.33, 0.76,
            "OBRIGADO! PERGUNTAS E ENCAMINHAMENTOS:",
            "Eduardo Lopes Jonker · PPGCAP/CCT/UDESC · Ciência de fronteira com linguagem clara e impacto real para Santa Catarina!",
            bg=C_NAVY, accent=C_GOLD, size=10.0,
        )
        for sh in s.shapes:
            if sh.has_text_frame and "OBRIGADO!" in sh.text_frame.text:
                for p in sh.text_frame.paragraphs:
                    for idx_r, r in enumerate(p.runs):
                        r.font.color.rgb = C_GOLD if idx_r == 0 else C_WHITE

        self._footer(s)
        self._notes(s, make_notes(
            "Deixe este slide na tela para o debate final: anote objetivamente o 'sim/não' e as datas para cada uma das 4 decisões e agradeça pela orientação.",
            "Todas as 4 decisões correspondem exatamente à Seção 8.2 de relatorio_orientadores_final.pdf."
        ))

    def audit_and_save(self, out_path: Path):
        overflows = 0
        notes_ok = 0
        w_max, h_max = int(SLIDE_W) + 5000, int(SLIDE_H) + 5000
        for idx, slide in enumerate(self.prs.slides, 1):
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
                notes_ok += 1
            for sh in slide.shapes:
                if sh.left < -5000 or sh.top < -5000 or (sh.left + sh.width) > w_max or (sh.top + sh.height) > h_max:
                    overflows += 1
                    print(f"[OVERFLOW] Slide {idx}: {sh.name}")

        self.prs.save(str(out_path))
        print(f"✓ Salvo: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
        print(f"Slides: {len(self.prs.slides)} | Notas privadas: {notes_ok}/{len(self.prs.slides)} | Overflows: {overflows}")
        assert overflows == 0, f"{overflows} overflows encontrados!"
        assert notes_ok == 14, "Faltam notas privadas!"

        for dest_dir in [ROOT / "relatorios_pdf", ROOT / "Documentos", ROOT / "relatorio_orientadores"]:
            if dest_dir.exists():
                dst = dest_dir / out_path.name
                shutil.copy2(out_path, dst)
                print(f"✓ Espelho: {dst}")


def main():
    deck = FinalReportDeck()
    deck.build_all()
    deck.audit_and_save(SAIDA_PPTX)


if __name__ == "__main__":
    main()
