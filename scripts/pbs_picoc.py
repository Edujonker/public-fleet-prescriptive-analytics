#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise PICOC da PBS (Santos, Pimenta e Nobre, 2007; Kitchenham e Charters, 2007).

Não altera a execução da revisão. Lê os textos completos já extraídos (revisao_sistematica/textos_completos/TXT)
dos estudos incluídos e acrescenta os dois componentes que a ficha de extração não registrava:

  C, comparação:       com o que o estudo compara a proposta (baseline, modelo opaco, decisão humana ou prática atual)
  O, desfecho medido:  o que o estudo mede (desempenho preditivo, qualidade da explicação, avaliação com usuários,
                       resultado da decisão, conformidade e auditabilidade)

A codificação é por regras explícitas (contagem de termos no corpo do texto, sem as referências), como no restante
da PBS, e deve ser conferida na validação humana. Grava revisao_sistematica/dados/09b_picoc.csv e
revisao_sistematica/picoc_resumo.json. Uso: .venv/bin/python scripts/pbs_picoc.py
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RS = ROOT / "revisao_sistematica"
TXT = RS / "textos_completos" / "TXT"

# (categoria, padrões, mínimo de ocorrências no corpo do texto)
COMPARACAO = [
    ("Modelo de referência (baseline)", [r"\bbaselines?\b", r"\bcompared (?:with|to|against)\b", r"\boutperform", r"\bstate[- ]of[- ]the[- ]art\b", r"\bbenchmark(?:ed|ing)? (?:against|with)\b"], 3),
    ("Modelo opaco x interpretável", [r"\bblack[- ]box (?:model|approach|method)s?\b.{0,80}\b(?:interpretable|explainable|transparent)\b", r"\binterpretable (?:model|approach)s?\b.{0,80}\bblack[- ]box\b", r"\bglass[- ]box\b"], 1),
    ("Decisão humana ou prática atual", [r"\bmanual (?:process|inspection|review|decision|selection|method)s?\b", r"\bhuman (?:experts?|decision[- ]makers?|analysts?)\b.{0,60}\b(?:compared|versus|vs\.?|against)\b", r"\bcurrent (?:practice|process|policy|approach)\b", r"\bexisting (?:practice|process|policy)\b", r"\brule[- ]based (?:system|approach)s?\b"], 2),
]
DESFECHO = [
    ("Desempenho preditivo", [r"\baccuracy\b", r"\bauc\b", r"\bf1(?:[- ]score)?\b", r"\brmse\b", r"\bmae\b", r"\bprecision\b", r"\brecall\b"], 5),
    ("Qualidade da explicação", [r"\bfidelity\b", r"\bfaithfulness\b", r"\bstability of (?:the )?explanations?\b", r"\bexplanation stability\b", r"\bconsistency of (?:the )?explanations?\b", r"\binfidelity\b", r"\bdeletion (?:curve|metric|test)\b", r"\b(?:jaccard|rank correlation|kendall|spearman)\b"], 2),
    ("Estudo com pessoas", [r"\buser stud(?:y|ies)\b", r"\bparticipants\b", r"\bquestionnaires?\b", r"\binterviews?\b", r"\bsurvey (?:of|with) (?:users|participants|experts|practitioners)\b", r"\busability\b"], 3),
    ("Resultado da decisão (custo, tempo, eficiência)", [r"\bcost (?:reduction|savings?)\b", r"\bsavings\b", r"\breduc(?:e|ed|ing|tion)(?: in)? (?:the )?(?:total |operational )?costs?\b", r"\bdowntime\b", r"\bprofit\b", r"\bresource allocation\b.{0,40}\b(?:improv|efficien)", r"\btime savings?\b"], 2),
    ("Conformidade e auditabilidade", [r"\baudit(?:ability|able|s|ing)?\b", r"\bcompliance\b", r"\bgdpr\b", r"\baccountability\b", r"\bregulat(?:ion|ory)\b"], 4),
]


def corpo(texto: str) -> str:
    m = list(re.finditer(r"\n\s*(references|bibliography|referências)\s*\n", texto, re.I))
    return texto[:m[-1].start()] if m and m[-1].start() > len(texto) * 0.5 else texto


def codificar(texto: str, regras) -> list[str]:
    t = re.sub(r"\s+", " ", texto.lower())
    return [nome for nome, pads, minimo in regras if sum(len(re.findall(p, t)) for p in pads) >= minimo]


def main():
    ext = list(csv.DictReader(open(RS / "dados" / "09_extracao_qualidade.csv", encoding="utf-8-sig"), delimiter=";"))
    tc = {r["id"]: r for r in csv.DictReader(open(RS / "dados" / "06_07_texto_completo_elegibilidade.csv", encoding="utf-8-sig"), delimiter=";")}
    sb = {r["id"]: r for r in csv.DictReader(open(RS / "dados" / "08_snowballing.csv", encoding="utf-8-sig"), delimiter=";")}
    txts = {p.stem: p for p in TXT.glob("*.txt")}
    linhas, sem_texto = [], 0
    for r in ext:
        pdf = (tc.get(r["id"]) or sb.get(r["id"]) or {}).get("pdf", "")
        p = txts.get(Path(pdf).stem) if pdf else None
        if p is None:                                            # o nome do PDF começa pelo id do registro
            p = next((v for k, v in txts.items() if k.startswith(r["id"] + "_")), None)
        if p is None:
            sem_texto += 1
            linhas.append(dict(id=r["id"], titulo=r["titulo"], comparacao="", desfecho_medido="", texto="não encontrado"))
            continue
        t = corpo(p.read_text(encoding="utf-8", errors="ignore"))
        c, o = codificar(t, COMPARACAO), codificar(t, DESFECHO)
        linhas.append(dict(id=r["id"], titulo=r["titulo"], comparacao="; ".join(c) or "Sem comparação identificada",
                           desfecho_medido="; ".join(o) or "Sem desfecho medido identificado", texto=p.name))
    saida = RS / "dados" / "09b_picoc.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), delimiter=";")
        w.writeheader(); w.writerows(linhas)
    lidos = [l for l in linhas if l["texto"] != "não encontrado"]
    cont = lambda campo: Counter(x.strip() for l in lidos for x in l[campo].split(";") if x.strip())
    pub = {r["id"] for r in ext if r.get("contexto_publico_CI4") == "sim"}
    cruz = Counter()
    for l in lidos:
        tem_c = not l["comparacao"].startswith("Sem")
        tem_o_dec = "Resultado da decisão" in l["desfecho_medido"]
        tem_o_exp = "Qualidade da explicação" in l["desfecho_medido"] or "Estudo com pessoas" in l["desfecho_medido"]
        cruz["comparação e qualidade da explicação"] += tem_c and tem_o_exp
        cruz["comparação e resultado da decisão"] += tem_c and tem_o_dec
        cruz["setor público com comparação"] += tem_c and l["id"] in pub
        cruz["setor público com resultado da decisão"] += tem_o_dec and l["id"] in pub
        cruz["picoc completo (C, O de explicação e O de decisão)"] += tem_c and tem_o_exp and tem_o_dec
        cruz["picoc completo no setor público"] += tem_c and tem_o_exp and tem_o_dec and l["id"] in pub
    res = dict(n=len(linhas), lidos=len(lidos), sem_texto=sem_texto, setor_publico=len(pub),
               comparacao=dict(cont("comparacao").most_common()), desfecho=dict(cont("desfecho_medido").most_common()), cruzamentos=dict(cruz))
    (RS / "picoc_resumo.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
