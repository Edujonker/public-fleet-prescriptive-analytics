#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tradução dos artigos em PDF do projeto para o português (pt-BR) e manutenção das cópias traduzidas.

A tradução roda no computador, sem enviar texto a serviços externos: usa os modelos abertos do Argos Translate
(OpenNMT) executados com ctranslate2 e sentencepiece. Inglês e espanhol têm modelo direto para o português;
os demais idiomas disponíveis passam pelo inglês (por exemplo, chinês → inglês → português).

Saída: arquivos_traduzidos/pdf/<eixo temático>/<nome>_pt.pdf e arquivos_traduzidos/epub/<eixo temático>/<nome>_pt.epub
(mesmos eixos de artigos_por_eixo/), mais o manifesto arquivos_traduzidos/manifesto.json.
Exemplo: artigos/2025_parate_EXPLAINABLE_AI....pdf → arquivos_traduzidos/pdf/04_Manutencao_Confiabilidade_e_Frotas/2025_parate_..._pt.pdf

Manutenção
  - Cada frase traduzida fica em cache (traducao/cache/segmentos.sqlite3); refazer um PDF já visto reaproveita o cache.
  - O manifesto guarda o hash do original, do glossário e dos modelos. "verificar" lista as cópias desatualizadas
    e "atualizar" refaz só essas. Um lote interrompido pode ser retomado: o que já foi traduzido é pulado.
  - O glossário (traducao/glossario.csv) corrige termos técnicos depois da tradução. Alterar o glossário
    desatualiza as cópias, mas a regeneração usa o cache e não retraduz nada.

Uso (a partir da raiz do projeto)
  .venv/bin/python traducao/traduzir_pt.py traduzir artigos/2025_parate_EXPLAINABLE_AI_IN_FLEET_PREDICTIVE_MAINTENANCE_USING_SHAP_AND_LIME_FOR.pdf
  .venv/bin/python traducao/traduzir_pt.py traduzir artigos_por_eixo/04_Manutencao_Confiabilidade_e_Frotas
  .venv/bin/python traducao/traduzir_pt.py traduzir --acervo --limite 20     # 20 primeiros PDFs de artigos/ ainda não traduzidos
  .venv/bin/python traducao/traduzir_pt.py verificar
  .venv/bin/python traducao/traduzir_pt.py atualizar
  .venv/bin/python traducao/traduzir_pt.py texto "Predictive maintenance reduces downtime."
  .venv/bin/python traducao/traduzir_pt.py modelos --baixar en es zh
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import html
import io
import json
import os
import re
import sqlite3
import sys
import unicodedata
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
MODELOS = PASTA / "modelos"
CACHE = PASTA / "cache" / "segmentos.sqlite3"
SAIDA = RAIZ / "arquivos_traduzidos"
MANIFESTO = SAIDA / "manifesto.json"
GLOSSARIO = PASTA / "glossario.csv"
ACERVO = RAIZ / "artigos"
INDICE_URL = "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
FERRAMENTA_VERSAO = "1.0"
NOMES_IDIOMA = {"en": "inglês", "es": "espanhol", "fr": "francês", "de": "alemão", "it": "italiano", "zh": "chinês", "ja": "japonês",
                "ko": "coreano", "ru": "russo", "ar": "árabe", "pt": "português", "nl": "holandês", "pl": "polonês", "tr": "turco",
                "uk": "ucraniano", "hi": "hindi", "id": "indonésio", "fa": "persa", "sv": "sueco", "cs": "tcheco"}


def nome_idioma(c: str) -> str:
    return NOMES_IDIOMA.get(c, c)


# ───────────────────────────── modelos ─────────────────────────────
def _indice(atualizar: bool = False) -> list[dict]:
    MODELOS.mkdir(parents=True, exist_ok=True)
    local = MODELOS / "index.json"
    if atualizar or not local.exists():
        import requests
        r = requests.get(INDICE_URL, timeout=60)
        r.raise_for_status()
        local.write_bytes(r.content)
    return json.loads(local.read_text(encoding="utf-8"))


def _registro() -> dict:
    p = MODELOS / "registro.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _salvar_registro(reg: dict):
    (MODELOS / "registro.json").write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")


def rota(origem: str, indice: list[dict]) -> list[str]:
    """Pares necessários para levar 'origem' ao português: direto, ou pelo inglês."""
    pares = {(p["from_code"], p["to_code"]) for p in indice}
    if (origem, "pt") in pares:
        return [f"{origem}_pt"]
    if (origem, "en") in pares and ("en", "pt") in pares:
        return [f"{origem}_en", "en_pt"]
    raise ValueError(f"sem modelo para {nome_idioma(origem)} ({origem}) → português")


def garantir_modelo(par: str, indice: list[dict], baixar: bool = True) -> Path:
    reg = _registro()
    if par in reg and (MODELOS / reg[par]["pasta"] / "model" / "model.bin").exists():
        return MODELOS / reg[par]["pasta"]
    if not baixar:
        raise SystemExit(f"Modelo {par} não instalado. Rode: traduzir_pt.py modelos --baixar {par.split('_')[0]}")
    a, b = par.split("_")
    pac = max((p for p in indice if p["from_code"] == a and p["to_code"] == b), key=lambda p: [int(x) for x in p["package_version"].split(".")])
    import requests
    url = pac["links"][0]
    print(f"  baixando modelo {par} {pac['package_version']} ({url}) ...", flush=True)
    r = requests.get(url, timeout=600)
    r.raise_for_status()
    dados = r.content
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        raiz = z.namelist()[0].split("/")[0]
        z.extractall(MODELOS)
    reg[par] = dict(pasta=raiz, versao=pac["package_version"], url=url, sha256=hashlib.sha256(dados).hexdigest(),
                    baixado_em=datetime.now().isoformat(timespec="seconds"))
    _salvar_registro(reg)
    return MODELOS / raiz


class Motor:
    """Tradução por modelos Argos (OpenNMT) com ctranslate2 + sentencepiece, com cache em SQLite."""

    def __init__(self, baixar: bool = True, beam: int = 4, lote: int = 24):
        self.indice = _indice()
        self.baixar, self.beam, self.lote = baixar, beam, lote
        self._trad: dict[str, tuple] = {}
        self._ids: dict[str, str] = {}
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(CACHE)
        self.db.execute("CREATE TABLE IF NOT EXISTS seg (chave TEXT PRIMARY KEY, origem TEXT, traducao TEXT, rota TEXT, criado TEXT)")
        self.chamadas = 0
        self.acertos = 0

    def ident(self, origem: str) -> str:
        if origem not in self._ids:
            partes = []
            for par in rota(origem, self.indice):
                garantir_modelo(par, self.indice, self.baixar)
                partes.append(f"{par}-{_registro()[par]['versao']}")
            self._ids[origem] = "argos:" + "+".join(partes)
        return self._ids[origem]

    def _carregar(self, par: str):
        if par not in self._trad:
            import ctranslate2
            import sentencepiece as spm
            d = garantir_modelo(par, self.indice, self.baixar)
            sp = spm.SentencePieceProcessor(model_file=str(d / "sentencepiece.model"))
            tr = ctranslate2.Translator(str(d / "model"), device="cpu", intra_threads=max(1, min(8, (os.cpu_count() or 2) // 2)))
            self._trad[par] = (tr, sp)
        return self._trad[par]

    def _passo(self, par: str, frases: list[str]) -> list[str]:
        tr, sp = self._carregar(par)
        saida = []
        for i in range(0, len(frases), self.lote):
            bloco = frases[i:i + self.lote]
            toks = [sp.encode(f, out_type=str)[:400] for f in bloco]
            res = tr.translate_batch(toks, beam_size=self.beam, max_decoding_length=400, repetition_penalty=1.1)
            saida += ["".join(r.hypotheses[0]).replace("\u2581", " ").strip() for r in res]
            self.chamadas += len(bloco)
        return saida

    def traduzir(self, frases: list[str], origem: str) -> list[str]:
        ident = self.ident(origem)
        chaves = [hashlib.sha256(f"{ident}\x00{f}".encode()).hexdigest() for f in frases]
        prontas = {}
        for k in set(chaves):
            row = self.db.execute("SELECT traducao FROM seg WHERE chave=?", (k,)).fetchone()
            if row:
                prontas[k] = row[0]
        faltam = [(k, f) for k, f in dict(zip(chaves, frases)).items() if k not in prontas]
        self.acertos += sum(1 for k in chaves if k in prontas)
        if faltam:
            textos = [f for _, f in faltam]
            for par in rota(origem, self.indice):
                textos = self._passo(par, textos)
            agora = datetime.now().isoformat(timespec="seconds")
            self.db.executemany("INSERT OR REPLACE INTO seg VALUES (?,?,?,?,?)", [(k, f, t, ident, agora) for (k, f), t in zip(faltam, textos)])
            self.db.commit()
            prontas.update({k: t for (k, _), t in zip(faltam, textos)})
        return [prontas[k] for k in chaves]


# ───────────────────────────── glossário ─────────────────────────────
@dataclass
class Glossario:
    regras: list = field(default_factory=list)
    sha: str = ""

    @classmethod
    def carregar(cls, caminho: Path = GLOSSARIO) -> "Glossario":
        if not caminho.exists():
            return cls([], "sem-glossario")
        bruto = caminho.read_bytes()
        regras = []
        for r in csv.DictReader(io.StringIO(bruto.decode("utf-8-sig")), delimiter=";"):
            pad = (r.get("padrao") or "").strip()
            if not pad or pad.startswith("#"):
                continue
            regras.append((re.compile(pad, re.I), r.get("substituicao") or ""))
        return cls(regras, hashlib.sha256(bruto).hexdigest()[:16])

    def aplicar(self, t: str) -> str:
        for rx, sub in self.regras:
            def troca(m, sub=sub):
                novo = m.expand(sub)
                return novo[:1].upper() + novo[1:] if m.group(0)[:1].isupper() and novo[:1].islower() else novo
            t = rx.sub(troca, t)
        return t


# ───────────────────────────── texto ─────────────────────────────
ABREV = r"(?:e\.g|i\.e|et al|etc|vs|cf|fig|figs|eq|eqs|ref|refs|no|nos|vol|pp|p|sec|ch|approx|dr|mr|mrs|ms|prof|inc|ltd|jr|sr|st|u\.s|e\.u)"
_FIM = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-ZÀ-ÖØ-Þ0-9])|(?<=[。！？])")
_PROTEGER = re.compile(r"(https?://\S+|www\.\S+|\b10\.\d{4,9}/\S+|[\w.+-]+@[\w-]+\.[\w.-]+)")


def normalizar(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u00ad", "").replace("\u200b", "")
    return re.sub(r"[ \t\u00a0]+", " ", s).strip()


def frases(texto: str) -> list[str]:
    """Divide um parágrafo em frases, sem quebrar em abreviações e números decimais."""
    texto = normalizar(texto)
    if not texto:
        return []
    marc = re.sub(rf"\b({ABREV})\.", lambda m: m.group(1).replace(".", "\x01") + "\x01", texto, flags=re.I)
    out = []
    for p in (x.replace("\x01", ".").strip() for x in _FIM.split(marc)):
        if not p:
            continue
        while len(p) > 700:  # frase longa demais para o modelo: corta em ponto e vírgula ou vírgula perto do meio
            meio = len(p) // 2
            cortes = [m.end() for m in re.finditer(r"[;,]\s", p)]
            c = min(cortes, key=lambda x: abs(x - meio)) if cortes else meio
            out.append(p[:c].strip())
            p = p[c:].strip()
        out.append(p)
    return out


def traduzivel(t: str) -> bool:
    """Falso para trechos sem palavras a traduzir (números, códigos, URLs, fórmulas curtas)."""
    letras = sum(ch.isalpha() for ch in t)
    return letras >= 3 and letras >= 0.35 * len(t.replace(" ", ""))


def detectar_idioma(t: str) -> str | None:
    from langdetect import DetectorFactory, detect_langs
    DetectorFactory.seed = 0
    t = normalizar(t)[:6000]
    if sum(ch.isalpha() for ch in t) < 40:
        return None
    try:
        melhor = detect_langs(t)[0]
    except Exception:
        return None
    return melhor.lang.split("-")[0] if melhor.prob >= 0.70 else None


# ───────────────────────────── extração do PDF ─────────────────────────────
@dataclass
class El:
    tipo: str              # h1, h2, p, li, tabela, img, pagina
    texto: str = ""
    linhas: list = None    # tabela: lista de linhas (lista de células)
    dados: bytes = b""     # img: JPEG
    traduzir: bool = True


_REF = re.compile(r"^\s*(?:[\dIVX]+\.?\s*)?(references|bibliography|literature cited|works cited|referências( bibliográficas)?|referencias|bibliografia|参考文献)\s*:?\s*$", re.I)


def _jpeg(dados: bytes, largura: int = 1200) -> bytes:
    from PIL import Image
    im = Image.open(io.BytesIO(dados))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        fundo = Image.new("RGB", im.size, "white")
        fundo.paste(im, mask=im.split()[-1])
        im = fundo
    im = im.convert("RGB")
    if im.width > largura:
        im = im.resize((largura, int(im.height * largura / im.width)))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    return b.getvalue()


def extrair_pdf(caminho: Path, tabelas: bool = True) -> tuple[list[El], dict]:
    import pymupdf
    doc = pymupdf.open(caminho)
    n = doc.page_count
    tam, linhas_pag = Counter(), Counter()
    for pg in doc:
        vistas = set()
        for b in pg.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    tam[round(s["size"], 1)] += len(s["text"].strip())
                chave = re.sub(r"\d+", "#", normalizar("".join(s["text"] for s in l["spans"])))[:90]
                if chave and chave not in vistas:
                    vistas.add(chave)
                    linhas_pag[chave] += 1
    corpo = tam.most_common(1)[0][0] if tam else 10.0
    repetidas = {k for k, v in linhas_pag.items() if n >= 4 and v >= max(3, 0.4 * n)}  # cabeçalhos e rodapés
    els: list[El] = []
    for ip, pg in enumerate(doc, 1):
        els.append(El("pagina", str(ip), traduzir=False))
        W = pg.rect.width
        achadas = []
        if tabelas:
            try:
                for t in pg.find_tables().tables:
                    ls = t.extract()
                    if ls and len(ls) >= 2 and max(len(r) for r in ls) >= 2:
                        achadas.append((pymupdf.Rect(t.bbox), ls))
            except Exception:
                pass
        itens = [(r, El("tabela", linhas=[[normalizar(c or "") for c in linha] for linha in ls])) for r, ls in achadas]
        for b in pg.get_text("dict")["blocks"]:
            r = pymupdf.Rect(b["bbox"])
            if any(r.intersects(tr) and (r & tr).get_area() > 0.5 * max(r.get_area(), 1) for tr, _ in achadas):
                continue
            if b["type"] == 1:
                if b["width"] >= 60 and b["height"] >= 40:
                    try:
                        itens.append((r, El("img", dados=_jpeg(b["image"]), traduzir=False)))
                    except Exception:
                        pass
                continue
            partes, tmax, negrito = [], 0.0, True
            for l in b["lines"]:
                txt = normalizar("".join(s["text"] for s in l["spans"]))
                if not txt or re.fullmatch(r"\d{1,4}", txt) or re.sub(r"\d+", "#", txt)[:90] in repetidas:
                    continue
                for s in l["spans"]:
                    if s["text"].strip():
                        tmax = max(tmax, s["size"])
                        negrito &= bool(s["flags"] & 16 or "Bold" in s["font"])
                if partes and re.search(r"[a-zà-ÿ]-$", partes[-1]) and txt[:1].islower():
                    partes[-1] = partes[-1][:-1] + txt   # junta palavra hifenizada na quebra de linha
                else:
                    partes.append(txt)
            if not partes:
                continue
            texto = " ".join(partes)
            if tmax >= corpo * 1.45 and len(texto) < 200:
                tipo = "h1"
            elif (tmax >= corpo * 1.15 or (negrito and len(texto) < 110)) and len(texto) < 180:
                tipo = "h2"
            elif re.match(r"^\s*(?:[•·▪◦‣∙-]|\(?\d{1,2}[.)])\s+", texto):
                tipo = "li"
            else:
                tipo = "p"
            itens.append((r, El(tipo, texto)))
        # ordem de leitura em duas colunas: blocos de largura total separam faixas; em cada faixa, coluna esquerda e depois a direita
        itens.sort(key=lambda x: (x[0].y0, x[0].x0))
        faixa, ordenados = [], []
        for r, el in itens:
            if r.width > 0.6 * W:
                ordenados += sorted(faixa, key=lambda x: (x[0].x0 >= W * 0.45, x[0].y0))
                faixa = []
                ordenados.append((r, el))
            else:
                faixa.append((r, el))
        ordenados += sorted(faixa, key=lambda x: (x[0].x0 >= W * 0.45, x[0].y0))
        # página só com gráfico vetorial: guarda a página como imagem
        if sum(len(el.texto) for _, el in ordenados) < 80 and not any(el.tipo == "img" for _, el in ordenados) and len(pg.get_drawings()) > 30:
            ordenados.append((pg.rect, El("img", dados=_jpeg(pg.get_pixmap(dpi=110).tobytes("png")), traduzir=False)))
        els += [el for _, el in ordenados]
    els = _juntar_paragrafos(els)
    _marcar_referencias(els)
    return els, dict(paginas=n, titulo=(doc.metadata or {}).get("title") or "")


class ErroLeitura(Exception):
    pass


def _extrair_em_dicts(caminho: str, tabelas: bool):
    els, meta = extrair_pdf(Path(caminho), tabelas)
    return [vars(el) for el in els], meta


def extrair_isolado(caminho: Path, limite_s: int = 600) -> tuple[list[El], dict, str]:
    """Lê o PDF num processo separado: uma falha da biblioteca de PDF (por exemplo, segfault em find_tables)
    derruba só esse processo. Se falhar, tenta de novo sem a detecção de tabelas."""
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    from concurrent.futures.process import BrokenProcessPool
    erros = []
    for tabelas in (True, False):
        ex = ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context("spawn"))
        try:
            dicts, meta = ex.submit(_extrair_em_dicts, str(caminho), tabelas).result(timeout=limite_s)
            ex.shutdown()
            return [El(**d) for d in dicts], meta, ("" if tabelas else "tabelas não extraídas (falha do leitor de PDF)")
        except BrokenProcessPool:
            erros.append("leitor de PDF encerrou com falha" + (" ao detectar tabelas" if tabelas else ""))
        except TimeoutError:
            erros.append(f"leitura passou de {limite_s} s")
            for proc in list(getattr(ex, "_processes", {}).values()):
                proc.kill()
        except Exception as e:
            erros.append(f"{type(e).__name__}: {e}")
            if not tabelas:
                break
        ex.shutdown(wait=False, cancel_futures=True)
    raise ErroLeitura("; ".join(erros))


def _juntar_paragrafos(els: list[El]) -> list[El]:
    """Une parágrafos cortados por quebra de coluna ou de página (termina sem pontuação e o seguinte começa em minúscula)."""
    out: list[El] = []
    for el in els:
        ant = next((x for x in reversed(out) if x.tipo != "pagina"), None)
        if (el.tipo == "p" and ant is not None and ant.tipo == "p" and el.texto[:1].islower()
                and not re.search(r"[.!?:;。]\s*$", ant.texto)):
            ant.texto = (ant.texto[:-1] if re.search(r"[a-zà-ÿ]-$", ant.texto) else ant.texto + " ") + el.texto
        else:
            out.append(el)
    return out


def _marcar_referencias(els: list[El]):
    """A partir do título "References" (ou equivalente), mantém o texto no idioma original."""
    em_ref = False
    for el in els:
        if el.tipo in ("h1", "h2", "p") and _REF.match(el.texto or ""):
            em_ref = True
            el.tipo, el.texto, el.traduzir = "h2", "Referências", False
            continue
        if em_ref and el.tipo in ("p", "li", "tabela"):
            el.traduzir = False


# ───────────────────────────── tradução do documento ─────────────────────────────
def traduzir_blocos(textos: list[str], origem: str, motor: Motor, glos: Glossario) -> list[str]:
    """Protege URLs, DOIs e e-mails, divide em frases, usa o cache e aplica o glossário."""
    plano, todas = [], []
    for t in textos:
        mapa = {}

        def proteger(m):
            k = f"URL{len(mapa)}X"
            mapa[k] = m.group(0)
            return k
        fs = frases(_PROTEGER.sub(proteger, t))
        plano.append((fs, mapa))
        todas += [f for f in fs if traduzivel(f)]
    unicas = list(dict.fromkeys(todas))
    trad = dict(zip(unicas, motor.traduzir(unicas, origem))) if unicas else {}
    saida = []
    for fs, mapa in plano:
        t = " ".join(trad.get(f, f) if traduzivel(f) else f for f in fs)
        for k, v in mapa.items():
            t = t.replace(k, v)
        saida.append(glos.aplicar(t))
    return saida


def traduzir_elementos(els: list[El], origem: str, motor: Motor, glos: Glossario) -> dict:
    alvos, textos, pulados_pt = [], [], 0
    for i, el in enumerate(els):
        if not el.traduzir:
            continue
        if el.tipo == "tabela":
            for a, linha in enumerate(el.linhas):
                for b, c in enumerate(linha):
                    if c and traduzivel(c):
                        alvos.append((i, a, b)); textos.append(c)
        elif el.texto and traduzivel(el.texto):
            if len(el.texto) >= 120 and detectar_idioma(el.texto) == "pt":   # resumo em português num artigo estrangeiro
                pulados_pt += 1
                continue
            alvos.append((i, None, None)); textos.append(el.texto)
    for (i, a, b), t in zip(alvos, traduzir_blocos(textos, origem, motor, glos)):
        if a is None:
            els[i].texto = t
        else:
            els[i].linhas[a][b] = t
    return dict(blocos=len(textos), ja_em_portugues=pulados_pt)


# ───────────────────────────── PDF traduzido ─────────────────────────────
CSS = """
@page { size: A4; margin: 20mm 18mm 20mm 18mm;
  @bottom-center { content: "Tradução automática, não revisada · p. " counter(page) " de " counter(pages); font: 8pt 'DejaVu Sans', sans-serif; color: #666; } }
html { font-family: 'Liberation Serif', 'DejaVu Serif', serif; font-size: 10.5pt; line-height: 1.42; color: #111; }
h1 { font-size: 15pt; color: #0b3a6e; margin: 12pt 0 6pt; } h2 { font-size: 12pt; color: #17406f; margin: 10pt 0 4pt; }
p { margin: 0 0 5pt; text-align: justify; hyphens: auto; } ul { margin: 0 0 5pt 14pt; padding: 0; } li { margin-bottom: 2pt; text-align: justify; }
.aviso { border: 1px solid #c98a00; background: #fff7e0; padding: 6pt 9pt; margin: 0 0 12pt; font-size: 8.8pt; line-height: 1.35; }
.aviso b { color: #7a5200; } .pg { font: 7.5pt 'DejaVu Sans', sans-serif; color: #888; text-align: right; border-top: 0.5pt dotted #bbb; margin: 8pt 0 4pt; padding-top: 1pt; }
.ref { color: #333; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; margin: 4pt 0 8pt; } td { border: 0.5pt solid #aaa; padding: 2pt 3pt; vertical-align: top; }
tr:first-child td { background: #e8eef6; font-weight: bold; } img { max-width: 100%; max-height: 120mm; display: block; margin: 5pt auto; }
"""


def montar_html(els: list[El], meta: dict, origem_rel: str, idioma: str, motor_id: str, glos_sha: str) -> str:
    e = html.escape
    titulo = next((el.texto for el in els if el.tipo == "h1"), "") or meta.get("titulo") or Path(origem_rel).stem
    h = [f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{e(titulo)} (tradução)</title><style>{CSS}</style></head><body>',
         f'<div class="aviso"><b>Tradução automática para o português (pt-BR), não revisada.</b> Original: <code>{e(origem_rel)}</code> · '
         f'idioma de origem: {e(nome_idioma(idioma))} · mecanismo: {e(motor_id)} (execução local, sem envio de texto a terceiros) · '
         f'glossário {e(glos_sha)} · gerado em {datetime.now():%d/%m/%Y %H:%M}. Para citar, conferir o original: a tradução pode '
         f'alterar termos técnicos e números. As referências bibliográficas foram mantidas no idioma original. '
         f'O direito autoral do texto pertence aos autores e editores do original; esta cópia é para estudo pessoal.</div>']
    lista = False
    for el in els:
        if el.tipo != "li" and lista:
            h.append("</ul>"); lista = False
        cls = "" if el.traduzir else ' class="ref"'
        if el.tipo == "pagina":
            h.append(f'<div class="pg">página {e(el.texto)} do original</div>')
        elif el.tipo in ("h1", "h2"):
            h.append(f"<{el.tipo}>{e(el.texto)}</{el.tipo}>")
        elif el.tipo == "li":
            if not lista:
                h.append("<ul>"); lista = True
            h.append(f'<li{cls}>{e(re.sub(r"^\s*[•·▪◦‣∙-]\s+", "", el.texto))}</li>')
        elif el.tipo == "p":
            h.append(f"<p{cls}>{e(el.texto)}</p>")
        elif el.tipo == "tabela":
            h.append("<table>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in linha) + "</tr>" for linha in el.linhas) + "</table>")
        elif el.tipo == "img":
            h.append(f'<img src="data:image/jpeg;base64,{base64.b64encode(el.dados).decode()}" alt="">')
    if lista:
        h.append("</ul>")
    return "".join(h) + "</body></html>"


def gravar_epub(els: list[El], meta: dict, origem_rel: str, idioma: str, motor_id: str, glos_sha: str, alvo: Path, paginas_por_capitulo: int = 8):
    """EPUB 3 reflowable com a mesma tradução do PDF: um capítulo a cada N páginas do original."""
    sys.path.insert(0, str(RAIZ / "scripts"))
    import epub_util as U
    e = html.escape
    titulo = next((el.texto for el in els if el.tipo == "h1"), "") or meta.get("titulo") or Path(origem_rel).stem
    ep = U.Epub(f"{titulo} (tradução)", "Tradução automática local", idioma="pt-BR",
                descricao=f"Tradução automática, não revisada, de {origem_rel}.")
    ep.definir_capa(U.capa_jpeg(titulo[:110], "Tradução automática para o português, não revisada", Path(origem_rel).name[:60]))
    ep.add_capitulo("Sobre esta tradução",
                    f"<h1>Sobre esta tradução</h1><p>Tradução automática para o português (pt-BR), não revisada.</p><p>Original: <code>{e(origem_rel)}</code>.</p>"
                    f"<p>Idioma de origem: {e(nome_idioma(idioma))}. Mecanismo: {e(motor_id)}, executado localmente, sem envio de texto a terceiros. Glossário {e(glos_sha)}.</p>"
                    "<p>Para citar, conferir o original: a tradução pode alterar termos técnicos e números. As referências bibliográficas foram mantidas no idioma original. "
                    "O direito autoral pertence aos autores e editores do original; esta cópia é para estudo pessoal.</p>")
    corpo, ini, pag, lista = [], 1, 1, False

    def fechar(fim):
        nonlocal corpo, lista
        if lista:
            corpo.append("</ul>"); lista = False
        if corpo:
            nome = f"Páginas {ini}–{fim} do original" if meta.get("paginas") else "Texto"
            ep.add_capitulo(nome, f"<h1>{e(nome)}</h1>" + "".join(corpo))
        corpo = []
    for el in els:
        if el.tipo == "pagina":
            pag = int(el.texto)
            if pag > ini and (pag - ini) % paginas_por_capitulo == 0:
                fechar(pag - 1); ini = pag
            corpo.append(f'<p class="fonte" id="p{pag}">[página {pag} do original]</p>')
            continue
        if el.tipo != "li" and lista:
            corpo.append("</ul>"); lista = False
        if el.tipo in ("h1", "h2"):
            corpo.append(f"<h2>{e(el.texto)}</h2>" if el.tipo == "h1" else f"<h3>{e(el.texto)}</h3>")
        elif el.tipo == "li":
            if not lista:
                corpo.append("<ul>"); lista = True
            corpo.append(f"<li>{e(re.sub(r'^\s*[•·▪◦‣∙-]\s+', '', el.texto))}</li>")
        elif el.tipo == "p":
            corpo.append(f'<p{"" if el.traduzir else " class=\"fonte\""}>{e(el.texto)}</p>')
        elif el.tipo == "tabela":
            corpo.append("<table>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in linha) + "</tr>" for linha in el.linhas) + "</table>")
        elif el.tipo == "img":
            corpo.append(f'<figure><img src="img/{ep.add_imagem(el.dados, "jpg")}" alt=""/></figure>')
    fechar(meta.get("paginas") or pag)
    alvo.parent.mkdir(parents=True, exist_ok=True)
    ep.salvar(alvo)


# ───────────────────────────── manifesto ─────────────────────────────
def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _rel(p: Path) -> str:
    p = p.resolve()
    try:
        return str(p.relative_to(RAIZ))
    except ValueError:
        return str(p)


_EIXOS: dict[str, str] | None = None


def _mapa_eixos() -> dict[str, str]:
    """Nome do arquivo → pasta do eixo (e domínio), lido de artigos_por_eixo/INDICE.csv."""
    global _EIXOS
    if _EIXOS is None:
        _EIXOS = {}
        indice = RAIZ / "artigos_por_eixo" / "INDICE.csv"
        if indice.exists():
            with open(indice, encoding="utf-8-sig") as f:
                for r in csv.DictReader(f, delimiter=";"):
                    caminho = Path(r["arquivo"])
                    _EIXOS[caminho.name] = str(caminho.parent.relative_to("artigos_por_eixo"))
    return _EIXOS


def _subpasta(origem: Path) -> Path:
    """<eixo>[/<domínio>]; fora do índice de eixos, repete o caminho de origem em _sem_eixo/."""
    eixo = _mapa_eixos().get(origem.name)
    if eixo:
        return Path(eixo)
    try:
        rel = origem.resolve().relative_to(RAIZ)
        if rel.parts and rel.parts[0] == "artigos_por_eixo":
            return Path(*rel.parts[1:]).parent
        return Path("_sem_eixo") / rel.parent
    except ValueError:
        return Path("_sem_eixo") / "externos"


def destino(origem: Path, formato: str = "pdf") -> Path:
    """arquivos_traduzidos/pdf/<eixo>/<nome>_pt.pdf ou arquivos_traduzidos/epub/<eixo>/<nome>_pt.epub."""
    return SAIDA / formato / _subpasta(origem) / f"{origem.stem}_pt.{formato}"


def carregar_manifesto() -> dict:
    return json.loads(MANIFESTO.read_text(encoding="utf-8")) if MANIFESTO.exists() else {}


def salvar_manifesto(m: dict):
    SAIDA.mkdir(parents=True, exist_ok=True)
    tmp = MANIFESTO.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(MANIFESTO)


def situacao(chave: str, reg: dict, glos: Glossario) -> str:
    origem = Path(chave) if Path(chave).is_absolute() else RAIZ / chave
    if not origem.exists():
        return "original ausente"
    if reg.get("status") in ("português", "sem texto", "idioma sem modelo", "falha na leitura"):
        return "atualizado" if reg.get("sha256") == _sha(origem) else "original alterado"
    if not (RAIZ / reg["saida"]).exists() or (reg.get("saida_epub") and not (RAIZ / reg["saida_epub"]).exists()):
        return "cópia ausente"
    if not reg.get("saida_epub"):
        return "EPUB ausente"
    if reg.get("sha256") != _sha(origem):
        return "original alterado"
    if reg.get("glossario") != glos.sha:
        return "glossário alterado"
    if reg.get("ferramenta") != FERRAMENTA_VERSAO:
        return "ferramenta atualizada"
    return "atualizado"


# ───────────────────────────── operações ─────────────────────────────
def traduzir_arquivo(origem: Path, motor: Motor, glos: Glossario, manifesto: dict, idioma: str = "auto", forcar: bool = False) -> str:
    chave = _rel(origem)
    if not forcar and chave in manifesto and situacao(chave, manifesto[chave], glos) == "atualizado":
        st = manifesto[chave].get("status", "traduzido")
        return f"já feito      {chave}" + ("" if st == "traduzido" else f" ({st})")
    base0 = dict(sha256=_sha(origem), ferramenta=FERRAMENTA_VERSAO, registrado_em=datetime.now().isoformat(timespec="seconds"), saida="")
    try:
        els, meta, aviso_leitura = extrair_isolado(origem)
    except ErroLeitura as ex:
        manifesto[chave] = dict(base0, status="falha na leitura", idioma=None, erro=str(ex)); salvar_manifesto(manifesto)
        return f"falha leitura {chave} ({ex})"
    amostra = " ".join(el.texto for el in els if el.tipo in ("p", "li") and el.traduzir)[:8000]
    lang = idioma if idioma != "auto" else detectar_idioma(amostra)
    base = dict(sha256=_sha(origem), ferramenta=FERRAMENTA_VERSAO, paginas_origem=meta.get("paginas"),
                registrado_em=datetime.now().isoformat(timespec="seconds"), saida="", aviso_leitura=aviso_leitura)
    if lang is None:
        manifesto[chave] = dict(base, status="sem texto", idioma=None); salvar_manifesto(manifesto)
        return f"sem texto     {chave} (texto insuficiente ou PDF de imagem; precisaria de OCR)"
    if lang == "pt" and not forcar:
        manifesto[chave] = dict(base, status="português", idioma="pt"); salvar_manifesto(manifesto)
        return f"português     {chave} (já está em português)"
    try:
        motor_id = motor.ident(lang)
    except ValueError as ex:
        manifesto[chave] = dict(base, status="idioma sem modelo", idioma=lang); salvar_manifesto(manifesto)
        return f"sem modelo    {chave} ({ex})"
    antes_c, antes_a = motor.chamadas, motor.acertos
    est = traduzir_elementos(els, lang, motor, glos)
    alvo = destino(origem)
    alvo.parent.mkdir(parents=True, exist_ok=True)
    import weasyprint
    weasyprint.HTML(string=montar_html(els, meta, chave, lang, motor_id, glos.sha), base_url=str(RAIZ)).write_pdf(alvo)
    alvo_epub = destino(origem, "epub")
    gravar_epub(els, meta, chave, lang, motor_id, glos.sha, alvo_epub)
    manifesto[chave] = dict(base, status="traduzido", idioma=lang, motor=motor_id, glossario=glos.sha, saida=_rel(alvo), saida_epub=_rel(alvo_epub),
                            blocos=est["blocos"], blocos_ja_em_portugues=est["ja_em_portugues"])
    salvar_manifesto(manifesto)
    return (f"traduzido     {chave} → {_rel(alvo)} e epub/ ({nome_idioma(lang)}; {aviso_leitura + '; ' if aviso_leitura else ''}{motor.chamadas - antes_c} frases pelo modelo, "
            f"{motor.acertos - antes_a} do cache)")


def listar_pdfs(entradas: list[str]) -> list[Path]:
    out = []
    for ent in entradas:
        p = Path(ent)
        p = p if p.is_absolute() else Path.cwd() / p
        if p.is_dir():
            out += sorted(x for x in p.rglob("*.pdf") if x.is_file() and SAIDA not in x.parents)
        elif p.is_file() and p.suffix.lower() == ".pdf":
            out.append(p)
        else:
            print(f"ignorado (não é PDF ou não existe): {ent}", file=sys.stderr)
    vistos, unicos = set(), []
    for p in out:  # hardlinks (artigos_por_eixo/ aponta para artigos/) e cópias: traduz o mesmo arquivo uma vez
        k = (p.stat().st_dev, p.stat().st_ino)
        if k not in vistos:
            vistos.add(k); unicos.append(p)
    return unicos


def _executar(pdfs: list[Path], a, manifesto, glos):
    motor = Motor(baixar=not a.sem_download)
    feitos = 0
    for i, p in enumerate(pdfs, 1):
        try:
            msg = traduzir_arquivo(p, motor, glos, manifesto, a.de if hasattr(a, "de") else "auto", getattr(a, "forcar", False))
        except Exception as ex:
            msg = f"ERRO          {_rel(p)}: {type(ex).__name__}: {ex}"
        print(f"[{i}/{len(pdfs)}] {msg}", flush=True)
        feitos += msg.startswith("traduzido")
        if getattr(a, "limite", None) and feitos >= a.limite:
            print(f"Limite de {a.limite} traduções atingido; rode de novo para continuar.")
            break


def cmd_traduzir(a):
    entradas = list(a.entradas) + ([str(ACERVO)] if a.acervo else [])
    if not entradas:
        raise SystemExit("Informe PDFs ou pastas, ou use --acervo para traduzir os artigos de artigos/.")
    pdfs = listar_pdfs(entradas)
    if not pdfs:
        raise SystemExit("Nenhum PDF encontrado.")
    _executar(pdfs, a, carregar_manifesto(), Glossario.carregar())


def cmd_verificar(a) -> int:
    glos, manifesto = Glossario.carregar(), carregar_manifesto()
    if not manifesto:
        print("Nenhuma tradução registrada ainda.")
        return 0
    cont, status = Counter(), Counter(r.get("status", "traduzido") for r in manifesto.values())
    for chave in sorted(manifesto):
        s = situacao(chave, manifesto[chave], glos)
        cont[s] += 1
        if s != "atualizado" or a.todos:
            print(f"{s:22s} {chave}")
    print("Situação: " + ", ".join(f"{v} {k}" for k, v in cont.most_common()))
    print("Registros: " + ", ".join(f"{v} {k}" for k, v in status.most_common()))
    return 0 if set(cont) <= {"atualizado"} else 1


def cmd_atualizar(a):
    glos, manifesto = Glossario.carregar(), carregar_manifesto()
    sit = {k: situacao(k, manifesto[k], glos) for k in manifesto}
    pend = [RAIZ / k if not Path(k).is_absolute() else Path(k) for k, s in sorted(sit.items()) if s not in ("atualizado", "original ausente")]
    orfas = [k for k, s in sorted(sit.items()) if s == "original ausente"]
    if pend:
        a.forcar = True
        _executar(pend, a, manifesto, glos)
    else:
        print("Todas as cópias estão atualizadas.")
    if orfas:
        if a.remover_orfas:
            for k in orfas:
                for campo in ("saida", "saida_epub"):
                    if manifesto[k].get(campo) and (RAIZ / manifesto[k][campo]).exists():
                        (RAIZ / manifesto[k][campo]).unlink()
                del manifesto[k]
            salvar_manifesto(manifesto)
            print(f"{len(orfas)} cópia(s) de originais apagados removida(s).")
        else:
            print(f"{len(orfas)} cópia(s) com original ausente; use --remover-orfas para apagá-las.")


def cmd_texto(a):
    texto = " ".join(a.texto) if a.texto else sys.stdin.read()
    lang = a.de if a.de != "auto" else (detectar_idioma(texto) or "en")
    if lang == "pt":
        print(texto)
        return
    blocos = [b for b in re.split(r"\n\s*\n", texto) if b.strip()]
    print("\n\n".join(traduzir_blocos(blocos, lang, Motor(baixar=not a.sem_download), Glossario.carregar())))


def cmd_modelos(a):
    indice = _indice(atualizar=a.atualizar_indice)
    for lang in a.baixar or []:
        for par in rota(lang, indice):
            garantir_modelo(par, indice)
    reg = _registro()
    pares = sorted({(p["from_code"], p["to_code"]) for p in indice})
    disp = sorted({x for x, y in pares if (x, "pt") in pares or ((x, "en") in pares and ("en", "pt") in pares)} - {"pt"})
    print("Instalados:", ", ".join(f"{k} {v['versao']}" for k, v in sorted(reg.items())) or "nenhum")
    print("Idiomas que podem ser traduzidos:", ", ".join(f"{c} ({nome_idioma(c)})" for c in disp))
    print("Direto para o português:", ", ".join(x for x, y in pares if y == "pt") + "; os demais passam pelo inglês.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tradução local dos artigos em PDF para o português (pt-BR) e manutenção das cópias.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("traduzir", help="traduz PDFs ou pastas e grava em arquivos_traduzidos/pdf/ e epub/")
    t.add_argument("entradas", nargs="*")
    t.add_argument("--acervo", action="store_true", help="inclui todos os PDFs de artigos/")
    t.add_argument("--limite", type=int, help="para depois de N traduções novas (o restante continua na próxima execução)")
    t.add_argument("--de", default="auto", help="idioma de origem (en, es, zh...); padrão: detectar")
    t.add_argument("--forcar", action="store_true", help="refaz mesmo que a cópia esteja atualizada (usa o cache)")
    t.add_argument("--sem-download", action="store_true", help="não baixa modelos ausentes")
    v = sub.add_parser("verificar", help="lista cópias desatualizadas (código de saída 1 se houver)")
    v.add_argument("--todos", action="store_true", help="lista também as atualizadas")
    u = sub.add_parser("atualizar", help="refaz as cópias desatualizadas")
    u.add_argument("--sem-download", action="store_true")
    u.add_argument("--remover-orfas", action="store_true", help="apaga cópias cujo original não existe mais")
    x = sub.add_parser("texto", help="traduz um texto curto (argumento ou entrada padrão)")
    x.add_argument("texto", nargs="*")
    x.add_argument("--de", default="auto")
    x.add_argument("--sem-download", action="store_true")
    m = sub.add_parser("modelos", help="lista e baixa modelos de tradução")
    m.add_argument("--baixar", nargs="*", metavar="IDIOMA")
    m.add_argument("--atualizar-indice", action="store_true")
    a = ap.parse_args(argv)
    return {"traduzir": cmd_traduzir, "verificar": cmd_verificar, "atualizar": cmd_atualizar, "texto": cmd_texto, "modelos": cmd_modelos}[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
