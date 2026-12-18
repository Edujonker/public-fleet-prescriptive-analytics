#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a Coleção de Revistas em Quadrinhos (Edições Nº 02, Nº 03 e Nº 04),
uma HQ completa e independente para cada pilar do projeto de Eduardo Lopes Jonker
(PPGCAP / CCT / UDESC):

  - Edição Nº 02: revista_hq_biblio_now.pptx     (6 páginas · Biblio-Now & Protocolo SIGMA)
  - Edição Nº 03: revista_hq_pbs.pptx            (6 páginas · PBS PRISMA 2020, PICOC & NIST)
  - Edição Nº 04: revista_hq_sistema_frotas.pptx (6 páginas · Sistema de Frotas FDPA, FastAPI & LGPD)

Cada revista reutiliza a estética autêntica de quadrinhos da Edição Nº 01
(papel creme, molduras nanquim 3pt, caixas amarelas de narrador, balões de fala,
onomatopeias, 100% dados reais auditados v6.0, 100% LGPD e notas privadas em todas as páginas).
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
FIGS_DF = ROOT / "dissertacao_frotas/resultados/figuras"
CHARTS = ROOT / "charts"
FIG_PRISMA = ROOT / "revisao_sistematica/modelo_qualidade/fig_funil.png"

# Paleta HQ Clássica
C_PAPER = RGBColor(0xFF, 0xFB, 0xEB)
C_INK = RGBColor(0x11, 0x18, 0x27)
C_YELLOW = RGBColor(0xFE, 0xF0, 0x8A)
C_GOLD = RGBColor(0xFA, 0xCC, 0x15)
C_RED = RGBColor(0xDC, 0x26, 0x26)
C_SOFT_RED = RGBColor(0xFE, 0xE2, 0xE2)
C_GREEN = RGBColor(0x00, 0x69, 0x3E)
C_SOFT_GREEN = RGBColor(0xDC, 0xFC, 0xE7)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_NAVY = RGBColor(0x0F, 0x30, 0x52)
C_SOFT_BLUE = RGBColor(0xDB, 0xEA, 0xFE)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_ORANGE = RGBColor(0xEA, 0x58, 0x0C)
C_PURPLE = RGBColor(0x6D, 0x28, 0xD9)
C_SOFT_PURPLE = RGBColor(0xF3, 0xE8, 0xFF)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "DejaVu Sans"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


class ComicIssueBuilder:
    def __init__(self, issue_label: str, total_pages: int = 6):
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_W
        self.prs.slide_height = SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.issue_label = issue_label
        self.total = total_pages
        self.num = 0

    def _bg(self, slide, color=C_PAPER):
        f = slide.background.fill
        f.solid()
        f.fore_color.rgb = color

    def _notes(self, slide, txt: str):
        slide.notes_slide.notes_text_frame.text = (
            f"=== NOTAS PRIVADAS ({self.issue_label}) ===\n\n"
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

    def _add_lines(self, tf, text: str, size=10.0, bold=False, italic=False, color=C_INK, align=PP_ALIGN.LEFT):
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

    def _caption_bar(self, slide, x, y, w, h, tag: str, text: str, bg=C_YELLOW, tag_color=C_RED):
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None)
        sh = self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.2)
        tf = sh.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.12); tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.03); tf.margin_bottom = Inches(0.03)
        p = tf.paragraphs[0]
        r0 = p.add_run()
        r0.text = tag.upper() + "  "
        r0.font.name = FONT; r0.font.size = Pt(10.3); r0.font.bold = True; r0.font.color.rgb = tag_color
        r1 = p.add_run()
        r1.text = text
        r1.font.name = FONT; r1.font.size = Pt(10.3); r1.font.bold = True; r1.font.color.rgb = C_INK

    def _speech_bubble(self, slide, x, y, w, h, speaker: str, quote: str, speaker_color=C_NAVY, bg=C_WHITE, size=9.5):
        self._shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None, adjust=0.14)
        sh = self._shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0, adjust=0.14)
        tf = sh.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.13); tf.margin_right = Inches(0.13)
        tf.margin_top = Inches(0.05); tf.margin_bottom = Inches(0.05)
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(2)
        rs = p0.add_run()
        rs.text = speaker.upper() + ":"
        rs.font.name = FONT; rs.font.size = Pt(8.4); rs.font.bold = True; rs.font.color.rgb = speaker_color
        p1 = tf.add_paragraph()
        rq = p1.add_run()
        rq.text = f"“{quote}”"
        rq.font.name = FONT; rq.font.size = Pt(size); rq.font.color.rgb = C_INK

    def _burst(self, slide, x, y, w, h, text: str, bg=C_RED, fg=C_YELLOW, size=10.2):
        sh = self._shape(slide, MSO_SHAPE.EXPLOSION1, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.02); tf.margin_right = Inches(0.02)
        self._add_lines(tf, text, size=size, bold=True, color=fg, align=PP_ALIGN.CENTER)

    def _fact_box(self, slide, x, y, w, h, title: str, text: str, accent=C_GREEN, bg=C_SOFT_GREEN, size=9.1):
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.05, y + 0.05, w, h, C_INK, border_rgb=None)
        self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, bg, border_rgb=C_INK, border_pt=2.0)
        hdr = self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, 0.30, accent, border_rgb=C_INK, border_pt=1.8)
        hdr.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(hdr.text_frame, title.upper(), size=8.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        tb = slide.shapes.add_textbox(Inches(x + 0.10), Inches(y + 0.34), Inches(w - 0.20), Inches(h - 0.38))
        tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(tb.text_frame, text, size=size, bold=True, color=C_INK)

    def _panel_art_fit(self, slide, img_path: Path, x, y, w, h, fill_bg=C_WHITE):
        assert img_path.exists(), f"Imagem não encontrada: {img_path}"
        self._shape(slide, MSO_SHAPE.RECTANGLE, x + 0.06, y + 0.06, w, h, C_INK, border_rgb=None)
        self._shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill_bg, border_rgb=None)
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = iw / ih
        pw, ph = w, w / ratio
        if ph > h:
            ph = h
            pw = ph * ratio
        px = x + (w - pw) / 2
        py = y + (h - ph) / 2
        slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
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
            f"{self.issue_label} · Eduardo Lopes Jonker (PPGCAP/UDESC) · {teaser}",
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

    def add_cover(
        self,
        img_path: Path,
        masthead: str,
        masthead_bg: RGBColor,
        title_lines: list[str],
        subtitle: str,
        burst_txt: str,
        burst_bg: RGBColor,
        title_color: RGBColor,
        notes: str,
    ):
        s = self.new_page()
        self._panel_art_fit(s, img_path, 0.35, 0.82, 12.63, 6.32, fill_bg=C_NAVY)

        # Cabeçalho de banca
        self._shape(s, MSO_SHAPE.RECTANGLE, 0.35, 0.22, 12.63, 0.52, masthead_bg, border_rgb=C_INK, border_pt=2.5)
        tb_top = s.shapes.add_textbox(Inches(0.50), Inches(0.25), Inches(12.33), Inches(0.45))
        tb_top.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        self._add_lines(tb_top.text_frame, masthead, size=10.6, bold=True, color=C_YELLOW, align=PP_ALIGN.CENTER)

        # Caixa de título à direita no topo
        self._shape(s, MSO_SHAPE.RECTANGLE, 5.52, 1.07, 7.22, 1.78, C_INK, border_rgb=None)
        tbox = self._shape(s, MSO_SHAPE.RECTANGLE, 5.45, 1.00, 7.22, 1.78, C_YELLOW, border_rgb=C_INK, border_pt=3.0)
        tf = tbox.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.14); tf.margin_right = Inches(0.14)
        for i, tl in enumerate(title_lines):
            pt = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            pt.alignment = PP_ALIGN.CENTER
            rt = pt.add_run()
            rt.text = tl
            rt.font.name = FONT; rt.font.size = Pt(24.5); rt.font.bold = True; rt.font.color.rgb = title_color
        ps = tf.add_paragraph(); ps.alignment = PP_ALIGN.CENTER
        rs = ps.add_run()
        rs.text = subtitle
        rs.font.name = FONT; rs.font.size = Pt(9.8); rs.font.bold = True; rs.font.color.rgb = C_NAVY

        self._burst(s, 11.05, 2.74, 1.75, 0.94, burst_txt, bg=burst_bg, fg=C_YELLOW, size=10.0)

        # Créditos
        self._shape(s, MSO_SHAPE.RECTANGLE, 6.17, 5.67, 6.58, 1.24, C_INK, border_rgb=None)
        cred = self._shape(s, MSO_SHAPE.RECTANGLE, 6.10, 5.60, 6.58, 1.24, C_WHITE, border_rgb=C_INK, border_pt=2.4)
        cred.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        cred.text_frame.margin_left = Inches(0.14); cred.text_frame.margin_right = Inches(0.14)
        self._add_lines(
            cred.text_frame,
            "ROTEIRO & PESQUISA: Eduardo Lopes Jonker (Mestrando PPGCAP/UDESC)\n"
            "ORIENTAÇÃO: Profa. Dra. Vivian Kremer Kalempa & Prof. Dr. Yuri Kaszubowski Lopes\n"
            "VERSÃO AUDITADA v6.0 · DEZEMBRO 2026 · 100% REPRODUTÍVEL E ÉTICO (UDESC 2025)",
            size=8.6, bold=True, color=C_NAVY,
        )
        self._notes(s, notes)

    def add_story_page(
        self,
        img_path: Path,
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
        self._caption_bar(s, 0.42, 0.24, 12.49, 0.62, cap_tag, narrator, bg=C_YELLOW)
        self._panel_art_fit(s, img_path, 0.42, 1.04, 8.32, 4.68, fill_bg=C_WHITE)

        b_txt, b_bg, b_fg = burst
        self._burst(s, 7.10, 0.90, 1.84, 0.85, b_txt, bg=b_bg, fg=b_fg, size=9.8)

        bh = 1.48
        gap = 0.16
        by = 1.04
        for sp, qt, scol, bbg in bubbles:
            self._speech_bubble(s, 8.96, by, 3.95, bh, sp, qt, speaker_color=scol, bg=bbg, size=9.4)
            by += bh + gap
        self._fact_box(s, 8.96, by, 3.95, 5.72 - by, fact_title, fact_body, accent=fact_accent, bg=fact_bg, size=9.0)

        self._caption_bar(s, 0.42, 5.92, 12.49, 0.82, "NOS DADOS REAIS:", bottom_strip, bg=C_WHITE)
        self._page_footer(s, teaser)
        self._notes(s, notes)

    def add_epilogue(
        self,
        img_path: Path,
        narrator: str,
        burst_txt: str,
        morais: list[tuple[str, str, RGBColor, RGBColor]],
        fim_tag: str,
        fim_body: str,
        notes: str,
    ):
        s = self.new_page()
        self._caption_bar(s, 0.42, 0.22, 12.49, 0.58, "EPÍLOGO:", narrator, bg=C_YELLOW)
        self._panel_art_fit(s, img_path, 0.42, 0.94, 7.90, 4.44, fill_bg=C_WHITE)
        self._burst(s, 6.70, 0.84, 1.86, 0.88, burst_txt, bg=C_GREEN, fg=C_YELLOW, size=9.6)

        my = 0.94
        for tit, txt, acc, bg in morais:
            self._fact_box(s, 8.54, my, 4.37, 1.03, tit, txt, accent=acc, bg=bg, size=8.4)
            my += 1.135

        self._caption_bar(s, 0.42, 5.62, 12.49, 1.14, fim_tag, fim_body, bg=C_WHITE)
        self._page_footer(s, "FIM DA EDIÇÃO! · Coleção Completa PPGCAP/UDESC")
        self._notes(s, notes)

    def save_and_mirror(self, out_path: Path):
        overflows = 0
        w_max, h_max = int(SLIDE_W) + 5000, int(SLIDE_H) + 5000
        for idx, sl in enumerate(self.prs.slides, 1):
            for sh in sl.shapes:
                if sh.left < -5000 or sh.top < -5000 or (sh.left + sh.width) > w_max or (sh.top + sh.height) > h_max:
                    overflows += 1
                    print(f"[OVERFLOW] {out_path.name} Pág {idx}: {sh.name}")
        assert overflows == 0, f"Overflows em {out_path.name}: {overflows}"
        self.prs.save(str(out_path))
        print(f"✓ Salvo: {out_path.name} ({len(self.prs.slides)} págs · {out_path.stat().st_size/1e6:.2f} MB · 0 overflows)")
        for d in [ROOT / "relatorios_pdf", ROOT / "Documentos"]:
            if d.exists():
                shutil.copy2(out_path, d / out_path.name)


# =============================================================================
# EDIÇÃO Nº 02 — BIBLIO-NOW & PROTOCOLO SIGMA
# =============================================================================
def build_biblio_now():
    b = ComicIssueBuilder("EDIÇÃO Nº 02 · BIBLIO-NOW & PROTOCOLO SIGMA", total_pages=6)
    b.add_cover(
        HQ_DIR / "hq_bn_01_capa.jpg",
        "EDIÇÃO ESPECIAL Nº 02  ★  ENGENHARIA BIBLIOGRÁFICA  ★  PPGCAP / UDESC  ★  SHA-256",
        C_BLUE,
        ["BIBLIO-NOW:", "CAÇADOR DE ARTIGOS!"],
        "Como automatizar buscas científicas (Scopus, OpenAlex, Crossref, arXiv) com prova criptográfica!",
        "99,1%\nSUCESSO!",
        C_RED,
        C_NAVY,
        "Apresente a Edição Nº 02 da coleção em quadrinhos: a história do Biblio-Now, o sistema criado no mestrado para caçar, deduplicar, traduzir e certificar artigos científicos com hash SHA-256.",
    )
    b.add_story_page(
        HQ_DIR / "hq_bn_02_caos.jpg",
        "CAPÍTULO 1:",
        "TODO PESQUISADOR CONHECE ESSE PESADELO: 50 ABAS ABERTAS, PDFS DUPLICADOS E DOIs PERDIDOS!",
        [
            ("Eduardo", "Não dá mais para baixar centenas de artigos na mão, perder qual base veio de onde e acabar com dezenas de cópias repetidas na pasta!", C_RED, C_WHITE),
            ("Robô Biblio-Now", "Calma! Vamos criar pesquisas separadas por tema, blocos com operador OU e sugestão inteligente de palavras-chave — tudo rastreado!", C_BLUE, C_SOFT_BLUE),
        ],
        ("SOCORRO!\n50 ABAS!", C_RED, C_YELLOW),
        "O QUE NASCEU EM biblio_now/",
        "• Pesquisas isoladas por projeto\n• Operador lógico OU entre blocos\n• Sugestão automática de termos\n• Pasta relatorios/ e painel web",
        "O Biblio-Now nasceu de uma dor real da pós-graduação: transformar uma rotina caótica de planilhas soltas em uma linha de montagem científica 100% reproduzível!",
        "Próxima página: a caçada multibase + API Scopus!",
        "Explique como o Biblio-Now resolve o caos da revisão de literatura separando projetos e registrando cada consulta.",
        fact_accent=C_BLUE, fact_bg=C_SOFT_BLUE,
    )
    b.add_story_page(
        FIGS_DF / "arquitetura_biblio_now_integridade.png",
        "CAPÍTULO 2:",
        "O BIBLIO-NOW DISPARA CONSULTAS EM MÚLTIPLAS BASES AO MESMO TEMPO E DEDUPLICA PELO DOI!",
        [
            ("Robô Biblio-Now", "Conectei a API oficial da Scopus (Elsevier), OpenAlex, Crossref e arXiv! Quando o mesmo artigo vem de 3 bases, eu reconheço o DOI e salvo só 1 vez!", C_TEAL, C_SOFT_GREEN),
            ("Eduardo", "E o melhor: consolidamos 2.452 obras únicas e 1.159 PDFs locais com taxa de sucesso de download de 99,1%!", C_NAVY, C_WHITE),
        ],
        ("BEEP!\nAPI SCOPUS!", C_GREEN, C_YELLOW),
        "RESULTADO DA CAÇADA REAL",
        "• 2.452 obras únicas consolidadas\n• 1.159 PDFs no acervo artigos/\n• Taxa download: 99,1% (Wilson 95%)\n• API Scopus integrada (.env seguro)",
        "Cada artigo é conferido pelo DOI oficial — zero referências inventadas ou alucinadas por IA generativa, cumprindo rigorosamente o Guia Ético da UDESC (2025)!",
        "Próxima página: o escudo criptográfico do Protocolo SIGMA!",
        "Mostre a arquitetura real do Biblio-Now (figura oficial do repositório) destacando a integração com a API Elsevier/Scopus e validação por DOI.",
        fact_accent=C_GREEN, fact_bg=C_SOFT_GREEN,
    )
    b.add_story_page(
        FIGS_DF / "fluxo_protocolo_sigma_artigos.png",
        "CAPÍTULO 3:",
        "ENTRA EM CENA O PROTOCOLO SIGMA: CADA PDF RECEBE UM SELO CRIPTOGRÁFICO SHA-256 IMUTÁVEL!",
        [
            ("Eduardo", "Se uma banca ou auditor perguntar 'de onde veio este artigo e quando foi baixado?', o Protocolo SIGMA prova com cadeia de hashes SHA-256!", C_NAVY, C_WHITE),
            ("Robô Biblio-Now", "Gero automaticamente fichamento.xlsx, registro_buscas.csv, matriz estatística da baixa e o laudo protocolo_sigma_base_artigos.pdf!", C_BLUE, C_SOFT_BLUE),
        ],
        ("SHA-256!\nBLINDADO!", C_NAVY, C_YELLOW),
        "PROTOCOLO SIGMA AUDITADO",
        "• Cadeia criptográfica SHA-256\n• 667 PDFs conferidos (~1,4 GB)\n• 7 execuções registradas em log\n• Matriz estatística de cobertura",
        "Com o Protocolo SIGMA, a revisão bibliográfica deixa de ser 'caixa-preta' e ganha trilha forense de integridade — igual a um cartório digital para ciência!",
        "Próxima página: tradução local PT-BR sem travar!",
        "Destaque o diferencial raro do Protocolo SIGMA: prova criptográfica de integridade dos downloads e das consultas executadas.",
        fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
    )
    b.add_story_page(
        HQ_DIR / "hq_bn_05_traducao.png",
        "CAPÍTULO 4:",
        "E PARA LER TUDO EM PORTUGUÊS? UM PIPELINE LOCAL BLINDADO GERA PDFs E EPUBs POR EIXO!",
        [
            ("Robô Biblio-Now", "No começo, um PDF quebrado derrubava o lote inteiro! Aí separei cada PDF num subprocesso isolado — se um falhar, o resto segue firme!", C_ORANGE, C_YELLOW),
            ("Eduardo", "E a rotina diária atualizacao_diaria_artigos.sh mantém o acervo vivo, entregando cópias traduzidas em PDF e EPUB por eixo temático!", C_GREEN, C_SOFT_GREEN),
        ],
        ("ZAP!\nPDF + EPUB!", C_ORANGE, C_YELLOW),
        "ENGENHARIA RESILIENTE",
        "• Tradução local EN→PT e ES→PT\n• Isolamento contra segfault find_tables\n• Saída dupla: pdf/ e epub/ por eixo\n• Atualização diária automatizada",
        "A solução técnica do commit a435c49 (subprocesso isolado por PDF) transformou um tradutor frágil numa linha robusta para ler artigos até no celular ou e-reader!",
        "Última página: o grande legado do Biblio-Now!",
        "Mostre o aprendizado real de engenharia de software (correção do segfault em find_tables) e a utilidade prática dos EPUBs por eixo.",
        fact_accent=C_ORANGE, fact_bg=C_YELLOW,
    )
    b.add_epilogue(
        HQ_DIR / "hq_03_biblioteca_prisma.jpg",
        "COM O BIBLIO-NOW, A PESQUISA CIENTÍFICA GANHOU VELOCIDADE, RIGOR E PROVA DE INTEGRIDADE!",
        "100%\nAUDITÁVEL!",
        [
            ("1. MULTIBASE + SCOPUS", "OpenAlex, Crossref, arXiv, CAPES e API oficial Elsevier/Scopus integradas.", C_BLUE, C_SOFT_BLUE),
            ("2. ZERO ALUCINAÇÃO", "100% das referências conferidas pelo DOI oficial e salvas com PDF local.", C_GREEN, C_SOFT_GREEN),
            ("3. SELO SIGMA SHA-256", "Cada busca e download registrado com hash criptográfico e relatório PDF.", C_NAVY, C_SOFT_BLUE),
            ("4. PRONTO PARA TODOS", "Traduz localmente para PT-BR (PDF + EPUB) e segue o Guia Ético UDESC 2025.", C_ORANGE, C_YELLOW),
        ],
        "FIM DA EDIÇÃO Nº 02!",
        "Biblio-Now & Protocolo SIGMA — criado por Eduardo Lopes Jonker (PPGCAP / CCT / UDESC). Veja o relatório completo em relatorios_pdf/protocolo_sigma_base_artigos.pdf e docs/relatorio.biblionow.pdf!",
        "Encerre a Edição 02 reforçando que o Biblio-Now é um artefato de software reutilizável por qualquer pesquisador do PPGCAP/UDESC.",
    )
    b.save_and_mirror(ROOT / "revista_hq_biblio_now.pptx")


# =============================================================================
# EDIÇÃO Nº 03 — MISSÃO PBS (PRISMA 2020, SSF, PICOC & NIST)
# =============================================================================
def build_pbs():
    b = ComicIssueBuilder("EDIÇÃO Nº 03 · MISSÃO PBS (PRISMA 2020 + SSF)", total_pages=6)
    b.add_cover(
        HQ_DIR / "hq_03_biblioteca_prisma.jpg",
        "EDIÇÃO ESPECIAL Nº 03  ★  PESQUISA BIBLIOGRÁFICA SISTEMÁTICA  ★  PRISMA 2020 + PICOC",
        C_GREEN,
        ["MISSÃO PBS:", "5.330 → 245!"],
        "A expedição científica de Gil, Volpato e Ferenhof que descobriu a ilha vazia do setor público!",
        "APENAS 1\nESTUDO!",
        C_RED,
        C_GREEN,
        "Apresente a Edição Nº 03: como a Pesquisa Bibliográfica Sistemática (PBS) provou com números exatos (5.330 → 245) a lacuna inédita da dissertação.",
    )
    b.add_story_page(
        FIGS_DF / "articulacao_tripartite_gil_volpato_ferenhof.png",
        "CAPÍTULO 1:",
        "PARA UMA REVISÃO INVENCÍVEL, UNIMOS TRÊS GIGANTES DA METODOLOGIA — EM VEZ DE ESCOLHER SÓ UM!",
        [
            ("Eduardo", "Gil garante o delineamento empírico sólido; Volpato amarra a lógica dedutiva e o texto sem enrolação; e Ferenhof traz o método SSF atualizado para a era da IA (Biblios 2025)!", C_NAVY, C_WHITE),
            ("Robô FDPA", "Juntos eles formam uma aliança tripartite perfeita: nenhum ponto cego entre coleta, análise, síntese e redação científica!", C_GREEN, C_SOFT_GREEN),
        ],
        ("ALIANÇA\nTRIPARTITE!", C_GREEN, C_YELLOW),
        "POR QUE MESCLAR OS 3?",
        "• Gil: delineamento e validade\n• Volpato: método lógico-dedutivo\n• Ferenhof (2025): SSF em 4 fases + IA\n• 41 obras seminais no OpenAlex",
        "A força está na complementaridade: Gil diz COMO estruturar a pesquisa, Volpato diz COMO provar com rigor lógico e Ferenhof diz COMO revisar a literatura com IA auditável!",
        "Próxima página: o grande funil PRISMA 2020!",
        "Explique por que combinar Gil, Volpato e Ferenhof (DOI: 10.5195/biblios.2025.1317) é muito mais produtivo do que escolher apenas um autor metodológico.",
        fact_accent=C_GREEN, fact_bg=C_SOFT_GREEN,
    )
    b.add_story_page(
        FIG_PRISMA,
        "CAPÍTULO 2:",
        "HORA DE FILTRAR A MONTANHA! 5.330 REGISTROS ENTRARAM NO FUNIL PRISMA 2020 AUDITADO EM 13/12/2026!",
        [
            ("Robô FDPA", "Começamos com 5.330 registros (691 de Scopus/IEEE + 4.639 de OpenAlex/CAPES/Paperpile). Tirando duplicatas sobraram 3.020 únicos!", C_BLUE, C_SOFT_BLUE),
            ("Eduardo", "Depois dos critérios objetivos (2.151), triagem (855) e texto completo (230), ficamos com 190 diretos + 55 de snowballing = 245 estudos incluídos!", C_NAVY, C_WHITE),
        ],
        ("5.330 →\n245!", C_BLUE, C_YELLOW),
        "FUNIL PRISMA AUDITADO",
        "• Identificados: 5.330 registros\n• Únicos (CO1): 3.020 obras\n• Elegíveis texto completo: 190\n• + 55 snowballing = 245 finais!",
        "Nenhuma escolha 'no chutômetro': cada exclusão foi registrada por critério objetivo (CO1–CO5) e de conteúdo (CI1–CI4), totalmente reproduzível em scripts/rsl_prisma.py!",
        "Próxima página: a descoberta da ilha vazia com a lupa PICOC!",
        "Apresente o funil real atualizado em 13/12/2026 (5.330 → 245), destacando que o funil antigo (274) foi formalmente arquivado.",
        fact_accent=C_BLUE, fact_bg=C_SOFT_BLUE,
    )
    b.add_story_page(
        HQ_DIR / "hq_pbs_04_lacuna.jpg",
        "CAPÍTULO 3:",
        "COM A LUPA PICOC SOBRE OS 245 ESTUDOS, REVELOU-SE O TESOURO: A ILHA QUASE VAZIA DA CIÊNCIA!",
        [
            ("Eduardo", "Olha que descoberta incrível: 86,1% dos artigos só param na PREVISÃO! Apenas 3,3% prescrevem com otimização e só 20,4% avaliam as explicações XAI!", C_RED, C_SOFT_RED),
            ("Robô FDPA", "E no Setor Público (17,1%)... APENAS 1 ÚNICO ESTUDO NO MUNDO reúne comparação, avaliação de XAI e decisão otimizada! Bandeira fincada!", C_GREEN, C_SOFT_GREEN),
        ],
        ("EUREKA!\nSÓ 1 NO\nMUNDO!", C_RED, C_YELLOW),
        "LACUNA MEDIDA (PICOC)",
        "• 86,1% só preveem falhas\n• Apenas 3,3% prescrevem (MILP)\n• Só 20,4% avaliam XAI\n• Apenas 1 estudo fecha o PICOC público!",
        "A análise PICOC prova matematicamente que nossa dissertação não é 'mais do mesmo' — ela preenche exatamente o ponto vazio entre IA explicável, otimização e setor público!",
        "Próxima página: qualidade Q1–Q4 e caça aos vieses NIST!",
        "Use a metáfora da ilha vazia (arte gerada sob medida!) para fixar os números do PICOC na memória da banca.",
        fact_accent=C_RED, fact_bg=C_SOFT_RED,
    )
    b.add_story_page(
        HQ_DIR / "hq_pbs_05_nist.png",
        "CAPÍTULO 4:",
        "NÃO BASTA LER OS ARTIGOS: CRIAMOS UM MODELO MATEMÁTICO DE QUALIDADE E CAÇAMOS 14 VIESES!",
        [
            ("Eduardo", "Cada um dos 245 estudos recebeu nota ponderada (Q1–Q4) com teste de sensibilidade — e ainda mapeamos 1.304 artigos pela taxonomia NIST SP 1270!", C_NAVY, C_WHITE),
            ("Robô FDPA", "Também fizemos autoavaliação honesta de 14 vieses da nossa própria pesquisa e corrigimos DeLong exato e imputação antes da defesa!", C_GREEN, C_SOFT_GREEN),
        ],
        ("ZERO\nVIÉS!", C_NAVY, C_YELLOW),
        "RIGOR & TRANSPARÊNCIA",
        "• Modelo Q1–Q4 + sensibilidade\n• vieses.pdf: 1.304 artigos (NIST SP 1270)\n• 14 vieses autoavaliados\n• Próximo passo: Kappa humano",
        "O relatório vieses.pdf e o modelo matemático da PBS elevam a revisão de literatura ao nível de periódico internacional — com transparência até sobre o viés de disponibilidade!",
        "Última página: PBS blindada e artigo com 100% DOIs!",
        "Mostre o amadurecimento metodológico: Q1–Q4, NIST SP 1270, 14 vieses autoavaliados e o plano claro de dupla conferência (Kappa) com os orientadores.",
        fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
    )
    b.add_epilogue(
        HQ_DIR / "hq_pbs_04_picoc.png",
        "A MISSÃO PBS ESTÁ PRONTA: FUNIL AUDITADO, ARTIGO COM 100% DOIs E LACUNA CIENTÍFICA COMPROVADA!",
        "PBS\nBLINDADA!",
        [
            ("1. RELATÓRIO PBS.pdf", "31 páginas completas com funil 5.330→245, PICOC, Q1–Q4 e metodologia tripartite.", C_GREEN, C_SOFT_GREEN),
            ("2. ARTIGO COM 100% DOIs", "artigo_pbs_prescritiva_xai_governanca.docx/.pdf pronto para submissão.", C_BLUE, C_SOFT_BLUE),
            ("3. 41 OBRAS SEMINAIS", "Conferidas no OpenAlex e conciliadas com cada módulo prático da dissertação.", C_NAVY, C_SOFT_BLUE),
            ("4. PRÓXIMA MISSÃO", "Validação humana amostral (Kappa de Cohen) pactuada com os orientadores!", C_ORANGE, C_YELLOW),
        ],
        "FIM DA EDIÇÃO Nº 03!",
        "Missão PBS — Eduardo Lopes Jonker (PPGCAP / CCT / UDESC). Documentos oficiais: relatorios_pdf/PBS.pdf, Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.pdf e vieses.pdf!",
        "Encerre destacando que o gráfico PICOC ao lado resume em 5 segundos a justificativa científica inteira da dissertação.",
    )
    b.save_and_mirror(ROOT / "revista_hq_pbs.pptx")


# =============================================================================
# EDIÇÃO Nº 04 — SISTEMA DE FROTAS FDPA (ENGENHARIA, FASTAPI & LGPD)
# =============================================================================
def build_sistema_frotas():
    b = ComicIssueBuilder("EDIÇÃO Nº 04 · SISTEMA DE FROTAS FDPA", total_pages=6)
    b.add_cover(
        HQ_DIR / "hq_08_teia_oficinas.jpg",
        "EDIÇÃO ESPECIAL Nº 04  ★  ENGENHARIA DE SOFTWARE PÚBLICO  ★  FASTAPI + PYQT6 + LGPD",
        C_NAVY,
        ["SISTEMA DE FROTAS", "MOTOR FDPA!"],
        "Dos dados brutos à sala de comando: 216 scripts, 112 rotas FastAPI, 38 indicadores GFI e Pytest 20/20!",
        "PYTEST\n20/20!",
        C_GREEN,
        C_NAVY,
        "Apresente a Edição Nº 04: como a pesquisa científica virou um software público completo, seguro, auditável e pronto para uso em secretarias e prefeituras.",
    )
    b.add_story_page(
        CHARTS / "fig64_pipeline_arquitetura_integrada.png",
        "CAPÍTULO 1:",
        "NÃO FICOU SÓ NO PAPEL! CONSTRUÍMOS UMA TORRE DE SOFTWARE EM 4 CAMADAS INTEGRADAS!",
        [
            ("Eduardo", "Na base está o Pipeline Científico (01–09) com 216 scripts e 81.573 linhas de código! Acima dele roda uma API FastAPI assíncrona com 112 rotas!", C_NAVY, C_WHITE),
            ("Robô FDPA", "E na ponta o servidor escolhe: usa o painel Web no navegador, o Aplicativo Desktop nativo em PyQt6 ou conversa com o Copiloto de IA!", C_GREEN, C_SOFT_GREEN),
        ],
        ("216 SCRIPTS!\n112 ROTAS!", C_BLUE, C_YELLOW),
        "ARQUITETURA EM 4 CAMADAS",
        "• Camada 1: Pipeline Científico 01–09\n• Camada 2: API FastAPI (112 rotas)\n• Camada 3: Web + App Desktop PyQt6\n• Camada 4: Enterprise & LGPD",
        "Tudo conectado sobre bancos SQLite analíticos (resultados_dissertacao.db), Parquet colunar e grafo Neo4j local — arquitetura limpa, modular e 100% open-source!",
        "Próxima página: a sala de controle dos 38 indicadores GFI!",
        "Apresente a maturidade de engenharia: não é um notebook solto, mas um sistema completo em 4 camadas documentado em README.pdf.",
        fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
    )
    b.add_story_page(
        FIGS_DF / "fig92_antieconomicidade_lgpd.png",
        "CAPÍTULO 2:",
        "NO COCKPIT DO GESTOR: 38 INDICADORES GFI, ALERTAS DE ANOMALIA E RADAR DE 242 CARROS PARA LEILÃO!",
        [
            ("Gestor da Frota", "Com 1 clique no dashboard eu vejo os 38 Indicadores GFI da Cartilha SEA/SC 2026, o mapa das oficinas e os 242 veículos que já gastaram > 40% do valor contábil!", C_GREEN, C_SOFT_GREEN),
            ("Eduardo", "E o Copiloto de IA explica cada alerta com SHAP em português claro — sempre mantendo a placa pseudonimizada e a decisão na mão do gestor!", C_NAVY, C_WHITE),
        ],
        ("38 GFI +\n242 CARROS!", C_ORANGE, C_YELLOW),
        "ENTREGA PRÁTICA SEA/SC",
        "• 38 Indicadores GFI padronizados\n• Radar: 242 carros (> 40% venal)\n  somando R$ 11,69M históricos\n• Dashboard Web + Copiloto CLI/API",
        "O sistema substitui planilhas manuais fragmentadas por indicadores padronizados em tempo real, listagens auditáveis para comissões de leilão e alertas preventivos!",
        "Próxima página: a fortaleza digital Security-by-Design!",
        "Mostre o gráfico LGPD-safe de antieconomicidade (sem placas reais!) e como o gestor opera o dashboard e o app PyQt6 no dia a dia.",
        fact_accent=C_ORANGE, fact_bg=C_YELLOW,
    )
    b.add_story_page(
        HQ_DIR / "hq_04_faxina_dados.jpg",
        "CAPÍTULO 3:",
        "SEGURANÇA NÃO É REMENDO: O SISTEMA NASCEU COMO UMA FORTALEZA DIGITAL (SECURITY-BY-DESIGN)!",
        [
            ("Robô FDPA", "Senhas protegidas com Argon2id, tokens JWT, perfis RBAC, cabeçalhos OWASP e cofre de senhas (.env fora do código)! Zero segredos expostos!", C_BLUE, C_SOFT_BLUE),
            ("Eduardo", "E para a LGPD: Microsoft Presidio + HMAC-SHA256 limpam nomes, CPFs e placas, enquanto o Ledger JSONL grava cada ação numa trilha imutável!", C_GREEN, C_SOFT_GREEN),
        ],
        ("BLINDADO!\nOWASP+LGPD", C_NAVY, C_YELLOW),
        "CAMADA ENTERPRISE / LGPD",
        "• RBAC + Argon2id + JWT + OWASP\n• Microsoft Presidio + HMAC-SHA256\n• Cofre de senhas (cofre_senhas/)\n• trilha_auditoria_ledger.jsonl",
        "Projetado para passar no crivo de órgãos de controle (TCE-SC) e auditorias de segurança: proteção de dados pessoais desde o desenho (Art. 20 LGPD e Lei 14.133/2021)!",
        "Próxima página: o teste de fogo Linux × Windows 11!",
        "Enfatize as práticas DevSecOps e LGPD já implementadas no código (sem hardcode de segredos, Argon2id, ledger imutável).",
        fact_accent=C_NAVY, fact_bg=C_SOFT_BLUE,
    )
    b.add_story_page(
        HQ_DIR / "hq_sys_05_cross.png",
        "CAPÍTULO 4:",
        "TESTE DE FOGO: RODAMOS TUDO EM LINUX UBUNTU E WINDOWS 11 PRO — E OS CENTAVOS BATERAM EXATOS!",
        [
            ("Robô FDPA", "20 de 20 checkpoints aprovados nos dois sistemas operacionais! Economia MILP S0: R$ 6.990.697,14 no Linux e R$ 6.990.697,14 no Windows — DRIFT ZERO!", C_RED, C_SOFT_RED),
            ("Eduardo", "Além disso, passamos em 20/20 testes automatizados do Pytest e em 1.000 repetições bootstrap de robustez com 100% de estabilidade decisória!", C_GREEN, C_SOFT_GREEN),
        ],
        ("DRIFT:\nR$ 0,00!", C_RED, C_YELLOW),
        "HOMOLOGAÇÃO CERTIFICADA",
        "• Cross-platform: Linux × Windows 11\n• Diferença numérica: R$ 0,00 exato\n• Pytest: 20/20 PASSED (100%)\n• Robustez: 1.000× bootstrap",
        "Reprodutibilidade não é promessa — está certificada em resultado.pdf e certificado_reprodutibilidade_cientifica.json com execução limpa em máquinas independentes!",
        "Última página: pronto para escalar pelo Brasil!",
        "Mostre o peso científico e de engenharia dessa homologação cross-platform: zero drift numérico entre Python 3.14 (Linux) e Python 3.15 (Windows 11).",
        fact_accent=C_RED, fact_bg=C_SOFT_RED,
    )
    b.add_epilogue(
        HQ_DIR / "hq_09_maquina_preventiva.jpg",
        "O SISTEMA DE FROTAS FDPA ESTÁ PRONTO PARA TRANSFORMAR DADOS PÚBLICOS EM SERVIÇO MELHOR!",
        "PRONTO P/\nESCALAR!",
        [
            ("1. CÓDIGO AUDITADO", "216 scripts, 81.573 linhas, 112 rotas FastAPI e Pytest 20/20 aprovado.", C_NAVY, C_SOFT_BLUE),
            ("2. DECISÃO ACIONÁVEL", "38 indicadores GFI, 662 alertas explicados (SHAP) e 242 carros no radar de leilão.", C_GREEN, C_SOFT_GREEN),
            ("3. SEGURANÇA & LGPD", "Argon2id, RBAC, Presidio, HMAC-SHA256 e trilha de auditoria imutável.", C_BLUE, C_SOFT_BLUE),
            ("4. HUMANO NO COMANDO", "Software livre reproduzível, auditável pelo TCE-SC e a serviço do cidadão!", C_ORANGE, C_YELLOW),
        ],
        "FIM DA EDIÇÃO Nº 04!",
        "Sistema de Frotas FDPA — Eduardo Lopes Jonker (PPGCAP / CCT / UDESC). Documentação técnica completa em README.pdf (v6.0) e relatorios_pdf/README_SISTEMA_FROTAS.pdf!",
        "Encerre a coleção celebrando o ecossistema completo: pesquisa rigorosa + software real pronto para gerar impacto público.",
    )
    b.save_and_mirror(ROOT / "revista_hq_sistema_frotas.pptx")


def main():
    print("=" * 74)
    print("GERANDO COLEÇÃO DE REVISTAS EM QUADRINHOS (EDIÇÕES 02, 03 E 04)")
    print("=" * 74)
    build_biblio_now()
    build_pbs()
    build_sistema_frotas()
    print("=" * 74)
    print("TODAS AS 3 REVISTAS GERADAS E ESPELHADAS COM SUCESSO!")
    print("=" * 74)


if __name__ == "__main__":
    main()
