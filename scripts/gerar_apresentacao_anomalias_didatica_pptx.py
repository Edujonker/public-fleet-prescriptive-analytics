#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera apresentacao_anomalias_didatica.pptx:
Apresentação 100% didática, visual e acessível a qualquer leigo (gestores,
secretários, cidadãos ou banca multidisciplinar), estruturada em torno de
anomalias reais encontradas e explicadas na frota pública de Santa Catarina
(SEA/SC, 2020–2026).

Características principais:
  - 22 slides em 5 Atos com linguagem simples (zero jargão sem tradução).
  - 6 casos reais 100% anonimizados (LGPD), cada um com:
      [O que aconteceu] -> [Por que a IA acendeu o alerta] -> [O que fazer]
  - 4 gráficos inéditos feitos sob medida para leitura leiga + 1 figura de grafos.
  - Campo privado de Observações do Apresentador (notes_slide) em 22/22 slides,
    visível SOMENTE para o apresentador no Modo Apresentador (inclui fala leiga,
    respaldo técnico para banca, Q&A e espaço de anotações pessoais).
  - Auditoria automática de bounding-box (zero estouro de margem) e cópias em
    relatorios_pdf/ e Documentos/.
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
SAIDA_PPTX = ROOT / "apresentacao_anomalias_didatica.pptx"

# Paleta limpa, moderna e de altíssimo contraste
C_NAVY = RGBColor(0x0F, 0x38, 0x5A)        # Azul institucional escuro
C_GREEN = RGBColor(0x00, 0x69, 0x3E)       # Verde UDESC
C_DARK_GREEN = RGBColor(0x00, 0x4D, 0x2C)  # Verde escuro capa
C_SOFT_GREEN = RGBColor(0xE6, 0xF4, 0xEC)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)        # Normal / sereno
C_SOFT_TEAL = RGBColor(0xE6, 0xF7, 0xF5)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_SOFT_BLUE = RGBColor(0xEC, 0xF4, 0xFF)
C_RED = RGBColor(0xC8, 0x1E, 0x1E)         # Alerta / Anomalia
C_SOFT_RED = RGBColor(0xFD, 0xEC, 0xEC)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)       # Atenção
C_SOFT_AMBER = RGBColor(0xFE, 0xF7, 0xE0)
C_PURPLE = RGBColor(0x6D, 0x28, 0xD9)
C_SOFT_PURPLE = RGBColor(0xF3, 0xE8, 0xFF)
C_GOLD = RGBColor(0xFF, 0xE0, 0x82)

C_BG = RGBColor(0xF8, 0xFA, 0xFC)          # Fundo super limpo
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def format_notes(fala: str, tecnico: str, qa: str) -> str:
    return (
        "=== OBSERVAÇÕES PRIVADAS DO APRESENTADOR (VISÍVEL APENAS NO MODO APRESENTADOR) ===\n\n"
        f"1. FALA SIMPLES PARA LEIGOS (30–60s):\n{fala}\n\n"
        f"2. RESPALDO TÉCNICO (CASO UM PROFESSOR OU AUDITOR PERGUNTE):\n{tecnico}\n\n"
        f"3. PERGUNTA PROVÁVEL E RESPOSTA RÁPIDA:\n{qa}\n\n"
        "4. MINHAS ANOTAÇÕES PESSOAIS:\n"
        "[Escreva aqui seus lembretes pessoais antes da apresentação — o público não vê este campo]"
    )


class DidacticDeck:
    def __init__(self, total_slides: int = 22):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.total = total_slides
        self.num = 0

    def _set_bg(self, slide, color: RGBColor):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = color

    def _notes(self, slide, text: str):
        if text:
            slide.notes_slide.notes_text_frame.text = text

    def _rect(self, slide, x, y, w, h, fill_rgb, border_rgb=None, border_pt=0.9, rounded=False):
        st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
        sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if rounded:
            sh.adjustments[0] = 0.05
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
        size=12.0,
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
        tf.margin_top = Inches(0.03)
        tf.margin_bottom = Inches(0.03)
        if text:
            for idx_line, line in enumerate(text.split("\n")):
                p = tf.paragraphs[0] if idx_line == 0 else tf.add_paragraph()
                p.alignment = align
                r = p.add_run()
                r.text = line
                r.font.name = FONT
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.italic = italic
                r.font.color.rgb = color
        return tb

    def _bullets(
        self,
        slide,
        x,
        y,
        w,
        h,
        items,
        size=11.5,
        color=C_TEXT,
        space_after=6,
        bullet_char="• ",
    ):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.06)
        tf.margin_right = Inches(0.06)
        tf.margin_top = Inches(0.03)
        tf.margin_bottom = Inches(0.03)
        for idx, item in enumerate(items):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.space_after = Pt(space_after)
            if isinstance(item, tuple):
                lead, body = item
                r0 = p.add_run()
                r0.text = bullet_char + lead + " "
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
                r.text = bullet_char + str(item)
                r.font.name = FONT
                r.font.size = Pt(size)
                r.font.color.rgb = color
        return tb

    def _badge(self, slide, x, y, w, h, text, bg_rgb, fg_rgb=C_WHITE, size=9.5):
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

    def _header(self, slide, ato: str, title: str, subtitle: str = "", accent=C_GREEN):
        # Barra superior fina
        self._rect(slide, 0, 0, 13.333, 0.10, accent)
        # Pílula do Ato com largura dinâmica para zero estouro
        pill_w = max(3.20, min(5.60, len(ato) * 0.112 + 0.45))
        self._badge(slide, 0.55, 0.24, pill_w, 0.28, ato.upper(), accent, C_WHITE, size=8.3)
        # Número do slide no canto direito
        self._textbox(
            slide,
            11.4,
            0.22,
            1.40,
            0.30,
            f"Slide {self.num:02d} / {self.total:02d}",
            size=9.0,
            bold=True,
            color=C_MUTED,
            align=PP_ALIGN.RIGHT,
        )
        # Título em 1 linha garantida com escala automática
        tsize = 20.0 if len(title) <= 52 else (17.8 if len(title) <= 66 else 16.0)
        self._textbox(slide, 0.55, 0.56, 12.25, 0.44, title, size=tsize, bold=True, color=C_NAVY)
        if subtitle:
            self._textbox(slide, 0.55, 1.00, 12.25, 0.34, subtitle, size=11.0, italic=False, color=C_MUTED)
        # Linha divisória sutil
        self._rect(slide, 0.55, 1.38, 12.25, 0.018, C_BORDER)

    def _footer(self, slide, msg: str = "Frota Estadual SEA/SC (2020–2026) · Pesquisa PPGCAP/UDESC · Dados 100% Anonimizados (LGPD)"):
        self._rect(slide, 0, 7.12, 13.333, 0.38, C_WHITE)
        self._rect(slide, 0, 7.11, 13.333, 0.015, C_BORDER)
        self._textbox(slide, 0.55, 7.17, 9.8, 0.25, msg, size=8.5, color=C_MUTED)
        self._textbox(
            slide,
            10.5,
            7.17,
            2.3,
            0.25,
            f"{self.num} / {self.total}",
            size=8.5,
            bold=True,
            color=C_NAVY,
            align=PP_ALIGN.RIGHT,
        )

    def _kpi_card(self, slide, x, y, w, h, valor: str, rotulo: str, detalhe: str = "", accent=C_NAVY, bg=C_WHITE):
        self._rect(slide, x, y, w, h, bg, border_rgb=C_BORDER, border_pt=0.9, rounded=True)
        self._rect(slide, x + 0.08, y + 0.08, w - 0.16, 0.08, accent, rounded=False)
        vsize = 24.0 if len(valor) <= 10 else (20.0 if len(valor) <= 15 else 16.5)
        self._textbox(slide, x + 0.12, y + 0.22, w - 0.24, 0.48, valor, size=vsize, bold=True, color=accent, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        self._textbox(slide, x + 0.12, y + 0.72, w - 0.24, 0.38, rotulo, size=10.5, bold=True, color=C_TEXT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)
        if detalhe:
            self._textbox(slide, x + 0.12, y + 1.08, w - 0.24, h - 1.15, detalhe, size=9.2, color=C_MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)

    def _card(self, slide, x, y, w, h, titulo: str, items, accent=C_NAVY, bg=C_WHITE, title_bg=None, size=11.0, bullet_char="• "):
        self._rect(slide, x, y, w, h, bg, border_rgb=C_BORDER, border_pt=0.9, rounded=True)
        hdr_bg = title_bg if title_bg is not None else accent
        self._rect(slide, x, y, w, 0.42, hdr_bg, rounded=False)
        self._textbox(slide, x + 0.14, y + 0.04, w - 0.28, 0.34, titulo, size=11.2, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
        if isinstance(items, str):
            self._textbox(slide, x + 0.14, y + 0.50, w - 0.28, h - 0.58, items, size=size, color=C_TEXT)
        else:
            self._bullets(slide, x + 0.12, y + 0.50, w - 0.24, h - 0.58, items, size=size, bullet_char=bullet_char)

    def _callout(self, slide, x, y, w, h, label: str, text: str, bg=C_SOFT_GREEN, accent=C_GREEN, size=10.8):
        self._rect(slide, x, y, w, h, bg, border_rgb=accent, border_pt=1.0, rounded=True)
        self._rect(slide, x, y, 0.12, h, accent)
        tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.06), Inches(w - 0.32), Inches(h - 0.12))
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

    def _fit_image(self, slide, img_path: Path, x, y, max_w, max_h):
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = iw / ih
        w, h = max_w, max_w / ratio
        if h > max_h:
            h = max_h
            w = h * ratio
        px = x + (max_w - w) / 2
        py = y + (max_h - h) / 2
        # Moldura limpa
        self._rect(slide, x, y, max_w, max_h, C_WHITE, border_rgb=C_BORDER, border_pt=0.8, rounded=True)
        slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))

    def new_slide(self, bg=C_BG):
        self.num += 1
        s = self.prs.slides.add_slide(self.blank)
        self._set_bg(s, bg)
        return s

    # =========================================================================
    # TEMPLATE REUTILIZÁVEL PARA OS 6 CASOS REAIS DE ANOMALIA
    # =========================================================================
    def add_case_slide(
        self,
        caso_num: int,
        apelido: str,
        veiculo_tag: str,
        kpis: list[tuple[str, str, RGBColor]],
        aconteceu: list,
        porque_alerta: list,
        acao_gestor: list,
        licao_ouro: str,
        notes_text: str,
        accent=C_RED,
    ):
        s = self.new_slide()
        self._header(
            s,
            f"Ato 3 · Caso Real {caso_num} de 6",
            f"Caso {caso_num}: {apelido}",
            f"Registro real anonimizado (LGPD): {veiculo_tag}",
            accent=accent,
        )

        # Faixa de 4 KPIs do caso (y = 1.54 .. 2.74)
        kw = 2.92
        gap = 0.19
        for i, (val, lbl, col) in enumerate(kpis):
            kx = 0.55 + i * (kw + gap)
            self._rect(s, kx, 1.54, kw, 1.12, C_WHITE, border_rgb=col, border_pt=1.2, rounded=True)
            self._rect(s, kx, 1.54, kw, 0.09, col)
            vsize = 20.5 if len(val) <= 12 else (17.5 if len(val) <= 17 else 15.0)
            self._textbox(s, kx + 0.10, 1.68, kw - 0.20, 0.44, val, size=vsize, bold=True, color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, kx + 0.10, 2.14, kw - 0.20, 0.46, lbl, size=9.6, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)

        # 3 Colunas Didáticas (y = 2.86 .. 5.96)
        cw = 3.95
        cgap = 0.20
        self._card(
            s, 0.55, 2.86, cw, 3.12,
            "1. O que aconteceu na prática?",
            aconteceu,
            accent=C_NAVY,
            bg=C_WHITE,
            size=10.8,
        )
        self._card(
            s, 0.55 + cw + cgap, 2.86, cw, 3.12,
            "2. Por que a IA acendeu o alerta?",
            porque_alerta,
            accent=accent,
            bg=C_SOFT_RED if accent == C_RED else C_SOFT_AMBER,
            size=10.8,
        )
        self._card(
            s, 0.55 + 2 * (cw + cgap), 2.86, cw, 3.12,
            "3. O que o gestor deve verificar?",
            acao_gestor,
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=10.8,
        )

        # Barra inferior de lição para leigos (y = 6.14 .. 6.94)
        self._callout(
            s, 0.55, 6.14, 12.25, 0.80,
            "EM UMA FRASE:",
            licao_ouro,
            bg=C_SOFT_BLUE,
            accent=C_NAVY,
            size=10.8,
        )
        self._footer(s)
        self._notes(s, notes_text)

    # =========================================================================
    # CONSTRUÇÃO DOS 22 SLIDES
    # =========================================================================
    def build_all(self):
        # ---------------------------------------------------------------------
        # SLIDE 1 — CAPA
        # ---------------------------------------------------------------------
        s = self.new_slide(bg=C_DARK_GREEN)
        # Painel geométrico decorativo limpo à direita
        self._rect(s, 9.6, 0, 3.733, 7.5, C_NAVY)
        self._rect(s, 9.48, 0, 0.12, 7.5, C_GOLD)

        self._badge(s, 0.70, 0.65, 5.20, 0.36, "GUIA DIDÁTICO · SEM JARGÃO TÉCNICO · DADOS REAIS", C_GREEN, C_GOLD, size=9.2)
        self._textbox(
            s, 0.70, 1.35, 8.45, 1.75,
            "Encontrando e Explicando\nAnomalias na Frota Pública\nde Santa Catarina",
            size=31.0, bold=True, color=C_WHITE,
        )
        self._textbox(
            s, 0.70, 3.32, 8.35, 1.15,
            "Como a Inteligência Artificial ajuda o gestor público a enxergar gastos fora da curva, "
            "entender em português claro o porquê de cada alerta e tomar decisões mais econômicas.",
            size=13.5, color=RGBColor(0xE2, 0xF1, 0xE8),
        )
        self._rect(s, 0.70, 4.72, 7.80, 0.03, C_GOLD)
        self._textbox(
            s, 0.70, 4.95, 8.30, 1.20,
            "Eduardo Lopes Jonker  ·  Mestrado em Computação Aplicada (PPGCAP / CCT / UDESC)\n"
            "Base Real: Secretaria de Estado da Administração de Santa Catarina (SEA/SC · 2020–2026)\n"
            f"Versão Didática Baseada em Casos Reais Anonimizados (LGPD)  ·  {datetime.now().strftime('%d/%m/%Y')}",
            size=10.8, color=C_WHITE,
        )

        # 4 Cartões de destaque na coluna azul da capa
        destaques = [
            ("77.867", "Ordens de Serviço\nanalisadas pela IA"),
            ("662", "Ordens fora da curva\n(0,85% mais atípicas)"),
            ("~30×", "Mais cara na mediana\nque uma ordem normal"),
            ("6 Casos", "Reais explicados passo\na passo (100% LGPD)"),
        ]
        for idx, (num_txt, desc_txt) in enumerate(destaques):
            cy = 0.85 + idx * 1.50
            self._rect(s, 9.95, cy, 2.95, 1.24, RGBColor(0x16, 0x48, 0x70), border_rgb=C_GOLD, border_pt=0.8, rounded=True)
            self._textbox(s, 10.05, cy + 0.12, 2.75, 0.45, num_txt, size=24.0, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER)
            self._textbox(s, 10.05, cy + 0.62, 2.75, 0.52, desc_txt, size=9.8, color=C_WHITE, align=PP_ALIGN.CENTER)

        self._notes(s, format_notes(
            "Dê boas-vindas e diga claramente: hoje não vamos falar de fórmulas difíceis nem de caixa-preta. Vamos ver casos reais de manutenção de carros do Estado de Santa Catarina que a Inteligência Artificial encontrou, entender por que cada caso acendeu um alerta e o que um gestor faz com essa informação.",
            "Dissertação PPGCAP/UDESC baseada na base longitudinal real SEA/SC (2020–2026): 77.867 OSs únicas, 350.737 itens, 5.914 veículos no painel preditivo e 7.291 veículos / 1.039 oficinas no grafo Neo4j.",
            "P: Essa apresentação expõe placas ou oficinas reais? R: Não! Todos os exemplos são 100% reais nos valores e características, mas pseudonimizados (IDs criptográficos) em conformidade rigorosa com a LGPD."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 2 — IMAGINE CUIDAR DE 7.291 VEÍCULOS
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 1 · O Desafio em Linguagem Simples",
            "Imagine Cuidar da Oficina de 7.291 Veículos ao Mesmo Tempo",
            "Para entender o tamanho do problema, compare o seu carro particular com a frota do Estado de Santa Catarina.",
            accent=C_NAVY,
        )

        # Comparação visual: 1 carro vs Frota do Estado
        self._card(
            s, 0.55, 1.56, 5.85, 2.68,
            "Na sua casa (1 carro particular)",
            [
                ("Você lembra de tudo:", "sabe quando trocou o óleo, o pneu e se o mecânico cobrou caro."),
                ("Poucas notas por ano:", "2 ou 3 idas à oficina são fáceis de conferir na ponta do lápis."),
                ("Sinal óbvio:", "se o carro volta para a oficina todo mês, você percebe na hora que algo está errado."),
            ],
            accent=C_TEAL,
            bg=C_SOFT_TEAL,
            size=11.0,
        )
        self._card(
            s, 6.75, 1.56, 6.05, 2.68,
            "No Estado de Santa Catarina (Frota SEA/SC)",
            [
                ("Escala gigante:", "ambulâncias, viaturas, caminhões, vans, ônibus e máquinas espalhados pelo Estado."),
                ("Volume diário intenso:", "são 77.867 Ordens de Serviço e 350.737 peças/serviços entre 2020 e 2026."),
                ("Rede espalhada:", "1.039 oficinas credenciadas atendendo dezenas de órgãos públicos diferentes."),
            ],
            accent=C_NAVY,
            bg=C_SOFT_BLUE,
            size=11.0,
        )

        # 4 KPIs reais da escala
        self._kpi_card(s, 0.55, 4.46, 2.90, 1.55, "7.291", "Veículos na Rede", "Carros, picapes, vans, caminhões e máquinas", accent=C_NAVY)
        self._kpi_card(s, 3.66, 4.46, 2.90, 1.55, "1.039", "Oficinas Credenciadas", "Estabelecimentos distribuídos por SC", accent=C_TEAL)
        self._kpi_card(s, 6.77, 4.46, 2.90, 1.55, "77.867", "Ordens de Serviço", "Aprox. 35 ordens por dia útil em 6 anos", accent=C_GREEN)
        self._kpi_card(s, 9.88, 4.46, 2.92, 1.55, "350.737", "Itens de Peças e MO", "Cada linha é uma peça ou hora cobrada", accent=C_AMBER)

        self._callout(
            s, 0.55, 6.18, 12.25, 0.76,
            "O DESAFIO:",
            "Quando o volume passa de 77 mil notas fiscais, nenhum ser humano consegue cruzar de cabeça o histórico de cada carro, cada oficina e cada valor ao mesmo tempo.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=10.8,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Comece conectando com o dia a dia da plateia: todo mundo sabe cuidar de um carro. Agora multiplique isso por 7.291 veículos e mais de 1.000 oficinas. Esse é o cenário real que estudamos em Santa Catarina.",
            "Escala verificada em 13/12/2026: 7.291 nós Veículo e 1.039 nós Oficina no grafo Neo4j (T1_integridade); 5.914 veículos no painel longitudinal mensal (2020–2026); 77.867 OSs agregadas de 350.737 registros de itens.",
            "P: Todos esses dados são reais? R: Sim, são dados reais de manutenção da frota do Estado de Santa Catarina (SEA/SC), tratados e anonimizados no mestrado."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 3 — PARA ONDE VAI O DINHEIRO HOJE?
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 1 · O Desafio em Linguagem Simples",
            "Para Onde Vai o Dinheiro Hoje? (Fechamento Contábil Real)",
            "Antes de falar de Inteligência Artificial, precisamos reconhecer o filtro que os servidores já fazem muito bem.",
            accent=C_NAVY,
        )

        # Barra visual proporcional do orçamento (y = 1.62 .. 2.75)
        self._textbox(s, 0.55, 1.52, 12.25, 0.30, "TOTAL ORÇADO PELAS OFICINAS (2020–2026):  R$ 198,81 MILHÕES  (100%)", size=12.0, bold=True, color=C_NAVY)
        # 69.8% = 8.55 in, 30.2% = 3.70 in (total = 12.25 in)
        b_pago = self._rect(s, 0.55, 1.90, 8.55, 0.92, C_NAVY, rounded=False)
        tfp = b_pago.text_frame
        tfp.vertical_anchor = MSO_ANCHOR.MIDDLE
        for idx_l, txt_l in enumerate(["R$ 138,76 MILHÕES  (69,8%)", "Valor efetivamente aprovado e pago às oficinas"]):
            p = tfp.paragraphs[0] if idx_l == 0 else tfp.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = txt_l
            r.font.name = FONT; r.font.size = Pt(13.0 if idx_l == 0 else 11.2); r.font.bold = (idx_l == 0); r.font.color.rgb = C_WHITE

        b_glosa = self._rect(s, 9.10, 1.90, 3.70, 0.92, C_GREEN, rounded=False)
        tfg = b_glosa.text_frame
        tfg.vertical_anchor = MSO_ANCHOR.MIDDLE
        for idx_l, txt_l in enumerate(["R$ 60,05 MILHÕES (30,2%)", "Glosas fiscais (cortes)"]):
            pg = tfg.paragraphs[0] if idx_l == 0 else tfg.add_paragraph()
            pg.alignment = PP_ALIGN.CENTER
            rg = pg.add_run()
            rg.text = txt_l
            rg.font.name = FONT; rg.font.size = Pt(12.0 if idx_l == 0 else 10.8); rg.font.bold = (idx_l == 0); rg.font.color.rgb = C_WHITE

        # 2 Cards explicativos claros
        self._card(
            s, 0.55, 3.06, 5.95, 2.86,
            "O que é a Glosa Fiscal (os R$ 60,05 milhões)?",
            [
                ("É o desconto feito na conferência:", "quando a oficina cobra acima da tabela ou inclui um serviço fora do contrato, o fiscal/sistema corta o valor."),
                ("Mérito da gestão atual:", "esses R$ 60,05 milhões são resultado do controle administrativo histórico da SEA/SC — NÃO foram economizados pela IA."),
                ("Foco item a item:", "funciona muito bem para pegar peça cara demais ou serviço não autorizado naquela nota isolada."),
            ],
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=10.8,
        )
        self._card(
            s, 6.80, 3.06, 6.00, 2.86,
            "Então, onde entra a Inteligência Artificial?",
            [
                ("Nos R$ 138,76 milhões que PASSARAM:", "mesmo com preços dentro da tabela, muitas ordens são completamente fora do normal quando vistas no conjunto."),
                ("Exemplo fácil:", "um carro de 1 ano ficar 75 dias parado custando R$ 54 mil, ou um caminhão custar R$ 165 mil num único reparo."),
                ("Parceria humano + máquina:", "a glosa fiscal checa o preço da peça; a IA enxerga o comportamento estranho da OS inteira e do histórico do veículo."),
            ],
            accent=C_AMBER,
            bg=C_SOFT_AMBER,
            size=10.8,
        )

        self._callout(
            s, 0.55, 6.14, 12.25, 0.80,
            "TRANSPARÊNCIA CIENTÍFICA:",
            "R$ 198,81M orçados = R$ 60,05M em glosas fiscais já aplicadas pela SEA/SC + R$ 138,76M liquidados. A IA chega para somar inteligência preventiva e de auditoria sobre o que o olho humano não consegue cruzar sozinho.",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Reforce a honestidade dos números: mostre que o Estado já corta 30% do que as oficinas pedem por meio das glosas fiscais. A nossa IA não vem dizer que nada funcionava — ela vem encontrar o que escapa desse filtro de tabela.",
            "Fechamento contábil exato auditado (certificado_reprodutibilidade_cientifica.json): R$ 198.806.964,49 orçados = R$ 60.047.310,67 glosas (30,20%) + R$ 138.759.653,82 liquidados (69,80%).",
            "P: Então os R$ 60 milhões foram economizados pela sua pesquisa? R: Não! Deixo isso muito claro: esses R$ 60 milhões são glosas administrativas históricas já existentes na SEA/SC. O papel da IA é achar os casos atípicos dentro do que passa sem glosa e otimizar a manutenção preventiva."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 4 — O PONTO CEGO QUE A IA REVELOU
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 1 · O Desafio em Linguagem Simples",
            "O Ponto Cego: 84,3% das Anomalias Passaram Sem Nenhuma Glosa",
            "Por que um filtro tradicional baseado só em tabela de preços deixa escapar padrões combinados fora da curva?",
            accent=C_RED,
        )

        # 3 KPIs grandes de impacto
        self._kpi_card(s, 0.55, 1.58, 3.85, 1.72, "662 OSs", "Anomalias Encontradas pela IA", "Apenas 0,85% das 77.867 ordens,\nmas somam R$ 16,58 milhões aprovados", accent=C_RED, bg=C_SOFT_RED)
        self._kpi_card(s, 4.74, 1.58, 3.85, 1.72, "558 OSs (84,3%)", "Passaram Sem Nenhuma Glosa", "Aprovadas integralmente sem corte\nfiscal tradicional no momento da OS", accent=C_AMBER, bg=C_SOFT_AMBER)
        self._kpi_card(s, 8.93, 1.58, 3.87, 1.72, "R$ 14,13 mi", "Aprovados Nessas 558 Ordens", "Volume financeiro que mereceria\nolhar prioritário antes do pagamento", accent=C_NAVY, bg=C_SOFT_BLUE)

        # Tabela visual comparando Filtro Tradicional vs Olhar da IA
        self._card(
            s, 0.55, 3.56, 5.95, 2.40,
            "O que o filtro tradicional (glosa) enxerga bem",
            [
                ("Peça acima do teto:", "corta quando o preço unitário ultrapassa a tabela de referência."),
                ("Erro burocrático:", "barra item sem autorização prévia ou código inválido."),
                ("Limite natural:", "24,4% das ordens normais têm glosa — mas se cada peça tiver preço de tabela, uma reforma de R$ 130 mil pode passar sem glosa!"),
            ],
            accent=C_TEAL,
            bg=C_WHITE,
            size=10.6,
        )
        self._card(
            s, 6.80, 3.56, 6.00, 2.40,
            "O que a IA (Detector de Anomalias) enxerga junto",
            [
                ("Combinação fora do padrão:", "cruza valor total + tempo na oficina + quantidade de itens + horas de MO + idade + km."),
                ("Inconsistências ocultas:", "pega carro novo com conta de caminhão, ou máquina de 16 anos marcando 10 km."),
                ("Fila curta e acionável:", "em vez de revisar 77.867 notas, o auditor recebe os 0,85% mais fora da curva primeiro."),
            ],
            accent=C_RED,
            bg=C_WHITE,
            size=10.6,
        )

        self._callout(
            s, 0.55, 6.14, 12.25, 0.80,
            "CONCEITO-CHAVE:",
            "Filtro de glosa e IA não competem — eles se completam! Um olha o preço de cada peça; o outro olha se a história inteira daquela Ordem de Serviço faz sentido.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=10.8,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Este é o slide que faz a chave virar na cabeça de qualquer gestor: 84,3% das 662 ordens mais atípicas da base passaram sem um único real de glosa, somando R$ 14,13 milhões. Por quê? Porque cada peça isolada podia estar no preço de tabela, mas o conjunto inteiro era anormal.",
            "Dados extraídos diretamente de os_anomalias_detectadas.parquet: teve_glosa=1 em 18.816/77.205 normais (24,4%) vs. 104/662 anômalas (15,7%). As 558 anômalas com teve_glosa=0 somam R$ 14.132.661,81 aprovados; as 104 com glosa somam R$ 2.449.261,26 aprovados e R$ 527.883,91 em glosas.",
            "P: Por que a taxa de glosa é menor nas anomalias (15,7%) do que nas normais (24,4%)? R: Isso demonstra ortogonalidade (complementaridade): a glosa captura desvios de preço unitário frequentes em OSs rotineiras, enquanto o Isolation Forest captura desvios multivariados estruturais (custo extremo, duração extrema, excesso de itens, inconsistência de hodômetro)."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 5 — COMO A IA ENCONTRA A AGULHA NO PALHEIRO (ANALOGIA)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 2 · Como a IA Funciona (Sem Jargão)",
            "Como a IA Encontra a Agulha no Palheiro? (Em 4 Passos Simples)",
            "A técnica chama-se 'Floresta de Isolamento' (Isolation Forest) — e a ideia por trás dela é muito intuitiva.",
            accent=C_GREEN,
        )

        # Analogia visual no topo
        self._callout(
            s, 0.55, 1.52, 12.25, 0.92,
            "ANALOGIA DO DIA A DIA:",
            "Imagine uma sala com 1.000 notas de oficina espalhadas na mesa. Se você fizer perguntas aleatórias para separar as notas ('Custou mais de R$ 50 mil?', 'Ficou mais de 60 dias parado?'), as notas comuns ficam misturadas no bolo — já as notas muito estranhas ficam SOZINHAS logo nas primeiras perguntas!",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=10.8,
        )

        # 4 Passos em cards horizontais (y = 2.66 .. 5.88)
        passos = [
            ("PASSO 1", "Olha 6 pistas juntas", C_NAVY,
             "Para cada Ordem de Serviço, a IA observa ao mesmo tempo:\n\n• Valor aprovado e orçado\n• Dias parado na oficina\n• Quantidade de itens\n• Horas de mão de obra\n• Idade do veículo\n• Quilometragem registrada"),
            ("PASSO 2", "Isola quem foge do bando", C_BLUE,
             "O algoritmo cria centenas de árvores de perguntas simples.\n\nQuem se comporta como a maioria precisa de muitas perguntas para ser separado.\n\nQuem foge do padrão é isolado em pouquíssimos cortes!"),
            ("PASSO 3", "Testa 50 vezes para ter certeza", C_TEAL,
             "Não confiamos em um único sorteio.\n\nRepetimos o processo 50 vezes com sementes diferentes e medimos se a IA aponta sempre as mesmas ordens.\n\nConsistência atingida: 80,6% (estabilidade certificada!)."),
            ("PASSO 4", "Entrega uma fila curta ao auditor", C_RED,
             "De 77.867 Ordens de Serviço, o sistema separa apenas as 662 mais fora da curva (0,85%).\n\nResultado: em vez de procurar no escuro, o gestor começa pelo topo da lista de prioridade."),
        ]
        pw = 2.92
        pgap = 0.19
        for i, (tag, tit, col, corpo) in enumerate(passos):
            px = 0.55 + i * (pw + pgap)
            self._rect(s, px, 2.66, pw, 3.24, C_WHITE, border_rgb=col, border_pt=1.0, rounded=True)
            self._rect(s, px, 2.66, pw, 0.44, col)
            self._textbox(s, px + 0.10, 2.70, pw - 0.20, 0.36, f"{tag} · {tit}", size=10.2, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, px + 0.14, 3.20, pw - 0.28, 2.60, corpo, size=10.2, color=C_TEXT)

        self._callout(
            s, 0.55, 6.12, 12.25, 0.80,
            "POR QUE ESSA TÉCNICA É IDEAL PARA SETOR PÚBLICO?",
            "Não precisa de uma lista prévia de 'fraudes confirmadas' para funcionar (aprendizado não supervisionado) — ela aprende o que é normal na própria frota e aponta o que destoa.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=10.6,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Explique o Isolation Forest com a metáfora da sala cheia de notas: quem é diferente fica sozinho muito rápido. Qualquer pessoa, de qualquer área, entende isso em 20 segundos.",
            "Isolation Forest (Liu et al., 2008), contaminação calibrada em ν = 0,0085 (0,85% = 662 OSs), estabilidade média Jaccard = 0,8055 ao longo de 50 sementes aleatórias (critério ≥ 0,80 certificado em relatorio_deteccao_anomalias.json).",
            "P: Por que escolheram 0,85% (662 OSs) e não 5%? R: Testamos vários limiares (0,5%, 0,85%, 1%, 2%). Em 0,5% a estabilidade caía para 78,8% (< 80%). Em 0,85% alcançamos estabilidade certificada (> 80%) mantendo uma fila enxuta e humanamente auditável."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 6 — RAIO-X: ORDEM NORMAL VS ANÔMALA (GRÁFICO 1)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 2 · Como a IA Funciona (Sem Jargão)",
            "Raio-X Visual: A Diferença Entre Uma Ordem Normal e Uma Anômala",
            "Veja como os números saltam aos olhos quando comparamos as 77.205 ordens comuns com as 662 separadas pela IA.",
            accent=C_RED,
        )
        self._fit_image(s, FIG_DIR / "fig_didatica_normal_vs_anomala.png", 0.55, 1.52, 12.25, 4.46)
        self._callout(
            s, 0.55, 6.12, 12.25, 0.82,
            "COMO LER ESTE GRÁFICO:",
            "Uma ordem normal típica custa R$ 728, leva 4,8 dias, tem 4,4 itens e 3 horas de mão de obra. Já uma ordem anômala típica custa R$ 21.518 (~30× mais), fica quase 1 mês parada (29,1 dias), acumula 18,9 itens e 42,1 horas faturadas!",
            bg=C_SOFT_RED, accent=C_RED, size=10.6,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Deixe o público absorver os quatro selos vermelhos por 5 segundos: 30 vezes mais cara, 6 vezes mais tempo parada, 4 vezes mais itens e 14 vezes mais horas de mão de obra. Isso prova visualmente que a IA não está pegando 'ruído aleatório'.",
            "Valores exatos de os_anomalias_detectadas.parquet: Mediana aprovada Normal R$ 728,00 vs Anômala R$ 21.518,32 (29,56×); Média aprovada R$ 1.582,51 vs R$ 25.048,22 (15,83×); Mediana duração 4,84 dias vs 29,05 dias (6,0×); Média itens 4,38 vs 18,89 (4,31×); Mediana MO 3,0 h vs 42,08 h (14,03×).",
            "P: Por que usar mediana no valor e no tempo? R: Porque na vida real alguns valores extremos puxam a média para cima. A mediana mostra exatamente o 'caso do meio' — o que é típico em cada grupo."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 7 — OS 6 SINAIS CONCRETOS (GRÁFICO 2)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 2 · Como a IA Funciona (Sem Jargão)",
            "Quais Problemas Concretos Aparecem Dentro das 662 Anomalias?",
            "Quando abrimos a caixa das 662 ordens sinalizadas, aparecem 6 padrões bem claros no dia a dia da oficina.",
            accent=C_AMBER,
        )
        self._fit_image(s, FIG_DIR / "fig_didatica_tipos_anomalias.png", 0.55, 1.52, 8.20, 4.55)
        self._card(
            s, 8.95, 1.52, 3.85, 4.55,
            "O que esses 6 sinais significam?",
            [
                ("Quase metade (324 OSs)", "ficou mais de 30 dias parada na oficina — serviço público desfalcado!"),
                ("Frota envelhecida (168 OSs):", "veículos com mais de 15 anos gerando contas pesadas de manutenção."),
                ("Mão de obra extrema (131 OSs):", "acima de 100 horas cobradas em uma única ordem (até 1.233 horas!)."),
                ("Cadastros quebrados (30 OSs):", "veículos antigos marcando 10 km ou menos no hodômetro — erro que cega a gestão."),
            ],
            accent=C_NAVY,
            bg=C_WHITE,
            size=10.3,
        )
        self._callout(
            s, 0.55, 6.20, 12.25, 0.74,
            "DETALHE IMPORTANTE:",
            "Os 6 sinais se combinam: um mesmo carro antigo pode ficar 90 dias na oficina, acumular 63 itens e custar R$ 165 mil — acendendo vários alertas ao mesmo tempo.",
            bg=C_SOFT_AMBER, accent=C_AMBER, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Mostre que os alertas da IA não são números abstratos: quase metade das anomalias envolve veículos parados por mais de 1 mês na oficina, um quarto envolve carros com mais de 15 anos, e 30 casos têm hodômetro travado em menos de 10 km.",
            "Contagens exatas sobre N=662 anomalias (os_anomalias_detectadas.parquet): >30 dias = 324 (48,9%); idade >15 anos = 168 (25,4%); >100h MO = 131 (19,8%); >30 itens = 122 (18,4%); aprovado >R$50k = 36 (5,4%); km<=10 e idade>=5 = 30 (4,5%).",
            "P: 1.233 horas de mão de obra numa única OS não é erro de digitação? R: Pode muito bem ser erro de lançamento ou agrupamento indevido! E justamente por isso a IA é valiosa: ela aponta o registro distorcido para correção antes de contaminar contratos e pagamentos."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 8 — QUAIS VEÍCULOS MAIS ACENDEM ALERTA? (GRÁFICO 3)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 2 · Como a IA Funciona (Sem Jargão)",
            "Onde Estão as 662 Anomalias? Distribuição por Tipo de Veículo",
            "Não são só caminhões caros: carros de passeio e picapes lideram tanto em quantidade quanto em dinheiro envolvido.",
            accent=C_NAVY,
        )
        self._fit_image(s, FIG_DIR / "fig_didatica_anomalias_por_familia.png", 0.55, 1.52, 8.20, 4.55)
        self._card(
            s, 8.95, 1.52, 3.85, 4.55,
            "Três lições rápidas para o gestor",
            [
                ("Carros leves no topo:", "172 alertas e R$ 3,84 milhões aprovados — carros de uso diário sofrem alto desgaste e sinistros."),
                ("Picapes e Caminhões:", "juntos somam 226 alertas e R$ 6,03 milhões — peças caras exigem conferência redobrada."),
                ("Máquinas/Equipamentos:", "só 54 alertas, mas R$ 1,85 milhão (média de R$ 34 mil por alerta — alto valor unitário!)."),
            ],
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=10.4,
        )
        self._callout(
            s, 0.55, 6.20, 12.25, 0.74,
            "RESUMO FINANCEIRO DAS ANOMALIAS:",
            "As 662 ordens fora da curva representam apenas 0,85% das ordens, mas concentram R$ 16,58 milhões aprovados — quase 12% de todo o dinheiro pago em manutenção no período!",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Chame atenção para o número da caixa azul no rodapé: menos de 1% das ordens (0,85%) concentra quase 12% de todo o dinheiro liquidado na frota (R$ 16,58 milhões de R$ 138,76 milhões). Isso é eficiência máxima de auditoria.",
            "R$ 16.581.923,07 / R$ 138.759.653,82 = 11,95% do valor total liquidado concentrado em 0,85% das OSs. Top 4 famílias: Leve (172 / R$ 3,84M), Pickup Leve (120 / R$ 3,32M), Caminhão (106 / R$ 2,70M), Van (97 / R$ 2,30M).",
            "P: Carros leves aparecem mais porque quebram mais ou porque existem mais carros leves na frota? R: Os dois fatores atuam: carros leves são a maior parcela da frota, e quando sofrem sinistro grave ou ficam 90 dias parados, o custo destoa drasticamente do padrão de R$ 728."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 9 — REGRA DE OURO: ANOMALIA ≠ FRAUDE
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 2 · Como a IA Funciona (Sem Jargão)",
            "Regra de Ouro: Anomalia NÃO Significa Fraude Automática!",
            "Antes de abrir os 6 casos reais, é essencial entender o que um alerta da IA pode significar na prática.",
            accent=C_GREEN,
        )

        # 3 Colunas grandes de interpretação responsável
        self._card(
            s, 0.55, 1.62, 3.92, 4.18,
            "1. Pode ser um caso LEGÍTIMO",
            [
                ("O que é:", "um evento raro, mas real e devidamente autorizado."),
                ("Exemplos:", "colisão grave com laudo de sinistro, retífica completa de motor de caminhão essencial, peça importada que demorou a chegar."),
                ("O que o gestor faz:", "confere o laudo, confirma que está regular e arquiva com transparência."),
            ],
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=10.8,
        )
        self._card(
            s, 4.71, 1.62, 3.92, 4.18,
            "2. Pode ser ERRO DE CADASTRO",
            [
                ("O que é:", "falha de digitação, sensor quebrado ou data lançada fora de ordem no sistema."),
                ("Exemplos:", "hodômetro travado em 10 km num trator de 16 anos; 201 horas lançadas num serviço com data de entrada e saída no mesmo minuto."),
                ("O que o gestor faz:", "corrige a base e melhora o controle para não distorcer futuras decisões."),
            ],
            accent=C_AMBER,
            bg=C_SOFT_AMBER,
            size=10.8,
        )
        self._card(
            s, 8.87, 1.62, 3.93, 4.18,
            "3. Pode ser GASTO ANTIECONÔMICO",
            [
                ("O que é:", "reparo caro demais para a idade do bem, demora abusiva ou cobrança excessiva."),
                ("Exemplos:", "gastar R$ 78 mil numa picape com 919 mil km, ou deixar um carro público preso 3 meses na oficina sem justificativa."),
                ("O que o gestor faz:", "bloqueia o pagamento, aciona garantia/seguro ou encaminha o bem para leilão."),
            ],
            accent=C_RED,
            bg=C_SOFT_RED,
            size=10.8,
        )

        self._callout(
            s, 0.55, 6.06, 12.25, 0.88,
            "PRINCÍPIO ÉTICO DA PESQUISA:",
            "A Inteligência Artificial é uma LANTERNA que aponta onde olhar primeiro — ela nunca condena nem pune ninguém sozinha. A decisão final pertence sempre ao servidor público!",
            bg=C_NAVY, accent=C_GOLD, size=11.0,
        )
        # Ajustar cor do texto dentro do callout escuro
        for sh in s.shapes:
            if sh.has_text_frame and "PRINCÍPIO ÉTICO" in sh.text_frame.text:
                for p in sh.text_frame.paragraphs:
                    for idx_r, r in enumerate(p.runs):
                        r.font.color.rgb = C_GOLD if idx_r == 0 else C_WHITE

        self._footer(s)
        self._notes(s, format_notes(
            "Faça uma pausa enfática aqui! Esta é a mensagem de maturidade mais importante para qualquer público (técnico ou leigo): anomalia significa 'fora do comum', não 'crime'. Mostrar os 3 caminhos possíveis gera confiança imediata na ferramenta.",
            "Alinhado à literatura de auditoria assistida por IA (XAI em Governança Pública) e ao Guia de Uso de IA da UDESC (2025): modelo atua como sistema de triagem e apoio à decisão (human-in-the-loop), mitigando risco de falsos positivos acusatórios.",
            "P: E se a IA der um falso alarme? R: Por isso chamamos de triagem prioritária. Se um caso legítimo (como um sinistro documentado) acender o alerta, o auditor vê o laudo em 2 minutos e fecha o caso — o custo de checar é mínimo perto do ganho de pegar desperdícios."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 10 — ÍNDICE VISUAL DOS 6 CASOS REAIS (ATO 3)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 3 · 6 Casos Reais Encontrados e Explicados",
            "Agora Vamos Ver na Prática: 6 Casos Reais da Frota de SC",
            "Todos os casos abaixo são reais da base SEA/SC, com placas e oficinas ocultadas (LGPD). Vamos abrir cada um!",
            accent=C_RED,
        )

        casos_resumo = [
            ("CASO 1", "O Megarreparo de 90 Dias", "Caminhão (#b21ebf) · 13 anos", "R$ 165.000 aprovados · 63 itens · 350,6 h MO", C_RED),
            ("CASO 2", "O Carro Novo com Conta de Caminhão", "Carro Leve (#7c5af2) · 1 ano / 4.090 km", "R$ 54.328 aprovados · 75,8 dias · Sem glosa", C_AMBER),
            ("CASO 3", "A Trava Fiscal que Salvou R$ 78 Mil", "Picape Leve (#8e44e2) · 919.004 km", "R$ 78.208 orçados → R$ 0 pago (BLOQUEADA)", C_GREEN),
            ("CASO 4", "O Hodômetro Travado no Reparo de R$ 130 Mil", "Equipamento (#0c3e24) · 16 anos / 10 km", "R$ 129.999 aprovados · 201 h MO em < 1h", C_PURPLE),
            ("CASO 5", "O Ônibus dos 86 Itens na Mesma Nota", "Ônibus (#605e3e) · 16 anos / 532 mil km", "86 itens diferentes (20× a média) · R$ 46.536", C_NAVY),
            ("CASO 6", "Os Carros Presos 3 Meses na Oficina", "Carros Leves (#8d1f44 e #58b691) · 3–4 anos", "90 dias parados cada · Até 229,5 h MO", C_BLUE),
        ]
        bw = 3.92
        bh = 2.02
        bgap_x = 0.24
        bgap_y = 0.24
        for idx, (tag, tit, sub, met, col) in enumerate(casos_resumo):
            row = idx // 3
            col_i = idx % 3
            bx = 0.55 + col_i * (bw + bgap_x)
            by = 1.60 + row * (bh + bgap_y)
            self._rect(s, bx, by, bw, bh, C_WHITE, border_rgb=col, border_pt=1.2, rounded=True)
            self._rect(s, bx, by, bw, 0.36, col)
            self._textbox(s, bx + 0.12, by + 0.03, bw - 0.24, 0.30, tag, size=9.8, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, bx + 0.14, by + 0.44, bw - 0.28, 0.56, tit, size=12.0, bold=True, color=C_NAVY)
            self._textbox(s, bx + 0.14, by + 1.04, bw - 0.28, 0.34, sub, size=9.8, bold=True, color=C_MUTED)
            self._textbox(s, bx + 0.14, by + 1.42, bw - 0.28, 0.52, met, size=10.0, bold=True, color=col)

        self._callout(
            s, 0.55, 6.14, 12.25, 0.80,
            "PROTEÇÃO DE DADOS (LGPD):",
            "Os códigos como #b21ebf substituem as placas reais. Nenhuma pessoa, motorista ou oficina é exposta — o objetivo é demonstrar como a inteligência de dados melhora a gestão pública.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Apresente o 'cardápio' dos 6 casos reais que vamos percorrer agora. Cada um ilustra um tipo diferente de problema que acontece na vida real de qualquer frota pública: custo extremo, carro novo sinistrado, trava de carro velho, erro de cadastro, excesso de itens e demora na oficina.",
            "Todos os 6 casos foram extraídos diretamente de dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet (flag_anomalia == 1) com pseudonimização SHA-256 de 12 hexadecimais (veiculo_id).",
            "P: Esses casos foram escolhidos a dedo ou apareceram no topo da IA? R: Todos têm scores de anomalia extremamente negativos (entre -0,68 e -0,83), figurando no topo real dos alertas do Isolation Forest."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 11 — CASO 1: O MEGARREPARO DE 90 DIAS
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=1,
            apelido='"O Megarreparo de 90 Dias"',
            veiculo_tag="Veículo #b21ebf · Caminhão (Cargo) · 13 anos de uso · 71.053 km · Manutenção Corretiva (COBRADA)",
            kpis=[
                ("R$ 165.000", "Aprovados nesta única OS\n(226× a mediana normal!)", C_RED),
                ("90 dias", "Tempo parado na oficina\n(3 meses fora de operação)", C_AMBER),
                ("63 itens", "Peças e serviços lançados\n(14× a média normal)", C_NAVY),
                ("350,6 horas", "De mão de obra faturada\n(~44 dias úteis de 1 mecânico)", C_PURPLE),
            ],
            aconteceu=[
                ("Orçamento original:", "R$ 172.370,00 pedidos pela oficina para manutenção corretiva."),
                ("Glosa pequena:", "houve corte de R$ 7.370,00 (apenas 4,3%), aprovando R$ 165.000,00."),
                ("Tempo máximo:", "o caminhão ficou 90 dias parado — o teto de duração observado na base."),
            ],
            porque_alerta=[
                ("Valor extremo:", "é a Ordem de Serviço mais cara de toda a base analisada (score -0,828)."),
                ("Quatro sinais juntos:", "valor + tempo parado + 63 itens + 350,6 h de mão de obra fogem totalmente da curva."),
                ("Risco econômico:", "um único conserto desse porte pode se aproximar do valor de mercado de um caminhão de 13 anos!"),
            ],
            acao_gestor=[
                ("Conta de conserto vs. troca:", "comparar R$ 165 mil com o valor FIPE/patrimonial do caminhão antes de aprovar."),
                ("Verificar se houve sinistro:", "se foi acidente grave, apurar cobertura de seguro ou responsabilidade."),
                ("Avaliar desfazimento:", "em veículos com >13 anos, vale mais reformar tudo ou leiloar e renovar?"),
            ],
            licao_ouro="Quando um único conserto custa 226 vezes a média normal e trava o caminhão por 3 meses, o gestor precisa parar e perguntar: compensa consertar ou substituir?",
            notes_text=format_notes(
                "Conte este caso como uma história: um caminhão de 13 anos entra na oficina, fica 3 meses parado, junta 63 itens e 350 horas de mecânico e sai com uma conta de R$ 165 mil. O fiscal até deu um pequeno desconto de R$ 7 mil, mas a grande pergunta não era se um parafuso estava caro — era se fazia sentido gastar R$ 165 mil num caminhão de 13 anos!",
                "Registro exato: veiculo_id=b21ebf390c22, ds_familia=CAMINHAO, idade=13 anos, km=71.053, qtd_itens=63, qtd_horas_mo=350,6 h, duracao=90,0 dias, vl_orcado=R$ 172.370,00, vl_aprovado=R$ 165.000,00, vl_glosa=R$ 7.370,00, score=-0,8280.",
                "P: Pode ser um caminhão especializado caro (ex.: guindaste/bombeiro) onde R$ 165 mil faz sentido? R: Exatamente! Por isso a IA não proíbe o reparo — ela dispara uma revisão gerencial obrigatória antes do pagamento."
            ),
            accent=C_RED,
        )

        # ---------------------------------------------------------------------
        # SLIDE 12 — CASO 2: O CARRO NOVO COM CONTA DE CAMINHÃO
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=2,
            apelido='"O Carro Novo com Conta de Caminhão"',
            veiculo_tag="Veículo #7c5af2 · Carro Leve · Apenas 1 ano de uso e 4.090 km rodados · Corretiva (COBRADA)",
            kpis=[
                ("R$ 54.328", "Aprovados SEM glosa!\n(75× a mediana normal)", C_RED),
                ("1 ano / 4.090 km", "Carro praticamente zero km\n(ainda na faixa de garantia)", C_AMBER),
                ("75,8 dias", "Parado na oficina\n(2 meses e meio sem uso)", C_NAVY),
                ("114 horas", "De mão de obra + 34 itens\n(padrão de colisão grave)", C_PURPLE),
            ],
            aconteceu=[
                ("Carro seminovo:", "veículo de passeio com apenas 1 ano de fabricação e 4.090 km no hodômetro."),
                ("Conta pesada:", "R$ 54.328,50 orçados e aprovados integralmente — R$ 0,00 de glosa fiscal."),
                ("Longa espera:", "ficou 75,8 dias na oficina acumulando 34 itens e 114 horas de serviço."),
            ],
            porque_alerta=[
                ("Contradição óbvia:", "carros de 1 ano e 4 mil km costumam fazer revisão de R$ 500–800, nunca reparo de R$ 54 mil!"),
                ("Passou sem glosa:", "como as peças seguiam tabela, o filtro comum não barrou (score -0,824)."),
                ("Sinal clássico de sinistro:", "grande volume de peças + mais de 100h de MO em carro novo aponta acidente ou defeito grave."),
            ],
            acao_gestor=[
                ("Acionar garantia ou seguro:", "se foi defeito mecânico, a montadora deveria cobrir; se foi batida, há seguro ou terceiro culpado?"),
                ("Evitar perda total disfarçada:", "consertar um carro leve gastando grande fração do valor dele exige laudo de viabilidade."),
                ("Cobrar agilidade:", "75 dias parado gera custo indireto de falta de veículo na ponta."),
            ],
            licao_ouro="Um carro quase zero km com conta de R$ 54 mil e zero glosa é o exemplo perfeito do que a IA pesca: alerta imediato para checar garantia, seguro ou ressarcimento!",
            notes_text=format_notes(
                "Pergunte à plateia: se o seu carro novo, com 4 mil km rodados, chegasse com um orçamento de R$ 54 mil, você pagaria sem perguntar nada? Claro que não! Você ia perguntar se era garantia de fábrica ou seguro de batida. A IA faz exatamente essa pergunta automaticamente.",
                "Registro exato: veiculo_id=7c5af2ecee4d, ds_familia=LEVE, idade=1 ano, km=4.090, qtd_itens=34, qtd_horas_mo=114,0 h, duracao=75,8 dias, vl_orcado=R$ 54.328,50, vl_aprovado=R$ 54.328,50, vl_glosa=R$ 0,00, score=-0,8241.",
                "P: Como saber se foi acidente de trânsito? R: O sistema dispara a pergunta justamente para o gestor cruzar a OS com o Boletim de Ocorrência e o contrato de seguro — fechando a brecha de o Estado pagar sozinho por dano causado por terceiros."
            ),
            accent=C_AMBER,
        )

        # ---------------------------------------------------------------------
        # SLIDE 13 — CASO 3: A TRAVA FISCAL QUE SALVOU R$ 78 MIL
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=3,
            apelido='"A Trava Fiscal que Salvou R$ 78 Mil"',
            veiculo_tag="Veículo #8e44e2 · Picape Leve · 7 anos de uso · 919.004 km rodados · Status: BLOQUEADA",
            kpis=[
                ("R$ 78.208", "Valor orçado pela oficina\n(107× a mediana normal)", C_AMBER),
                ("R$ 0,00", "Valor pago pelo Estado!\n(100% bloqueado/glosado)", C_GREEN),
                ("919.004 km", "Quilometragem acumulada\n(quase 1 milhão de km!)", C_RED),
                ("33 itens / 97 h", "Reforma pesada em veículo\nno fim da vida útil", C_NAVY),
            ],
            aconteceu=[
                ("Veículo ultra-rodado:", "uma picape com 919 mil km — equivalente a 23 voltas ao redor da Terra!"),
                ("Orçamento altíssimo:", "oficina apresentou orçamento de R$ 78.207,73 com 33 itens e 97,1 horas de MO."),
                ("Final feliz:", "a ordem foi BLOQUEADA integralmente (glosa de 100%) em apenas 1 dia."),
            ],
            porque_alerta=[
                ("Validação perfeita:", "a IA também marcou esta ordem como anomalia (score -0,678) sem nem precisar saber que foi bloqueada!"),
                ("Gasto antieconômico claro:", "colocar R$ 78 mil numa picape perto de 1 milhão de km destrói valor público."),
                ("Prova de acerto do modelo:", "mostra que o detector da IA pensa como um auditor experiente."),
            ],
            acao_gestor=[
                ("Replicar o acerto em escala:", "neste caso o fiscal pegou a tempo — a IA garante que nenhum caso parecido passe batido no meio da correria."),
                ("Regra automática de leilão:", "veículos acima de certo limite de km e gasto acumulado entram automaticamente na fila de renovação."),
                ("Economia preventiva:", "evita gastar o preço de um carro seminovo num veículo esgotado."),
            ],
            licao_ouro="Aqui a gestão acertou em cheio barrando R$ 78 mil — e a IA confirmou o mesmo alerta automaticamente, provando que pode blindar o Estado em todos os casos parecidos!",
            notes_text=format_notes(
                "Este slide é ótimo porque valoriza o trabalho dos servidores da SEA/SC! Mostre que nesse caso a fiscalização bloqueou 100% do orçamento de R$ 78 mil numa picape de 919 mil km. E a nossa IA, olhando só os números, acendeu o mesmo alarme — provando que ela 'pensa' alinhada ao bom senso do auditor.",
                "Registro exato: veiculo_id=8e44e2422ab8, ds_familia=PICKUP LEVE, idade=7 anos, km=919.004, qtd_itens=33, qtd_horas_mo=97,1 h, duracao=1,0 dia, vl_orcado=R$ 78.207,73, vl_aprovado=R$ 0,00, vl_glosa=R$ 78.207,73, status=BLOQUEADAS, score=-0,6777.",
                "P: 919.004 km é real ou pode ser erro de digitação de hodômetro? R: Excelente ponto! Seja real (veículo esgotado) ou erro de digitação (ex.: digitou um zero a mais), ambos justificam bloquear o pagamento de R$ 78 mil até conferência física!"
            ),
            accent=C_GREEN,
        )

        # ---------------------------------------------------------------------
        # SLIDE 14 — CASO 4: O HODÔMETRO TRAVADO NO REPARO DE R$ 130 MIL
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=4,
            apelido='"O Hodômetro Travado no Reparo de R$ 130 Mil"',
            veiculo_tag="Veículo #0c3e24 · Equipamento Pesado · 16 anos de uso · 10 km registrados · Corretiva (COBRADA)",
            kpis=[
                ("R$ 129.999", "Aprovados SEM glosa!\n(178× a mediana normal)", C_RED),
                ("16 anos / 10 km", "Hodômetro travado/zerado\n(impossível em 16 anos!)", C_PURPLE),
                ("201 horas MO", "Faturadas no sistema\n(~25 dias de trabalho)", C_AMBER),
                ("< 1 hora", "Duração registrada entre\nabertura e conclusão da OS!", C_NAVY),
            ],
            aconteceu=[
                ("Dupla contradição no cadastro:", "máquina de 16 anos registrada com apenas 10 km no hodômetro."),
                ("Tempo impossível no relógio:", "201 horas de mecânico cobradas numa OS aberta e fechada praticamente no mesmo horário (0,0 dias)."),
                ("Valor alto sem glosa:", "R$ 129.999,04 aprovados integralmente na OS corretiva."),
            ],
            porque_alerta=[
                ("Incoerência entre campos:", "a IA cruza idade × km × horas × datas e percebe na hora que os números não batem (score -0,789)."),
                ("Não é caso isolado:", "encontramos 30 ordens anômalas com hodômetro ≤ 10 km em veículos com 5 anos ou mais!"),
                ("Cegueira gerencial:", "se o sistema aceita 201h em 0 dias, o gestor perde o controle real de prazo e uso da máquina."),
            ],
            acao_gestor=[
                ("Trava de validação no sistema:", "impedir fechamento de OS de alto valor sem foto do horímetro/hodômetro e datas reais de entrada/saída."),
                ("Conferência documental:", "checar se a OS foi lançada retroativamente 'de uma vez só' após o serviço já ter terminado."),
                ("Auditoria física:", "em reparos acima de R$ 100 mil, exigir laudo fotográfico antes e depois."),
            ],
            licao_ouro="Mesmo quando o serviço foi feito de verdade, lançar 201 horas em 0 dias com hodômetro de 10 km cega a auditoria. A IA pega esses furos de registro na hora!",
            notes_text=format_notes(
                "Esse caso é sensacional para explicar para leigos que anomalia também revela falhas de processo! Como alguém executa 201 horas de mão de obra em menos de 1 hora de relógio numa máquina de 16 anos que marca 10 km? Provavelmente lançaram a OS retroativamente tudo junto — e isso impede o Estado de auditar prazo e desgaste.",
                "Registro exato: veiculo_id=0c3e24a9d80c, ds_familia=EQUIPAMENTO, idade=16 anos, km=10, qtd_itens=16, qtd_horas_mo=201,0 h, duracao=0,0 dias, vl_orcado=R$ 129.999,04, vl_aprovado=R$ 129.999,04, vl_glosa=R$ 0,00, score=-0,7891.",
                "P: Em máquinas pesadas (tipo retroescavadeira) não se usa horímetro em vez de hodômetro? R: Perfeito! Muitas vezes o sistema força um campo 'km' que ninguém preenche direito (colocam '10'). Isso mostra uma melhoria imediata de software: criar campo específico de horímetro obrigatório para máquinas!"
            ),
            accent=C_PURPLE,
        )

        # ---------------------------------------------------------------------
        # SLIDE 15 — CASO 5: O ÔNIBUS DOS 86 ITENS NA MESMA NOTA
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=5,
            apelido='"O Ônibus dos 86 Itens na Mesma Nota"',
            veiculo_tag="Veículo #605e3e · Ônibus · 16 anos de uso · 532.067 km rodados · Corretiva (COBRADA)",
            kpis=[
                ("86 itens", "Peças e serviços numa só OS\n(Recorde! 20× a média normal)", C_NAVY),
                ("R$ 46.536", "Aprovados SEM glosa!\n(64× a mediana normal)", C_RED),
                ("532.067 km", "Meio milhão de km rodados\n(16 anos de operação)", C_AMBER),
                ("12,1 dias", "Execução rápida de 86 itens\n(38,9 h de mão de obra)", C_TEAL),
            ],
            aconteceu=[
                ("Recordista de itens:", "enquanto uma OS normal tem 4,4 itens em média, esta acumulou 86 linhas diferentes de peças e serviços."),
                ("Reforma 'pacotão':", "tudo lançado como manutenção CORRETIVA de uma só vez num ônibus de 16 anos."),
                ("Aprovação integral:", "R$ 46.535,57 aprovados sem nenhuma glosa registrada."),
            ],
            porque_alerta=[
                ("Volume extremo de itens:", "é a OS com maior número de itens dentre todas as 662 anomalias (score -0,816)."),
                ("Sinal de manutenção acumulada:", "deixar um ônibus chegar a precisar de 86 intervenções simultâneas mostra ausência de preventiva planejada."),
                ("Risco de duplicidade:", "listas gigantes de 80+ itens são difíceis de conferir linha a linha a olho nu — fáceis para escapar cobrança repetida."),
            ],
            acao_gestor=[
                ("Revisar lista de peças:", "verificar se há itens duplicados, consumíveis genéricos inflados ou serviços que já estavam em garantia."),
                ("Planejar preventiva:", "trocar o modelo 'deixa acumular 86 defeitos' por revisões menores programadas — mais seguras para passageiros!"),
                ("Avaliar ciclo de vida:", "ônibus com 16 anos e 532 mil km precisa de plano de substituição."),
            ],
            licao_ouro="Uma nota fiscal com 86 itens diferentes é um convite para o erro humano passar despercebido — e um alerta de que o veículo rodou sem manutenção preventiva em dia.",
            notes_text=format_notes(
                "Imagine conferir manualmente uma nota de oficina com 86 peças e serviços diferentes em poucos minutos. Fica quase impossível! Além do risco financeiro, um ônibus de 16 anos precisando de 86 reparos ao mesmo tempo levanta uma questão de segurança dos passageiros.",
                "Registro exato: veiculo_id=605e3e866ed3, ds_familia=ONIBUS, idade=16 anos, km=532.067, qtd_itens=86 (máximo das anomalias), qtd_horas_mo=38,9 h, duracao=12,1 dias, vl_orcado=R$ 46.535,57, vl_aprovado=R$ 46.535,57, vl_glosa=R$ 0,00, score=-0,8161.",
                "P: 86 itens em 38,9 horas dá menos de meia hora por item — isso é possível? R: Muitos itens são peças pequenas (parafusos, juntas, lâmpadas, mangueiras) trocadas no mesmo conjunto. Mas a alta densidade de itens exige conferência para garantir que não houve cobrança duplicada de mão de obra."
            ),
            accent=C_NAVY,
        )

        # ---------------------------------------------------------------------
        # SLIDE 16 — CASO 6: OS CARROS PRESOS 3 MESES NA OFICINA
        # ---------------------------------------------------------------------
        self.add_case_slide(
            caso_num=6,
            apelido='"Os Carros Presos 3 Meses na Oficina"',
            veiculo_tag="Veículos #8d1f44 (3 anos, 100 mil km) e #58b691 (4 anos, 200 mil km) · Carros Leves (COBRADAS)",
            kpis=[
                ("90 dias", "Cada carro parado na oficina\n(18× a mediana de 4,8 dias!)", C_RED),
                ("R$ 29.079", "Aprovados no Veículo #8d1f44\n(25 itens · 0% glosa)", C_AMBER),
                ("R$ 21.167", "Aprovados no Veículo #58b691\n(31 itens · 229,5 h de MO!)", C_NAVY),
                ("324 casos", "No total ficaram > 30 dias\nparados na frota estadual", C_BLUE),
            ],
            aconteceu=[
                ("Carros relativamente novos:", "dois veículos de passeio com apenas 3 e 4 anos de uso — deveriam estar rodando a serviço do cidadão."),
                ("Trimestre perdido:", "ambos ficaram exatamente 90 dias indisponíveis na oficina, com contas de R$ 29 mil e R$ 21 mil sem glosa."),
                ("Divergência de horas:", "enquanto um teve 25,5 horas de MO, o outro somou 229,5 horas — quase 10× mais horas para o mesmo prazo!"),
            ],
            porque_alerta=[
                ("Custo invisível no bolso:", "o prejuízo não é só a nota fiscal — é a equipe pública (saúde, fiscalização, polícia) sem viatura por 3 meses!"),
                ("Padrão recorrente:", "324 das 662 anomalias (quase metade!) têm permanência acima de 30 dias na oficina."),
                ("Sinal de gargalo:", "pode indicar falta crônica de peça, demora na aprovação interna ou oficina sobrecarregada."),
            ],
            acao_gestor=[
                ("Alerta automático no Dia 15:", "não esperar 90 dias! Se passar de 15 dias parado, cobrar justificativa da oficina (SLA contratual)."),
                ("Medir oficinas lentas:", "identificar quais oficinas retêm veículos por mais tempo e redistribuir a demanda."),
                ("Auditar horas excessivas:", "verificar por que um carro leve consumiu 229,5 horas de mão de obra."),
            ],
            licao_ouro="Na gestão pública, tempo parado também é dinheiro público desperdiçado: um carro preso 90 dias na oficina significa menos atendimento direto à população!",
            notes_text=format_notes(
                "Feche a sequência dos 6 casos com o impacto mais fácil para qualquer cidadão sentir: um carro de 3 ou 4 anos preso 3 meses na oficina. Mesmo que cada peça estivesse certa, a população ficou sem serviço por 90 dias — e isso aconteceu (acima de 30 dias) em 324 casos!",
                "Registros exatos: #8d1f4469fe47 (LEVE, 3 anos, 100.000 km, 25 itens, 25,5 h MO, 90,0 dias, R$ 29.078,88 aprovados, score -0,7855) e #58b691bf959e (LEVE, 4 anos, 200.303 km, 31 itens, 229,5 h MO, 90,0 dias, R$ 21.166,80 aprovados, score -0,7712).",
                "P: Por que aparece exatamente '90 dias' em vários casos? R: Na limpeza científica dos dados, durações superiores a 90 dias foram limitadas (winsorizadas/capadas em 90 dias = 2.160 h) para evitar que registros abertos há anos distorcessem a escala — ou seja, na prática alguns ficaram ATÉ MAIS de 90 dias!"
            ),
            accent=C_BLUE,
        )

        # ---------------------------------------------------------------------
        # SLIDE 17 — COMO A IA EXPLICA O PORQUÊ (SHAP - GRÁFICO 4)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 4 · Sem Caixa-Preta (IA Explicável)",
            "Por Que a IA Previu Risco Alto? (Explicação em Português Claro)",
            "Além de detectar anomalias passadas, a IA prevê quais veículos vão dar problema no mês seguinte — e explica o motivo!",
            accent=C_GREEN,
        )
        self._fit_image(s, FIG_DIR / "fig_didatica_shap_explicacao.png", 0.55, 1.52, 8.35, 4.55)
        self._card(
            s, 9.08, 1.52, 3.72, 4.55,
            "O que é o método SHAP?",
            [
                ("Pense num recibo detalhado:", "em vez de só dizer 'Risco Alto: 85%', o SHAP mostra quanto cada fator empurrou a nota para cima ou para baixo."),
                ("Faz total sentido mecânico:", "46,1% do peso vem de o carro já ter quebrado recentemente (efeito bola de neve!)."),
                ("Outros sinais claros:", "valor do carro (8,2%), idade (8,0%) e quilometragem (5,7%) completam o diagnóstico."),
                ("Poder de previsão:", "o modelo acerta o ranking de risco com excelente precisão (87,4% de poder discriminativo)."),
            ],
            accent=C_NAVY,
            bg=C_WHITE,
            size=10.2,
        )
        self._callout(
            s, 0.55, 6.20, 12.25, 0.74,
            "CONFIANÇA DO GESTOR:",
            "Quando a IA diz 'revise este veículo porque ele quebrou 2 vezes nos últimos 60 dias e tem 12 anos', o gestor entende, confere e confia — sem precisar acreditar cegamente na máquina!",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Agora dê o passo seguinte: mostramos anomalias que já aconteceram. Mas a nossa IA também olha para frente (prevê risco de quebra no mês seguinte) e usa o método SHAP para entregar um 'extrato explicativo' em português claro.",
            "Modelo preditivo: HistGradientBoostingClassifier com ROC-AUC = 0,8737 (IC95% [0,8613; 0,8871]), PR-AUC = 0,9510, F1 = 0,9111, Brier = 0,1046, ECE = 0,0189. SHAP avaliado em 1.500 instâncias (relatorio_explicabilidade_xai.json).",
            "P: Por que o valor de aquisição do carro (8,2%) pesa na previsão? R: Porque carros mais caros (caminhões, vans, máquinas, viaturas equipadas) têm sistemas mais complexos e custos de manutenção mais altos quando entram em regime corretivo."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 18 — POR QUE ESCOLHEMOS SHAP E DESCARTAMOS LIME?
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 4 · Sem Caixa-Preta (IA Explicável)",
            "Nem Toda 'Explicação de IA' É Confiável: O Teste Rigoroso",
            "Na pesquisa, colocamos dois métodos famosos à prova (SHAP e LIME) — e um deles foi reprovado no teste de verdade!",
            accent=C_NAVY,
        )

        # Dois cards grandes comparativos (Aprovado vs Reprovado)
        self._card(
            s, 0.55, 1.62, 5.95, 4.18,
            "APROVADO: Método SHAP (Nosso Explicador Oficial)",
            [
                ("Conta exata na ponta do lápis:", "a soma das explicações bate com a nota da IA com erro praticamente ZERO (0,0000000000000045)."),
                ("Sempre diz a mesma coisa:", "repetimos o teste várias vezes e ele manteve 97,9% de estabilidade no ranking dos motivos."),
                ("Na prática:", "o gestor pode imprimir o relatório de explicação e anexar num processo administrativo com total segurança técnica."),
            ],
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=11.0,
        )
        self._card(
            s, 6.80, 1.62, 6.00, 4.18,
            "REPROVADO COMO ÚNICO: Método LIME (Baixa Fidelidade)",
            [
                ("Explicação incompleta:", "conseguiu explicar apenas 24,3% do comportamento real da IA (o mínimo exigido era 50%)."),
                ("Por que falhou?", "o LIME tenta simplificar relações complexas da frota com uma 'reta aproximada', perdendo detalhes importantes."),
                ("Honestidade científica:", "em vez de esconder esse resultado negativo, registramos e descartamos o LIME como explicador principal!"),
            ],
            accent=C_RED,
            bg=C_SOFT_RED,
            size=11.0,
        )

        self._callout(
            s, 0.55, 6.06, 12.25, 0.86,
            "POR QUE ISSO IMPORTA PARA O CIDADÃO?",
            "Quando lidamos com dinheiro público, não basta a IA acertar a previsão — precisamos provar matematicamente que a explicação que ela dá ao auditor é fiel e não 'inventada'!",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=10.8,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Conte com orgulho científico: nós não aceitamos nenhuma ferramenta só porque é famosa. Testamos SHAP e LIME com critérios rígidos definidos antes do experimento. O SHAP passou com louvor; o LIME reprovou em fidelidade (só explicou 24,3%) e foi descartado como explicador único.",
            "Protocolo H4 pré-registrado em 15/11/2026 (relatorio_h4_fidelidade_estabilidade.json): F1 SHAP erro aditivo máx = 4,50×10⁻¹⁵ (< 0,001, Aprovado); E2 SHAP Spearman = 0,9789 (≥ 0,80, Aprovado); F2 LIME R² médio = 0,2435 (< 0,50, Reprovado); E1 LIME Jaccard = 1,00 (com semente fixa). Por isso H4 foi parcialmente sustentada.",
            "P: Se o LIME falhou, a pesquisa deu errado? R: Pelo contrário! Na boa ciência, descobrir que um método famoso (LIME) não tem fidelidade suficiente em dados tabulares de frota pública é uma contribuição científica valiosa que evita decisões mal fundamentadas."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 19 — MAPA DAS OFICINAS (GRAFOS EM LINGUAGEM SIMPLES)
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 5 · Da Detecção à Ação",
            "Mapa das Oficinas: Apenas 10% Concentram 69,7% de Todo o Gasto",
            "Conectamos os 7.291 veículos às 1.039 oficinas como uma 'rede social de manutenção' para ver onde focar a fiscalização.",
            accent=C_NAVY,
        )
        fig_graf = FIG_DIR / "grafos_modelo_nulo_e_concentracao.png"
        if fig_graf.exists():
            self._fit_image(s, fig_graf, 0.55, 1.52, 7.65, 4.55)
        else:
            self._kpi_card(s, 0.55, 1.52, 7.65, 4.55, "69,7%", "Concentração nas Top 10% Oficinas", "Rede Neo4j com 1.039 oficinas e 7.291 veículos", accent=C_NAVY)

        self._card(
            s, 8.40, 1.52, 4.40, 4.55,
            "Como ler esse mapa sem ser técnico?",
            [
                ("Alta concentração:", "de 1.039 oficinas credenciadas, cerca de 100 oficinas concentram quase 70% do dinheiro pago!"),
                ("18 polos regionais:", "a rede se organiza naturalmente em 18 grupos geográficos/especializados de atendimento."),
                ("Auditoria inteligente:", "em vez de sortear oficinas no escuro, o auditor prioriza os polos que movimentam milhões e acumulam mais alertas."),
                ("Zero 'acusação de cartel':", "concentração pode ser simplesmente oficina grande na capital — o mapa mostra onde olhar primeiro."),
            ],
            accent=C_TEAL,
            bg=C_SOFT_TEAL,
            size=10.3,
        )
        self._callout(
            s, 0.55, 6.20, 12.25, 0.74,
            "APLICAÇÃO PRÁTICA:",
            "Cruzando as 662 anomalias com o mapa das oficinas, o gestor sabe exatamente em quais estabelecimentos e regiões concentrar vistorias presenciais e renegociação de prazos.",
            bg=C_SOFT_GREEN, accent=C_GREEN, size=10.5,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Explique o grafo como uma 'rede social' ligando veículos e oficinas: descobrimos que apenas 10% das oficinas recebem quase 70% de todo o dinheiro da frota. Isso ajuda o gestor a mirar a fiscalização onde realmente faz diferença no orçamento.",
            "Grafo bipartido Neo4j verificado (relatorio_analise_grafos_neo4j.json): 7.291 veículos, 1.039 oficinas, 25.122 arestas de atendimento; projeção oficina-oficina com 803 nós e 6.937 arestas; 18 comunidades Louvain (Q = 0,5646 vs. modelo nulo, p < 0,001); top 10% oficinas = 69,7% do gasto.",
            "P: Uma oficina central receber muito dinheiro é sinal de irregularidade? R: Não necessariamente! Oficinas grandes em Florianópolis ou Joinville atendem muito mais carros. Mas quanto maior o volume financeiro, maior a prioridade de auditoria preventiva e controle de qualidade."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 20 — DA DETECÇÃO À ECONOMIA: PLANEJAMENTO E RENOVAÇÃO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 5 · Da Detecção à Ação",
            "Do Alerta à Economia: Prevenir Antes de Quebrar e Renovar Certo",
            "Não basta achar o problema depois que aconteceu — o sistema ajuda a planejar revisões e decidir quando trocar o carro.",
            accent=C_GREEN,
        )

        # 2 Grandes blocos práticos
        self._card(
            s, 0.55, 1.56, 6.00, 4.24,
            "1. Agenda Inteligente de Revisões (Otimização MILP)",
            [
                ("Problema de hoje:", "esperar o carro quebrar na rua custa muito mais caro do que fazer revisão programada."),
                ("Como a IA ajuda:", "usando as previsões de risco, um otimizador matemático monta a melhor agenda mensal de preventivas respeitando o teto de orçamento do Estado."),
                ("Ganho simulado (cenário S0):", "em simulação com 2.000 veículos reais ao longo de 36 meses, a agenda otimizada reduziu o custo em 13,66% (R$ 6,99 milhões)."),
                ("Nota honesta:", "trata-se de economia contrafactual simulada em computador — mostra o potencial real de adotar manutenção preventiva guiada por dados."),
            ],
            accent=C_GREEN,
            bg=C_SOFT_GREEN,
            size=10.5,
        )
        self._card(
            s, 6.78, 1.56, 6.02, 4.24,
            "2. Radar de Veículos Antieconômicos (Quando Leiloar?)",
            [
                ("Regra simples de gestão:", "se um carro já gastou em conserto mais de 40% do valor dele mesmo, continuar consertando vira 'poço sem fundo'."),
                ("Achado na frota de SC:", "identificamos 242 veículos que já ultrapassaram essa marca de 40% do valor patrimonial em manutenção acumulada."),
                ("Conexão com os casos reais:", "lembra da picape de 919 mil km (Caso 3) e do caminhão de R$ 165 mil (Caso 1)? Esse radar evita que o Estado pague um carro novo em prestações de oficina!"),
                ("Ação objetiva:", "gera uma lista priorizada e auditável para leilão ou substituição programada."),
            ],
            accent=C_AMBER,
            bg=C_SOFT_AMBER,
            size=10.5,
        )

        self._callout(
            s, 0.55, 6.06, 12.25, 0.86,
            "O CICLO COMPLETO DA GESTÃO INTELIGENTE:",
            "1) Detectar anomalias no passado (662 alertas)  →  2) Prever e explicar riscos futuros (SHAP)  →  3) Planejar revisões (13,66% simulado) e renovar os 242 carros antieconômicos!",
            bg=C_SOFT_BLUE, accent=C_NAVY, size=10.7,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Mostre como todas as peças se encaixam num ciclo completo: primeiro apagamos incêndios achando anomalias; depois passamos a prevenir incêndios agendando revisões e trocando os 242 veículos que já viraram 'poço sem fundo'.",
            "Otimização MILP (relatorio_otimizacao_milp.json): 2.000 veículos reais, 36 meses, 72.000 variáveis binárias, solver HiGHS, gap de integralidade 4,37×10⁻⁶ (R$ 193 em R$ 44,19M), economia de 13,66% (R$ 6,99M) no cenário semissintético contrafactual S0. Triagem patrimonial: 242 veículos > 40% do valor de aquisição.",
            "P: Essa economia de R$ 6,99 milhões já entrou no caixa do Estado? R: Não! Faço questão de deixar transparente: é uma economia simulada (cenário contrafactual) sobre 2.000 veículos reais para estimar o benefício caso a política preventiva otimizada seja implantada."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 21 — ÉTICA, PRIVACIDADE (LGPD) E CONTROLE HUMANO
        # ---------------------------------------------------------------------
        s = self.new_slide()
        self._header(
            s,
            "Ato 5 · Da Detecção à Ação",
            "Ética, Privacidade (LGPD) e Transparência em Primeiro Lugar",
            "Usar Inteligência Artificial no setor público exige quatro travas de segurança inegociáveis.",
            accent=C_NAVY,
        )

        pilares = [
            ("1. Privacidade Total (LGPD)", C_GREEN, C_SOFT_GREEN,
             "• Placas substituídas por códigos anonimizados (#b21ebf).\n• Nenhum nome de motorista, servidor ou oficina é exposto nos relatórios públicos.\n• Proteção desde o desenho do sistema."),
            ("2. Decisão Sempre Humana", C_NAVY, C_SOFT_BLUE,
             "• A IA não cancela contratos nem acusa ninguém sozinha.\n• Cada alerta chega com explicação clara para o auditor humano validar.\n• Garante ampla defesa e bom senso gerencial."),
            ("3. Auditoria Reprodutível", C_AMBER, C_SOFT_AMBER,
             "• Todos os resultados são rastreáveis por código aberto e logs datados.\n• Revisão científica auditada pelo Protocolo SIGMA com selo criptográfico SHA-256.\n• Zero dados inventados ou fabricados."),
            ("4. Alinhamento UDESC (2025)", C_PURPLE, C_SOFT_PURPLE,
             "• Segue integralmente o Guia de Uso Ético de IA da UDESC (2025).\n• Declaração formal de integridade científica assinada pelo pesquisador.\n• IA como ferramenta de rigor, nunca substituta da autoria."),
        ]
        pw, ph = 5.98, 2.08
        for idx, (tit, col, bg, txt) in enumerate(pilares):
            r_i = idx // 2
            c_i = idx % 2
            px = 0.55 + c_i * (pw + 0.28)
            py = 1.60 + r_i * (ph + 0.24)
            self._card(s, px, py, pw, ph, tit, txt, accent=col, bg=bg, size=10.6)

        self._callout(
            s, 0.55, 6.18, 12.25, 0.76,
            "CONFIANÇA INSTITUCIONAL:",
            "Uma ferramenta pública de IA só merece ser adotada quando protege os dados, explica suas decisões e mantém o servidor público no comando.",
            bg=C_WHITE, accent=C_NAVY, size=10.7,
        )
        self._footer(s)
        self._notes(s, format_notes(
            "Encerre o conteúdo técnico mostrando responsabilidade institucional: privacidade LGPD, humano no comando, rastreabilidade matemática e ética acadêmica da UDESC.",
            "Conformidade com LGPD (Lei 13.709/2018), Guia de Uso de IA da UDESC (2025), Protocolo SIGMA com hash SHA-256 na revisão bibliográfica (BiblioNow) e certificado_reprodutibilidade_cientifica.json.",
            "P: O código e a metodologia podem ser auditados pelo Tribunal de Contas (TCE/SC)? R: Sim! Todo o pipeline é reproduzível, versionado, com logs de execução e explicabilidade SHAP auditável instância a instância."
        ))

        # ---------------------------------------------------------------------
        # SLIDE 22 — RESUMO EM 4 FRASES E ENCERRAMENTO
        # ---------------------------------------------------------------------
        s = self.new_slide(bg=C_NAVY)
        self._rect(s, 0, 0, 13.333, 0.14, C_GOLD)

        self._badge(s, 0.65, 0.42, 4.30, 0.34, "RESUMO PARA LEVAR PARA CASA", C_GREEN, C_WHITE, size=9.2)
        self._textbox(
            s, 0.65, 0.90, 12.0, 0.56,
            "O Que Aprendemos Hoje em 4 Frases Simples",
            size=24.0, bold=True, color=C_WHITE,
        )

        frases = [
            ("01", "O PROBLEMA", "Cuidar de 7.291 veículos e 77.867 Ordens de Serviço (R$ 198,8 milhões orçados) é humanamente impossível só no olho nu.", C_GOLD),
            ("02", "A DESCOBERTA", "A IA encontrou 662 ordens fora da curva (~30× mais caras e 6× mais tempo parado) — e 84,3% delas (R$ 14,13 milhões) passaram sem nenhuma glosa fiscal.", RGBColor(0xFC, 0xA5, 0xA5)),
            ("03", "A EXPLICAÇÃO", "Cada alerta vem explicado em português claro (SHAP), sem caixa-preta — e anomalia nunca é fraude automática: é prioridade para o auditor humano.", RGBColor(0x86, 0xEF, 0xAC)),
            ("04", "O IMPACTO", "Auditoria focada nas top 10% oficinas (69,7% do gasto), plano preventivo com 13,66% de economia simulada e radar de 242 veículos antieconômicos.", RGBColor(0x93, 0xC5, 0xFD)),
        ]
        for idx, (num_f, tag_f, txt_f, col_f) in enumerate(frases):
            fy = 1.66 + idx * 1.16
            self._rect(s, 0.65, fy, 12.03, 0.98, RGBColor(0x16, 0x48, 0x70), border_rgb=col_f, border_pt=1.0, rounded=True)
            self._textbox(s, 0.80, fy + 0.14, 0.85, 0.70, num_f, size=24.0, bold=True, color=col_f, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, 1.75, fy + 0.08, 2.20, 0.82, tag_f, size=11.0, bold=True, color=col_f, anchor=MSO_ANCHOR.MIDDLE)
            self._textbox(s, 4.00, fy + 0.08, 8.50, 0.82, txt_f, size=11.5, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)

        # Rodapé de encerramento
        self._rect(s, 0.65, 6.40, 12.03, 0.02, C_GOLD)
        self._textbox(
            s, 0.65, 6.52, 9.6, 0.62,
            "Obrigado! Perguntas e Sugestões são muito bem-vindas.\n"
            "Eduardo Lopes Jonker · Mestrado PPGCAP / CCT / UDESC · Dados Reais SEA/SC (Anonimizados LGPD)",
            size=10.5, bold=True, color=C_WHITE,
        )
        self._textbox(
            s, 9.6, 6.58, 3.08, 0.40,
            f"Slide {self.num:02d} / {self.total:02d}",
            size=10.0, bold=True, color=C_GOLD, align=PP_ALIGN.RIGHT,
        )

        self._notes(s, format_notes(
            "Leia pausadamente as 4 frases de encerramento, agradeça a atenção e abra para perguntas! Se alguém perguntar sobre algum detalhe matemático, você tem todo o respaldo técnico nos slides anteriores e no relatório orientadores.pdf.",
            "Todos os indicadores desta apresentação são 100% reproduzíveis a partir dos artefatos de dissertacao_frotas/ (executados e auditados em 13/12/2026).",
            "P: Qual o próximo passo para colocar isso em produção no Estado? R: Integrar o painel de alertas (já prototipado em FastAPI + Next.js) ao fluxo de pré-aprovação de OSs da SEA/SC e validar em campo com os fiscais de frota."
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
                    print(f"[OVERFLOW] Slide {idx}: shape={sh.name} left={sh.left} top={sh.top} r={sh.left+sh.width} b={sh.top+sh.height}")

        self.prs.save(str(out_path))
        print(f"Salvo: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
        print(f"Slides: {len(self.prs.slides)} | Notas privadas: {notes_ok}/{len(self.prs.slides)} | Overflows: {overflows}")
        assert overflows == 0, f"Foram encontrados {overflows} estouros de margem!"
        assert notes_ok == len(self.prs.slides), "Nem todos os slides receberam notas privadas!"

        # Cópias espelho padronizadas
        for dest_dir in [ROOT / "relatorios_pdf", ROOT / "Documentos"]:
            if dest_dir.exists():
                dest = dest_dir / out_path.name
                shutil.copy2(out_path, dest)
                print(f"Espelho: {dest}")


def main():
    deck = DidacticDeck(total_slides=22)
    deck.build_all()
    deck.audit_and_save(SAIDA_PPTX)


if __name__ == "__main__":
    main()
