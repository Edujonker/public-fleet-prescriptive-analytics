#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrai, para cada artigo do acervo, os campos usados nos .bib por eixo e grava logs_livro/artigos/campos_artigos.json.

Campos (todos extrativos: frases tiradas do próprio artigo; nenhum texto é escrito por pessoa ou por modelo de linguagem):
  abstract / keywords             resumo e palavras-chave no idioma original (extraídos do PDF original)
  abstract_pt / palavras_chave    os mesmos, traduzidos para o português pela tradução local (traducao/traduzir_pt.py, com cache)
  objetivo_geral                  primeira frase de objetivo do resumo ou da introdução (texto em português)
  objetivos_especificos           frases que enumeram objetivos ou contribuições
  conclusao                       início da seção de conclusão
  limitacoes                      frases em que o artigo declara limitações ou trabalhos futuros

O arquivo fica fora do Git (contém trechos de textos de terceiros). Uso: .venv/bin/python scripts/extrair_campos_artigos.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "traducao"))
sys.path.insert(0, str(ROOT / "scripts"))
SAIDA = ROOT / "logs_livro" / "artigos" / "campos_artigos.json"

P_OBJ = re.compile(r"\b(o objetivo|objetivo (deste|do presente|desta|da presente|principal|geral)|este (artigo|estudo|trabalho|documento|paper) (prop|apresent|investig|examin|analis|desenvolv|avali|busca|visa|tem como|explor)|"
                   r"neste (artigo|estudo|trabalho)[, ]+(prop|apresent|investig|examin|analis|desenvolv|avali)|propomos|nós propomos|o presente (artigo|estudo|trabalho)|"
                   r"(este|o) (estudo|artigo|trabalho) (visa|pretende|procura|tem por objetivo))", re.I)
P_ESP = re.compile(r"\b(especificamente|objetivos espec[ií]ficos|em primeiro lugar|primeiro,|segundo,|terceiro,|por fim,|finalmente,|nossas? (principais )?contribui[cç][oõ]es|"
                   r"as (principais )?contribui[cç][oõ]es|a contribui[cç][aã]o (deste|do presente|desta)|\((i|ii|iii|1|2|3)\)|(contribui[cç][aã]o|contribui) (é|são) (tripla|dupla|tr[eê]s|duas))", re.I)
P_LIM = re.compile(r"\blimita[cç][aã]o|\blimita[cç][oõ]es|\blimitad[oa]s?\b|\btrabalhos? futuros?\b|\bpesquisas? futuras?\b|\bestudos? futuros?\b", re.I)
P_RUIDO = re.compile(r"@|orcid|https?://|www\.|\bE-mail\b|copyright|©|licen[cç]a|creative commons|received|recebido|aceito|accepted|ISSN|DOI:", re.I)


def limpa(fs: list[str]) -> list[str]:
    out = []
    for f in fs:
        f = f.strip()
        letras = sum(ch.isalpha() for ch in f)
        if len(f) < 40 or P_RUIDO.search(f) or letras < 0.6 * len(f.replace(" ", "")):
            continue
        out.append(f)
    return out


def ate(fs: list[str], max_pal: int) -> str:
    out, n = [], 0
    for f in fs:
        w = len(f.split())
        if n + w > max_pal and out:
            break
        out.append(f if n + w <= max_pal else " ".join(f.split()[:max_pal]) + " […]")
        n += w
    return " ".join(out)


def campos_texto(pdf: str) -> dict:
    """Lê um PDF (traduzido ou já em português) e separa objetivos, conclusão e limitações."""
    import gerar_resumo as R
    d = R.ler_traducao(Path(pdf))
    S = d["secoes"]
    fr = lambda t: limpa(R.frases(t or ""))
    inicio = fr(S.get("resumo", "") + " " + S.get("inicio", "") + " " + S.get("intro", ""))
    obj = [f for f in inicio if P_OBJ.search(f)]
    geral = obj[0] if obj else ""
    esp_fontes = inicio + fr(S.get("conclusao", ""))
    especificos = [f for f in esp_fontes if P_ESP.search(f) and f != geral][:4]
    if not especificos:
        especificos = [f for f in obj[1:4]]
    conc = fr(S.get("conclusao", ""))
    todas = fr(d["texto"])
    lim = [f for f in todas if P_LIM.search(f) and not re.search(r"\b(se[cç][aã]o|section)\s+\d", f, re.I)]
    return dict(objetivo_geral=ate([geral], 90) if geral else "", objetivos_especificos=ate(especificos, 150),
                conclusao=ate(conc, 160), limitacoes=ate(lim[:4], 140), titulo_pt=d["titulo"])


def _job(arg):
    arq, pdf = arg
    try:
        return arq, campos_texto(pdf), None
    except Exception as ex:
        return arq, None, f"{type(ex).__name__}: {ex}"


def main():
    import traduzir_pt as T
    analise = {a["arquivo"]: a for a in json.loads((ROOT / "logs_livro/artigos/analise.json").read_text(encoding="utf-8"))["artigos"]}
    man = json.loads((ROOT / "arquivos_traduzidos/manifesto.json").read_text(encoding="utf-8"))
    reg = {}
    for chave, r in man.items():                     # um registro por nome de arquivo (artigos/ e artigos_por_eixo/ são o mesmo PDF)
        nome = Path(chave).name
        if nome not in reg or (r.get("status") == "traduzido" and reg[nome].get("status") != "traduzido"):
            reg[nome] = dict(r, chave=chave)
    alvos = []
    for nome, a in analise.items():
        r = reg.get(nome, {})
        if r.get("status") == "traduzido" and r.get("saida") and (ROOT / r["saida"]).exists():
            alvos.append((nome, str(ROOT / r["saida"])))
        elif r.get("status") == "português" or (r.get("idioma") == "pt"):
            alvos.append((nome, str(ROOT / a["caminho"])))
    print(f"{len(analise)} artigos; leitura de {len(alvos)} textos em português", flush=True)
    with Pool(8) as pool:
        lidos = pool.map(_job, alvos, chunksize=8)
    texto = {a: c for a, c, err in lidos if c}
    falhas = [(a, err) for a, c, err in lidos if err]
    # tradução dos resumos e palavras-chave originais (cache da tradução local)
    motor, glos = T.Motor(), T.Glossario.carregar()
    por_lang = defaultdict(list)
    for nome, a in analise.items():
        lang = reg.get(nome, {}).get("idioma")
        if lang and lang != "pt":
            por_lang[lang].append(nome)
    trad_abs, trad_kw = {}, {}
    for lang, nomes in por_lang.items():
        try:
            motor.ident(lang)
        except ValueError:
            print(f"sem modelo para {lang}; resumos desse idioma ficam sem tradução")
            continue
        abs_ = [(n, analise[n].get("resumo") or "") for n in nomes if (analise[n].get("resumo") or "").strip()]
        kws = [(n, analise[n].get("palavras_chave") or "") for n in nomes if (analise[n].get("palavras_chave") or "").strip()]
        print(f"traduzindo {len(abs_)} resumos e {len(kws)} listas de palavras-chave ({lang})", flush=True)
        for i in range(0, len(abs_), 50):
            bloco = abs_[i:i + 50]
            trad_abs.update(zip([n for n, _ in bloco], T.traduzir_blocos([t for _, t in bloco], lang, motor, glos)))
        if kws:
            # palavras-chave: traduz cada termo separadamente para não virar frase
            termos = {n: [t.strip() for t in re.split(r"\s*[;,•·|]\s*", k) if t.strip()][:12] for n, k in kws}
            planos = [t for ts in termos.values() for t in ts]
            tt = dict(zip(planos, T.traduzir_blocos(planos, lang, motor, glos))) if planos else {}
            trad_kw.update({n: "; ".join(tt.get(t, t).rstrip(".") for t in ts) for n, ts in termos.items()})
    out = {}
    for nome, a in analise.items():
        r = reg.get(nome, {})
        lang = r.get("idioma") or ""
        kw = "; ".join(t.strip() for t in re.split(r"\s*[;,•·|]\s*", a.get("palavras_chave") or "") if t.strip())
        c = dict(idioma=lang, abstract=(a.get("resumo") or "").strip(), keywords=kw,
                 abstract_pt=(a.get("resumo") or "").strip() if lang == "pt" else trad_abs.get(nome, ""),
                 palavras_chave=kw if lang == "pt" else trad_kw.get(nome, ""))
        c.update(texto.get(nome, {}))
        out[nome] = c
    SAIDA.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    cont = lambda k: sum(1 for v in out.values() if v.get(k))
    print(f"OK: {SAIDA.relative_to(ROOT)}; {len(out)} artigos; com abstract {cont('abstract')}, abstract_pt {cont('abstract_pt')}, keywords {cont('keywords')}, "
          f"palavras_chave {cont('palavras_chave')}, objetivo_geral {cont('objetivo_geral')}, objetivos_especificos {cont('objetivos_especificos')}, "
          f"conclusao {cont('conclusao')}, limitacoes {cont('limitacoes')}; falhas de leitura {len(falhas)}; frases traduzidas agora {motor.chamadas}, do cache {motor.acertos}")


if __name__ == "__main__":
    main()
