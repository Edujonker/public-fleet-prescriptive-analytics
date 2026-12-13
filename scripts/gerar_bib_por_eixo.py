#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera um arquivo BibTeX por eixo temático com todos os artigos do acervo: referencias/por_eixo/<eixo>.bib.

Eixo de cada artigo: artigos_por_eixo/INDICE.csv (as mesmas pastas de artigos_por_eixo/).
Metadados, em ordem de preferência:
  1. DOI do arquivo (artigos/controle_downloads.json, Biblio-now) cruzado com os registros das buscas
     (artigos/**/resultados.csv e novos.csv) e da revisão sistemática (revisao_sistematica/dados/01_registros_identificados.csv);
  2. título normalizado, comparado com os mesmos registros;
  3. logs_livro/artigos/analise.json (fichamento e primeira página do PDF).
Entradas com metadados incompletos recebem note = {Metadados incompletos: conferir no PDF}.

Campos: author, title, journal/booktitle, year, doi, url, file (PDF no projeto), note (cópia traduzida, quando existe) e,
a partir de logs_livro/artigos/campos_artigos.json (scripts/extrair_campos_artigos.py), quando disponíveis:
  abstract, keywords            resumo e palavras-chave dos autores, no idioma original
  abstract_pt, palavras_chave   os mesmos traduzidos pela tradução local (automática)
  objetivo_geral, objetivos_especificos, conclusao, limitacoes   frases extraídas automaticamente do texto
Classificação do projeto: eixo, dominio, metodos_detectados (campos próprios, ignorados pelos estilos BibTeX).
Os campos extrativos não foram revisados por pessoa: conferir no artigo antes de usar.

Uso: .venv/bin/python scripts/gerar_bib_por_eixo.py
No LaTeX: \\bibliography{referencias/por_eixo/04_Manutencao_Confiabilidade_e_Frotas} (ou copie o .bib para o Overleaf).
"""
from __future__ import annotations

import csv
import glob
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import artigos_lexico as L

SAIDA = ROOT / "referencias" / "por_eixo"
STOP = set("a an the of on in for and to with from by at as is are via using towards toward o a os as de do da dos das em para com por um uma".split())
VAZIO = (None, "", "None", "none", "nan")


def ascii_(s: str) -> str:
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()


def norm_doi(d) -> str:
    d = (str(d) if d not in VAZIO else "").strip().lower()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d)
    return d.rstrip(".,;)]")


def norm_tit(t) -> str:
    return re.sub(r"[^a-z0-9]", "", ascii_(str(t or "")).lower())


def carregar_registros() -> tuple[dict, dict]:
    """Índices por DOI e por título normalizado (prefixo de 60 caracteres) a partir das buscas e da revisão."""
    por_doi, por_tit = {}, {}
    arquivos = sorted(glob.glob(str(ROOT / "artigos" / "**" / "resultados.csv"), recursive=True)
                      + glob.glob(str(ROOT / "artigos" / "**" / "novos.csv"), recursive=True))
    arquivos.append(str(ROOT / "revisao_sistematica" / "dados" / "01_registros_identificados.csv"))
    for f in arquivos:
        try:
            primeira = open(f, encoding="utf-8-sig").readline()
            linhas = csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";" if primeira.count(";") >= primeira.count(",") else ",")
            for r in linhas:
                tit = (r.get("titulo") or "").strip()
                if not tit:
                    continue
                reg = dict(titulo=tit, autores=(r.get("autores") or "").strip(), veiculo=(r.get("veiculo") or "").strip(),
                           ano=(r.get("ano") or "").strip(), doi=norm_doi(r.get("doi")), url=(r.get("url") or "").strip())
                pont = sum(bool(reg[k]) for k in ("autores", "veiculo", "ano", "doi"))
                for idx, k in ((por_doi, reg["doi"]), (por_tit, norm_tit(tit)[:60])):
                    if k and (k not in idx or pont > sum(bool(idx[k][c]) for c in ("autores", "veiculo", "ano", "doi"))):
                        idx[k] = reg
        except Exception as ex:
            print(f"aviso: {Path(f).name}: {ex}", file=sys.stderr)
    return por_doi, por_tit


def doi_por_arquivo() -> dict:
    p = ROOT / "artigos" / "controle_downloads.json"
    if not p.exists():
        return {}
    out = {}
    for chave, v in json.loads(p.read_text(encoding="utf-8")).items():
        if v.get("arquivo") and chave.startswith("doi:"):
            out[v["arquivo"]] = norm_doi(chave[4:])
    return out


def esc(t: str) -> str:
    """Texto de campo BibTeX: remove chaves soltas e escapa caracteres especiais do LaTeX."""
    t = re.sub(r"\s+", " ", str(t)).strip().replace("{", "").replace("}", "")
    for a, b in (("\\", ""), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("~", r"\~{}"), ("^", r"\^{}")):
        t = t.replace(a, b)
    return t


def corta(t: str, max_pal: int) -> str:
    w = str(t or "").split()
    return " ".join(w[:max_pal]) + (" […]" if len(w) > max_pal else "")


def autores_bib(autores: str) -> str:
    partes = [p.strip() for p in re.split(r"\s*;\s*|\s+and\s+", str(autores)) if p.strip() and p.strip() not in VAZIO]
    return " and ".join(esc(p) for p in partes[:30]) + (" and others" if len(partes) > 30 else "")


def chave(sobrenome: str, ano: str, titulo: str, usadas: set) -> str:
    s = re.sub(r"[^a-z]", "", ascii_(sobrenome).lower()) or "anon"
    palavra = next((w for w in re.findall(r"[a-z]+", ascii_(titulo).lower()) if w not in STOP and len(w) > 2), "artigo")
    base = f"{s}{ano if str(ano).isdigit() else 'sd'}{palavra}"
    k, i = base, 0
    while k in usadas:
        i += 1
        k = base + "abcdefghijklmnopqrstuvwxyz"[(i - 1) % 26] + ("" if i <= 26 else str(i // 26))
    usadas.add(k)
    return k


def tipo_entrada(veiculo: str) -> tuple[str, str]:
    if re.search(r"conference|proceedings|symposium|workshop|congress|congresso|simp[oó]sio|anais", veiculo or "", re.I):
        return "inproceedings", "booktitle"
    return ("article", "journal") if veiculo else ("misc", "howpublished")


def main():
    analise = {a["arquivo"]: a for a in json.loads((ROOT / "logs_livro/artigos/analise.json").read_text(encoding="utf-8"))["artigos"]}
    indice = list(csv.DictReader(open(ROOT / "artigos_por_eixo/INDICE.csv", encoding="utf-8-sig"), delimiter=";"))
    man_p = ROOT / "arquivos_traduzidos" / "manifesto.json"
    trad = {Path(k).name: v.get("saida") for k, v in json.loads(man_p.read_text(encoding="utf-8")).items() if v.get("saida")} if man_p.exists() else {}
    cp = ROOT / "logs_livro" / "artigos" / "campos_artigos.json"
    extra = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else {}
    if not extra:
        print("aviso: campos_artigos.json ausente; rode scripts/extrair_campos_artigos.py para incluir abstract, objetivos etc.", file=sys.stderr)
    preenchidos = Counter()
    por_doi, por_tit = carregar_registros()
    dois = doi_por_arquivo()
    SAIDA.mkdir(parents=True, exist_ok=True)
    grupos, usadas, origem = defaultdict(list), set(), Counter()
    for r in indice:
        arq = Path(r["arquivo"]).name
        a = analise.get(arq, {})
        eixo_pasta = Path(r["arquivo"]).parts[1]
        doi = dois.get(arq) or norm_doi(a.get("doi")) or norm_doi(a.get("doi_texto"))
        reg, fonte = None, "analise"
        if doi and doi in por_doi:
            reg, fonte = por_doi[doi], "doi"
        else:
            m = re.match(r"\d{4}_[^_]+_(.+)\.pdf$", arq)
            slug = norm_tit(m.group(1).replace("_", " "))[:60] if m else ""
            for cand in (norm_tit(a.get("titulo"))[:60], slug):
                if len(cand) >= 25 and cand in por_tit:
                    reg, fonte = por_tit[cand], "titulo"; break
            if reg is None and len(slug) >= 30:   # nome do arquivo traz o início do título, cortado
                reg = next((v for t, v in por_tit.items() if t.startswith(slug[:45])), None)
                fonte = "titulo" if reg else fonte
        origem[fonte] += 1
        mm = re.match(r"\d{4}_[^_]+_(.+)\.pdf$", arq)
        titulo = (reg or {}).get("titulo") or a.get("titulo") or (mm.group(1).replace("_", " ") if mm else Path(arq).stem)
        autores = (reg or {}).get("autores") or (a.get("autores") if a.get("autores") not in VAZIO else "")
        veiculo = (reg or {}).get("veiculo") or (a.get("veiculo") if a.get("veiculo") not in VAZIO else "")
        ano = (reg or {}).get("ano") or (str(a.get("ano")) if a.get("ano") not in VAZIO else "")
        ano = re.match(r"\d{4}", ano).group(0) if re.match(r"\d{4}", ano or "") else ""
        doi = doi or (reg or {}).get("doi", "")
        sobrenome = (re.split(r"[;,]| and ", autores)[0].strip().split()[-1] if autores else "") or (arq.split("_")[1] if arq.count("_") >= 2 else "anon")
        k = chave(sobrenome, ano, titulo, usadas)
        tipo, campo_veic = tipo_entrada(veiculo)
        so_sobrenome = bool(autores) and ";" not in autores and " " not in autores.strip()
        incompleto = not autores or so_sobrenome or not veiculo or not ano
        nome_eixo = L.EIXOS[[p[0] for p in L.EIXOS].index(eixo_pasta)][1] if eixo_pasta in [p[0] for p in L.EIXOS] else eixo_pasta
        dominio = a.get("dominio") if a.get("dominio") not in VAZIO else ""
        metodos = [x for x in (a.get("metodos") or []) if x and x not in VAZIO]
        e = extra.get(arq, {})
        limites = dict(abstract=400, abstract_pt=400, keywords=40, palavras_chave=40, objetivo_geral=90,
                       objetivos_especificos=150, conclusao=160, limitacoes=140)
        ext = [(c, esc(corta(e.get(c), n))) for c, n in limites.items() if (e.get(c) or "").strip()]
        preenchidos.update(c for c, _ in ext)
        tem_auto = any(c in ("abstract_pt", "palavras_chave", "objetivo_geral", "objetivos_especificos", "conclusao", "limitacoes") for c, _ in ext)
        campos = [("author", autores_bib(autores) if autores else ""), ("title", "{" + esc(titulo) + "}"), (campo_veic, esc(veiculo)), ("year", ano),
                  ("doi", doi), ("url", f"https://doi.org/{doi}" if doi else (reg or {}).get("url", "")),
                  ("file", str(Path(r["arquivo"]).as_posix()))] + ext + [
                  ("eixo", esc(nome_eixo)), ("dominio", esc(dominio)), ("metodos_detectados", esc("; ".join(metodos))),
                  ("note", "; ".join(x for x in [("Tradução automática: " + trad[arq]) if trad.get(arq) else "",
                                                    "Campos extrativos automáticos (abstract\\_pt, palavras\\_chave, objetivos, conclusão, limitações): conferir no artigo" if tem_auto else "",
                                                    "Metadados incompletos: conferir no PDF" if incompleto else ""] if x))]
        corpo = ",\n".join(f"  {c:<21}= {{{v}}}" for c, v in campos if v)
        grupos[eixo_pasta].append(f"@{tipo}{{{k},\n{corpo}\n}}")
    total = 0
    for pasta, titulo_eixo, desc in L.EIXOS:
        ents = grupos.get(pasta, [])
        if not ents:
            continue
        cab = (f"% {pasta}.bib — {titulo_eixo}\n% {desc}\n% {len(ents)} entradas, geradas por scripts/gerar_bib_por_eixo.py em {date.today():%d/%m/%Y}.\n"
               "% Metadados automáticos (Biblio-now, revisão sistemática e PDF): conferir antes de citar em trabalho formal.\n\n")
        texto = cab + "\n\n".join(ents) + "\n"
        assert texto.count("{") == texto.count("}"), f"chaves desbalanceadas em {pasta}"
        (SAIDA / f"{pasta}.bib").write_text(texto, encoding="utf-8")
        total += len(ents)
        print(f"{pasta}.bib: {len(ents)} entradas")
    leia = ["# Bibliografia por eixo temático", "", f"Arquivos BibTeX gerados por `scripts/gerar_bib_por_eixo.py` em {date.today():%d/%m/%Y}, um por eixo de `artigos_por_eixo/`.", "",
            "| Arquivo | Entradas |", "|---|---:|"] + [f"| `{p}.bib` | {len(grupos.get(p, []))} |" for p, _, _ in L.EIXOS if grupos.get(p)] + [
            "", f"Origem dos metadados: {origem['doi']} por DOI, {origem['titulo']} por título, {origem['analise']} só pela análise do PDF. "
            "As entradas com `note = {... Metadados incompletos ...}` precisam ser conferidas.", "",
            "Campos por entrada (quando disponíveis): `abstract` e `keywords` (originais dos autores), `abstract_pt` e `palavras_chave` "
            "(tradução automática local), `objetivo_geral`, `objetivos_especificos`, `conclusao` e `limitacoes` (frases extraídas automaticamente do texto, "
            "sem revisão humana), e a classificação do projeto em `eixo`, `dominio` e `metodos_detectados`.", "",
            "Preenchimento: " + ", ".join(f"{c} {preenchidos[c]}" for c in ("abstract", "abstract_pt", "keywords", "palavras_chave", "objetivo_geral",
                                                                              "objetivos_especificos", "conclusao", "limitacoes")) + f" (de {total} entradas).", "",
            "Uso no LaTeX: `\\bibliography{referencias/por_eixo/04_Manutencao_Confiabilidade_e_Frotas}` ou, no Overleaf, envie o `.bib` e cite pela chave."]
    (SAIDA / "LEIA-ME.md").write_text("\n".join(leia) + "\n", encoding="utf-8")
    print(f"total: {total} entradas em {len(grupos)} arquivos; metadados por DOI {origem['doi']}, por título {origem['titulo']}, só análise {origem['analise']}")


if __name__ == "__main__":
    main()
