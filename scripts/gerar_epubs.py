#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera versões EPUB (uso digital) em versao_epub/:
  livro/        "livro de frotas" a partir do HTML-fonte do livro (logs_livro/livro.html), com sumário, imagens e links
  tcc/          TCC (tcc_eduardo.pdf), versão reflowable a partir do PDF
  relatorios/   relatórios em PDF de relatorios_pdf/ (duplicatas por hash são puladas)

Uso:  .venv/bin/python scripts/gerar_epubs.py livro | tcc | relatorios | validar
O EPUB reflowable perde a paginação do PDF; para layout fiel, usar o PDF original.
"""
from __future__ import annotations
import hashlib
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse

from lxml import etree, html as lh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import epub_util as U

SAIDA = ROOT / "versao_epub"
AUTOR = "Eduardo Lopes Jonker"

CSS_LIVRO = U.CSS_BASE + """
h1.cap { font-size: 1.7em; color: #0b3a6e; border-bottom: 2px solid #0b3a6e; padding-bottom: .2em; page-break-before: always; }
h1.part { text-align: center; color: #0b3a6e; margin-top: 30%; } .divparte p { text-align: center; }
section.fig h3.figt { color: #0b3a6e; } section.fig img { border: 1px solid #ddd; }
p.blk { margin-bottom: .4em; } p.ficha { font-size: .8em; color: #444; border-top: 1px solid #ccc; padding-top: .25em; text-align: left; }
.metodo h4 { color: #0b3a6e; } dt { font-weight: bold; margin-top: .4em; } dd { margin: 0 0 .2em 1em; }
p.cap { font-weight: bold; font-size: .9em; text-align: left; } table.tab { font-size: .8em; }
.rosto { text-align: center; } .rosto p { text-align: center; }
.uma { background:#fffbea; border-left:3px solid #d9a400; padding:.25em .6em; margin:.3em 0; }
.exemplo { background:#f3f7ee; border-left:3px solid #5b8c2a; padding:.25em .7em; margin:.6em 0; }
.projeto { background:#eef5fc; border-left:3px solid #0b4a8f; padding:.25em .7em; margin:.6em 0; }
section.algo { border-top:1px solid #ccd; margin:1em 0; }
.politica { border-left: 3px solid #2e7d32; background: #eef7ee; padding: .3em .7em; margin: .8em 0; }
"""


def _xml(el) -> str:
    return etree.tostring(el, method="xml", encoding="unicode", with_tail=False)


def _texto(el) -> str:
    return " ".join("".join(el.itertext()).split())


def livro():
    fonte = ROOT / "logs_livro" / "livro.html"
    if not fonte.exists():
        raise SystemExit("Gere antes o livro: scripts/gerar_livro_gestao_frotas.py")
    doc = lh.document_fromstring(fonte.read_text(encoding="utf-8"))
    ep = U.Epub("Gestão de Frotas em Tempos de Inteligência Artificial", AUTOR,
                descricao="Analítica prescritiva para reduzir custos e fortalecer a governança na gestão de frotas, com estudo de caso em Santa Catarina, 101 figuras e testes explicados.", css=CSS_LIVRO)
    ep.definir_capa(U.capa_jpeg("Gestão de Frotas em Tempos de Inteligência Artificial", "Analítica prescritiva para reduzir custos e fortalecer a governança. Estudo de caso: Santa Catarina", AUTOR))

    def tratar_imagens(el):
        for im in el.iter("img"):
            src = im.get("src", "")
            if src.startswith("file://"):
                p = Path(unquote(urlparse(src).path))
                if p.exists():
                    jb, ext = U.jpeg_bytes(p.read_bytes(), 1100, 80)
                    im.set("src", "img/" + ep.add_imagem(jb, ext))
                    if im.get("alt") is None:
                        im.set("alt", "")
        return el

    body = doc.body
    parte_atual_nivel = 1
    figs: list = []

    def descarrega_figs():
        nonlocal figs
        if not figs:
            return
        ids = [f.get("id", "") for f in figs]
        ini, fim = ids[0].replace("fig", ""), ids[-1].replace("fig", "")
        corpo = "".join(_xml(tratar_imagens(f)) for f in figs)
        ep.add_capitulo(f"Figuras {ini} a {fim}", corpo, nivel=2)
        figs = []

    for el in body:
        cls = (el.get("class") or "").split()
        if "capa" in cls or "toc" in cls:
            continue
        if "fig" in cls:
            figs.append(el)
            if len(figs) == 10:
                descarrega_figs()
            continue
        descarrega_figs()
        if "rosto" in cls:
            ep.add_capitulo("Folha de rosto", _xml(el), nivel=1)
        elif "divparte" in cls:
            tit = _texto(el.find(".//h1"))
            ep.add_capitulo(tit, _xml(el), nivel=1)
        elif "chap" in cls:
            h1 = el.find(".//h1")
            partes = [t.strip() for t in h1.itertext()] if h1 is not None else [""]
            tit = ". ".join(p for p in partes if p) if h1 is not None else "Capítulo"
            nivel = 1 if el.get("id") in ("pref", "apE") else 2
            if el.get("id") == "apE":
                import uso_etico_ia
                ep.add_capitulo("Uso ético de inteligência artificial",
                                lh.tostring(lh.fromstring(uso_etico_ia.html("h1")), method="xml", encoding="unicode"), nivel=1)
            ep.add_capitulo(tit, _xml(tratar_imagens(el)), nivel=nivel)
        else:
            continue
    descarrega_figs()
    # resolve links internos entre arquivos
    donos = {}
    for c in ep.caps:
        for i in re.findall(r'\bid="([^"]+)"', c["corpo"]):
            donos.setdefault(i, c["arquivo"])
    for c in ep.caps:
        def fix(m, atual=c["arquivo"]):
            alvo = m.group(1)
            arq = donos.get(alvo)
            if arq is None:
                return ""  # link quebrado: remove o href
            return f'href="{alvo and (("#" + alvo) if arq == atual else (arq + "#" + alvo))}"'
        c["corpo"] = re.sub(r'href="#([^"]+)"', fix, c["corpo"])
    destino = SAIDA / "livro" / "livro_de_frotas.epub"
    ep.salvar(destino)
    print(f"livro: {len(ep.caps)} arquivos, {len(ep.imagens)} imagens, {destino.stat().st_size / 1e6:.1f} MB")


def _titulo_pdf(p: Path) -> str:
    t = p.stem.replace("_", " ").replace("  ", " ").strip()
    return t[:1].upper() + t[1:]


def tcc():
    origem = (ROOT / "relatorios/principais/tcc_eduardo.pdf").resolve()
    out = SAIDA / "tcc" / "tcc_eduardo.epub"
    r = U.pdf_para_epub(origem, out, "TCC – Eduardo Lopes Jonker (versão revisada)", AUTOR,
                        descricao=f"Versão digital reflowable de {origem.name}.")
    print("tcc:", r, f"{out.stat().st_size / 1e6:.1f} MB")


def relatorios():
    vistos, feitos = {}, []
    tcc_hash = hashlib.md5((ROOT / "relatorios/principais/tcc_eduardo.pdf").resolve().read_bytes()).hexdigest()
    for p in sorted((ROOT / "relatorios_pdf").glob("*.pdf")):
        h = hashlib.md5(p.read_bytes()).hexdigest()
        if h in vistos:
            print(f"  (duplicata de {vistos[h]}) {p.name}")
            continue
        vistos[h] = p.name
        out = SAIDA / "relatorios" / (re.sub(r"[^\w.-]+", "_", p.stem) + ".epub")
        try:
            r = U.pdf_para_epub(p, out, _titulo_pdf(p), AUTOR)
            print(f"  {p.name}: {r['paginas']} pág. -> {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
            feitos.append(p.name)
        except Exception as ex:
            print(f"  FALHA {p.name}: {type(ex).__name__}: {ex}")
    print("relatórios convertidos:", len(feitos))


def validar(caminho: Path) -> list[str]:
    """Verificações estruturais: mimetype, XML bem formado, manifesto, spine, imagens e links internos."""
    erros = []
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        if nomes[0] != "mimetype" or z.getinfo("mimetype").compress_type != zipfile.ZIP_STORED:
            erros.append("mimetype não é o primeiro item, sem compressão")
        opf = etree.fromstring(z.read("OEBPS/content.opf"))
        ns = {"o": "http://www.idpf.org/2007/opf"}
        itens = {i.get("id"): i.get("href") for i in opf.findall(".//o:item", ns)}
        for href in itens.values():
            if "OEBPS/" + href not in nomes:
                erros.append("manifesto aponta para arquivo ausente: " + href)
        for r in opf.findall(".//o:itemref", ns):
            if r.get("idref") not in itens:
                erros.append("spine com idref inexistente: " + r.get("idref"))
        ids_por_arq = {}
        corpos = {}
        for n in nomes:
            if n.endswith((".xhtml", ".ncx", ".opf")):
                try:
                    arv = etree.fromstring(z.read(n))
                except etree.XMLSyntaxError as ex:
                    erros.append(f"XML inválido em {n}: {ex}")
                    continue
                if n.endswith(".xhtml"):
                    corpos[n.split("/")[-1]] = arv
                    ids_por_arq[n.split("/")[-1]] = {e.get("id") for e in arv.iter() if e.get("id")}
        for arq, arv in corpos.items():
            for e in arv.iter("{http://www.w3.org/1999/xhtml}img"):
                s = e.get("src", "")
                if s and "OEBPS/" + s not in nomes:
                    erros.append(f"{arq}: imagem ausente {s}")
            for e in arv.iter("{http://www.w3.org/1999/xhtml}a"):
                h = e.get("href", "")
                if not h or h.startswith(("http", "mailto")):
                    continue
                f, _, frag = h.partition("#")
                alvo = f or arq
                if alvo not in corpos:
                    erros.append(f"{arq}: link para arquivo inexistente {h}")
                elif frag and frag not in ids_por_arq[alvo]:
                    erros.append(f"{arq}: âncora inexistente {h}")
    return erros


def main():
    alvo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if alvo in ("livro", "tudo"):
        livro()
    if alvo in ("tcc", "tudo"):
        tcc()
    if alvo in ("relatorios", "tudo"):
        relatorios()
    if alvo in ("validar", "tudo"):
        for ep in sorted(SAIDA.rglob("*.epub")):
            e = validar(ep)
            print(("OK   " if not e else f"ERROS({len(e)}) ") + str(ep.relative_to(ROOT)), *(e[:5]), sep="\n   " if e else "")


if __name__ == "__main__":
    main()
