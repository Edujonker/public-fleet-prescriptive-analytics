#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera revista_em_quadrinhos_frota_sc.pptx (e espelhos + PDF via LibreOffice):
Apresentação em formato de Revista em Quadrinhos (HQ — 10 páginas, 16:9),
contando toda a história do projeto de mestrado de Eduardo Lopes Jonker
(PPGCAP / CCT / UDESC) sobre a frota pública de Santa Catarina (SEA/SC).

Destaques:
  - 10 ilustrações inéditas em estilo HQ (ligne claire colorido, zero texto na arte).
  - Visual autêntico de revista em quadrinhos: papel creme (#FFFBEB), molduras
    pretas grossas (#111827), caixas amarelas de narrador, balões de fala,
    onomatopeias ("EUREKA!", "ALERTA!", "BLOQUEADO!", "SHAP!") e quadros de dados reais.
  - 100% dados reais auditados (v6.0) e 100% anonimizados (LGPD).
  - Notas privadas do apresentador (notes_slide) em 10/10 páginas.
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
HQ_DIR = ROOT / "dissertacao_frotas/resultados/figuras/hq"
SAIDA_PPTX = ROOT / "revista_em_quadrinhos_frota_sc.pptx"

# Paleta Revista em Quadrinhos Clássica (alto contraste, alegre e legível)
C_PAPER = RGBColor(0xFF, 0xFB, 0xEB)       # Papel HQ creme suave
C_INK = RGBColor(0x11, 0x18, 0x27)         # Nanquim preto
C_YELLOW = RGBColor(0xFE, 0xF0, 0x8A)      # Caixa de narrador amarela clássica
C_GOLD = RGBColor(0xFA, 0xCC, 0x15)        # Ouro destaque
C_RED = RGBColor(0xDC, 0x26, 0x26)         # Vermelho HQ ação
C_SOFT_RED = RGBColor(0xFE, 0xE2, 0xE2)
C_GREEN = RGBColor(0x00, 0x69, 0x3E)       # Verde UDESC
C_SOFT_GREEN = RGBColor(0xDC, 0xFC, 0xE7)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)        # Azul HQ
C_NAVY = RGBColor(0x0F, 0x30, 0x52)
C_SOFT_BLUE = RGBColor(0xDB, 0xEA, 0xFE)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_ORANGE = RGBColor(0xEA, 0x58, 0x0C)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


class ComicBookDeck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.total = 10
        self.num = 0

    def _bg(self, slide, color=C_PAPER):
        f = slide.background.fill
        f.solid()
        f.fore_color.rgb = color

    def _notes(self, slide, txt: str):
        slide.notes_slide.notes_text_frame.text = (
            "=== NOTAS PRIVADAS DO APRESENTADOR (REVISTA EM QUADRINHOS) ===\n\n"
            + txt
            + "\n\nMINHAS ANOTAÇÕES PESSOAIS:\n[Espaço livre para Eduardo Lopes Jonker]"
        )

    def _shape(self, slide, shape_type, x, y, w, h, fill_rgb, border_rgb=C_INK, border_pt=2.2, adjust=None):
        sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if adjust is not None:
            sh.adjustments[0] = adjust
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
        if border_rgb is not None:
            sh.line.color.rgb = border_rgb
            sh.line.width = Pt(border_pt)
        else:
            sh.line.fill.background()
        return sh

    def _add_lines(self, tf, text: str, size=10.5, bold=False, italic=False, color=C_INK, align=PP_ALIGN.LEFT):
        tf.word_wrap = True
        for i, line in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            r = p.add_run()
            r.text = line
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color

    def _caption_bar(self, slide, x, y, w, h, tag: str, text: str, bg=C_YELLOW):
        # Sombra sólida deslocada estilo HQ (sem blur)
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None)
        sh = self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.2)
        tf = sh.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.12)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.03)
        tf.margin_bottom = Inches(0.03)
        p = tf.paragraphs[0]
        r0 = p.add_run()
        r0.text = tag.upper() + "  "
        r0.font.name = FONT; r0.font.size = Pt(10.5); r0.font.bold = True; r0.font.color.rgb = C_RED
        r1 = p.add_run()
        r1.text = text
        r1.font.name = FONT; r1.font.size = Pt(10.5); r1.font.bold = True; r1.font.color.rgb = C_INK

    def _speech_bubble(self, slide, x, y, w, h, speaker: str, quote: str, speaker_color=C_NAVY, bg=C_WHITE, size=9.8):
        # Sombra preta nítida estilo quadrinhos
        self._shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None, adjust=0.14)
        sh = self._shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0, adjust=0.14)
        tf = sh.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.13)
        tf.margin_right = Inches(0.13)
        tf.margin_top = Inches(0.06)
        tf.margin_bottom = Inches(0.06)
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(2)
        rs = p0.add_run()
        rs.text = speaker.upper() + ":"
        rs.font.name = FONT; rs.font.size = Pt(8.5); rs.font.bold = True; rs.font.color.rgb = speaker_color
        p1 = tf.add_paragraph()
        rq = p1.add_run()
        rq.text = f"“{quote}”"
        rq.font.name = FONT; rq.font.size = Pt(size); rq.font.bold = False; rq.font.color.rgb = C_INK

    def _burst(self, slide, x, y, w, h, text: str, bg=C_RED, fg=C_YELLOW, size=11.5):
        sh = self._shape(slide, MSO_SHAPE.EXPLOSION1, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.02); tf.margin_right = Inches(0.02)
        self._add_lines(tf, text, size=size, bold=True, color=fg, align=PP_ALIGN.CENTER)

    def _fact_box(self, slide, x, y, w, h, title: str, text: str, accent=C_GREEN, bg=C_SOFT_GREEN, size=9.3):
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None)
        self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0)
        hdr = self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, 0.30, accent, border_rgb=C_INK, border_pt=1.8)
        hdr.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(hdr.text_frame, title.upper(), size=8.6, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        tb = slide.shapes.add_textbox(Inches(x + 0.10), Inches(y + 0.34), Inches(w - 0.20), Inches(h - 0.38))
        tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(tb.text_frame, text, size=size, bold=True, color=C_INK)

    def _panel_art(self, slide, img_path: Path, x, y, w, h):
        assert img_path.exists(), f"Arte não encontrada: {img_path}"
        # Sombra preta deslocada + quadro preto grosso
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.06, y + 0.06, w, h, C_INK, border_rgb=None)
        slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
        # Borda nanquim por cima (sem preenchimento)
        frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        frame.shadow.inherit = False
        frame.fill.background()
        frame.line.color.rgb = C_INK
        frame.line.width = Pt(3.0)

    def _page_footer(self, slide, teaser: str):
        self._shape(slide, MSO_SHAPE.RECTANGLE, 0.42, 6.96, 12.49, 0.36, C_NAVY, border_rgb=C_INK, border_pt=1.8)
        tb_l = slide.shapes.add_textbox(Inches(0.54), Inches(6.99), Inches(10.85), Inches(0.28))
        tb_l.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(
            tb_l.text_frame,
            f"OS DETETIVES DA FROTA PÚBLICA · Edição Nº 01 · Eduardo Lopes Jonker (PPGCAP/UDESC) · {teaser}",
            size=7.9, bold=True, color=C_WHITE,
        )
        tb_r = slide.shapes.add_textbox(Inches(11.45), Inches(6.99), Inches(1.32), Inches(0.28))
        tb_r.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(tb_r.text_frame, f"PÁG. {self.num:02d} / {self.total:02d}", size=8.4, bold=True, color=C_GOLD, align=PP_ALIGN.RIGHT)

    def new_page(self):
        self.num += 1
        s = self.prs.slides.add_slide(self.blank)
        self._bg(s, C_PAPER)
        return s

    def add_story_page(
        self,
        img_name: str,
        cap_tag: str,
        narrator: str,
        bubbles: list[tuple[str, str, RGBColor, RGBColor]],
        burst: tuple[str, RGBColor, RGBColor],
        fact_title: str,
        fact_body: str,
        bottom_strip: str,
        teaser: str,
        notes: str,
        fact_accent=C_GREEN,
        fact_bg=C_SOFT_GREEN,
    ):
        s = self.new_page()
        # 1. Faixa amarela do narrador no topo (y = 0.24 .. 0.86)
        self._caption_bar(s, 0.42, 0.24, 12.49, 0.62, cap_tag, narrator, bg=C_YELLOW)

        # 2. Quadro principal de arte HQ 16:9 à esquerda (x=0.42, y=1.04, w=8.32, h=4.68)
        self._panel_art(s, HQ_DIR / img_name, 0.42, 1.04, 8.32, 4.68)

        # 3. Selo de onomatopeia no canto superior direito da arte (discreto, nunca no meio de rostos)
        b_txt, b_bg, b_fg = burst
        self._burst(s, 7.15, 0.90, 1.80, 0.85, b_txt, bg=b_bg, fg=b_fg, size=10.5)

        # 4. Coluna direita de balões de fala + quadro de dados reais (x=8.96 .. 12.91, w=3.95)
        n_b = len(bubbles)
        if n_b == 2:
            bh = 1.48
            gap = 0.16
            by = 1.04
            for sp, qt, scol, bbg in bubbles:
                self._speech_bubble(s, 8.96, by, 3.95, bh, sp, qt, speaker_color=scol, bg=bbg, size=9.6)
                by += bh + gap
            self._fact_box(s, 8.96, by, 3.95, 5.72 - by, fact_title, fact_body, accent=fact_accent, bg=fact_bg, size=9.2)
        else:
            bh = 1.12
            gap = 0.12
            by = 1.04
            for sp, qt, scol, bbg in bubbles:
                self._speech_bubble(s, 8.96, by, 3.95, bh, sp, qt, speaker_color=scol, bg=bbg, size=9.1)
                by += bh + gap
            self._fact_box(s, 8.96, by, 3.95, 5.72 - by, fact_title, fact_body, accent=fact_accent, bg=fact_bg, size=8.9)

        # 5. Faixa narrativa inferior (y = 5.92 .. 6.76)
        self._caption_bar(s, 0.42, 5.92, 12.49, 0.82, "NOS DADOS REAIS:", bottom_strip, bg=C_WHITE)

        # 6. Rodapé da revista
        self._page_footer(s, teaser)
        self._notes(s, notes)

    def build_all(self):
        # =====================================================================
        # PÁGINA 1 — CAPA DA REVISTA EM QUADRINHOS
        # =====================================================================
        s = self.new_page()
        # Arte de capa preenchendo a revista dentro de moldura nanquim
        self._panel_art(s, HQ_DIR / "hq_01_capa.jpg", 0.35, 0.82, 12.63, 6.32)

        # Cabeçalho clássico de banca de jornal no topo
        self._shape(s, MSO_SHAPE.RECTANGLE, 0.35, 0.22, 12.63, 0.52, C_RED, border_rgb=C_INK, border_pt=2.5)
        tb_top = s.shapes.add_textbox(Inches(0.50), Inches(0.25), Inches(12.33), Inches(0.45))
        tb_top.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(
            tb_top.text_frame,
            "EDIÇÃO ESPECIAL Nº 01  ★  PPGCAP / CCT / UDESC  ★  DEZEMBRO 2026  ★  100% DADOS REAIS (LGPD)",
            size=11.0, bold=True, color=C_YELLOW, align=PP_ALIGN.CENTER,
        )

        # Logotipo / Título HQ no céu à direita (x=5.65..12.75, y=1.02..2.85 — longe do rosto do Eduardo à esquerda!)
        self._shape(s, MSO_SHAPE.RECTANGLE, 5.72, 1.07, 7.02, 1.72, C_INK, border_rgb=None)
        title_box = self._shape(s, MSO_SHAPE.RECTANGLE, 5.65, 1.00, 7.02, 1.72, C_YELLOW, border_rgb=C_INK, border_pt=3.0)
        tf = title_box.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.14); tf.margin_right = Inches(0.14)
        for idx_t, tline in enumerate(["OS DETETIVES DA", "FROTA PÚBLICA!"]):
            pt = tf.paragraphs[0] if idx_t == 0 else tf.add_paragraph()
            pt.alignment = PP_ALIGN.CENTER
            rt = pt.add_run()
            rt.text = tline
            rt.font.name = FONT; rt.font.size = Pt(27.0); rt.font.bold = True; rt.font.color.rgb = C_RED
        p1 = tf.add_paragraph(); p1.alignment = PP_ALIGN.CENTER
        r1 = p1.add_run()
        r1.text = "A Missão de Santa Catarina: 77.867 Ordens de Serviço Desvendadas por IA Explicável"
        r1.font.name = FONT; r1.font.size = Pt(9.8); r1.font.bold = True; r1.font.color.rgb = C_NAVY

        # Selo de ação "EDIÇÃO v6.0!"
        self._burst(s, 11.15, 2.72, 1.70, 0.95, "VERSÃO\nv6.0!", bg=C_GREEN, fg=C_YELLOW, size=10.5)

        # Caixa de créditos no canto inferior direito (sobre a água/árvores, sem cobrir Eduardo)
        self._shape(s, MSO_SHAPE.RECTANGLE, 6.27, 5.67, 6.48, 1.24, C_INK, border_rgb=None)
        cred = self._shape(s, MSO_SHAPE.RECTANGLE, 6.20, 5.60, 6.48, 1.24, C_WHITE, border_rgb=C_INK, border_pt=2.4)
        cred.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        cred.text_frame.margin_left = Inches(0.14); cred.text_frame.margin_right = Inches(0.14)
        self._add_lines(
            cred.text_frame,
            "ROTEIRO & PESQUISA: Eduardo Lopes Jonker (Mestrando PPGCAP/UDESC)\n"
            "ORIENTAÇÃO: Profa. Dra. Vivian Kremer Kalempa & Prof. Dr. Yuri Kaszubowski Lopes\n"
            "CENÁRIO REAL: Frota Estadual SEA/SC (2020–2026) · 100% Anonimizado (LGPD)",
            size=8.8, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT,
        )

        self._notes(s, (
            "Apresente a capa com leveza e entusiasmo: esta revista em quadrinhos conta toda a jornada real do mestrado "
            "de Eduardo Lopes Jonker na UDESC — do caos de 77 mil Ordens de Serviço até uma frota pública mais transparente, "
            "explicável e econômica em Santa Catarina."
        ))

        # =====================================================================
        # PÁGINA 2 — CAPÍTULO 1: O CAOS DAS 77 MIL NOTAS!
        # =====================================================================
        self.add_story_page(
            img_name="hq_02_caos_oficina.jpg",
            cap_tag="CAPÍTULO 1:",
            narrator="EM SANTA CATARINA, CUIDAR DE 7.291 VEÍCULOS E 1.039 OFICINAS VIROU UMA MONTANHA DE PAPEL...",
            bubbles=[
                ("Gestor da Frota", "Socorro! São 77.867 Ordens de Serviço e 350 mil peças em 6 anos! Já cortamos R$ 60 milhões em glosas, mas 77% das idas à oficina só acontecem DEPOIS que o carro quebra!", C_RED, C_WHITE),
                ("Eduardo", "Calma! O trabalho dos fiscais é excelente, mas ninguém consegue cruzar 35 notas por dia útil de cabeça. Eu e o FDPA vamos acender uma lanterna de IA!", C_GREEN, C_SOFT_GREEN),
            ],
            burst=("SOCORRO!", C_RED, C_YELLOW),
            fact_title="ESCALA REAL (SEA/SC 2020–2026)",
            fact_body="• Orçado bruto: R$ 198,81 milhões\n• Glosas fiscais (SEA/SC): R$ 60,05M (30,2%)\n• Valor liquidado: R$ 138,76M (69,8%)\n• 77,1% corretiva vs. 10,8% preventiva",
            bottom_strip="A glosa fiscal já é mérito dos servidores da SEA/SC. Nossa missão começa no que escapa desse filtro e no desafio de sair da oficina reativa para o planejamento!",
            teaser="Próxima página: a expedição pela biblioteca mundial!",
            notes="Contextualize a dor real da SEA/SC sem culpar ninguém: R$ 60,05M de glosas já são vitória da fiscalização atual. O problema é a escala gigante e o regime 77,1% corretivo.",
            fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
        )

        # =====================================================================
        # PÁGINA 3 — CAPÍTULO 2: A BIBLIOTECA GIGANTE E O MAPA VAZIO!
        # =====================================================================
        self.add_story_page(
            img_name="hq_03_biblioteca_prisma.jpg",
            cap_tag="CAPÍTULO 2:",
            narrator="ANTES DE PROGRAMAR, NOSSO DETETIVE MERGULHOU EM 5.330 ARTIGOS CIENTÍFICOS DO MUNDO INTEIRO!",
            bubbles=[
                ("Eduardo", "Passamos 5.330 artigos pelo funil PRISMA 2020 e ficamos com 245 estudos essenciais! Olha o mapa PICOC: 86% só preveem falhas, mas quase ninguém otimiza nem explica no setor público!", C_NAVY, C_WHITE),
                ("Robô FDPA", "BEEP! Encontrei uma ilha vazia no mapa! Apenas 1 estudo no mundo fechou previsão + explicação avaliada + decisão no setor público!", C_TEAL, C_SOFT_BLUE),
            ],
            burst=("EUREKA!", C_ORANGE, C_YELLOW),
            fact_title="FUNIL CIENTÍFICO (PBS PRISMA)",
            fact_body="• 5.330 artigos → 3.020 únicos → 245 finais\n• 86,1% preveem vs. 3,3% prescrevem\n• Só 20,4% avaliam explicações (XAI)\n• Auditoria SIGMA com selo SHA-256",
            bottom_strip="A Pesquisa Bibliográfica Sistemática (Gil + Volpato + Ferenhof SSF com IA) provou que nossa pesquisa ocupa exatamente a lacuna aberta na ciência mundial!",
            teaser="Próxima página: a faxina nos dados e os hodômetros malucos!",
            notes="Explique de forma leve a PBS: 5.330 registros filtrados com rigor até 245 inclusões finais, mostrando por que o projeto é cientificamente inédito.",
            fact_accent=C_GREEN, fact_bg=C_SOFT_GREEN,
        )

        # =====================================================================
        # PÁGINA 4 — CAPÍTULO 3: A FAXINA DOS HODÔMETROS MALUCOS (P1 + LGPD)
        # =====================================================================
        self.add_story_page(
            img_name="hq_04_faxina_dados.jpg",
            cap_tag="CAPÍTULO 3:",
            narrator="NA OFICINA DE DADOS, AS PISTAS ESTAVAM CHEIAS DE ARMADILHAS — E A PRIVACIDADE VEIO PRIMEIRO!",
            bubbles=[
                ("Eduardo", "Opa! Encontramos 8.816 hodômetros 'andando para trás' e contas com uma cauda pesada gigante (curtose 228,75)! Modelos lineares comuns iam errar feio aqui!", C_NAVY, C_WHITE),
                ("Robô FDPA", "Cadeados LGPD ativados! Troquei todas as placas e oficinas por códigos secretos (#b21ebf) — proteção total antes de qualquer análise!", C_TEAL, C_SOFT_GREEN),
            ],
            burst=("PLIM!\nLGPD!", C_BLUE, C_YELLOW),
            fact_title="PREMISSA P1: SUSTENTADA!",
            fact_body="• 8.816 saltos negativos de km corrigidos\n• Shapiro-Wilk W = 0,556 (p < 10⁻⁷⁶)\n• Weibull k = 1,458 (desgaste real)\n• Anonimização HMAC-SHA256 + Presidio",
            bottom_strip="Regra de ouro da engenharia de dados: limpar erros de cadastro, provar a não normalidade (P1) e blindar dados pessoais (LGPD) antes de treinar qualquer IA!",
            teaser="Próxima página: a floresta que encontra a agulha no palheiro!",
            notes="Mostre o valor da preparação: 8.816 saltos de hodômetro corrigidos, cauda pesada provada (P1 sustentada) e LGPD desde a origem.",
            fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
        )

        # =====================================================================
        # PÁGINA 5 — CAPÍTULO 4: A FLORESTA DAS ANOMALIAS (ISOLATION FOREST)
        # =====================================================================
        self.add_story_page(
            img_name="hq_05_floresta_anomalias.jpg",
            cap_tag="CAPÍTULO 4:",
            narrator="COM A FLORESTA DE ISOLAMENTO, O FDPA ACENDEU A LANTERNA SOBRE AS 662 ORDENS FORA DA CURVA!",
            bubbles=[
                ("Robô FDPA", "Separei as 662 notas mais estranhas entre 77.867! Elas são ~30 vezes mais caras na mediana (R$ 21.518 vs. R$ 728) e ficam 6 vezes mais tempo paradas!", C_RED, C_SOFT_RED),
                ("Auditora", "Incrível: 84,3% dessas 662 ordens (R$ 14,13 milhões!) passaram SEM nenhuma glosa! E lembrem: anomalia NÃO é fraude automática — eu sempre confiro e decido!", C_GREEN, C_WHITE),
            ],
            burst=("ALERTA!\n~30×!", C_RED, C_YELLOW),
            fact_title="ISOLATION FOREST CERTIFICADO",
            fact_body="• 662 anomalias (0,85% · R$ 16,58M)\n• Estabilidade Jaccard 80,6% (50 testes)\n• 558 de 662 sem glosa fiscal (84,3%)\n• + 13.936 anomalias em combustíveis",
            bottom_strip="Filtro de glosa checa preço unitário peça por peça; a IA enxerga a história completa (valor + dias + itens + idade + km). Juntos, humano e máquina ficam imbatíveis!",
            teaser="Próxima página: vamos abrir 4 casos reais misteriosos de SC!",
            notes="Reforce a regra de ouro: anomalia não é fraude automática — é prioridade de auditoria para o servidor humano.",
            fact_accent=C_RED, fact_bg=C_SOFT_RED,
        )

        # =====================================================================
        # PÁGINA 6 — CAPÍTULO 5: OS 4 CASOS MISTERIOSOS ENCONTRADOS EM SC!
        # =====================================================================
        s = self.new_page()
        self._caption_bar(
            s, 0.42, 0.20, 12.49, 0.58,
            "CAPÍTULO 5:",
            "CASOS REAIS ANONIMIZADOS (LGPD): VEJA O QUE A LANTERNA DA IA ENCONTROU NA FROTA DE SC!",
            bg=C_YELLOW,
        )

        # Grade 2x2 central de ilustrações (x=2.76, y=0.92, w=7.80, h=4.39) com 2 cartões HQ à esquerda e 2 à direita!
        self._panel_art(s, HQ_DIR / "hq_06_casos_reais.jpg", 3.36, 0.94, 6.62, 4.78)

        # 2 Casos à esquerda (alinhados aos quadrantes Top-Left e Bottom-Left)
        self._fact_box(
            s, 0.42, 0.94, 2.74, 2.28,
            "CASO 1 · #b21ebf",
            "“O Megarreparo de 90 Dias”\nCaminhão (13 anos)\n• R$ 165.000 aprovados (226×!)\n• 90 dias parado · 63 itens\n• 350,6 h de mão de obra\n→ Avaliar conserto vs. leilão!",
            accent=C_RED, bg=C_SOFT_RED, size=8.6,
        )
        self._fact_box(
            s, 0.42, 3.44, 2.74, 2.28,
            "CASO 3 · #0c3e24",
            "“O Hodômetro de 10 km”\nEquipamento (16 anos)\n• R$ 129.999 sem glosa!\n• Apenas 10 km no painel (!)\n• 201 h MO em < 1h de relógio\n→ Criar trava de foto/horímetro!",
            accent=C_ORANGE, bg=C_YELLOW, size=8.6,
        )

        # 2 Casos à direita (alinhados aos quadrantes Top-Right e Bottom-Right)
        self._fact_box(
            s, 10.18, 0.94, 2.73, 2.28,
            "CASO 2 · #7c5af2",
            "“Carro Novo, Conta Gigante”\nCarro Leve (1 ano · 4.090 km)\n• R$ 54.328 SEM glosa!\n• 75,8 dias na oficina · 114 h\n→ Checar garantia de fábrica,\nseguro ou terceiro culpado!",
            accent=C_BLUE, bg=C_SOFT_BLUE, size=8.6,
        )
        self._fact_box(
            s, 10.18, 3.44, 2.73, 2.28,
            "CASO 4 · #8e44e2",
            "“A Trava Heroica de R$ 78k”\nPicape Leve (919.004 km!)\n• Orçado: R$ 78.208\n• Pago: R$ 0,00 (BLOQUEADA!)\n→ Fiscais e IA concordaram\n100% em barrar o desperdício!",
            accent=C_GREEN, bg=C_SOFT_GREEN, size=8.6,
        )

        # Onomatopeia de vitória no canto inferior direito do painel
        self._burst(s, 8.60, 4.92, 1.50, 0.80, "BLOQUE-\nADO!", bg=C_GREEN, fg=C_YELLOW, size=9.2)

        self._caption_bar(
            s, 0.42, 5.90, 12.49, 0.84,
            "LIÇÃO DOS CASOS REAIS:",
            "Cada caso mostra um uso prático diferente: decisão de leilão (Caso 1), acionamento de seguro/garantia (Caso 2), correção de erro de cadastro (Caso 3) e prevenção de gasto antieconômico (Caso 4)!",
            bg=C_WHITE,
        )
        self._page_footer(s, "Próxima página: o grande duelo no ringue — SHAP vs. LIME!")
        self._notes(s, (
            "Percorra os 4 quadrinhos no sentido horário (1→2→3→4). Todos são registros reais da base SEA/SC, 100% anonimizados "
            "(LGPD), que qualquer cidadão ou secretário estadual entende em 10 segundos!"
        ))

        # =====================================================================
        # PÁGINA 7 — CAPÍTULO 6: O DUELO DOS EXPLICADORES (SHAP vs. LIME!)
        # =====================================================================
        self.add_story_page(
            img_name="hq_07_duelo_shap_lime.jpg",
            cap_tag="CAPÍTULO 6:",
            narrator="NO RINGUE DA CIÊNCIA HONESTA, COLOCAMOS DOIS EXPLICADORES FAMOSOS À PROVA PARA VALER!",
            bubbles=[
                ("Campeão SHAP", "Meu recibo fecha na ponta do lápis! Erro menor que 0,000000000000005 e 97,9% de estabilidade! 46,1% do risco vem de quebras recentes!", C_GREEN, C_SOFT_GREEN),
                ("LIME (Tonto)", "Ops... só consegui explicar 24,3% da decisão real (R² = 0,243)! Minhas peças não encaixam direito em dados de frota...", C_RED, C_SOFT_RED),
            ],
            burst=("SHAP\nVENCE!", C_GREEN, C_YELLOW),
            fact_title="CIÊNCIA SEM HARKING (H2 & H4)",
            fact_body="• HistGB vence risco: ROC-AUC 0,8737\n• SHAP aprovado · LIME reprovado!\n• Jaccard SHAP×LIME = só 42,9%\n• Publicar resultado negativo é rigor!",
            bottom_strip="Em dinheiro público, não basta a IA acertar — a explicação precisa ser verdadeira! Reprovar o LIME (H4) protege gestores e auditores do TCE-SC contra justificativas falsas!",
            teaser="Próxima página: o mapa holográfico das 1.039 oficinas!",
            notes="Este é o slide favorito da banca técnica e dos leigos: mostra com humor e rigor que testamos tudo sem maquiar resultados — SHAP passou com louvor e LIME foi descartado como explicador único.",
            fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
        )

        # =====================================================================
        # PÁGINA 8 — CAPÍTULO 7: A TEIA DAS 1.039 OFICINAS (NEO4J)
        # =====================================================================
        self.add_story_page(
            img_name="hq_08_teia_oficinas.jpg",
            cap_tag="CAPÍTULO 7:",
            narrator="NA SALA DE COMANDO, A REDE DE GRAFOS REVELOU ONDE O DINHEIRO PÚBLICO REALMENTE SE CONCENTRA!",
            bubbles=[
                ("Robô FDPA", "Conectei 7.291 veículos a 1.039 oficinas em 25.122 ligações! O mapa formou 18 polos regionais reais (modularidade Q = 0,5646)!", C_TEAL, C_SOFT_BLUE),
                ("Gestor da Frota", "Uau! Apenas 10% das oficinas recebem 69,7% de todo o gasto! Agora podemos focar vistorias presenciais onde o impacto é maior — sem acusar ninguém no escuro!", C_NAVY, C_WHITE),
            ],
            burst=("ZAP!\n69,7%!", C_BLUE, C_YELLOW),
            fact_title="GRAFOS NEO4J AUDITADOS",
            fact_body="• 7.291 veículos × 1.039 oficinas\n• 18 comunidades Louvain (z = 39,9)\n• Top 10% oficinas = 69,7% do gasto\n• Subgrafo de anomalias: R$ 4,18M",
            bottom_strip="A Teoria dos Grafos transforma uma lista fria de estabelecimentos num mapa estratégico de governança regional — priorizando qualidade, prazos e auditoria presencial!",
            teaser="Próxima página: a máquina do tempo preventiva (MILP + Leilão)!",
            notes="Explique o grafo como uma 'rede social de oficinas' validada no Neo4j local (T1–T3). Reforce sempre que concentração não significa irregularidade automática, mas sim prioridade de gestão.",
            fact_accent=C_TEAL, fact_bg=C_SOFT_GREEN,
        )

        # =====================================================================
        # PÁGINA 9 — CAPÍTULO 8: A MÁQUINA PREVENTIVA (MILP + RADAR DE LEILÃO)
        # =====================================================================
        self.add_story_page(
            img_name="hq_09_maquina_preventiva.jpg",
            cap_tag="CAPÍTULO 8:",
            narrator="EM VEZ DE SÓ APAGAR INCÊNDIOS, O FDPA LIGOU A MÁQUINA DE PREVENÇÃO E O RADAR DE RENOVAÇÃO!",
            bubbles=[
                ("Robô FDPA", "Com o otimizador HiGHS, montei uma agenda preventiva de 36 meses para 2.000 veículos reais: 13,66% de economia simulada (R$ 6,99M) e 100% das obrigatórias em dia!", C_GREEN, C_SOFT_GREEN),
                ("Eduardo", "E o radar patrimonial achou 242 veículos que já gastaram mais de 40% do próprio valor em oficina (R$ 11,69M)! Lista pronta para leilão e renovação inteligente!", C_NAVY, C_WHITE),
            ],
            burst=("-13,66%\nSIMULADO!", C_ORANGE, C_YELLOW),
            fact_title="HIPÓTESE H3 & RADAR GFI",
            fact_body="• MILP (Cenário S0 semissintético):\n  R$ 44,19M vs. R$ 51,18M (Gap 0,00%)\n• 38 indicadores GFI na API FastAPI\n• 242 carros > 40% valor contábil",
            bottom_strip="Transparência sempre: os 13,66% (R$ 6,99M) são economia contrafactual simulada (cenário S0) — provando o potencial real de trocar consertos de emergência por revisões planejadas!",
            teaser="Última página: o grande final em Santa Catarina!",
            notes="Destaque o salto de 'olhar o passado' para 'decidir o futuro': otimização MILP (H3 sustentada em S0) + 242 veículos no radar de desfazimento + 38 indicadores GFI.",
            fact_accent=C_GREEN, fact_bg=C_SOFT_GREEN,
        )

        # =====================================================================
        # PÁGINA 10 — EPÍLOGO: FROTA TRANSPARENTE, CIDADÃO GANHANDO!
        # =====================================================================
        s = self.new_page()
        self._caption_bar(
            s, 0.42, 0.22, 12.49, 0.58,
            "EPÍLOGO:",
            "COM DADOS LIMPOS, IA EXPLICÁVEL E SERVIDORES NO COMANDO, QUEM GANHA É O CIDADÃO CATARINENSE!",
            bg=C_YELLOW,
        )

        # Arte final panorâmica no topo-centro (x=0.42, y=0.94, w=7.90, h=4.44)
        self._panel_art(s, HQ_DIR / "hq_10_epilogo.jpg", 0.42, 0.94, 7.90, 4.44)
        self._burst(s, 6.72, 0.84, 1.85, 0.88, "MISSÃO\nCUMPRIDA!", bg=C_GREEN, fg=C_YELLOW, size=9.8)

        # 4 Quadros-resumo da moral da história na direita (x=8.54, w=4.37)
        morais = [
            ("1. AUDITORIA INTELIGENTE", "662 anomalias (~30× mais caras) e 84,3% fora do filtro comum — fila objetiva para auditores.", C_RED, C_SOFT_RED),
            ("2. ZERO CAIXA-PRETA", "SHAP explica cada alerta em português claro; LIME reprovado com total honestidade científica.", C_NAVY, C_SOFT_BLUE),
            ("3. ECONOMIA & PLANEJAMENTO", "Top 10% oficinas (69,7%), agenda MILP (-13,66% simulado) e radar de 242 carros antieconômicos.", C_GREEN, C_SOFT_GREEN),
            ("4. ÉTICA, LGPD & UDESC 2025", "100% pseudonimizado, código auditável (Pytest 20/20) e decisão final SEMPRE humana!", C_ORANGE, C_YELLOW),
        ]
        my = 0.94
        for tit, txt, acc, bg in morais:
            self._fact_box(s, 8.54, my, 4.37, 1.03, tit, txt, accent=acc, bg=bg, size=8.4)
            my += 1.135

        # Faixa final estilo "FIM DA EDIÇÃO Nº 01"
        self._caption_bar(
            s, 0.42, 5.62, 12.49, 1.14,
            "FIM DA EDIÇÃO Nº 01!",
            "Obrigado por acompanhar nossa aventura científica! Esta história é 100% baseada nos dados auditados v6.0 da dissertação de Eduardo Lopes Jonker (PPGCAP / CCT / UDESC — Orientação: Profa. Dra. Vivian Kremer Kalempa & Prof. Dr. Yuri Kaszubowski Lopes). Continua na Defesa de Mestrado 2026!",
            bg=C_WHITE,
        )
        self._page_footer(s, "FIM! · Obrigado e bom debate!")
        self._notes(s, (
            "Feche com um sorriso! A revista em quadrinhos resumiu 216 scripts, 81 mil linhas de código, 77.867 Ordens de Serviço "
            "e 245 artigos científicos numa história que qualquer pessoa — de um estudante a um Secretário de Estado — consegue "
            "entender, lembrar e defender."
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
                    print(f"[OVERFLOW] Pág {idx}: {sh.name}")

        self.prs.save(str(out_path))
        print(f"Salvo: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
        print(f"Páginas HQ: {len(self.prs.slides)} | Notas privadas: {notes_ok}/{len(self.prs.slides)} | Overflows: {overflows}")
        assert overflows == 0, f"{overflows} overflows!"
        assert notes_ok == 10, "Faltam notas privadas!"

        for dest_dir in [ROOT / "relatorios_pdf", ROOT / "Documentos"]:
            if dest_dir.exists():
                dst = dest_dir / out_path.name
                shutil.copy2(out_path, dst)
                print(f"Espelho PPTX: {dst}")


def main():
    deck = ComicBookDeck()
    deck.build_all()
    deck.audit_and_save(SAIDA_PPTX)


if __name__ == "__main__":
    main()
