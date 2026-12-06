#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoria de estilo dos documentos da pesquisa, segundo quatro regras de revisão:

  1. Resumo    sem exemplos ("por exemplo", "p. ex.", "como ...") nem números ilustrativos; diz o que a pesquisa é.
  2. Parênteses  poucos; sem "p. ex.", listas ou explicações longas entre parênteses (citações e siglas na 1ª menção são aceitas).
  3. Itálico   termos em inglês em itálico; palavras em português não ficam em itálico.
  4. Negrito   sem inícios de parágrafo em negrito nem rótulos como "Problema de pesquisa" no meio do texto (usar subseções).

Lê HTML (TCC renderizado pelo gerador, qualificação, livro), LaTeX (Overleaf, SBC, artigos, SIC) e DOCX (artigo da PBS).
A parte de Referências não é avaliada. Grava logs_livro/auditoria_estilo/RELATORIO.md e achados.json.

Uso: .venv/bin/python scripts/auditar_estilo.py
"""
from __future__ import annotations

import html as H
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
SAIDA = ROOT / "logs_livro" / "auditoria_estilo"

# termos em inglês que deveriam estar em itálico num texto em português (não inclui siglas nem nomes de método com maiúsculas)
INGLES = ["pipeline", "pipelines", "baseline", "baselines", "ensemble", "ensembles", "snowballing", "dataset", "datasets", "framework", "frameworks",
          "machine learning", "deep learning", "feature", "features", "outlier", "outliers", "dashboard", "dashboards", "benchmark", "benchmarks",
          "clustering", "cluster", "clusters", "random forest", "gradient boosting", "boosting", "bagging", "threshold", "score", "scores", "insight", "insights",
          "big data", "data lake", "workflow", "stakeholder", "stakeholders", "accountability", "compliance", "trade-off", "trade-offs", "overfitting",
          "cross-validation", "hold-out", "holdout", "string", "strings", "prompt", "prompts", "deploy", "open data", "black box", "black-box", "explainable",
          "feature importance", "isolation forest", "gradient", "embedding", "embeddings", "tuning", "fine-tuning", "grid search", "solver", "solvers",
          "survival", "hazard", "logs", "log", "checklist", "checklists", "ranking", "rankings", "lookup", "backlog", "pooling", "open access", "preprint", "preprints",
          "machine", "learning", "explainability", "fairness", "accuracy", "recall", "precision", "upload", "download", "downloads", "website", "web scraping",
          "data science", "performance", "design", "hub", "smart", "e-procurement", "procurement", "fleet management", "process mining"]
INGLES_RE = re.compile(r"(?<![\w-])(" + "|".join(sorted(map(re.escape, INGLES), key=len, reverse=True)) + r")(?![\w-])", re.I)
LATIM = {"et", "al", "al.", "apud", "in", "ad", "hoc", "a", "priori", "posteriori", "per", "capita", "i.e.", "e.g.", "vs", "vs.", "versus", "sic", "ex", "ante", "post", "lato", "sensu", "stricto", "op.", "cit.", "id.", "ibid."}
PT_FUNCAO = {"de", "da", "do", "das", "dos", "e", "o", "os", "as", "para", "com", "que", "não", "em", "no", "na", "nos", "nas", "por", "um", "uma", "ao", "se", "é", "são"}
P_ACENTO = re.compile(r"[ãõçáéíóúâêôà]", re.I)
P_EXEMPLO = re.compile(r"\b(por exemplo|p\.\s?ex\.|e\.\s?g\.|ex\.:|a exemplo d|tais como|como, por exemplo|for example|for instance|such as)\b", re.I)
P_NUM = re.compile(r"\b\d{1,3}(?:[.,]\d{3})+(?:,\d+)?\b|\bR\$\s?[\d.,]+|\b\d+(?:,\d+)?\s?%")
P_CIT = re.compile(r"^\s*([A-ZÀ-Ú][\wÀ-ú'’\-]+(?:\s+(?:et al\.|e|&|and)\s*[A-ZÀ-Ú]?[\wÀ-ú'’\-]*)*[,;]?\s*(?:\d{4}[a-z]?|s\.d\.)(?:[,;]\s*(?:p\.\s*)?[\d\-–]+)?(?:\s*;\s*.+?\d{4}[a-z]?)*|\d+(?:[,–-]\s*\d+)*|[ivx]+|[a-z]|\d{4}[a-z]?)\s*$")
P_SIGLA = re.compile(r"^\s*[A-Z][A-Za-z0-9\-/&]{1,12}s?\s*$")
P_ROTULO = re.compile(r"^\s*(problema de pesquisa|pergunta de pesquisa|objetivo geral|objetivos espec[ií]ficos|hip[oó]tese|justificativa|contribui[cç][aã]o|limita[cç][oõ]es|resultado|metodologia)s?\b", re.I)


@dataclass
class Par:
    runs: list = field(default_factory=list)      # (texto, negrito, itálico)
    resumo: bool = False
    cabecalho: bool = False

    @property
    def texto(self):
        return "".join(t for t, _, _ in self.runs)


# ───────────────────────── leitores ─────────────────────────
class LeitorHTML(HTMLParser):
    BLOCO = {"p", "li", "div", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "figcaption", "dd", "dt", "blockquote", "section", "br", "tr", "caption", "pre"}
    CAB = {"h1", "h2", "h3", "h4", "h5", "h6", "th", "dt", "caption"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pars, self.atual, self.b, self.i, self.pular, self.cab, self.tabela = [], Par(), 0, 0, 0, 0, 0

    def fecha(self):
        if self.atual.texto.strip():
            self.pars.append(self.atual)
        self.atual = Par()

    def handle_starttag(self, tag, attrs):
        st = dict(attrs).get("style", "") or ""
        if tag in ("style", "script", "code", "svg", "math"):
            self.pular += 1
        if tag in self.BLOCO:
            self.fecha()
        if tag in ("table",):
            self.tabela += 1
        if tag in self.CAB:
            self.cab += 1
        if tag in ("b", "strong") or "font-weight: bold" in st or "font-weight:bold" in st:
            self.b += 1
        if tag in ("i", "em", "cite") or "italic" in st:
            self.i += 1
        self._pilha = getattr(self, "_pilha", []) + [(tag, tag in ("b", "strong") or "bold" in st, tag in ("i", "em", "cite") or "italic" in st)]

    def handle_endtag(self, tag):
        pilha = getattr(self, "_pilha", [])
        for k in range(len(pilha) - 1, -1, -1):
            if pilha[k][0] == tag:
                _, eb, ei = pilha.pop(k)
                self.b -= eb; self.i -= ei
                break
        if tag in ("style", "script", "code", "svg", "math"):
            self.pular = max(0, self.pular - 1)
        if tag in self.CAB:
            self.atual.cabecalho = True
            self.cab = max(0, self.cab - 1)
        if tag == "table":
            self.tabela = max(0, self.tabela - 1)
        if tag in self.BLOCO:
            self.fecha()

    def handle_data(self, data):
        if self.pular or not data:
            return
        if self.tabela:
            self.atual.cabecalho = self.atual.cabecalho or False
            self.atual.tabela = True
        self.atual.runs.append((re.sub(r"\s+", " ", data), self.b > 0, self.i > 0))


def ler_html(texto: str) -> list[Par]:
    L = LeitorHTML()
    L.feed(texto)
    L.fecha()
    return L.pars


CMD_TEXTO = re.compile(r"\\(textbf|textit|emph|textsc|textrm|textsf|texttt|underline|mbox|text)\s*\{")


def latex_runs(s: str) -> list:
    """Converte um parágrafo LaTeX em runs (texto, negrito, itálico); remove comandos e citações."""
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\(cite[pt]?|citeonline|citeauthor|citeyear|ref|eqref|label|autoref|cref|url|href|footnote|includegraphics|input|hspace|vspace)\*?(\[[^\]]*\])*\{[^{}]*\}", lambda m: "(CIT)" if m.group(1).startswith("cite") and m.group(1) not in ("citeonline", "citeauthor") else "", s)
    s = re.sub(r"\$[^$]*\$", "X", s)
    s = s.replace("\\%", "%").replace("\\&", "&").replace("~", " ").replace("\\_", "_").replace("``", "“").replace("''", "”")
    s = re.sub(r"\{\\(bf|bfseries)\s+", r"\\textbf{", s)
    s = re.sub(r"\{\\(it|itshape|em)\s+", r"\\textit{", s)
    runs, pilha, buf, i = [], [], "", 0
    estado = lambda: (any(p == "b" for p in pilha), any(p == "i" for p in pilha))

    def flush():
        nonlocal buf
        if buf:
            runs.append((buf, *estado()))
            buf = ""
    while i < len(s):
        m = CMD_TEXTO.match(s, i)
        if m:
            flush()
            pilha.append({"textbf": "b", "textit": "i", "emph": "i"}.get(m.group(1), "-"))
            i = m.end(); continue
        c = s[i]
        if c == "{":
            flush(); pilha.append("-")
        elif c == "}":
            flush()
            if pilha:
                pilha.pop()
        elif c == "\\":
            m2 = re.match(r"\\([a-zA-Z]+\*?|.)", s[i:])
            i += len(m2.group(0)); continue
        else:
            buf += c
        i += 1
    flush()
    return [(re.sub(r"\s+", " ", t), b, it) for t, b, it in runs if t.strip() or t == " "]


def ler_latex(texto: str) -> list[Par]:
    texto = re.sub(r"\\begin\{(figure|table|tabular|equation|align|lstlisting|verbatim|tikzpicture)\*?\}.*?\\end\{\1\*?\}", "\n\n", texto, flags=re.S)
    pars, resumo = [], False
    for bloco in re.split(r"\n\s*\n|\\item\b|\\par\b", texto):
        if re.search(r"\\begin\{(resumo|abstract)\}|\\chapter\*?\{(Resumo|RESUMO|Abstract)", bloco):
            resumo = True
        cab = re.match(r"\s*\\(chapter|section|subsection|subsubsection|paragraph|title|caption)\*?\{", bloco)
        b = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^\]]*\])?", " ", bloco)
        if re.match(r"\s*\\(chapter|section)\*?\{(Refer[eê]ncias|References|REFER[EÊ]NCIAS|Bibliog)", bloco) or "\\bibliography{" in bloco or "\\begin{thebibliography}" in bloco:
            break
        p = Par(latex_runs(b), resumo, bool(cab))
        if p.texto.strip():
            pars.append(p)
        if re.search(r"\\end\{(resumo|abstract)\}|\\textbf\{Palavras-chave|Palavras-chave:", bloco):
            resumo = False
    return pars


def ler_docx(caminho: Path) -> list[Par]:
    import docx
    d, pars = docx.Document(str(caminho)), []
    for p in d.paragraphs:
        estilo = (p.style.name or "").lower()
        runs = [(r.text, bool(r.bold or (r.style and r.style.font.bold)), bool(r.italic or (r.style and r.style.font.italic))) for r in p.runs if r.text]
        if not runs:
            continue
        pars.append(Par(runs, cabecalho=estilo.startswith(("heading", "título", "title"))))
    return pars


def marcar_resumo_e_cortar(pars: list[Par]) -> list[Par]:
    """Marca o resumo (cabeçalho Resumo/Abstract ou parágrafo iniciado por 'Resumo.') e corta a partir das Referências."""
    out, no_resumo = [], False
    ref = [k for k, p in enumerate(pars) if re.match(r"^(\d+(\.\d+)*\s*)?(refer[eê]ncias|references|bibliografia)\b", p.texto.strip(), re.I)
           and (p.cabecalho or len(p.texto.strip()) < 40)]
    if ref and ref[-1] > 0.5 * len(pars):          # só a última ocorrência, e na segunda metade (o sumário também lista "Referências")
        pars = pars[:ref[-1]]
    for p in pars:
        t = p.texto.strip()
        if re.match(r"^(resumo|abstract|resumen)\s*[.:]?\s*$", t, re.I):
            no_resumo = True; continue
        if re.match(r"^(resumo|abstract)\s*[.:]\s+\S", t, re.I):
            p.resumo = True
        elif no_resumo:
            if p.cabecalho or re.match(r"^(palavras-chave|keywords)", t, re.I):
                no_resumo = False
            else:
                p.resumo = True
        out.append(p)
    return out


# ───────────────────────── regras ─────────────────────────
def parenteses(t: str) -> list[str]:
    out, prof, ini = [], 0, None
    for k, c in enumerate(t):
        if c == "(":
            if prof == 0:
                ini = k
            prof += 1
        elif c == ")" and prof:
            prof -= 1
            if prof == 0 and ini is not None:
                out.append(t[ini + 1:k])
    return out


def avaliar(nome: str, pars: list[Par], idioma: str = "pt") -> dict:
    corpo = [p for p in pars if not p.cabecalho and not getattr(p, "tabela", False)]
    palavras = sum(len(p.texto.split()) for p in corpo)
    A = defaultdict(list)
    # 1. resumo
    for p in pars:
        if p.resumo:
            t = p.texto
            for m in P_EXEMPLO.finditer(t):
                A["resumo_exemplo"].append(contexto(t, m.start(), m.end()))
            nums = P_NUM.findall(t)
            if nums:
                A["resumo_numeros"].append(f"{len(nums)} números: " + ", ".join(nums[:8]))
            A["resumo_parenteses"] += [f"({x})" for x in parenteses(t) if not P_CIT.match(x) and not P_SIGLA.match(x)]
    # 2. parênteses
    cont = Counter()
    for p in corpo:
        t = p.texto
        for x in parenteses(t):
            x0 = x.strip()
            if x0 == "CIT" or P_CIT.match(x0) or not x0 or re.fullmatch(r"[\d\s.,%x×=<>≥≤+\-–/]+", x0):
                continue
            if P_SIGLA.match(x0):
                cont["sigla"] += 1; continue
            n = len(x0.split())
            tipo = ("exemplo" if P_EXEMPLO.search(x0) or re.match(r"(ex\.|ex:|como )", x0, re.I) else
                    "lista" if x0.count(",") + x0.count(";") >= 2 else
                    "explicação longa" if n > 10 else "curto")
            cont[tipo] += 1
            if tipo != "curto":
                A[f"par_{tipo}"].append(f"({corta(x0, 25)})")
    # 3. itálico
    for p in corpo:
        for t, b, it in p.runs:
            if idioma == "pt" and not it:
                for m in INGLES_RE.finditer(t):
                    A["ital_ingles_sem"].append(m.group(1).lower())
            if it and idioma == "pt":
                ws = re.findall(r"[\wÀ-ú\-]+\.?", t.lower())
                if ws and not INGLES_RE.search(t) and all(w not in LATIM for w in ws[:2]) and (P_ACENTO.search(t) or sum(w in PT_FUNCAO for w in ws) >= 1) \
                        and not re.search(r"\b(the|of|and|for|with|to|in|on|data|learning|model)\b", t.lower()):
                    A["ital_portugues"].append(t.strip()[:80])
    # 4. negrito
    for p in corpo:
        rs = [r for r in p.runs if r[0].strip()]
        if not rs:
            continue
        total = len(p.texto.strip())
        neg = sum(len(t) for t, b, _ in rs if b)
        if rs[0][1] and len(rs[0][0].strip()) < 0.6 * total and total > 60:
            A["neg_inicio_paragrafo"].append(corta(rs[0][0].strip(), 12))
        if neg and neg < 0.6 * total:
            for t, b, _ in rs[1:]:
                if b and P_ROTULO.match(t):
                    A["neg_rotulo_meio"].append(corta(t.strip(), 10))
            A["_neg_trechos"].append(sum(1 for t, b, _ in rs if b))
        if rs[0][1] and P_ROTULO.match(rs[0][0]):
            A["neg_rotulo_meio"].append(corta(rs[0][0].strip(), 10))
    neg_tot = sum(A.pop("_neg_trechos", []))
    mil = max(palavras, 1) / 1000
    return dict(documento=nome, idioma=idioma, palavras=palavras, resumo_encontrado=any(p.resumo for p in pars),
                parenteses_por_mil=round(sum(v for k, v in cont.items() if k != "sigla") / mil, 1), parenteses_tipos=dict(cont),
                negrito_trechos_por_mil=round(neg_tot / mil, 1),
                contagens={k: len(v) for k, v in A.items()}, exemplos={k: (Counter(v).most_common(12) if k == "ital_ingles_sem" else v[:8]) for k, v in A.items()})


def contexto(t, a, b, raio=70):
    return ("…" if a > raio else "") + t[max(0, a - raio):b + raio].strip() + ("…" if b + raio < len(t) else "")


def corta(t, n):
    w = t.split()
    return " ".join(w[:n]) + (" …" if len(w) > n else "")


# ───────────────────────── documentos ─────────────────────────
def html_tcc() -> str:
    """Renderiza o HTML do TCC pelo próprio gerador, interrompendo antes do PDF (nada é gravado)."""
    import weasyprint
    capt = {}

    class Pare(Exception):
        pass

    class Falso:
        def __init__(self, string=None, **k):
            capt["html"] = string
            raise Pare
    orig = weasyprint.HTML
    weasyprint.HTML = Falso
    try:
        import compilar_dissertacao_mestrado_completa as C
        C.weasyprint.HTML = Falso
        C.main()
    except Pare:
        pass
    finally:
        weasyprint.HTML = orig
    return capt.get("html", "")


def documentos():
    docs = []
    try:
        docs.append(("TCC (PDF gerado por compilar_dissertacao_mestrado_completa.py)", "html", html_tcc(), "pt"))
    except Exception as ex:
        print(f"aviso: TCC não renderizado: {ex}", file=sys.stderr)
    ov = ROOT / "overleaf_dissertacao_udesc"
    tex = (ov / "PreTextuais" / "Resumo.tex").read_text(encoding="utf-8")
    tex = "\\begin{resumo}" + tex + "\\end{resumo}\n\n" if "begin{resumo}" not in tex else tex
    for f in sorted((ov / "Textuais").glob("*.tex")):
        tex += "\n\n" + f.read_text(encoding="utf-8")
    docs.append(("TCC Overleaf (LaTeX)", "tex", tex, "pt"))
    docs.append(("Qualificação (relatorios/qualificacao_pesquisa.html)", "html", (ROOT / "relatorios/qualificacao_pesquisa.html").read_text(encoding="utf-8"), "pt"))
    pbs = ROOT / "Metodologia de Pesquisa" / "artigo_pbs_prescritiva_xai_governanca.docx"
    if pbs.exists():
        docs.append(("Artigo da PBS (docx)", "docx", pbs, "pt"))
    docs.append(("Livro (logs_livro/livro.html)", "html", (ROOT / "logs_livro/livro.html").read_text(encoding="utf-8"), "pt"))
    for f in sorted((ROOT / "SBC").glob("*.tex")):
        docs.append((f"SBC/{f.name}", "tex", f.read_text(encoding="utf-8"), "pt"))
    for f in sorted((ROOT / "artigos_internacionais").glob("*/*.tex")):
        docs.append((f"artigos_internacionais/{f.parent.name[:2]}/{f.name}", "tex", f.read_text(encoding="utf-8"), "en" if "_en" in f.parent.name else "pt"))
    for f in sorted((ROOT / "SIC").glob("*.tex")):
        docs.append((f"SIC/{f.name}", "tex", f.read_text(encoding="utf-8"), "pt"))
    return docs


ROT = {"resumo_exemplo": "Resumo com exemplo", "resumo_numeros": "Resumo com números", "resumo_parenteses": "Resumo com parênteses",
       "par_exemplo": "Parênteses com exemplo", "par_lista": "Parênteses com lista", "par_explicação longa": "Parênteses com explicação longa",
       "ital_ingles_sem": "Inglês sem itálico", "ital_portugues": "Português em itálico", "neg_inicio_paragrafo": "Negrito no início do parágrafo",
       "neg_rotulo_meio": "Rótulo em negrito no texto"}


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    res = []
    for nome, tipo, conteudo, idioma in documentos():
        pars = ler_html(conteudo) if tipo == "html" else ler_latex(conteudo) if tipo == "tex" else ler_docx(conteudo)
        if tipo != "tex":
            pars = marcar_resumo_e_cortar(pars)
        r = avaliar(nome, pars, idioma)
        res.append(r)
        print(f"{nome}: {r['palavras']} palavras; " + ", ".join(f"{k} {v}" for k, v in r["contagens"].items()))
    (SAIDA / "achados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Auditoria de estilo", "", "Gerado por `scripts/auditar_estilo.py`. Regras: resumo sem exemplos; poucos parênteses; inglês em itálico e português sem itálico; "
         "negrito só em títulos. Referências, tabelas e títulos não entram na contagem.", "",
         "| Documento | Palavras | " + " | ".join(ROT.values()) + " | Parênteses por mil palavras | Trechos em negrito por mil palavras |",
         "|---|" + "---:|" * (len(ROT) + 3)]
    for r in res:
        L.append(f"| {r['documento']} | {r['palavras']} | " + " | ".join(str(r["contagens"].get(k, 0)) for k in ROT) + f" | {r['parenteses_por_mil']} | {r['negrito_trechos_por_mil']} |")
    for r in res:
        L += ["", f"## {r['documento']}", ""]
        if not r["resumo_encontrado"]:
            L.append("- Resumo não identificado automaticamente.")
        for k, rot in ROT.items():
            ex = r["exemplos"].get(k)
            if ex:
                itens = [f"{a} ({b}x)" for a, b in ex] if k == "ital_ingles_sem" else ex
                L.append(f"- **{rot}** ({r['contagens'][k]}): " + " · ".join(f"`{H.unescape(str(x)).replace('`', '')}`" for x in itens))
    (SAIDA / "RELATORIO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK: {(SAIDA / 'RELATORIO.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
