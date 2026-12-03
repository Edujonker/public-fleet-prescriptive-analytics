#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Conversor mínimo de LaTeX (subconjunto usado nos capítulos da dissertação) para HTML.
Cobre: seções, negrito/itálico/monoespaçado, listas, tabelas tabular, figuras, \\cite, matemática
inline e em bloco (convertida em texto com símbolos Unicode, sem MathJax).
"""
from __future__ import annotations
import html
import re
from pathlib import Path

SIMBOLOS = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\Delta": "Δ", r"\lambda": "λ",
    r"\mu": "μ", r"\nu": "ν", r"\rho": "ρ", r"\sigma": "σ", r"\tau": "τ", r"\theta": "θ", r"\epsilon": "ε",
    r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\in": "∈", r"\forall": "∀", r"\sum": "∑",
    r"\times": "×", r"\cdot": "·", r"\pm": "±", r"\dots": "…", r"\ldots": "…", r"\mid": "|", r"\quad": " ",
    r"\qquad": "  ", r"\min": "min", r"\max": "max", r"\log": "log", r"\neq": "≠", r"\approx": "≈",
    r"\rightarrow": "→", r"\to": "→", r"\infty": "∞", r"\sqrt": "√", r"\left": "", r"\right": "",
    r"\,": " ", r"\;": " ", r"\!": "", r"\ ": " ", r"\{": "{", r"\}": "}",
}


def _chaves(s: str, i: int):
    """Dado s[i] == '{', devolve (conteúdo, índice após o '}')."""
    prof, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def _sub_cmd(s: str, nome: str, fn, nargs: int = 1, opt: bool = False) -> str:
    """Substitui \\nome[opt]{a1}{a2}... por fn(*args)."""
    pad = re.compile(r"\\" + nome + r"(?![a-zA-Z])")
    out, pos = [], 0
    while True:
        m = pad.search(s, pos)
        if not m:
            out.append(s[pos:])
            break
        out.append(s[pos:m.start()])
        j = m.end()
        if opt:
            mo = re.match(r"\s*\[[^\]]*\]", s[j:])
            if mo:
                j += mo.end()
        args = []
        for _ in range(nargs):
            while j < len(s) and s[j] in " \n\t":
                j += 1
            if j < len(s) and s[j] == "{":
                a, j = _chaves(s, j)
                args.append(a)
            else:
                args.append("")
        out.append(fn(*args))
        pos = j
    return "".join(out)


def matematica(m: str) -> str:
    m = _sub_cmd(m, "label", lambda a: "")
    m = m.replace("\\\\", "; ")
    m = _sub_cmd(m, "text", lambda a: a)
    m = _sub_cmd(m, "mathbf", lambda a: a)
    m = _sub_cmd(m, "mathrm", lambda a: a)
    m = _sub_cmd(m, "frac", lambda a, b: f"({a})/({b})", 2)
    for k in sorted(SIMBOLOS, key=len, reverse=True):
        m = m.replace(k, SIMBOLOS[k])
    m = re.sub(r"_\{([^{}]*)\}", lambda x: f"<sub>{x.group(1)}</sub>", m)
    m = re.sub(r"\^\{([^{}]*)\}", lambda x: f"<sup>{x.group(1)}</sup>", m)
    m = re.sub(r"_([A-Za-z0-9])", lambda x: f"<sub>{x.group(1)}</sub>", m)
    m = re.sub(r"\^([A-Za-z0-9])", lambda x: f"<sup>{x.group(1)}</sup>", m)
    m = re.sub(r"\\[a-zA-Z]+", "", m).replace("{", "").replace("}", "").replace("&", " ")
    return m.strip()


def _proteger_math(s: str, blocos: list) -> str:
    def blk(x):
        blocos.append(("bloco", x.group(1)))
        return f"\x00M{len(blocos) - 1}\x00"

    def inl(x):
        blocos.append(("inline", x.group(1)))
        return f"\x00M{len(blocos) - 1}\x00"
    s = re.sub(r"\\begin\{(?:equation|align|displaymath)\*?\}(.*?)\\end\{(?:equation|align|displaymath)\*?\}", blk, s, flags=re.S)
    s = re.sub(r"\\\[(.*?)\\\]", blk, s, flags=re.S)
    s = re.sub(r"\$\$(.*?)\$\$", blk, s, flags=re.S)
    s = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", inl, s, flags=re.S)
    return s


def _inline(s: str) -> str:
    s = _sub_cmd(s, "textbf", lambda a: f"<strong>{a}</strong>")
    s = _sub_cmd(s, "textit", lambda a: f"<em>{a}</em>")
    s = _sub_cmd(s, "emph", lambda a: f"<em>{a}</em>")
    s = _sub_cmd(s, "texttt", lambda a: f"<code>{a}</code>")
    s = _sub_cmd(s, "textsuperscript", lambda a: f"<sup>{a}</sup>")
    s = _sub_cmd(s, "cite", lambda a: f"[{a}]", opt=True)
    s = _sub_cmd(s, "citeonline", lambda a: f"[{a}]", opt=True)
    s = _sub_cmd(s, "ref", lambda a: "acima")
    s = _sub_cmd(s, "label", lambda a: "")
    s = _sub_cmd(s, "footnote", lambda a: f" ({a})")
    s = _sub_cmd(s, "url", lambda a: a)
    s = _sub_cmd(s, "href", lambda a, b: b, 2)
    s = re.sub(r"\\(?:vspace|hspace)\*?\{[^}]*\}", "", s)
    s = re.sub(r"\\(?:noindent|centering|small|scriptsize|footnotesize|large|Large|newpage|clearpage|FloatBarrier|medskip|bigskip|smallskip)\b", "", s)
    s = s.replace(r"\%", "%").replace(r"\&", "&").replace(r"\_", "_").replace(r"\#", "#").replace(r"\$", "R$")
    s = s.replace("``", "“").replace("''", "”").replace("---", "—").replace("--", "–").replace("~", " ")
    s = s.replace("\\\\", "<br>")
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    return s


def _tabela(corpo: str) -> str:
    corpo = re.sub(r"\\(?:hline|toprule|midrule|bottomrule)", "", corpo)
    linhas = [l.strip() for l in re.split(r"\\\\", corpo) if l.strip()]
    out = ['<table class="tab">']
    for i, l in enumerate(linhas):
        cels = [_inline(c.strip()) for c in l.split("&")]
        tag = "th" if i == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cels) + "</tr>")
    out.append("</table>")
    return "".join(out)


def tex_para_html(tex: str, base_figuras: list[Path] | None = None) -> tuple[str, str]:
    """Devolve (título do \\chapter, html do corpo). Seções viram h2/h3."""
    base_figuras = base_figuras or []
    s = re.sub(r"(?<!\\)%.*", "", tex)
    blocos: list = []
    s = _proteger_math(s, blocos)
    titulo = ""
    m = re.search(r"\\chapter\*?\{", s)
    if m:
        titulo, fim = _chaves(s, m.end() - 1)
        s = s[:m.start()] + s[fim:]
        titulo = _inline(titulo)

    def fig(x):
        corpo = x.group(1)
        mc = re.search(r"\\caption\{", corpo)
        legenda = _chaves(corpo, mc.end() - 1)[0] if mc else ""
        mi = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", corpo)
        img = ""
        if mi:
            nome = Path(mi.group(1)).name
            for b in base_figuras:
                p = b / nome
                if p.exists():
                    img = f'<img src="{p.resolve().as_uri()}" alt="">'
                    break
        mf = re.search(r"\\fonte\{", corpo)
        fonte = _chaves(corpo, mf.end() - 1)[0] if mf else ""
        if not img:
            return ""
        return (f'<figure class="tex">{img}<figcaption>{_inline(legenda)}'
                + (f'<br><span class="fonte">Fonte: {_inline(fonte)}</span>' if fonte else "") + "</figcaption></figure>")
    s = re.sub(r"\\begin\{figure\*?\}(?:\[[^\]]*\])?(.*?)\\end\{figure\*?\}", fig, s, flags=re.S)

    def tab(x):
        corpo = x.group(1)
        mc = re.search(r"\\caption\{", corpo)
        legenda = _chaves(corpo, mc.end() - 1)[0] if mc else ""
        mt = re.search(r"\\begin\{tabular\*?\}(?:\{[^}]*\})+(.*?)\\end\{tabular\*?\}", corpo, flags=re.S)
        t = _tabela(mt.group(1)) if mt else ""
        mf = re.search(r"\\fonte\{", corpo)
        fonte = _chaves(corpo, mf.end() - 1)[0] if mf else ""
        return (f'<div class="tabwrap"><p class="cap">{_inline(legenda)}</p>{t}'
                + (f'<p class="fonte">Fonte: {_inline(fonte)}</p>' if fonte else "") + "</div>")
    s = re.sub(r"\\begin\{table\*?\}(?:\[[^\]]*\])?(.*?)\\end\{table\*?\}", tab, s, flags=re.S)
    s = re.sub(r"\\begin\{tabular\*?\}(?:\{[^}]*\})+(.*?)\\end\{tabular\*?\}", lambda x: _tabela(x.group(1)), s, flags=re.S)

    s = re.sub(r"\\begin\{itemize\}", "\x01UL\x01", s)
    s = re.sub(r"\\end\{itemize\}", "\x01/UL\x01", s)
    s = re.sub(r"\\begin\{enumerate\}", "\x01OL\x01", s)
    s = re.sub(r"\\end\{enumerate\}", "\x01/OL\x01", s)
    s = re.sub(r"\\item(?:\[[^\]]*\])?", "\x01LI\x01", s)
    s = re.sub(r"\\begin\{[a-zA-Z*]+\}(?:\[[^\]]*\])?|\\end\{[a-zA-Z*]+\}", "", s)

    s = _sub_cmd(s, "section", lambda a: f"\x02<h2>{_inline(a)}</h2>\x02")
    s = _sub_cmd(s, "subsection", lambda a: f"\x02<h3>{_inline(a)}</h3>\x02")
    s = _sub_cmd(s, "subsubsection", lambda a: f"\x02<h4>{_inline(a)}</h4>\x02")
    s = _sub_cmd(s, "paragraph", lambda a: f"\x02<h4>{_inline(a)}</h4>\x02")
    s = _sub_cmd(s, "fonte", lambda a: f'\x02<p class="fonte">Fonte: {_inline(a)}</p>\x02')
    s = re.sub(r"\\star(?:section|subsection)\b", "", s)

    s = _inline(s)
    s = s.replace("\x01UL\x01", "\x02<ul>\x02").replace("\x01/UL\x01", "\x02</ul>\x02")
    s = s.replace("\x01OL\x01", "\x02<ol>\x02").replace("\x01/OL\x01", "\x02</ol>\x02")
    # itens: fecha o item anterior
    partes = s.split("\x01LI\x01")
    s = partes[0] + "".join(f"\x02<li>\x02{p}\x02</li>\x02" for p in partes[1:])
    # restaura matemática
    def volta(x):
        tipo, conteudo = blocos[int(x.group(1))]
        t = matematica(conteudo)
        return f'\x02<div class="eq">{t}</div>\x02' if tipo == "bloco" else f"<i>{t}</i>"
    s = re.sub(r"\x00M(\d+)\x00", volta, s)
    # parágrafos
    out = []
    for trecho in s.split("\x02"):
        if trecho.lstrip().startswith("<") and not trecho.lstrip().startswith(("<strong", "<em", "<i>", "<code", "<sup", "<br")):
            out.append(trecho)
        else:
            for p in re.split(r"\n\s*\n", trecho):
                p = " ".join(p.split())
                if p:
                    out.append(f"<p>{p}</p>")
    return titulo, "\n".join(out)


def arquivo_para_html(caminho: Path, base_figuras=None):
    return tex_para_html(caminho.read_text(encoding="utf-8"), base_figuras)


if __name__ == "__main__":
    import sys
    t, h = arquivo_para_html(Path(sys.argv[1]))
    print(t)
    print(html.unescape(h)[:3000])
