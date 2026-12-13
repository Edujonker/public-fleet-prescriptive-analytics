#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modelo matemático de avaliação da qualidade dos artigos da PBS e de análise do fluxo PRISMA.

Lê revisao_sistematica/dados/ (gerado por scripts/rsl_prisma.py) e grava revisao_sistematica/modelo_qualidade/.

Parte 1, funil PRISMA
    retenção por etapa r_k = n_k / n_(k-1); rendimento total = produto dos r_k;
    viés de disponibilidade: teste qui-quadrado (e V de Cramér) entre textos recuperados e não recuperados,
    por grupo de fonte e por ano.
Parte 2, índice de qualidade
    Q = Q1 + Q2 + Q3 + Q4 (cada Qi em {0, 1, 2});
    I = soma(w_i Q_i) / (2 soma(w_i)), em [0, 1], com pesos iguais e com peso 2 em Q3 (evidência e validação);
    faixas: alta I >= 0,75; média 0,50 <= I < 0,75; baixa I < 0,50;
    validade: alfa de Cronbach dos quatro itens e correlação de Spearman entre Q e o tamanho do texto
    (as notas vêm de contagem de termos, então textos longos podem pontuar mais);
    sensibilidade: as proporções que sustentam as conclusões, recalculadas só com os estudos de qualidade alta.
Parte 3, confiabilidade da triagem automática (depende da avaliação humana)
    kappa de Cohen kappa = (p_o - p_e) / (1 - p_e); kappa ponderado quadrático para Q1–Q4;
    sensibilidade, especificidade, VPP e VPN da triagem automática, com intervalo de Wilson;
    a amostra é estratificada (metade mantidos, metade excluídos), então a sensibilidade e a especificidade
    são corrigidas pelos tamanhos dos estratos; estudos relevantes perdidos = N_excluídos x (1 - VPN);
    tamanho de amostra para estimar kappa com margem d: n = z^2 p_o (1 - p_o) / ((1 - p_e)^2 d^2).

Uso:
  .venv/bin/python scripts/pbs_modelo_qualidade.py amostra      cria as planilhas cegas dos avaliadores A e B (não sobrescreve)
  .venv/bin/python scripts/pbs_modelo_qualidade.py analisar     calcula as três partes (a Parte 3 usa o que já foi preenchido)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
DADOS = ROOT / "revisao_sistematica" / "dados"
SAIDA = ROOT / "revisao_sistematica" / "modelo_qualidade"
VALID = ROOT / "revisao_sistematica" / "validacao_humana"
SEMENTE = 20261206
PESOS = {"iguais": {"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1}, "Q3_dobro": {"Q1": 1, "Q2": 1, "Q3": 2, "Q4": 1}}
FAIXAS = ((0.75, "alta"), (0.50, "média"), (0.0, "baixa"))
RUBRICA = {
    "Q1": "Contexto e dados: 0 = não descreve os dados; 1 = descreve de forma parcial (origem ou tamanho); 2 = descreve origem, tamanho e período ou coleta.",
    "Q2": "Procedimento: 0 = método não descrito; 1 = método citado sem detalhes para repetir; 2 = método descrito o suficiente para ser repetido.",
    "Q3": "Evidência e validação: 0 = sem avaliação; 1 = avaliação simples (uma métrica, sem comparação); 2 = métricas com comparação a outro método, validação cruzada ou teste com usuários.",
    "Q4": "XAI e governança: 0 = não trata; 1 = trata um dos dois; 2 = trata explicabilidade e algum mecanismo de governança, privacidade ou responsabilização.",
}
CRITERIOS = {
    "CI1": "Analítica para decisão: previsão, prescrição, otimização ou mineração de processos.",
    "CI2": "Explicabilidade ou transparência de modelos.",
    "CI3": "Governança, privacidade ou responsabilização.",
    "CI4": "Contexto público (governo, setor público, serviços públicos).",
}
REGRA = "Incluir se CI1 E CI2 E (CI3 OU CI4). Excluir também estudos secundários (revisões), que vão para o snowballing."


def ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(DADOS / nome, sep=";", dtype=str, keep_default_na=False)


def wilson(k: float, n: float, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    c = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    return (max(0.0, m - c), min(1.0, m + c))


def n_kappa(po: float, pe: float, d: float, z: float = 1.96) -> int:
    """Tamanho de amostra aproximado para estimar kappa com semiamplitude d (erro-padrão de Cohen sob p_o e p_e esperados)."""
    return math.ceil(z * z * po * (1 - po) / ((1 - pe) ** 2 * d * d))


def cramer_v(tab: pd.DataFrame) -> tuple[float, float, float]:
    chi2, p, _, _ = stats.chi2_contingency(tab)
    n = tab.values.sum()
    return chi2, p, math.sqrt(chi2 / (n * (min(tab.shape) - 1)))


def cronbach(itens: pd.DataFrame) -> float:
    k = itens.shape[1]
    return k / (k - 1) * (1 - itens.var(ddof=1).sum() / itens.sum(axis=1).var(ddof=1))


def faixa(i: float) -> str:
    return next(nome for lim, nome in FAIXAS if i >= lim)


def r4(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 4)


# ───────────────────────── Parte 1 ─────────────────────────
def parte1() -> dict:
    P = json.loads((ROOT / "revisao_sistematica" / "resultados_prisma.json").read_text(encoding="utf-8"))
    reg, cri, tri, tc = ler("01_registros_identificados.csv"), ler("04_criterios_objetivos.csv"), ler("05_triagem_titulo_resumo.csv"), ler("06_07_texto_completo_elegibilidade.csv")
    rec = tc["recuperacao"].str.startswith("recuperado")
    prim = tc["grupo"] != "snowballing"                 # o snowballing entra direto no texto completo; fica fora do funil principal
    etapas = [("Identificados (bases e outros métodos)", len(reg)), ("Únicos após duplicatas", len(cri)),
              ("Aprovados nos critérios objetivos", len(tri)), ("Mantidos na triagem por título e resumo", int(tri["triagem"].str.startswith("segue").sum())),
              ("Textos completos recuperados", int((rec & prim).sum())), ("Incluídos (bases e outros métodos)", int(((tc["elegibilidade"] == "incluído") & prim).sum()))]
    sb = dict(buscados=int((~prim).sum()), recuperados=int((rec & ~prim).sum()), incluidos=int(((tc["elegibilidade"] == "incluído") & ~prim).sum()))
    funil = []
    for i, (nome, n) in enumerate(etapas):
        funil.append(dict(etapa=nome, n=n, retencao=None if i == 0 else r4(n / etapas[i - 1][1])))
    rend = etapas[-1][1] / etapas[0][1]
    # viés de disponibilidade
    tc = tc.assign(recuperado=np.where(rec, "recuperado", "não recuperado"),
                   periodo=pd.cut(pd.to_numeric(tc["ano"], errors="coerce"), [0, 2022, 2024, 2025, 2100], labels=["até 2022", "2023–2024", "2025", "2026"]))
    testes = {}
    for var in ("grupo", "periodo"):
        tab = pd.crosstab(tc[var], tc["recuperado"])
        chi2, p, v = cramer_v(tab)
        taxa = (tab["recuperado"] / tab.sum(axis=1)).round(4).to_dict()
        testes[var] = dict(chi2=r4(chi2), gl=(tab.shape[0] - 1) * (tab.shape[1] - 1), p=r4(p), v_cramer=r4(v),
                           taxa_recuperacao={str(k): v for k, v in taxa.items()}, tabela={str(k): {str(c): int(x) for c, x in row.items()} for k, row in tab.iterrows()})
    return dict(funil=funil, rendimento_total=r4(rend), snowballing=sb, snowballing_incluidos=sb["incluidos"],
                incluidos_total=int(P.get("n_incluidos", 0)), vies_disponibilidade=testes)


# ───────────────────────── Parte 2 ─────────────────────────
def indicadores(d: pd.DataFrame) -> dict:
    n = len(d)
    tem = lambda col, txt: d[col].str.contains(txt, regex=False)
    ind = {
        "sem validação da explicação (XAI)": (d["validacao_xai"].str.strip() == ""),
        "validação com usuários": tem("validacao_xai", "Estudo com usuários"),
        "métricas de fidelidade ou estabilidade": tem("validacao_xai", "Métricas de fidelidade"),
        "contexto público": d["contexto_publico_CI4"] == "sim",
        "proposta conceitual (sem avaliação)": tem("evidencia", "Proposta conceitual"),
        "estudo de caso com dados reais": tem("evidencia", "Estudo de caso com dados reais"),
    }
    out = {}
    for nome, m in ind.items():
        k = int(m.sum())
        lo, hi = wilson(k, n)
        out[nome] = dict(k=k, n=n, p=r4(k / n if n else float("nan")), ic95=[r4(lo), r4(hi)])
    return out


def parte2() -> tuple[dict, pd.DataFrame]:
    d = ler("09_extracao_qualidade.csv")
    for q in ("Q1", "Q2", "Q3", "Q4", "Q_total", "palavras"):
        d[q] = pd.to_numeric(d[q], errors="coerce")
    res = dict(n=len(d), media_Q=r4(d["Q_total"].mean()), dp_Q=r4(d["Q_total"].std()),
               distribuicao_Q={int(k): int(v) for k, v in d["Q_total"].value_counts().sort_index().items()},
               itens={q: {int(k): int(v) for k, v in d[q].value_counts().sort_index().items()} for q in ("Q1", "Q2", "Q3", "Q4")})
    for nome, w in PESOS.items():
        d[f"I_{nome}"] = sum(w[q] * d[q] for q in w) / (2 * sum(w.values()))
        d[f"faixa_{nome}"] = d[f"I_{nome}"].map(faixa)
        res[f"faixas_{nome}"] = {f: int((d[f"faixa_{nome}"] == f).sum()) for _, f in FAIXAS}
        res[f"I_medio_{nome}"] = r4(d[f"I_{nome}"].mean())
    res["reclassificados_entre_pesos"] = int((d["faixa_iguais"] != d["faixa_Q3_dobro"]).sum())
    res["alfa_cronbach"] = r4(cronbach(d[["Q1", "Q2", "Q3", "Q4"]]))
    rho, p = stats.spearmanr(d["Q_total"], d["palavras"])
    res["spearman_Q_palavras"] = dict(rho=r4(rho), p=r4(p))
    res["correlacao_itens"] = {a: {b: r4(stats.spearmanr(d[a], d[b])[0]) for b in ("Q1", "Q2", "Q3", "Q4")} for a in ("Q1", "Q2", "Q3", "Q4")}
    res["ajustada_por_tamanho"], d = nota_por_densidade(d)
    todos, alta = indicadores(d), indicadores(d[d["faixa_iguais"] == "alta"])
    res["sensibilidade"] = {k: dict(todos=todos[k], alta=alta[k], diferenca_pp=r4(100 * ((alta[k]["p"] or 0) - (todos[k]["p"] or 0))))
                            for k in todos}
    return res, d


# Correção do viés de medição: as notas Q1–Q3 de scripts/rsl_prisma.py contam termos no texto inteiro, e textos longos
# pontuam mais. A versão ajustada usa a densidade (ocorrências por mil palavras) e corta nos tercis do próprio corpus.
_Q_TERMOS = {
    "Q1": [r"\bdataset", r"\bdata set", r"\brecords\b", r"\bcollected", r"\bsample of", r"\bobservations\b"],
    "Q2": [r"\bmethodology", r"\bframework", r"\barchitecture", r"\balgorithm", r"\bpipeline", r"\bprocedure"],
    "Q3": [r"\baccuracy", r"\bprecision\b", r"\brecall\b", r"\bf1\b", r"\bauc\b", r"\brmse\b", r"\bmae\b", r"\bevaluat", r"\bvalidat"],
}


def nota_por_densidade(d: pd.DataFrame):
    import re
    txt_dir = ROOT / "revisao_sistematica" / "textos_completos" / "TXT"
    pic = DADOS / "09b_picoc.csv"
    if not pic.exists():
        return {"situacao": "09b_picoc.csv ausente (rode scripts/pbs_picoc.py)"}, d
    arq = dict(pd.read_csv(pic, sep=";", dtype=str)[["id", "texto"]].values)
    dens = {q: [] for q in _Q_TERMOS}
    for i in d["id"]:
        f = txt_dir / str(arq.get(i, ""))
        t = f.read_text(encoding="utf-8", errors="ignore").lower() if f.is_file() else ""
        m = re.search(r"\n\s*(references|bibliography)\s*\n", t)
        t = t[:m.start()] if m and m.start() > len(t) * 0.5 else t
        n = max(len(t.split()), 1)
        for q, pads in _Q_TERMOS.items():
            dens[q].append(1000 * sum(len(re.findall(p, t)) for p in pads) / n if t else np.nan)
    d = d.copy()
    for q in _Q_TERMOS:
        v = pd.Series(dens[q], index=d.index)
        c1, c2 = v.quantile([1 / 3, 2 / 3])
        d[f"{q}_adj"] = np.select([v >= c2, v >= c1], [2, 1], 0).astype(float)
        d.loc[v.isna(), f"{q}_adj"] = np.nan
    d["Q4_adj"] = d["Q4"]                                   # Q4 conta categorias de XAI e governança, não termos
    d["Q_adj"] = d[[f"Q{k}_adj" for k in range(1, 5)]].sum(axis=1, min_count=4)
    d["I_adj"] = d["Q_adj"] / 8
    d["faixa_adj"] = d["I_adj"].map(lambda x: faixa(x) if pd.notna(x) else "sem texto")
    ok = d["Q_adj"].notna()
    rho, p = stats.spearmanr(d.loc[ok, "Q_adj"], d.loc[ok, "palavras"])
    alta = d[d["faixa_adj"] == "alta"]
    sens = indicadores(d[ok]), indicadores(alta)
    res = dict(metodo="densidade por mil palavras de Q1–Q3, cortada nos tercis do corpus; Q4 inalterada", n=int(ok.sum()),
               spearman_Q_palavras=dict(rho=r4(rho), p=r4(p)), alfa_cronbach=r4(cronbach(d.loc[ok, ["Q1_adj", "Q2_adj", "Q3_adj", "Q4_adj"]])),
               media_Q=r4(d.loc[ok, "Q_adj"].mean()), faixas={f: int((d["faixa_adj"] == f).sum()) for _, f in FAIXAS},
               concordancia_faixa_com_original=r4((d.loc[ok, "faixa_adj"] == d.loc[ok, "faixa_iguais"]).mean()),
               sensibilidade={k: dict(todos=sens[0][k], alta=sens[1][k], diferenca_pp=r4(100 * ((sens[1][k]["p"] or 0) - (sens[0][k]["p"] or 0)))) for k in sens[0]})
    return res, d


# ───────────────────────── Parte 3: amostra ─────────────────────────
def resumos_openalex() -> dict:
    try:
        from buscar_artigos import resumo_de_indice
    except Exception:
        return {}
    cache = ROOT / "revisao_sistematica" / "cache" / "openalex_doi.json"
    if not cache.exists():
        return {}
    out = {}
    for doi, w in json.loads(cache.read_text(encoding="utf-8")).items():
        if isinstance(w, dict) and w.get("abstract_inverted_index"):
            out[doi.lower()] = resumo_de_indice(w["abstract_inverted_index"])
    return out


def amostra_estratificada(df: pd.DataFrame, positivo: pd.Series, n_pos: int, n_neg: int, rng) -> pd.DataFrame:
    pos, neg = df[positivo], df[~positivo]
    return pd.concat([pos.sample(min(n_pos, len(pos)), random_state=rng), neg.sample(min(n_neg, len(neg)), random_state=rng)]).sample(frac=1, random_state=rng)


def criar_amostra(n_tri: int, n_tc: int, n_q: int, forcar: bool) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    VALID.mkdir(parents=True, exist_ok=True)
    alvos = [VALID / "avaliador_A.xlsx", VALID / "avaliador_B.xlsx"]
    if any(p.exists() for p in alvos) and not forcar:
        print("As planilhas já existem e podem ter avaliações. Nada foi alterado (use --forcar para recriar).")
        return
    rng = SEMENTE
    tri, tc, ext = ler("05_triagem_titulo_resumo.csv"), ler("06_07_texto_completo_elegibilidade.csv"), ler("09_extracao_qualidade.csv")
    resumos = resumos_openalex()
    a_tri = amostra_estratificada(tri, tri["triagem"].str.startswith("segue"), n_tri // 2, n_tri - n_tri // 2, rng)
    rec = tc[tc["recuperacao"].str.startswith("recuperado")]
    a_tc = amostra_estratificada(rec, rec["elegibilidade"] == "incluído", n_tc // 2, n_tc - n_tc // 2, rng)
    ext["Q_total_n"] = pd.to_numeric(ext["Q_total"])
    ext["estrato"] = pd.cut(ext["Q_total_n"], [-1, 5, 7, 8], labels=["baixa", "media", "alta"])
    a_q = ext.groupby("estrato", observed=True, group_keys=False).apply(lambda g: g.sample(min(len(g), max(1, round(n_q * len(g) / len(ext)))), random_state=rng))
    # chave com as decisões automáticas (não vai para os avaliadores)
    chave = pd.concat([
        a_tri.assign(etapa="triagem", decisao_automatica=np.where(a_tri["triagem"].str.startswith("segue"), "incluir", "excluir"), detalhe=a_tri["triagem"])[["etapa", "id", "decisao_automatica", "detalhe", "t_CI1", "t_CI2", "t_CI3", "t_CI4"]],
        a_tc.assign(etapa="texto_completo", decisao_automatica=np.where(a_tc["elegibilidade"] == "incluído", "incluir", "excluir"), detalhe=a_tc["elegibilidade"])[["etapa", "id", "decisao_automatica", "detalhe"]],
        a_q.assign(etapa="qualidade", decisao_automatica="", detalhe="Q_total=" + a_q["Q_total"])[["etapa", "id", "decisao_automatica", "detalhe", "Q1", "Q2", "Q3", "Q4"]],
    ])
    chave.to_csv(VALID / "chave_decisoes_automaticas.csv", sep=";", index=False)
    pdfs = dict(zip(tc["id"], tc["pdf"]))
    negrito, cab = Font(bold=True), PatternFill("solid", fgColor="DDE6F0")
    for nome_av in ("A", "B"):
        wb = Workbook()
        ins = wb.active
        ins.title = "Instruções"
        linhas = [f"Avaliador {nome_av}: dupla avaliação independente da PBS (amostra gerada em {date.today():%d/%m/%Y}, semente {SEMENTE}).",
                  "Não consulte a decisão automática nem a planilha do outro avaliador. Preencha só as colunas em amarelo.", "",
                  "Aba Triagem: leia título e resumo e marque cada critério (sim/não) e a decisão (incluir/excluir/dúvida).",
                  *[f"  {k}: {v}" for k, v in CRITERIOS.items()], f"  Regra: {REGRA}", "",
                  "Aba TextoCompleto: abra o PDF indicado e decida se o estudo atende aos critérios no texto completo.", "",
                  "Aba Qualidade: dê nota 0, 1 ou 2 em cada item, conforme a rubrica:", *[f"  {k}: {v}" for k, v in RUBRICA.items()], "",
                  "Depois de preencher, rode: .venv/bin/python scripts/pbs_modelo_qualidade.py analisar"]
        for i, t in enumerate(linhas, 1):
            ins.cell(i, 1, t)
        ins.column_dimensions["A"].width = 160
        amarelo = PatternFill("solid", fgColor="FFF5C2")
        abas = [("Triagem", a_tri, ["id", "titulo", "ano", "doi", "resumo"], ["CI1", "CI2", "CI3", "CI4", "decisao", "observacoes"]),
                ("TextoCompleto", a_tc, ["id", "titulo", "ano", "doi", "pdf"], ["decisao", "motivo_se_excluir", "observacoes"]),
                ("Qualidade", a_q, ["id", "titulo", "ano", "doi", "pdf"], ["Q1", "Q2", "Q3", "Q4", "observacoes"])]
        for titulo, df, fixas, livres in abas:
            ws = wb.create_sheet(titulo)
            cols = fixas + livres
            ws.append(cols)
            for c in ws[1]:
                c.font, c.fill = negrito, cab
            for _, r in df.iterrows():
                doi = (r.get("doi") or "").lower()
                val = {"resumo": resumos.get(doi, "") or "(sem resumo no cache: consulte pelo DOI)", "pdf": pdfs.get(r["id"], r.get("pdf", "")),
                       "doi": f"https://doi.org/{doi}" if doi else ""}
                ws.append([val.get(c, r.get(c, "")) if c in fixas else "" for c in cols])
            n = len(df) + 1
            for j, c in enumerate(cols, 1):
                letra = ws.cell(1, j).column_letter
                ws.column_dimensions[letra].width = {"titulo": 50, "resumo": 90, "pdf": 40, "observacoes": 30, "motivo_se_excluir": 30}.get(c, 12)
                if c in livres:
                    for i in range(2, n + 1):
                        ws.cell(i, j).fill = amarelo
                opcoes = {"decisao": '"incluir,excluir,dúvida"', "CI1": '"sim,não"', "CI2": '"sim,não"', "CI3": '"sim,não"', "CI4": '"sim,não"'}.get(c)
                if c in ("Q1", "Q2", "Q3", "Q4"):
                    opcoes = '"0,1,2"'
                if opcoes:
                    dv = DataValidation(type="list", formula1=opcoes, allow_blank=True)
                    ws.add_data_validation(dv)
                    dv.add(f"{letra}2:{letra}{n}")
            for row in ws.iter_rows(min_row=2):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.freeze_panes = "C2"
        wb.save(VALID / f"avaliador_{nome_av}.xlsx")
    print(f"Amostra: triagem {len(a_tri)}, texto completo {len(a_tc)}, qualidade {len(a_q)}; planilhas em {VALID.relative_to(ROOT)}/ "
          f"(resumos disponíveis {sum(1 for d in a_tri['doi'] if resumos.get(d.lower()))} de {len(a_tri)}).")


# ───────────────────────── Parte 3: análise ─────────────────────────
def ler_avaliador(nome: str) -> dict:
    p = VALID / f"avaliador_{nome}.xlsx"
    if not p.exists():
        return {}
    out = {}
    for aba in ("Triagem", "TextoCompleto", "Qualidade"):
        df = pd.read_excel(p, sheet_name=aba, dtype=str).fillna("")
        out[aba] = df.set_index("id")
    return out


def concordancia(a: pd.Series, b: pd.Series, ponderado: bool = False) -> dict:
    from sklearn.metrics import cohen_kappa_score
    m = (a != "") & (b != "") & (a != "dúvida") & (b != "dúvida")
    a, b = a[m], b[m]
    if len(a) < 5 or a.nunique() + b.nunique() < 3:
        return dict(n=int(len(a)), kappa=None, concordancia=r4((a == b).mean()) if len(a) else None)
    k = cohen_kappa_score(a, b, weights="quadratic" if ponderado else None)
    # intervalo por bootstrap (2.000 reamostragens, semente fixa)
    rng, ks, idx = np.random.default_rng(SEMENTE), [], np.arange(len(a))
    for _ in range(2000):
        s = rng.choice(idx, len(idx))
        if len(set(a.iloc[s])) + len(set(b.iloc[s])) > 2:
            ks.append(cohen_kappa_score(a.iloc[s], b.iloc[s], weights="quadratic" if ponderado else None))
    return dict(n=int(len(a)), kappa=r4(k), ic95=[r4(np.nanpercentile(ks, 2.5)), r4(np.nanpercentile(ks, 97.5))], concordancia=r4((a == b).mean()),
                leitura=landis_koch(k))


def landis_koch(k: float) -> str:
    return next(t for lim, t in ((0.81, "quase perfeita"), (0.61, "substancial"), (0.41, "moderada"), (0.21, "razoável"), (0.0, "leve"), (-1, "pobre")) if k >= lim)


def desempenho(auto: pd.Series, ref: pd.Series, n_pos_pop: int, n_neg_pop: int) -> dict:
    """Desempenho da decisão automática contra a referência humana, corrigido pela estratificação."""
    m = ref.isin(["incluir", "excluir"])
    auto, ref = auto[m], ref[m]
    vp = int(((auto == "incluir") & (ref == "incluir")).sum()); fp = int(((auto == "incluir") & (ref == "excluir")).sum())
    vn = int(((auto == "excluir") & (ref == "excluir")).sum()); fn = int(((auto == "excluir") & (ref == "incluir")).sum())
    if vp + fp == 0 or vn + fn == 0:
        return dict(vp=vp, fp=fp, vn=vn, fn=fn, aviso="avaliações insuficientes nos dois estratos")
    vpp, vpn = vp / (vp + fp), vn / (vn + fn)
    rel_mantidos, rel_excluidos = vpp * n_pos_pop, (1 - vpn) * n_neg_pop     # relevantes estimados em cada estrato da população
    irr_mantidos, irr_excluidos = (1 - vpp) * n_pos_pop, vpn * n_neg_pop
    return dict(vp=vp, fp=fp, vn=vn, fn=fn, vpp=r4(vpp), vpp_ic95=[r4(x) for x in wilson(vp, vp + fp)], vpn=r4(vpn), vpn_ic95=[r4(x) for x in wilson(vn, vn + fn)],
                sensibilidade=r4(rel_mantidos / (rel_mantidos + rel_excluidos)), especificidade=r4(irr_excluidos / (irr_mantidos + irr_excluidos)),
                relevantes_perdidos_estimados=round(rel_excluidos, 1),
                relevantes_perdidos_ic95=[round(n_neg_pop * (1 - x), 1) for x in reversed(wilson(vn, vn + fn))])


def parte3() -> dict:
    tri, tc = ler("05_triagem_titulo_resumo.csv"), ler("06_07_texto_completo_elegibilidade.csv")
    rec = tc[tc["recuperacao"].str.startswith("recuperado")]
    pop = {"Triagem": (int(tri["triagem"].str.startswith("segue").sum()), int((~tri["triagem"].str.startswith("segue")).sum())),
           "TextoCompleto": (int((rec["elegibilidade"] == "incluído").sum()), int((rec["elegibilidade"] != "incluído").sum()))}
    res = dict(tamanho_amostra={f"d={d}": n_kappa(0.85, 0.5, d) for d in (0.10, 0.15, 0.20)},
               premissas_tamanho="p_o = 0,85 e p_e = 0,50 esperados; z = 1,96", populacao={k: dict(mantidos=v[0], excluidos=v[1]) for k, v in pop.items()})
    ch_p = VALID / "chave_decisoes_automaticas.csv"
    A, B = ler_avaliador("A"), ler_avaliador("B")
    if not ch_p.exists() or not A:
        res["situacao"] = "amostra não criada: rode o comando 'amostra'"
        return res
    chave = pd.read_csv(ch_p, sep=";", dtype=str, keep_default_na=False)
    preench = {nome: {aba: int((df[{"Triagem": "decisao", "TextoCompleto": "decisao", "Qualidade": "Q1"}[aba]] != "").sum()) for aba, df in av.items()}
               for nome, av in (("A", A), ("B", B)) if av}
    res["preenchidas"] = preench
    if not any(v for av in preench.values() for v in av.values()):
        res["situacao"] = "aguardando avaliação humana"
        return res
    res["situacao"] = "parcial" if any(v < len(A[aba]) for av in preench.values() for aba, v in av.items()) else "completa"
    for aba, etapa in (("Triagem", "triagem"), ("TextoCompleto", "texto_completo")):
        auto = chave[chave["etapa"] == etapa].set_index("id")["decisao_automatica"]
        bloco = {}
        for nome, av in (("A", A), ("B", B)):
            if av and aba in av:
                h = av[aba]["decisao"].reindex(auto.index).fillna("")
                bloco[f"automatica_x_{nome}"] = concordancia(auto, h)
                bloco[f"desempenho_ref_{nome}"] = desempenho(auto, h, *pop[aba])
        if A and B:
            a, b = A[aba]["decisao"].reindex(auto.index).fillna(""), B[aba]["decisao"].reindex(auto.index).fillna("")
            bloco["A_x_B"] = concordancia(a, b)
            consenso = a.where(a == b, "")
            bloco["desempenho_ref_consenso"] = desempenho(auto, consenso, *pop[aba])
        if aba == "Triagem":
            for ci in ("CI1", "CI2", "CI3", "CI4"):
                auto_ci = chave[chave["etapa"] == "triagem"].set_index("id")[f"t_{ci}"].map({"1": "sim", "0": "não"}).fillna("")
                if A:
                    bloco[f"{ci}_automatica_x_A"] = concordancia(auto_ci, A[aba][ci].reindex(auto_ci.index).fillna(""))
        res[aba] = bloco
    chq = chave[chave["etapa"] == "qualidade"].set_index("id")
    bq = {}
    for q in ("Q1", "Q2", "Q3", "Q4"):
        for nome, av in (("A", A), ("B", B)):
            if av:
                bq[f"{q}_automatica_x_{nome}"] = concordancia(chq[q], av["Qualidade"][q].reindex(chq.index).fillna(""), ponderado=True)
        if A and B:
            bq[f"{q}_A_x_B"] = concordancia(A["Qualidade"][q].reindex(chq.index).fillna(""), B["Qualidade"][q].reindex(chq.index).fillna(""), ponderado=True)
    if A:
        h = A["Qualidade"][["Q1", "Q2", "Q3", "Q4"]].reindex(chq.index).apply(pd.to_numeric, errors="coerce")
        ok = h.notna().all(axis=1)
        if ok.sum() >= 5:
            auto_t, hum_t = chq.loc[ok, ["Q1", "Q2", "Q3", "Q4"]].astype(int).sum(axis=1), h[ok].sum(axis=1)
            bq["Q_total_A"] = dict(n=int(ok.sum()), media_automatica=r4(auto_t.mean()), media_humana=r4(hum_t.mean()),
                                   diferenca_media=r4((auto_t - hum_t).mean()), spearman=r4(stats.spearmanr(auto_t, hum_t)[0]))
    res["Qualidade"] = bq
    return res


# ───────────────────────── relatório ─────────────────────────
def figuras(p1: dict, d: pd.DataFrame) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    SAIDA.mkdir(parents=True, exist_ok=True)
    out = []
    fig, ax = plt.subplots(figsize=(8, 4))
    nomes, ns = [f["etapa"] for f in p1["funil"]][::-1], [f["n"] for f in p1["funil"]][::-1]
    ax.barh(nomes, ns, color="#3b6ea5")
    for i, n in enumerate(ns):
        ax.text(n, i, f" {n:,}".replace(",", "."), va="center", fontsize=8)
    ax.set_xlabel("registros"); ax.set_title("Funil PRISMA: registros por etapa")
    fig.tight_layout(); fig.savefig(SAIDA / "fig_funil.png", dpi=200); plt.close(fig); out.append("fig_funil.png")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    vc = d["Q_total"].value_counts().sort_index()
    cores = ["#c0392b" if q / 8 < 0.5 else ("#e6a700" if q / 8 < 0.75 else "#2e8b57") for q in vc.index]
    axs[0].bar(vc.index.astype(int), vc.values, color=cores); axs[0].set_xlabel("Q total (0 a 8)"); axs[0].set_ylabel("estudos")
    axs[0].set_title("Distribuição da qualidade (cor = faixa)")
    axs[1].scatter(d["palavras"] / 1000, d["Q_total"] + np.random.default_rng(1).uniform(-0.15, 0.15, len(d)), s=8, alpha=0.6, color="#3b6ea5")
    axs[1].set_xlabel("tamanho do texto (mil palavras)"); axs[1].set_ylabel("Q total"); axs[1].set_title("Qualidade x tamanho do texto")
    fig.tight_layout(); fig.savefig(SAIDA / "fig_qualidade.png", dpi=200); plt.close(fig); out.append("fig_qualidade.png")
    return out


def br(x, casas=1):
    return "–" if x is None else f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x):
    return "–" if x is None else br(100 * x) + "%"


def relatorio_md(p1: dict, p2: dict, p3: dict) -> str:
    L = [f"# Modelo de avaliação da qualidade da PBS", "", f"Gerado por `scripts/pbs_modelo_qualidade.py` em {date.today():%d/%m/%Y}, a partir de `revisao_sistematica/dados/`.", "",
         "## 1. Funil PRISMA", "", "| Etapa | Registros | Retenção |", "|---|---:|---:|"]
    L += [f"| {f['etapa']} | {br(f['n'], 0)} | {pct(f['retencao'])} |" for f in p1["funil"]]
    L += ["", f"Rendimento das bases e outros métodos: {pct(p1['rendimento_total'])} dos registros identificados foram incluídos. "
          f"O snowballing, que entra direto no texto completo, teve {p1['snowballing']['buscados']} textos buscados, {p1['snowballing']['recuperados']} recuperados "
          f"e {p1['snowballing']['incluidos']} incluídos, para {p1['incluidos_total']} estudos no total.", "",
          "Viés de disponibilidade (textos recuperados x não recuperados):", ""]
    for var, t in p1["vies_disponibilidade"].items():
        taxas = "; ".join(f"{k}: {pct(v)}" for k, v in t["taxa_recuperacao"].items())
        L.append(f"- **{ {'grupo': 'Grupo de fonte', 'periodo': 'Ano de publicação'}[var] }:** χ² = {br(t['chi2'], 2)}, gl = {t['gl']}, p = {br(t['p'], 4)}, V de Cramér = {br(t['v_cramer'], 3)}. Taxa de recuperação: {taxas}.")
    L += ["", "## 2. Índice de qualidade", "",
          f"Os {p2['n']} estudos incluídos têm Q médio de {br(p2['media_Q'], 2)} em 8 (desvio-padrão {br(p2['dp_Q'], 2)}).", "",
          "| Faixa | Pesos iguais | Peso 2 em Q3 |", "|---|---:|---:|"]
    L += [f"| {f} | {p2['faixas_iguais'][f]} | {p2['faixas_Q3_dobro'][f]} |" for _, f in FAIXAS]
    L += ["", f"Mudar o peso de Q3 reclassifica {p2['reclassificados_entre_pesos']} estudos.",
          f"Alfa de Cronbach dos quatro itens: {br(p2['alfa_cronbach'], 3)}. "
          f"Correlação de Spearman entre Q e o tamanho do texto: ρ = {br(p2['spearman_Q_palavras']['rho'], 3)} (p = {br(p2['spearman_Q_palavras']['p'], 4)}).", "",
          "Análise de sensibilidade (todos os incluídos x só qualidade alta, pesos iguais):", "",
          "| Indicador | Todos | Qualidade alta | Diferença (p.p.) |", "|---|---:|---:|---:|"]
    for k, v in p2["sensibilidade"].items():
        L.append(f"| {k} | {pct(v['todos']['p'])} ({v['todos']['k']}/{v['todos']['n']}) | {pct(v['alta']['p'])} ({v['alta']['k']}/{v['alta']['n']}) | {br(v['diferenca_pp'])} |")
    aj = p2.get("ajustada_por_tamanho", {})
    if aj.get("n"):
        L += ["", "### Nota ajustada pelo tamanho do texto", "",
              f"Método: {aj['metodo']}. Correlação de Spearman entre a nota ajustada e o tamanho do texto: ρ = {br(aj['spearman_Q_palavras']['rho'], 3)} (p = {br(aj['spearman_Q_palavras']['p'], 4)}), "
              f"contra ρ = {br(p2['spearman_Q_palavras']['rho'], 3)} na nota original. Alfa de Cronbach: {br(aj['alfa_cronbach'], 3)}. "
              f"Faixas: alta {aj['faixas']['alta']}, média {aj['faixas']['média']}, baixa {aj['faixas']['baixa']}. "
              f"Concordância de faixa com a nota original: {pct(aj['concordancia_faixa_com_original'])}.", "",
              "| Indicador | Todos | Qualidade alta (nota ajustada) | Diferença (p.p.) |", "|---|---:|---:|---:|"]
        L += [f"| {k} | {pct(v['todos']['p'])} | {pct(v['alta']['p'])} ({v['alta']['k']}/{v['alta']['n']}) | {br(v['diferenca_pp'])} |" for k, v in aj["sensibilidade"].items()]
    L += ["", "## 3. Confiabilidade da triagem automática", "", f"Situação: **{p3.get('situacao')}**.", "",
          "Tamanho de amostra para estimar o kappa (" + p3["premissas_tamanho"] + "): " + "; ".join(f"{k}: {v} registros" for k, v in p3["tamanho_amostra"].items()) + "."]
    for aba in ("Triagem", "TextoCompleto", "Qualidade"):
        if aba in p3:
            L += ["", f"### {aba}", "", "```json", json.dumps(p3[aba], ensure_ascii=False, indent=1), "```"]
    return "\n".join(L) + "\n"


def analisar() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    p1 = parte1()
    p2, d = parte2()
    p3 = parte3()
    figs = figuras(p1, d)
    (SAIDA / "resultados.json").write_text(json.dumps(dict(gerado_em=str(date.today()), funil=p1, qualidade=p2, confiabilidade=p3, figuras=figs),
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    d.drop(columns=[c for c in d.columns if c not in ("id", "titulo", "ano", "Q1", "Q2", "Q3", "Q4", "Q_total", "palavras", "I_iguais", "faixa_iguais", "I_Q3_dobro", "faixa_Q3_dobro")]) \
        .to_csv(SAIDA / "indice_qualidade_por_estudo.csv", sep=";", index=False, decimal=",")
    (SAIDA / "RELATORIO.md").write_text(relatorio_md(p1, p2, p3), encoding="utf-8")
    print(f"OK: {SAIDA.relative_to(ROOT)}/ (resultados.json, RELATORIO.md, indice_qualidade_por_estudo.csv, {', '.join(figs)})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("amostra", help="cria as planilhas cegas dos avaliadores A e B")
    a.add_argument("--triagem", type=int, default=100); a.add_argument("--texto", type=int, default=40); a.add_argument("--qualidade", type=int, default=30)
    a.add_argument("--forcar", action="store_true", help="recria as planilhas (apaga avaliações já feitas)")
    sub.add_parser("analisar", help="calcula funil, índice de qualidade e confiabilidade")
    args = ap.parse_args()
    if args.cmd == "amostra":
        criar_amostra(args.triagem, args.texto, args.qualidade, args.forcar)
    else:
        analisar()


if __name__ == "__main__":
    main()
