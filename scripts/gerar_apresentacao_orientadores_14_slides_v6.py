#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera apresentacao_orientadores_14_slides_v6.pptx:
Apresentação técnica enxuta de 14 slides (35 min exposição + 10 min debate),
focada exclusivamente na versão auditada v6.0 (relatorio_dissertacao_completo.pdf
e auditoria.pdf) e desenhada para pesquisadores de Computação Aplicada:
  - Orientadora: Profa. Dra. Vivian Kremer Kalempa
  - Coorientador: Prof. Dr. Yuri Kaszubowski Lopes
  - Mestrando: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)

Características técnicas e visuais:
  - Widescreen 16:9 (13,333 x 7,5 pol), design plano de alto contraste (sem sombras).
  - Títulos rigorosamente em 1 linha, parágrafos centralizados corretos (sem desalinhamento).
  - Figuras 100% reais do repositório (priorizando figuras auditadas v6.0 de 13/12/2026).
  - Notas privadas do apresentador (notes_slide) em 14/14 slides com cronômetro,
    fala-chave, respaldo de arguição e campo pessoal.
  - Auditoria automática de bounding-box (0 overflows) + espelhos em relatorios_pdf/ e Documentos/.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SAIDA_PPTX = ROOT / "apresentacao_orientadores_14_slides_v6.pptx"

CHARTS = ROOT / "charts"
FIGS_DF = ROOT / "dissertacao_frotas/resultados/figuras"
FIG_PRISMA = ROOT / "revisao_sistematica/modelo_qualidade/fig_funil.png"

# Paleta científica executiva (UDESC + Computação Aplicada)
C_NAVY = RGBColor(0x0F, 0x30, 0x52)
C_DARK_GREEN = RGBColor(0x00, 0x4D, 0x2C)
C_GREEN = RGBColor(0x00, 0x69, 0x3E)
C_SOFT_GREEN = RGBColor(0xE8, 0xF5, 0xEE)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_SOFT_BLUE = RGBColor(0xED, 0xF4, 0xFF)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_SOFT_TEAL = RGBColor(0xE6, 0xF7, 0xF5)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)
C_SOFT_AMBER = RGBColor(0xFE, 0xF7, 0xE0)
C_RED = RGBColor(0xB9, 0x1C, 0x1C)
C_SOFT_RED = RGBColor(0xFD, 0xEC, 0xEC)
C_GOLD = RGBColor(0xFF, 0xDF, 0x7A)
C_BG = RGBColor(0xF7, 0xF9, 0xFB)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_ROW_ALT = RGBColor(0xF4, 0xF7, 0xFA)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def notes_block(tempo: str, fala: str, arguicao: str) -> str:
    return (
        f"=== NOTAS PRIVADAS DO APRESENTADOR (MODO APRESENTADOR) | TEMPO: {tempo} ===\n\n"
        f"1. FALA-CHAVE (FOCO COMPUTAÇÃO APLICADA):\n{fala}\n\n"
        f"2. PREPARAÇÃO PARA ARGUIÇÃO (PROFA. VIVIAN / PROF. YURI):\n{arguicao}\n\n"
        "3. MINHAS ANOTAÇÕES PESSOAIS:\n"
        "[Espaço reservado para Eduardo Lopes Jonker]"
    )


class TechDeck14:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.total = 14
        self.num = 0

    def _set_bg(self, slide, color: RGBColor):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = color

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

    def _bullets(self, slide, x, y, w, h, items, size=10.3, color=C_TEXT, space_after=5.0, bullet="▪ "):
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

    def _badge(self, slide, x, y, w, h, text, bg_rgb, fg_rgb=C_WHITE, size=8.5):
        sh = self._rect(slide, x, y, w, h, bg_rgb, rounded=True)
        tf = sh.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.04)
        tf.margin_right = Inches(0.04)
        tf.margin_top = Inches(0.01)
        tf.margin_bottom = Inches(0.01)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = fg_rgb
        return sh

    def _header(self, slide, bloco: str, title: str, subtitle: str = "", accent=C_NAVY, badge_right: tuple | None = None):
        self._rect(slide, 0, 0, 13.333, 0.09, accent)
        pill_w = max(3.30, min(6.20, len(bloco) * 0.105 + 0.45))
        self._badge(slide, 0.50, 0.20, pill_w, 0.27, bloco.upper(), accent, C_WHITE, size=8.0)

        if badge_right:
            btxt, bbg, bfg = badge_right
            bw = max(2.25, min(3.85, len(btxt) * 0.105 + 0.35))
            self._badge(slide, 12.83 - bw, 0.20, bw, 0.27, btxt, bbg, bfg, size=8.2)
        else:
            self._textbox(
                slide, 10.6, 0.18, 2.23, 0.28,
                f"Slide {self.num:02d} / {self.total:02d}  ·  v6.0",
                size=8.8, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT,
            )

        tsize = 19.0 if len(title) <= 58 else (17.2 if len(title) <= 72 else 15.5)
        self._textbox(slide, 0.50, 0.52, 12.33, 0.42, title, size=tsize, bold=True, color=C_NAVY)
        if subtitle:
            self._textbox(slide, 0.50, 0.94, 12.33, 0.30, subtitle, size=10.2, color=C_MUTED)
            self._rect(slide, 0.50, 1.28, 12.33, 0.016, C_BORDER)
        else:
            self._rect(slide, 0.50, 0.99, 12.33, 0.016, C_BORDER)

    def _footer(self, slide):
        self._rect(slide, 0, 7.14, 13.333, 0.36, C_WHITE)
        self._rect(slide, 0, 7.13, 13.333, 0.014, C_BORDER)
        self._textbox(
            slide, 0.50, 7.19, 10.2, 0.24,
            "FDPA · Eduardo Lopes Jonker · PPGCAP / CCT / UDESC · Versão Auditada v6.0 (Dezembro/2026) · SEA/SC (LGPD)",
            size=8.2, color=C_MUTED,
        )
        self._textbox(
            slide, 11.2, 7.19, 1.63, 0.24,
            f"{self.num:02d} / {self.total:02d}",
            size=8.4, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT,
        )

    def _card(self, slide, x, y, w, h, title: str, items, accent=C_NAVY, bg=C_WHITE, size=10.1, space_after=5.0):
        self._rect(slide, x, y, w, h, bg, border_rgb=C_BORDER, border_pt=0.85, rounded=True)
        self._rect(slide, x, y, w, 0.36, accent)
        self._textbox(slide, x + 0.12, y + 0.03, w - 0.24, 0.30, title, size=10.4, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
        if isinstance(items, str):
            self._textbox(slide, x + 0.12, y + 0.44, w - 0.24, h - 0.50, items, size=size, color=C_TEXT)
        else:
            self._bullets(slide, x + 0.10, y + 0.43, w - 0.20, h - 0.49, items, size=size, space_after=space_after)

    def _callout(self, slide, x, y, w, h, label: str, text: str, bg=C_SOFT_BLUE, accent=C_NAVY, size=9.8):
        self._rect(slide, x, y, w, h, bg, border_rgb=accent, border_pt=0.95, rounded=True)
        self._rect(slide, x, y, 0.11, h, accent)
        tb = slide.shapes.add_textbox(Inches(x + 0.20), Inches(y + 0.04), Inches(w - 0.28), Inches(h - 0.08))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        r0 = p.add_run()
        r0.text = label + " "
        r0.font.name = FONT
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = accent
        r1 = p.add_run()
        r1.text = text
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.color.rgb = C_TEXT

    def _fit_fig(self, slide, img_path: Path, x, y, w, h, caption: str = ""):
        assert img_path.exists(), f"Figura não encontrada: {img_path}"
        self._rect(slide, x, y, w, h, C_WHITE, border_rgb=C_BORDER, border_pt=0.85, rounded=True)
        top_pad = 0.28 if caption else 0.06
        if caption:
            self._rect(slide, x, y, w, 0.26, C_ROW_ALT)
            self._textbox(slide, x + 0.08, y + 0.02, w - 0.16, 0.22, caption, size=8.1, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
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
        self._set_bg(s, bg)
        return s

    # =========================================================================
    # CONSTRUÇÃO DOS 14 SLIDES
    # =========================================================================
    def build_all(self):
        # ---------------------------------------------------------------------
        # SLIDE 1 — CAPA E IDENTIFICAÇÃO
        # ---------------------------------------------------------------------
        s = self.new_slide(bg=C_NAVY)
        self._rect(s, 0, 0, 13.333, 0.12, C_GOLD)
        self._rect(s, 9.55, 0.12, 3.783, 7.38, C_DARK_GREEN)
        self._rect(s, 9.45, 0.12, 0.10, 7.38, C_GOLD)

        self._badge(s, 0.65, 0.58, 5.45, 0.34, "PPGCAP / CCT / UDESC  ·  VERSÃO AUDITADA v6.0", C_GREEN, C_GOLD, size=9.0)
        self._textbox(
            s, 0.65, 1.18, 8.45, 2.05,
            "Analítica Prescritiva, Teoria dos Grafos e\nInteligência Artificial Explicável para a\nGestão de Frota Veicular no Setor Público",
            size=25.5, bold=True, color=C_WHITE,
        )
        self._textbox(
            s, 0.65, 3.38, 8.60, 0.50,
            "Framework de Decisão Pública Auditável (FDPA) · Base Empírica SEA/SC (2020–2026)",
            size=11.6, bold=True, color=C_GOLD,
        )
        self._rect(s, 0.65, 4.10, 8.20, 0.025, C_GOLD)
        self._textbox(
            s, 0.65, 4.35, 8.40, 2.15,
            "Mestrando: Eduardo Lopes Jonker\n"
            "Orientadora: Profa. Dra. Vivian Kremer Kalempa\n"
            "Coorientador: Prof. Dr. Yuri Kaszubowski Lopes\n\n"
            "Linha de Pesquisa: Metodologia e Técnicas de Computação (MTC)\n"
            "Reunião de Validação Metodológica e Fechamento  ·  Dezembro / 2026",
            size=11.8, color=RGBColor(0xE8, 0xF0, 0xF7),
        )

        # Painel direito com estrutura dos 3 Blocos (35 min + 10 min debate)
        self._textbox(s, 9.85, 0.62, 3.18, 0.40, "ROTEIRO TÉCNICO\n35 min + 10 min debate", size=12.5, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER)
        blocos = [
            ("BLOCO 1 · 8 min", "Slides 01–04", "Contexto SEA/SC, lacuna PBS (PRISMA/PICOC) e arquitetura FDPA"),
            ("BLOCO 2 · 15 min", "Slides 05–10", "Resultados empíricos e teste de P1 e H1–H4 (IForest, ML, XAI, MILP)"),
            ("BLOCO 3 · 12 min", "Slides 11–14", "Grafos Neo4j, governança GFI/leilão, matriz final e 4 decisões"),
        ]
        for idx, (b_tag, b_sl, b_desc) in enumerate(blocos):
            by = 1.48 + idx * 1.78
            self._rect(s, 9.85, by, 3.18, 1.54, RGBColor(0x00, 0x61, 0x38), border_rgb=C_GOLD, border_pt=0.85, rounded=True)
            self._textbox(s, 9.98, by + 0.12, 2.92, 0.30, b_tag, size=10.8, bold=True, color=C_GOLD)
            self._textbox(s, 9.98, by + 0.42, 2.92, 0.26, b_sl, size=9.5, bold=True, color=C_WHITE)
            self._textbox(s, 9.98, by + 0.72, 2.92, 0.74, b_desc, size=9.2, color=RGBColor(0xE6, 0xF4, 0xEC))

        self._notes(s, notes_block(
            "1,5 min",
            "Alinhar logo na abertura: o núcleo experimental, o pipeline reproduzível e a auditoria estatística estão concluídos na versão auditada v6.0 (relatorio_dissertacao_completo.pdf e auditoria.pdf). O objetivo desta reunião técnica de 35 minutos + 10 de debate é validar o rigor metodológico (incluindo resultados negativos sem HARKing) e fechar 4 pontos objetivos para qualificação e defesa.",
            "Se perguntarem sobre sincronização de artefatos: todos os scripts 01–09, robustez 1.000×, Neo4j T1–T3 e PBS (5.330 → 245) foram reauditados em 13/12/2026 com Pytest 20/20."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 2 — PROBLEMA REAL E ESCALA EMPÍRICA (SEA/SC 2020–2026)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 1 · Contexto, Lacuna e Arquitetura (8 min)",
            "Problema Real e Escala Empírica (SEA/SC 2020–2026)",
            "Fragmentação de bases e gestão predominantemente reativa (77,1% corretiva vs. 10,8% preventiva).",
            accent=C_NAVY,
        )

        # 3 Cards censitários superiores (y = 1.40 .. 2.76)
        cards_s2 = [
            ("MANUTENÇÃO (2020–2026)", C_NAVY, C_SOFT_BLUE,
             "77.867 OSs únicas (350.737 itens)\nR$ 198,81M orçados = R$ 60,05M glosados (30,2%)\n+ R$ 138,76M liquidados (69,8%)"),
            ("PATRIMÔNIO ESTADUAL", C_GREEN, C_SOFT_GREEN,
             "34.280 bens cadastrados\n12.707 ativos na base patrimonial\nBase para fusão M+P e triagem de leilão"),
            ("ABASTECIMENTO (2019–2022)", C_AMBER, C_SOFT_AMBER,
             "1.000.000 transações auditadas\n34,31 milhões de litros · R$ 153,49 milhões\nSem sobreposição temporal com teste 2025–2026"),
        ]
        cw = 3.98
        for i, (tit, col, bg, body) in enumerate(cards_s2):
            cx = 0.50 + i * (cw + 0.195)
            self._card(s, cx, 1.38, cw, 1.36, tit, body, accent=col, bg=bg, size=9.6)

        # 2 Figuras lado a lado (y = 2.86 .. 6.26)
        self._fit_fig(s, CHARTS / "fig01_status_distribuicao.png", 0.50, 2.86, 6.08, 3.40, "Distribuição de Status Contratual das OSs (fig01)")
        self._fit_fig(s, CHARTS / "fig02_tipos_manutencao.png", 6.75, 2.86, 6.08, 3.40, "Corretiva (77,1%) vs. Preventiva (10,8%) (fig02)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.64,
            "SEPARAÇÃO CONTÁBIL HONESTA:",
            "Os R$ 60,05M em glosas são mérito exclusivo da fiscalização atual da SEA/SC (nunca atribuídos ao modelo). A pesquisa atua sobre planejamento preditivo/prescritivo e anomalias não capturadas por tabela de preços.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,0 min",
            "Destacar a escala censitária das 3 bases reais (Manutenção, Patrimônio e Abastecimento) e reforçar a separação contábil honesta: os R$ 60,05M glosados são controle administrativo histórico da SEA/SC. Nossa contribuição computacional incide sobre o regime reativo (77,1% corretivas) e padrões multivariados invisíveis à tabela de preços.",
            "Se perguntarem sobre o campo de tipo de manutenção: o campo 'TRIM(ds_codigo_manutencao)' recupera o sinal real (77,1% corretiva vs. 10,8% preventiva), corrigindo o viés de preenchimento do campo 'tipo_manutencao_oficina'."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 3 — ESTADO DA ARTE E LACUNA CIENTÍFICA (PBS PRISMA 2020 + SSF)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 1 · Contexto, Lacuna e Arquitetura (8 min)",
            "Estado da Arte e Lacuna Científica (PBS PRISMA 2020 + SSF)",
            "A dissertação ocupa exatamente a interseção vazia da literatura: predição calibrada + XAI auditada + otimização fiscal pública.",
            accent=C_GREEN,
        )

        # Esquerda: Fluxo PRISMA + Evidência PICOC
        self._card(
            s, 0.50, 1.40, 6.15, 2.55,
            "Fluxo PRISMA 2020 + SSF com IA (2020–2026)",
            [
                ("Identificação:", "5.330 registros (691 de bases Scopus/IEEE + 4.639 de outros métodos/OpenAlex/CAPES/Paperpile)."),
                ("Deduplicação (CO1):", "3.020 registros únicos normalizados por DOI e título."),
                ("Elegibilidade + Snowballing:", "190 elegíveis em texto completo + 55 via snowballing = 245 estudos incluídos finais."),
                ("Auditoria de qualidade:", "Modelo matemático ponderado (Q1–Q4) + Protocolo SIGMA com hash SHA-256."),
            ],
            accent=C_NAVY, bg=C_WHITE, size=9.9, space_after=4.5,
        )
        self._card(
            s, 0.50, 4.10, 6.15, 2.22,
            "Evidência Quantitativa da Lacuna (Análise PICOC)",
            [
                ("Predição vs. Prescrição:", "86,1% dos estudos apenas preveem; somente 3,3% prescrevem com otimização."),
                ("Déficit de avaliação XAI:", "apenas 20,4% avaliam explicações com usuários ou critérios formais."),
                ("Sub-representação pública:", "apenas 17,1% atuam no setor público sob restrições legais/fiscais."),
                ("Interseção vazia:", "apenas 1 estudo no corpus reúne comparação, avaliação de XAI e desfecho decisório no setor público."),
            ],
            accent=C_RED, bg=C_SOFT_RED, size=9.9, space_after=4.0,
        )

        # Direita: Funil PRISMA oficial
        self._fit_fig(s, FIG_PRISMA, 6.85, 1.40, 5.98, 4.92, "Funil PRISMA 2020 Oficial — 5.330 → 245 Inclusões (fig_funil.png)")

        self._callout(
            s, 0.50, 6.42, 12.33, 0.60,
            "CONTRIBUIÇÃO ORIGINAL:",
            "Acoplar detecção não supervisionada estável, predição probabilística calibrada, XAI auditada (SHAP vs. LIME) e otimização MILP sob regras legais do setor público.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.6,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,0 min",
            "Mostrar com os dados do funil PRISMA atualizado (5.330 → 245) e do enquadramento PICOC que a lacuna não é retórica — é mensurada: 86,1% só preveem, 3,3% prescrevem, 20,4% avaliam XAI e apenas 1 estudo fecha o ciclo completo no setor público.",
            "Se a Profa. Vivian ou Prof. Yuri perguntarem sobre dupla revisão humana na PBS: já está mapeado como Item 1 da pauta de decisões no Slide 14 (cálculo de Kappa amostral nas 245 inclusões)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 4 — ARQUITETURA COMPUTACIONAL (FDPA) E PROTOCOLO DE RIGOR
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 1 · Contexto, Lacuna e Arquitetura (8 min)",
            "Arquitetura Computacional (FDPA) e Protocolo de Rigor",
            "Princípio do Devido Processo Algorítmico (Art. 20 da LGPD e Lei 14.133/2021): suporte auditável, decisão final humana.",
            accent=C_NAVY,
        )

        # Esquerda: 4 Camadas + 4 Travas
        self._card(
            s, 0.50, 1.40, 5.75, 2.32,
            "Arquitetura em 4 Camadas (216 scripts · 112 rotas)",
            [
                ("1. Pipeline Científico (01–09):", "auditoria, saneamento, ML, IForest, grafos, XAI, MILP e validação estatística."),
                ("2. API FastAPI (src/api/):", "endpoints assíncronos de predição, auditoria, anomalias e XAI."),
                ("3. Sistema Operacional:", "gestão de frotas, 38 indicadores GFI, painel web e desktop PyQt6."),
                ("4. Camada Enterprise / LGPD:", "RBAC, Argon2id, JWT, ledger imutável e anonimização na origem."),
            ],
            accent=C_NAVY, bg=C_WHITE, size=9.7, space_after=3.5,
        )
        self._card(
            s, 0.50, 3.86, 5.75, 2.48,
            "4 Travas Formais Contra Vieses e Vazamento",
            [
                ("Integridade & LGPD:", "cadeia SHA-256 + pseudonimização HMAC-SHA256 e Microsoft Presidio."),
                ("Zero HARKing:", "pré-registro de hipóteses com critério duplo antes da execução."),
                ("Bloqueio de lookahead:", "validação temporal Expanding-Window (5 dobras) com embargo de 30 dias."),
                ("Reprodutibilidade:", "homologação cross-platform Linux × Windows 11, seed 42, Pytest 20/20."),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=9.7, space_after=3.5,
        )

        # Direita: Diagrama fig64
        self._fit_fig(s, CHARTS / "fig64_pipeline_arquitetura_integrada.png", 6.45, 1.40, 6.38, 4.94, "Arquitetura Integrada do FDPA (fig64_pipeline_arquitetura_integrada.png)")

        self._callout(
            s, 0.50, 6.44, 12.33, 0.58,
            "DEVIDO PROCESSO ALGORÍTMICO:",
            "Toda recomendação algorítmica é reproduzível, explicável e contestável — respeitando o direito à revisão humana (Art. 20 LGPD) e motivação dos atos (Lei 14.133/2021).",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,5 min",
            "Enfatizar o rigor de engenharia e metodologia: Expanding-Window com embargo de 30 dias impede qualquer vazamento temporal (lookahead bias); o pré-registro com critério duplo impede ajuste post-hoc de hipóteses; e a reprodutibilidade foi certificada em Linux e Windows 11 com diferença de R$ 0,00.",
            "Se perguntarem sobre segurança e dados pessoais: as bases cruas da SEA/SC nunca entram no repositório público; os modelos e artefatos processados usam pseudonimização HMAC-SHA256."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 5 — PREMISSA P1 & SANEAMENTO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Premissa P1 & Saneamento: Não Normalidade e Cauda Pesada",
            "Veta modelos lineares gaussianos (OLS) e fundamenta métodos não paramétricos e ensembles de árvores.",
            accent=C_GREEN,
            badge_right=("P1: SUSTENTADA", C_GREEN, C_WHITE),
        )

        # Faixa superior com 4 métricas-chave (y = 1.38 .. 2.38)
        m_s5 = [
            ("8.816 saltos (3,22%)", "Regressões de hodômetro\ncorrigidas no saneamento", C_NAVY),
            ("W = 0,5563", "Shapiro-Wilk (p = 1,38×10⁻⁷⁷)\nKS = 0,2905 (p < 10⁻¹⁵)", C_RED),
            ("Assim. 9,83 · Curt. 228,75", "Cauda pesada severa\nnos dispêndios de OS", C_AMBER),
            ("Weibull k = 1,458 > 1", "Regime de desgaste progressivo\n(justifica preventiva)", C_GREEN),
        ]
        kw = 2.94
        for i, (val, lbl, col) in enumerate(m_s5):
            kx = 0.50 + i * (kw + 0.19)
            self._rect(s, kx, 1.38, kw, 1.00, C_WHITE, border_rgb=col, border_pt=1.0, rounded=True)
            self._rect(s, kx, 1.38, kw, 0.08, col)
            vsize = 14.5 if len(val) <= 18 else 12.2
            self._textbox(s, kx + 0.08, 1.48, kw - 0.16, 0.36, val, size=vsize, bold=True, color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, kx + 0.08, 1.86, kw - 0.16, 0.46, lbl, size=8.7, color=C_MUTED, align=PP_ALIGN.CENTER)

        # 2 Figuras lado a lado (y = 2.50 .. 6.24)
        self._fit_fig(s, CHARTS / "fig04_auditoria_hodometro.png", 0.50, 2.50, 5.85, 3.74, "Auditoria de Saltos Negativos de Hodômetro (fig04)")
        self._fit_fig(s, CHARTS / "fig76_pipeline_normalidade_qqplots.png", 6.53, 2.50, 6.30, 3.74, "Diagnóstico Formal de Normalidade e Q-Q Plots (fig76)")

        self._callout(
            s, 0.50, 6.36, 12.33, 0.64,
            "IMPOSIÇÃO METODOLÓGICA DE P1:",
            "Sob curtose de 228,75, médias aritméticas e OLS sofrem colapso por outliers extremos. Toda a inferência da dissertação adota testes não paramétricos (Wilcoxon, DeLong, Passing-Bablok) e ensembles robustos.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,0 min",
            "Justificar matematicamente a escolha dos métodos da tese: com assimetria 9,83 e curtose 228,75 (Shapiro-Wilk p = 1,38e-77), qualquer abordagem paramétrica gaussiana ou regressão OLS distorce auditorias e previsões. Além disso, o parâmetro de forma Weibull k = 1,458 > 1 confirma desgaste progressivo da frota.",
            "Se perguntarem como os 8.816 saltos negativos de hodômetro foram tratados: validação monotônica por veículo com correção documentada em log de rastreabilidade (sem exclusão silenciosa de registros)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 6 — DETECÇÃO NÃO SUPERVISIONADA DE ANOMALIAS (ISOLATION FOREST)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Detecção Não Supervisionada de Anomalias (Isolation Forest)",
            "Ortogonalidade entre filtro fiscal de tabela e detecção multivariada: 84,3% das anomalias passaram sem glosa.",
            accent=C_RED,
            badge_right=("JACCARD = 0,8055 (50 SEEDS)", C_GREEN, C_WHITE),
        )

        # Esquerda: achados técnicos (y = 1.40 .. 6.26)
        self._card(
            s, 0.50, 1.40, 4.95, 4.86,
            "Calibração e Evidência Operacional (v6.0)",
            [
                ("Calibração multissemente:", "50 repetições; contaminação ν = 0,0085 atinge estabilidade Jaccard J = 0,8055 (≥ 0,80 certificado)."),
                ("Volume sinalizado:", "662 OSs anômalas (0,85% das 77.867 OSs), concentrando R$ 16,58M aprovados (11,95% do gasto total)."),
                ("Distância estrutural:", "mediana aprovada R$ 21.518 vs. R$ 728 nas normais (~30×); permanência 29,1 vs. 4,8 dias (6×)."),
                ("Achado central (ponto cego):", "84,3% das anomalias (558 OSs / R$ 14,13M) passaram SEM nenhuma glosa fiscal tradicional."),
                ("Extensão a combustíveis:", "13.936 transações anômalas detectadas em abastecimentos (1,39% de 1.000.000)."),
            ],
            accent=C_RED, bg=C_WHITE, size=9.8, space_after=5.5,
        )

        # Direita: 2 figuras auditadas v6.0 empilhadas/lado a lado
        self._fit_fig(s, FIGS_DF / "estabilidade_jaccard_contaminacao.png", 5.65, 1.40, 7.18, 2.34, "Estabilidade Estocástica Jaccard por Contaminação (50 sementes — v6.0)")
        self._fit_fig(s, FIGS_DF / "distribuicao_scores_anomalia_glosas.png", 5.65, 3.88, 7.18, 2.38, "Distribuição de Anomaly Scores vs. Glosas Fiscais Reais (v6.0)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "RIGOR DE INTERPRETAÇÃO:",
            "Anomalia estatística é fila prioritária de triagem para auditoria humana — jamais prova isolada de fraude. A baixa sobreposição com glosas demonstra complementaridade entre controles.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,5 min",
            "Mostrar por que escolhemos ν = 0,0085 (662 OSs): em 0,5% o Jaccard caía para 0,788 (< 0,80); em 0,85% certificamos estabilidade de 0,8055 com fila humanamente auditável. Destacar a ortogonalidade: 558 de 662 anomalias (R$ 14,13M) não sofreram glosa fiscal.",
            "Se perguntarem sobre a validação externa de anomalias: teste confirmatório prospectivo da aderência às glosas na base cega de 2026 está pré-registrado como hipótese E2."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 7 — MODELAGEM PREDITIVA E HIPÓTESE H2
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Modelagem Preditiva e Hipótese H2 (Classificação vs. Regressão)",
            "HistGradientBoosting domina classificação calibrada, mas não supera SVR/mediana no MAE sob cauda pesada.",
            accent=C_NAVY,
            badge_right=("H2: NÃO SUSTENTADA", C_RED, C_WHITE),
        )

        # Esquerda: Classificação + Regressão
        self._card(
            s, 0.50, 1.40, 5.20, 2.48,
            "Classificação de Risco Corretivo (t+1)",
            [
                ("HistGradientBoosting campeão:", "PR-AUC = 0,9510 · ROC-AUC = 0,8737 [0,8613; 0,8871] · F1 = 0,9111."),
                ("Calibração superior:", "Brier = 0,1046 · ECE = 0,0189 (probabilidades aptas ao MILP)."),
                ("Inferência formal:", "supera SVC-RBF (+0,0463 AUC) e Regressão Logística (DeLong p = 9,81×10⁻¹⁵)."),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=9.7, space_after=4.0,
        )
        self._card(
            s, 0.50, 4.02, 5.20, 2.24,
            "Regressão de Custos (R$/mês) & Trade-off L1 vs. L2",
            [
                ("Erro quadrático (L2):", "HistGB reduz RMSE em 10,23% vs. mediana (R$ 3.769 vs. R$ 4.199)."),
                ("Erro absoluto (L1):", "perde em MAE para mediana (R$ 2.223,84 vs. R$ 2.133,49) e para SVR-RBF na subamostra (+8,65% MAE)."),
                ("Veredito H2:", "NÃO SUSTENTADA — vence em classificação e escalabilidade, não em MAE sob cauda pesada."),
            ],
            accent=C_RED, bg=C_SOFT_RED, size=9.7, space_after=4.0,
        )

        # Direita: Curvas ROC/PR (v6.0) + Calibração
        self._fit_fig(s, FIGS_DF / "curvas_roc_pr_classificacao.png", 5.90, 1.40, 6.93, 2.40, "Curvas ROC e Precision-Recall na Partição Temporal Retida (v6.0)")
        self._fit_fig(s, CHARTS / "fig09_calibracao_probabilidades.png", 5.90, 3.92, 6.93, 2.34, "Diagrama de Confiabilidade e Calibração de Probabilidades — ECE (fig09)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "DECISÃO ARQUITETURAL (H2):",
            "Manter o critério pré-registrado revelou o trade-off L1 vs. L2: usa-se mediana/SVR para estimar OS individual típica, e HistGB calibrado para probabilidade de risco e previsão de orçamento agregado.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,5 min",
            "Ressaltar a disciplina científica de manter o critério pré-registrado em H2: o HistGB brilha na classificação (PR-AUC 0,9510, ECE 0,0189, DeLong p = 9,81e-15), mas em regressão de cauda pesada o MAE (norma L1) favorece a mediana e o SVR-RBF, enquanto o RMSE (norma L2) favorece o HistGB.",
            "Se o Prof. Yuri perguntar por que usar HistGB no MILP se o MAE perde para a mediana: porque o MILP usa a probabilidade calibrada de falha (ECE 0,0189) e o valor esperado agregado (L2), não a mediana individual."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 8 — ESTUDO ABLATIVO MULTIMODAL E HIPÓTESE H1
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Estudo Ablativo Multimodal e Hipótese H1 (M vs. M+P)",
            "Fusão com patrimônio produz ganho estatisticamente significante em classificação, mas abaixo de 15% no MAE.",
            accent=C_AMBER,
            badge_right=("H1: PARCIALMENTE SUSTENTADA", C_AMBER, C_WHITE),
        )

        # Esquerda: Diagnóstico da Ablação
        self._card(
            s, 0.50, 1.40, 5.45, 4.86,
            "Comparação Pareada Controlada: M vs. M+P",
            [
                ("Escopo honesto da fusão:", "Manutenção Isolada (M) vs. Manutenção + Patrimônio (M+P). Abastecimento (2019–2022) não entra no teste retido 2025–2026 por ausência de sobreposição temporal."),
                ("Ganho na Classificação:", "ROC-AUC sobe +0,0095 [IC95: 0,0045; 0,0146] — ganho estatisticamente significante, porém modesto."),
                ("Ganho na Regressão:", "MAE reduz 0,62% [IC95: -0,26%; 1,52%] (R$ 2.237,81 → R$ 2.223,84) — muito abaixo do limiar prático pré-registrado de 15,0%."),
                ("Veredito H1 (Critério Duplo):", "PARCIALMENTE SUSTENTADA (atende direção do anteprojeto em classificação; não atende limiar de 15% na qualificação)."),
            ],
            accent=C_AMBER, bg=C_WHITE, size=9.9, space_after=5.5,
        )

        # Direita: Figura de ablação (Dec 13)
        self._fit_fig(s, CHARTS / "fig12_ablativo_fontes_m_vs_mp.png", 6.15, 1.40, 6.68, 4.86, "Estudo Ablativo de Fontes: Espaço M vs. M+P (fig12 — 13/12/2026)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "IMPLICAÇÃO PRÁTICA PARA GESTÃO PÚBLICA:",
            "O histórico de Ordens de Serviço já concentra a maior parte do sinal preditivo; integrar cadastros patrimoniais estáticos sem telemetria IoT traz ganho marginal — priorizar qualidade de OS e telemetria.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,0 min",
            "Transformar o resultado parcial de H1 em insight gerencial poderoso: municípios ou secretarias que ainda não têm base patrimonial integrada já conseguem quase todo o ganho preditivo apenas com o histórico limpo de OSs. Saltos maiores exigirão telemetria embarcada (IoT/OBD-II).",
            "Se perguntarem por que abastecimento não entrou na ablação: a base de abastecimento cobre 2019–2022 e a partição de teste temporal é 2025–2026; forçar imputação geraria vazamento ou ruído artificial."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 9 — INTELIGÊNCIA ARTIFICIAL EXPLICÁVEL (XAI) E HIPÓTESE H4
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Inteligência Artificial Explicável (XAI) e Hipótese H4",
            "Refutação de H4 prova que explicadores pós-hoc não são intercambiáveis e exige auditoria de fidelidade.",
            accent=C_RED,
            badge_right=("H4: NÃO SUSTENTADA", C_RED, C_WHITE),
        )

        # Esquerda: Preditores + Confronto SHAP vs LIME
        self._card(
            s, 0.50, 1.40, 5.10, 2.05,
            "Preditores Dominantes no Modelo (SHAP Global)",
            [
                ("Histórico recente de corretivas:", "46,1% da importância (mês t: 30,1% + mês t-1: 16,0%)."),
                ("Características do ativo:", "valor patrimonial (8,2%), idade do veículo (8,0%) e odômetro (5,7%)."),
            ],
            accent=C_NAVY, bg=C_WHITE, size=9.7, space_after=4.0,
        )
        self._card(
            s, 0.50, 3.58, 5.10, 2.68,
            "Auditoria Formal de Fidelidade e Estabilidade (H4)",
            [
                ("SHAP (APROVADO):", "erro aditivo máx = 4,50×10⁻¹⁵ (< 10⁻³); estabilidade Spearman = 0,979 (≥ 0,80)."),
                ("LIME (REPROVADO):", "fidelidade local R² médio = 0,243 (< 0,50 mínimo) — distorce não linearidades."),
                ("Divergência entre métodos:", "Jaccard Top-5 = 42,86% e Spearman ρ = 0,4481 (meta pré-registrada: > 85%)."),
            ],
            accent=C_RED, bg=C_SOFT_RED, size=9.7, space_after=4.0,
        )

        # Direita: 2 figuras XAI (fig13 + comparativo SHAP vs LIME v6.0)
        self._fit_fig(s, CHARTS / "fig13_importancia_atributos_xai.png", 5.80, 1.40, 7.03, 2.34, "Importância Global dos Atributos no Modelo Campeão (fig13)")
        self._fit_fig(s, FIGS_DF / "figura_xai_comparativo_local_shap_lime.png", 5.80, 3.88, 7.03, 2.38, "Confronto Local SHAP vs. LIME — Divergência Estrutural (v6.0)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "CONTRIBUIÇÃO CENTRAL DA DISSERTAÇÃO:",
            "A refutação de H4 demonstra que adotar LIME isoladamente em dados tabulares heterogêneos gera justificativas infiéis — fundamentando a exigência de SHAP + protocolo de triangulação perante o TCE-SC.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "3,0 min",
            "Esta é uma das contribuições científicas mais fortes do trabalho: mostramos empiricamente com critérios pré-registrados (15/11/2026) que SHAP e LIME discordam em mais de metade do Top-5 (Jaccard 42,86%) e que o LIME falha no teste de fidelidade local (R² = 0,243). Isso protege órgãos públicos contra 'teatro de explicabilidade'.",
            "Se perguntarem por que o LIME teve R² tão baixo: perturbações gaussianas locais geram combinações fora da variedade (out-of-manifold) em dados tabulares assimétricos e com variáveis discretas/defasadas."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 10 — OTIMIZAÇÃO PRESCRITIVA (MILP) E HIPÓTESE H3
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 2 · Resultados Empíricos e Hipóteses (15 min)",
            "Otimização Prescritiva (MILP) e Hipótese H3 (Cenário S0)",
            "Garantia formal de ótimo global (HiGHS Gap 0,0000%) e 100% de conformidade legal sob restrições fiscais.",
            accent=C_GREEN,
            badge_right=("H3: SUSTENTADA (CENÁRIO S0)", C_GREEN, C_WHITE),
        )

        # Esquerda: Certificação + Desempenho
        self._card(
            s, 0.50, 1.40, 5.45, 2.25,
            "Formulação e Certificação Matemática (HiGHS)",
            [
                ("Instância S0 (semissintética):", "2.000 veículos reais sorteados, horizonte de 36 meses, 72.000 variáveis binárias."),
                ("Otimalidade certificada:", "MIP Gap = 0,0000% (ótimo global provado)."),
                ("Força poliedral:", "Gap de integralidade LP–MIP = 0,00044% (apenas R$ 193,27 em R$ 44,19M)."),
            ],
            accent=C_NAVY, bg=C_WHITE, size=9.8, space_after=4.0,
        )
        self._card(
            s, 0.50, 3.80, 5.45, 2.46,
            "Desempenho Financeiro e Conformidade Legal",
            [
                ("To-Be vs. Prática Reconstruída:", "R$ 44,19M vs. R$ 51,18M → economia contrafactual simulada de 13,66% (R$ 6,99 milhões)."),
                ("Restrições obrigatórias:", "100,00% das preventivas mandatórias cumpridas sob teto mensal."),
                ("MILP vs. Heurística Gulosa:", "sob mesmas travas, heurística custa R$ 848,32 a mais; sem trava legal, viola 34,53% das revisões obrigatórias."),
            ],
            accent=C_GREEN, bg=C_SOFT_GREEN, size=9.8, space_after=4.0,
        )

        # Direita: Figura MILP (Dec 13)
        self._fit_fig(s, CHARTS / "fig14_otimizacao_sensibilidade_orcamento.png", 6.15, 1.40, 6.68, 4.86, "Comparativo de Políticas e Sensibilidade Orçamentária — Cenário S0 (fig14)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "TRANSPARÊNCIA METODOLÓGICA:",
            "Os 13,66% (R$ 6,99M) são economia contrafactual em instância semissintética (S0), não caixa realizado. O valor decisivo do MILP é provar viabilidade legal e orçamentária simultânea.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "3,0 min",
            "Explicar com transparência absoluta que S0 é uma instância semissintética (2.000 veículos reais com parâmetros contrafactuais, seed 42) e que a grande força do MILP frente à heurística gulosa está na certificação formal de conformidade legal (0% de violação vs. 34,53% sem trava) com gap de integralidade quase nulo (0,00044%).",
            "Conectar diretamente ao Item 2 da pauta final (Slide 14): validar com os orientadores se o enquadramento atual de S0 como prova de conceito está fechado para a dissertação."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 11 — TEORIA DOS GRAFOS E REDES COMPLEXAS (NEO4J / NETWORKX)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 3 · Grafos, Governança e Alinhamentos (12 min)",
            "Teoria dos Grafos e Redes Complexas (Neo4j / NetworkX)",
            "Topologia bipartida veículo–oficina direciona vistorias físicas e auditoria amostral por concentração real.",
            accent=C_TEAL,
        )

        # Faixa superior de 4 KPIs de rede (y = 1.38 .. 2.34)
        g_kpis = [
            ("7.291 × 1.039", "Nós na rede bipartida\n(25.122 arestas de serviço)", C_NAVY),
            ("18 comunidades", "Louvain Q = 0,5646\n(z = 39,9 vs. nulo, p < 0,001)", C_GREEN),
            ("10% → 69,7%", "Top 10% das oficinas\nabsorvem 69,7% do gasto", C_AMBER),
            ("R$ 4,18 milhões", "Subgrafo de anomalias\n(triagem sem inferir conluio)", C_RED),
        ]
        kw = 2.94
        for i, (val, lbl, col) in enumerate(g_kpis):
            kx = 0.50 + i * (kw + 0.19)
            self._rect(s, kx, 1.38, kw, 0.96, C_WHITE, border_rgb=col, border_pt=1.0, rounded=True)
            self._rect(s, kx, 1.38, kw, 0.08, col)
            self._textbox(s, kx + 0.08, 1.47, kw - 0.16, 0.34, val, size=14.8, bold=True, color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, kx + 0.08, 1.83, kw - 0.16, 0.45, lbl, size=8.6, color=C_MUTED, align=PP_ALIGN.CENTER)

        # 2 Figuras lado a lado (y = 2.48 .. 6.24)
        self._fit_fig(s, CHARTS / "fig94_grafo_bipartido_veiculos_oficinas.png", 0.50, 2.48, 6.08, 3.76, "Grafo Bipartido Veículos × Oficinas (fig94)")
        self._fit_fig(s, FIGS_DF / "grafos_modelo_nulo_e_concentracao.png", 6.75, 2.48, 6.08, 3.76, "Modularidade vs. Modelo Nulo e Curva de Concentração de Gastos (v6.0)")

        self._callout(
            s, 0.50, 6.36, 12.33, 0.64,
            "AUDITORIA ORIENTADA POR TOPOLOGIA:",
            "A modularidade Q = 0,5646 (z = 39,9) comprova estrutura regional forte, não aleatória. O subgrafo de R$ 4,18M prioriza vistorias in loco sem jamais fazer inferência causal de conluio.",
            bg=C_SOFT_TEAL, accent=C_TEAL, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "3,0 min",
            "Mostrar a validação completa no Neo4j local (T1 integridade, T2 projeção 6.937 arestas sem divergência de peso, T3 reprodução Louvain Q = 0,5646 com z = 39,9 contra modelo nulo). Ressaltar que a concentração (top 10% = 69,7%) serve para alocação inteligente de vistorias físicas, mantendo cautela causal.",
            "Se perguntarem sobre a diferença entre os 7.291 veículos do grafo e os 5.914 do painel preditivo: o painel preditivo filtra veículos com histórico longitudinal elegível para janelas temporais t → t+1, enquanto o grafo cobre toda a rede de atendimento."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 12 — GOVERNANÇA PÚBLICA: INDICADORES GFI E TRIAGEM PATRIMONIAL
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 3 · Grafos, Governança e Alinhamentos (12 min)",
            "Governança Pública: Indicadores GFI e Triagem Patrimonial",
            "Entrega operacional imediata para a SEA/SC: 38 indicadores padronizados e fila auditável de desfazimento.",
            accent=C_NAVY,
        )

        # Faixa superior: 2 cards institucionais (y = 1.38 .. 2.74)
        self._card(
            s, 0.50, 1.38, 6.08, 1.40,
            "Matriz dos 38 Indicadores GFI (Cartilha SEA/SC 2026)",
            [
                ("Integração nativa:", "38 indicadores oficiais consolidados em SQLite analítico e expostos via API FastAPI."),
                ("Rastreabilidade:", "suporta acompanhamento mensal por órgão gestor, família veicular e oficina."),
            ],
            accent=C_NAVY, bg=C_SOFT_BLUE, size=9.6, space_after=3.0,
        )
        self._card(
            s, 6.75, 1.38, 6.08, 1.40,
            "Radar de Antieconomicidade (> 40% do Valor Contábil)",
            [
                ("242 veículos sinalizados:", "somam R$ 11,69 milhões em gastos históricos de manutenção acumulada."),
                ("Base normativa:", "benchmarking Dec. MG 47.539/2018 aplicado aos Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020."),
            ],
            accent=C_AMBER, bg=C_SOFT_AMBER, size=9.6, space_after=3.0,
        )

        # 2 Figuras lado a lado (y = 2.90 .. 6.26)
        self._fit_fig(s, CHARTS / "fig87_patrimonio_liquido_vs_gastos_manut.png", 0.50, 2.90, 6.08, 3.36, "Patrimônio Líquido vs. Gastos Acumulados de Manutenção (fig87)")
        self._fit_fig(s, FIGS_DF / "fig92_antieconomicidade_lgpd.png", 6.75, 2.90, 6.08, 3.36, "Critérios Objetivos de Baixa / Leilão — Top 10 Anonimizados (LGPD)")

        self._callout(
            s, 0.50, 6.38, 12.33, 0.62,
            "VALOR IMEDIATO PARA A ADMINISTRAÇÃO ESTADUAL:",
            "Transforma critérios dispersos em lista objetiva, reproduzível e auditável para comissões de avaliação, baixa patrimonial e leilão de veículos antieconômicos na SEA/SC.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.5,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,5 min",
            "Demonstrar que a pesquisa não termina em métricas de laboratório: entrega 38 indicadores GFI integrados à API FastAPI e um radar objetivo de 242 veículos antieconômicos (R$ 11,69M em gastos acumulados) prontos para subsidiar comissões de leilão da SEA/SC.",
            "Se perguntarem sobre o limite de 40%: como SC (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020) não fixa percentual numérico único na norma, adotou-se o benchmarking expresso do Decreto MG 47.539/2018 como parâmetro parametrizável no sistema."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 13 — MATRIZ CONSOLIDADA DAS HIPÓTESES (RESUMO CIENTÍFICO)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 3 · Grafos, Governança e Alinhamentos (12 min)",
            "Matriz Consolidada das Hipóteses (Resumo Científico v6.0)",
            "Integridade científica sem HARKing: publicação transparente dos resultados sustentados, parciais e refutados.",
            accent=C_NAVY,
        )

        # Tabela nativa python-pptx limpa (6 linhas x 4 colunas)
        rows, cols = 6, 4
        tbl_sh = s.shapes.add_table(rows, cols, Inches(0.50), Inches(1.44), Inches(12.33), Inches(4.68))
        tbl = tbl_sh.table
        col_ws = [Inches(0.95), Inches(3.15), Inches(5.78), Inches(2.45)]
        for i, cw_i in enumerate(col_ws):
            tbl.columns[i].width = cw_i

        headers = ["Hip.", "Critério Pré-Registrado", "Resultado Empírico Auditado (v6.0)", "Veredito Final"]
        dados_tab = [
            ("P1", "Rejeitar normalidade (p < 0,05) e confirmar cauda pesada",
             "Shapiro-Wilk W = 0,5563 (p = 1,38×10⁻⁷⁷); KS = 0,2905 (p < 10⁻¹⁵); assimetria 9,83; curtose 228,75; Weibull k = 1,458.",
             "SUSTENTADA", C_GREEN, C_SOFT_GREEN),
            ("H1", "Fusão M+P eleva desempenho e reduz MAE ≥ 15%",
             "Classificação: ROC-AUC +0,0095 [0,0045; 0,0146] (significante). Regressão: MAE -0,62% [-0,26%; 1,52%] (abaixo de 15%).",
             "PARCIALMENTE\nSUSTENTADA", C_AMBER, C_SOFT_AMBER),
            ("H2", "Ensembles superam SVR/SVC e baselines em risco e custo",
             "Classificação: HistGB vence (AUC 0,8737; +0,0463 vs. SVC; DeLong p = 9,81×10⁻¹⁵). Regressão: perde em MAE para mediana e SVR (+8,65%).",
             "NÃO SUSTENTADA", C_RED, C_SOFT_RED),
            ("H3", "MILP reduz custo ≥ 10% com 100% de preventivas obrigatórias",
             "Cenário S0 (semissintético): R$ 44,19M vs. R$ 51,18M → economia simulada de 13,66% (R$ 6,99M); MIP Gap 0,0000%; 100% obrigatórias.",
             "SUSTENTADA\n(Cenário S0)", C_GREEN, C_SOFT_GREEN),
            ("H4", "SHAP e LIME fiéis (LIME R² ≥ 0,50) e concordantes (> 85%)",
             "SHAP aprovado (erro 4,50×10⁻¹⁵; Spearman 0,979). LIME reprovado (R² = 0,243 < 0,50). Concordância: Jaccard 42,86%; Spearman 0,448.",
             "NÃO SUSTENTADA", C_RED, C_SOFT_RED),
        ]

        # Estilizar cabeçalho
        for c_i, htxt in enumerate(headers):
            cell = tbl.cell(0, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_NAVY
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_i in (0, 3) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = htxt
            r.font.name = FONT; r.font.size = Pt(10.0); r.font.bold = True; r.font.color.rgb = C_WHITE

        # Estilizar linhas
        for r_i, (hip, crit, res, verd, vcol, vbg) in enumerate(dados_tab, 1):
            row_bg = C_WHITE if r_i % 2 == 1 else C_ROW_ALT
            for c_i, txt in enumerate([hip, crit, res, verd]):
                cell = tbl.cell(r_i, c_i)
                cell.fill.solid()
                cell.fill.fore_color.rgb = vbg if c_i == 3 else row_bg
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame
                tf.word_wrap = True
                for li, line in enumerate(txt.split("\n")):
                    p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                    p.alignment = PP_ALIGN.CENTER if c_i in (0, 3) else PP_ALIGN.LEFT
                    r = p.add_run()
                    r.text = line
                    r.font.name = FONT
                    r.font.size = Pt(10.5 if c_i == 0 else (9.2 if c_i == 3 else 9.3))
                    r.font.bold = c_i in (0, 3)
                    r.font.color.rgb = vcol if c_i == 3 else (C_NAVY if c_i == 0 else C_TEXT)

        self._callout(
            s, 0.50, 6.26, 12.33, 0.74,
            "RIGOR CIENTÍFICO PERANTE A BANCA:",
            "Manter os critérios pré-registrados intactos (100% de estabilidade decisória no estudo de robustez 1.000×) blinda a dissertação contra HARKing e transforma as refutações de H2 e H4 em contribuições metodológicas originais.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=9.6,
        )
        self._footer(s)
        self._notes(s, notes_block(
            "2,5 min",
            "Passar os olhos rapidamente pelas 5 linhas e reforçar a tese central de rigor: na ciência aplicada séria, publicar resultados negativos sob critérios pré-registrados (H2 e H4) aumenta drasticamente a credibilidade da defesa diante da banca examinadora.",
            "Lembrar também que os 3 testes prospectivos adicionais (E1, E2, E3) já estão pré-registrados para a janela cega de 2026."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 14 — PONTOS DE DECISÃO E PRÓXIMOS PASSOS (PAUTA PARA ORIENTADORES)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s, "Bloco 3 · Grafos, Governança e Alinhamentos (12 min)",
            "Pontos de Decisão e Próximos Passos (Pauta para os Orientadores)",
            "4 deliberações objetivas para fechar o escopo da qualificação, da dissertação e das publicações em 2026.",
            accent=C_GREEN,
            badge_right=("DEBATE · 10 MIN", C_AMBER, C_WHITE),
        )

        decisoes = [
            ("DECISÃO 01 · PBS (PRISMA 2020)", C_NAVY, C_SOFT_BLUE,
             "Dupla Conferência Amostral (Kappa)",
             [
                 ("Pergunta:", "Realizar dupla conferência amostral com cálculo de Kappa de Cohen nas 245 inclusões antes da qualificação?"),
                 ("Estado atual:", "Funil PRISMA (5.330 → 245), análise PICOC e modelo matemático Q1–Q4 já executados e auditados."),
             ]),
            ("DECISÃO 02 · MILP (CENÁRIO S0)", C_GREEN, C_SOFT_GREEN,
             "Enquadramento da Instância Semissintética",
             [
                 ("Pergunta:", "O enquadramento atual (instância semissintética S0 como prova de conceito prescritiva) está fechado ou requer experimento adicional?"),
                 ("Estado atual:", "Ótimo global HiGHS (Gap 0,0000%), economia simulada 13,66% e 100% das preventivas obrigatórias."),
             ]),
            ("DECISÃO 03 · ESTRUTURA DA DISSERTAÇÃO", C_AMBER, C_SOFT_AMBER,
             "Enxugamento Visual do Capítulo 12",
             [
                 ("Pergunta:", "Mover parte das 97–101 figuras do Cap. 12 para Apêndices para deixar o texto principal mais enxuto e fluente?"),
                 ("Estado atual:", "Todas as figuras estão catalogadas a 300 DPI com memória de cálculo vinculada."),
             ]),
            ("DECISÃO 04 · PUBLICAÇÕES E CRONOGRAMA", C_RED, C_SOFT_RED,
             "Alvos de Submissão e Datas de 2026",
             [
                 ("Pergunta:", "Definir prioridade dos artigos (ex.: artigo da PBS + artigo técnico FDPA/XAI) e fechar datas-alvo de Qualificação e Defesa?"),
                 ("Estado atual:", "Artigo da PBS (100% DOIs) e 4 artigos SBC já redigidos; pipeline 100% reproduzível."),
             ]),
        ]

        dw, dh = 6.04, 2.26
        for idx, (tag, col, bg, subtit, bullets) in enumerate(decisoes):
            r_i = idx // 2
            c_i = idx % 2
            dx = 0.50 + c_i * (dw + 0.25)
            dy = 1.42 + r_i * (dh + 0.22)
            self._rect(s, dx, dy, dw, dh, bg, border_rgb=col, border_pt=1.1, rounded=True)
            self._rect(s, dx, dy, dw, 0.36, col)
            self._textbox(s, dx + 0.12, dy + 0.03, dw - 0.24, 0.30, tag, size=9.8, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, dx + 0.14, dy + 0.43, dw - 0.28, 0.30, subtit, size=11.0, bold=True, color=C_NAVY)
            self._bullets(s, dx + 0.12, dy + 0.76, dw - 0.24, dh - 0.82, bullets, size=9.6, space_after=4.5)

        self._callout(
            s, 0.50, 6.32, 12.33, 0.68,
            "OBRIGADO! ABERTO AO DEBATE:",
            "Eduardo Lopes Jonker · PPGCAP/CCT/UDESC · Auditados v6.0: relatorio_dissertacao_completo.pdf · auditoria.pdf · README.pdf",
            bg=C_NAVY, accent=C_GOLD, size=9.4,
        )
        # Texto branco no callout escuro
        for sh in s.shapes:
            if sh.has_text_frame and "OBRIGADO!" in sh.text_frame.text:
                for p in sh.text_frame.paragraphs:
                    for idx_r, r in enumerate(p.runs):
                        r.font.color.rgb = C_GOLD if idx_r == 0 else C_WHITE

        self._footer(s)
        self._notes(s, notes_block(
            "4,0 min + 10 min debate",
            "Deixar este slide aberto na tela durante os 10 minutos finais de debate e anotar objetivamente a decisão da Profa. Vivian e do Prof. Yuri sobre cada um dos 4 itens (Kappa na PBS, fechamento do MILP S0, envio de figuras excedentes para Apêndices e calendário de submissões/qualificação/defesa).",
            "Anotar cada encaminhamento diretamente nas suas anotações pessoais ou ata da reunião para atualizar o cronograma do projeto."
        ))

    def audit_and_save(self, out_path: Path):
        overflows = 0
        notes_ok = 0
        w_max = int(SLIDE_W) + 5000
        h_max = int(SLIDE_H) + 5000
        for idx, slide in enumerate(self.prs.slides, 1):
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
                notes_ok += 1
            for sh in slide.shapes:
                if sh.left < -5000 or sh.top < -5000 or (sh.left + sh.width) > w_max or (sh.top + sh.height) > h_max:
                    overflows += 1
                    print(f"[OVERFLOW] Slide {idx}: {sh.name}")

        self.prs.save(str(out_path))
        print(f"Salvo: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
        print(f"Slides: {len(self.prs.slides)} | Notas privadas: {notes_ok}/{len(self.prs.slides)} | Overflows: {overflows}")
        assert overflows == 0, f"{overflows} overflows encontrados!"
        assert notes_ok == 14, "Nem todos os 14 slides têm notas!"

        for dest_dir in [ROOT / "relatorios_pdf", ROOT / "Documentos"]:
            if dest_dir.exists():
                dst = dest_dir / out_path.name
                shutil.copy2(out_path, dst)
                print(f"Espelho: {dst}")


def main():
    deck = TechDeck14()
    deck.build_all()
    deck.audit_and_save(SAIDA_PPTX)


if __name__ == "__main__":
    main()
