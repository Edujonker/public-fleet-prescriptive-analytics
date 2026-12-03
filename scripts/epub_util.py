# -*- coding: utf-8 -*-
"""Utilitário mínimo para gerar EPUB 3 sem dependências externas (zipfile + lxml + PyMuPDF + Pillow)."""
from __future__ import annotations
import hashlib
import html
import io
import re
import uuid
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

NS = 'xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}" lang="{lang}"'
CSS_BASE = """
body { font-family: serif; line-height: 1.45; margin: 0 4%; }
h1 { font-size: 1.6em; margin: 1.2em 0 .6em; line-height: 1.2; }
h2 { font-size: 1.3em; margin: 1.1em 0 .4em; } h3 { font-size: 1.1em; margin: 1em 0 .3em; } h4 { font-size: 1em; margin: .8em 0 .2em; }
p { margin: 0 0 .7em; text-align: justify; } img { max-width: 100%; height: auto; }
table { border-collapse: collapse; width: 100%; font-size: .85em; margin: .8em 0; }
th { background: #dbe4f0; text-align: left; } th, td { border: 1px solid #aab; padding: 2px 4px; vertical-align: top; }
pre { font-family: monospace; font-size: .72em; white-space: pre-wrap; word-wrap: break-word; background: #f3f3f3; padding: .4em; }
code { font-family: monospace; font-size: .85em; }
figure { margin: .8em 0; text-align: center; } figcaption { font-size: .85em; color: #444; }
.fonte { font-size: .8em; color: #555; } .centro { text-align: center; }
.caso, .alerta, .roteiro, .teste { border-left: 3px solid #0b4a8f; background: #eef5fc; padding: .3em .7em; margin: .8em 0; }
.alerta { border-color: #e08600; background: #fff3e0; } .roteiro { border-color: #999; background: #f4f4f4; }
.ok { color: #0a7a2f; font-weight: bold; } .falha { color: #b00020; font-weight: bold; }
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def jpeg_bytes(data: bytes, largura: int = 1100, qualidade: int = 80) -> tuple[bytes, str]:
    """Reduz a imagem; devolve (bytes, extensão). Mantém PNG apenas quando há transparência real."""
    im = Image.open(io.BytesIO(data))
    transparente = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if im.width > largura:
        im = im.resize((largura, max(1, int(im.height * largura / im.width))), Image.LANCZOS)
    buf = io.BytesIO()
    if transparente:
        im = im.convert("RGBA")
        fundo = Image.new("RGB", im.size, "white")
        fundo.paste(im, mask=im.split()[-1])
        im = fundo
    im.convert("RGB").save(buf, "JPEG", quality=qualidade, optimize=True)
    return buf.getvalue(), "jpg"


class Epub:
    def __init__(self, titulo: str, autor: str, idioma: str = "pt-BR", descricao: str = "", css: str = CSS_BASE):
        self.titulo, self.autor, self.idioma, self.descricao, self.css = titulo, autor, idioma, descricao, css
        self.id = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, titulo + autor))
        self.caps: list[dict] = []     # arquivo, titulo, nivel, linear
        self.imagens: dict[str, bytes] = {}
        self._hash_img: dict[str, str] = {}
        self.capa: str | None = None

    def add_imagem(self, data: bytes, ext: str = "jpg") -> str:
        h = hashlib.md5(data).hexdigest()
        if h in self._hash_img:
            return self._hash_img[h]
        nome = f"img{len(self.imagens) + 1:05d}.{ext}"
        self.imagens[nome] = data
        self._hash_img[h] = nome
        return nome

    def definir_capa(self, data_jpeg: bytes):
        self.capa = self.add_imagem(data_jpeg, "jpg")

    @staticmethod
    def _reparar(corpo: str) -> str:
        """Garante XHTML bem formado: tenta XML estrito; se falhar, repara com o parser HTML do lxml."""
        from lxml import etree, html as lh
        try:
            etree.fromstring(f'<div xmlns="http://www.w3.org/1999/xhtml">{corpo}</div>')
            return corpo
        except etree.XMLSyntaxError:
            frag = lh.fragment_fromstring(corpo, create_parent="div")
            return "".join(etree.tostring(c, method="xml", encoding="unicode") for c in frag) if len(frag) else esc(frag.text or "")

    def add_capitulo(self, titulo: str, corpo: str, nivel: int = 1, nav: bool = True) -> str:
        corpo = self._reparar(corpo)
        arq = f"cap{len(self.caps) + 1:04d}.xhtml"
        self.caps.append(dict(arquivo=arq, titulo=titulo, nivel=nivel, corpo=corpo, nav=nav))
        return arq

    # --- serialização ---------------------------------------------------
    def _xhtml(self, titulo: str, corpo: str) -> str:
        return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
                f'<html {NS.format(lang=self.idioma)}><head><meta charset="utf-8"/><title>{esc(titulo)}</title>'
                '<link rel="stylesheet" type="text/css" href="estilo.css"/></head>'
                f'<body>{corpo}</body></html>')

    def _nav(self) -> str:
        itens, pilha = [], 0
        for c in self.caps:
            if not c["nav"]:
                continue
            while pilha < c["nivel"]:
                itens.append("<ol>"); pilha += 1
            while pilha > c["nivel"]:
                itens.append("</ol></li>"); pilha -= 1
            itens.append(f'<li><a href="{c["arquivo"]}">{esc(c["titulo"])}</a>')
            itens.append("</li>")
        while pilha > 0:
            itens.append("</ol>"); pilha -= 1
        # abre/fecha <li> de forma válida: aninhamento simples (um nível de sub-lista dentro de <li>)
        return self._nav_valida()

    def _nav_valida(self) -> str:
        """Gera <ol> aninhado válido: itens de nível 2 ficam dentro do <li> do último item de nível 1."""
        partes, aberto_sub, aberto_li = ['<ol>'], False, False
        for c in (x for x in self.caps if x["nav"]):
            link = f'<a href="{c["arquivo"]}">{esc(c["titulo"])}</a>'
            if c["nivel"] <= 1:
                if aberto_sub:
                    partes.append("</ol>"); aberto_sub = False
                if aberto_li:
                    partes.append("</li>")
                partes.append(f"<li>{link}"); aberto_li = True
            else:
                if not aberto_li:
                    partes.append("<li><span>…</span>"); aberto_li = True
                if not aberto_sub:
                    partes.append("<ol>"); aberto_sub = True
                partes.append(f"<li>{link}</li>")
        if aberto_sub:
            partes.append("</ol>")
        if aberto_li:
            partes.append("</li>")
        partes.append("</ol>")
        return "".join(partes)

    def salvar(self, caminho: Path):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        itens_manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                          '<item id="css" href="estilo.css" media-type="text/css"/>',
                          '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>']
        spine = []
        for i, c in enumerate(self.caps, 1):
            itens_manifest.append(f'<item id="c{i}" href="{c["arquivo"]}" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="c{i}"/>')
        for nome in self.imagens:
            props = ' properties="cover-image"' if nome == self.capa else ""
            itens_manifest.append(f'<item id="{nome.split(".")[0]}" href="img/{nome}" media-type="image/jpeg"{props}/>')
        opf = ('<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid">'
               f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bid">{self.id}</dc:identifier>'
               f'<dc:title>{esc(self.titulo)}</dc:title><dc:creator>{esc(self.autor)}</dc:creator><dc:language>{self.idioma}</dc:language>'
               + (f'<dc:description>{esc(self.descricao)}</dc:description>' if self.descricao else "")
               + f'<meta property="dcterms:modified">{agora}</meta></metadata>'
               f'<manifest>{"".join(itens_manifest)}</manifest><spine toc="ncx"><itemref idref="nav" linear="no"/>{"".join(spine)}</spine></package>')
        nav = self._xhtml("Sumário", f'<nav epub:type="toc" id="toc"><h1>Sumário</h1>{self._nav()}</nav>')
        pontos = []
        for i, c in enumerate((x for x in self.caps if x["nav"]), 1):
            pontos.append(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{esc(c["titulo"])}</text></navLabel><content src="{c["arquivo"]}"/></navPoint>')
        ncx = ('<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
               f'<head><meta name="dtb:uid" content="{self.id}"/></head><docTitle><text>{esc(self.titulo)}</text></docTitle>'
               f'<navMap>{"".join(pontos)}</navMap></ncx>')
        with zipfile.ZipFile(caminho, "w") as z:
            z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
            z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                       '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',
                       compress_type=zipfile.ZIP_DEFLATED)
            z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr("OEBPS/toc.ncx", ncx, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr("OEBPS/estilo.css", self.css, compress_type=zipfile.ZIP_DEFLATED)
            for c in self.caps:
                z.writestr("OEBPS/" + c["arquivo"], self._xhtml(c["titulo"], c["corpo"]), compress_type=zipfile.ZIP_DEFLATED)
            for nome, dados in self.imagens.items():
                z.writestr("OEBPS/img/" + nome, dados, compress_type=zipfile.ZIP_STORED)


def capa_jpeg(titulo: str, subtitulo: str = "", autor: str = "", cor=(11, 58, 110)) -> bytes:
    """Capa simples (1200 × 1800) gerada com Pillow."""
    from PIL import ImageDraw, ImageFont
    W, H = 1200, 1800
    im = Image.new("RGB", (W, H), cor)
    d = ImageDraw.Draw(im)
    fonte = lambda t, s: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{t}.ttf", s)

    def bloco(txt, f, y, cor_txt=(255, 255, 255), largura=22):
        import textwrap
        for linha in textwrap.wrap(txt, width=largura):
            w = d.textlength(linha, font=f)
            d.text(((W - w) / 2, y), linha, font=f, fill=cor_txt)
            y += int(f.size * 1.25)
        return y
    y = bloco(titulo, fonte("-Bold", 96), 420, largura=18)
    if subtitulo:
        y = bloco(subtitulo, fonte("", 48), y + 60, (207, 224, 243), largura=34)
    if autor:
        bloco(autor, fonte("", 44), H - 330, (255, 255, 255), largura=34)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return buf.getvalue()


# ───────────────────────── PDF → EPUB (reflowable) ─────────────────────────
def _span_html(sp) -> str:
    t = esc(sp["text"])
    if not t.strip():
        return t
    f = sp.get("flags", 0)
    if f & 16 or "Bold" in sp.get("font", ""):
        t = f"<strong>{t}</strong>"
    if f & 2 or "Italic" in sp.get("font", "") or "Oblique" in sp.get("font", ""):
        t = f"<em>{t}</em>"
    return t


def pdf_para_epub(pdf: Path, saida: Path, titulo: str, autor: str, descricao: str = "", paginas_por_parte: int = 10) -> dict:
    import pymupdf
    doc = pymupdf.open(pdf)
    n = doc.page_count
    ep = Epub(titulo, autor, descricao=descricao or f"Versão digital reflowable de {pdf.name}.")
    # tamanho de fonte do corpo e linhas repetidas (cabeçalho/rodapé)
    cont, linhas_pag = Counter(), Counter()
    amostra = range(0, n, max(1, n // 40))
    for i in amostra:
        d = doc[i].get_text("dict")
        vistos = set()
        for b in d["blocks"]:
            if b["type"] != 0:
                continue
            for l in b["lines"]:
                txt = "".join(s["text"] for s in l["spans"]).strip()
                for s in l["spans"]:
                    cont[round(s["size"], 1)] += len(s["text"].strip())
                chave = re.sub(r"\d+", "#", txt)[:80]
                if chave and chave not in vistos:
                    vistos.add(chave); linhas_pag[chave] += 1
    corpo_tam = cont.most_common(1)[0][0] if cont else 10
    limite = max(2, int(0.35 * len(list(amostra))))
    repetidas = {k for k, v in linhas_pag.items() if v >= limite and len(list(amostra)) >= 4}

    def imagem(data):
        try:
            jb, ext = jpeg_bytes(data)
            return ep.add_imagem(jb, ext)
        except Exception:
            return None

    def pagina_html(pg) -> str:
        d = pg.get_text("dict")
        elems = []
        tabelas = []
        try:
            for t in pg.find_tables().tables:
                linhas = t.extract()
                if linhas and len(linhas) >= 2 and max(len(r) for r in linhas) >= 2:
                    tabelas.append((pymupdf.Rect(t.bbox), linhas))
        except Exception:
            pass
        for r, linhas in tabelas:
            cab, *resto = linhas
            h = ["<table><tr>" + "".join(f"<th>{esc((c or '').strip())}</th>" for c in cab) + "</tr>"]
            for ln in resto:
                h.append("<tr>" + "".join(f"<td>{esc((c or '').strip())}</td>" for c in ln) + "</tr>")
            h.append("</table>")
            elems.append((r.y0, r.x0, "".join(h)))
        for b in d["blocks"]:
            r = pymupdf.Rect(b["bbox"])
            if any(r.intersects(tr) and (r & tr).get_area() > 0.5 * r.get_area() for tr, _ in tabelas):
                continue
            if b["type"] == 1:
                if b["width"] < 60 or b["height"] < 40:
                    continue
                nome = imagem(b["image"])
                if nome:
                    elems.append((r.y0, r.x0, f'<figure><img src="img/{nome}" alt=""/></figure>'))
                continue
            partes, tam_max, todas_negrito = [], 0, True
            for l in b["lines"]:
                txt = "".join(s["text"] for s in l["spans"]).strip()
                if not txt or re.fullmatch(r"\d{1,4}", txt) or re.sub(r"\d+", "#", txt)[:80] in repetidas:
                    continue
                for s in l["spans"]:
                    if s["text"].strip():
                        tam_max = max(tam_max, s["size"])
                        todas_negrito &= bool(s["flags"] & 16 or "Bold" in s["font"])
                linha = "".join(_span_html(s) for s in l["spans"]).strip()
                if partes and partes[-1].endswith("-") and not partes[-1].endswith(" -"):
                    partes[-1] = partes[-1][:-1] + linha
                else:
                    partes.append(linha)
            if not partes:
                continue
            texto = " ".join(partes)
            if tam_max >= corpo_tam * 1.5 and len(texto) < 160:
                tag = "h2"
            elif (tam_max >= corpo_tam * 1.2 or (todas_negrito and len(texto) < 110)) and len(texto) < 160:
                tag = "h3"
            elif re.match(r"^\s*(?:•|·|-|–)\s", re.sub(r"<[^>]+>", "", texto)):
                tag = "li"
            else:
                tag = "p"
            if tag == "li":
                texto = re.sub(r"^((?:<[^>]+>)*)\s*(?:•|·|-|–)\s*", r"\1", texto)
                elems.append((r.y0, r.x0, f"<ul><li>{texto}</li></ul>"))
            else:
                elems.append((r.y0, r.x0, f"<{tag}>{texto}</{tag}>"))
        elems.sort(key=lambda e: (round(e[0] / 4), e[1]))
        corpo = "".join(e[2] for e in elems)
        corpo = corpo.replace("</ul><ul>", "")
        # página só com gráficos vetoriais, sem texto nem imagem: renderiza a página
        if not elems and len(pg.get_drawings()) > 20:
            pix = pg.get_pixmap(dpi=100)
            nome = imagem(pix.tobytes("png"))
            if nome:
                corpo = f'<figure><img src="img/{nome}" alt=""/></figure>'
        return corpo

    # partes: pelo sumário (nível 1) se houver, senão blocos de N páginas
    toc = [t for t in doc.get_toc(simple=True) if t[0] == 1 and 1 <= t[2] <= n]
    if len(toc) >= 3:
        cortes = [(t[1].strip() or f"Parte {i + 1}", t[2] - 1) for i, t in enumerate(toc)]
        if cortes[0][1] > 0:
            cortes.insert(0, ("Início", 0))
    else:
        cortes = [(f"Páginas {i + 1}–{min(i + paginas_por_parte, n)}", i) for i in range(0, n, paginas_por_parte)]
    cortes.append(("", n))
    for (tit, ini), (_, fim) in zip(cortes, cortes[1:]):
        if fim <= ini:
            continue
        corpo = f"<h1>{esc(tit)}</h1>" + "".join(pagina_html(doc[p]) for p in range(ini, fim))
        ep.add_capitulo(tit, corpo)
    # capa: primeira página renderizada
    try:
        pix = doc[0].get_pixmap(dpi=90)
        ep.definir_capa(jpeg_bytes(pix.tobytes("png"), 900, 85)[0])
    except Exception:
        ep.definir_capa(capa_jpeg(titulo, autor=autor))
    ep.salvar(saida)
    return dict(paginas=n, capitulos=len(ep.caps), imagens=len(ep.imagens))
