#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera vieses.pdf: vieses identificados nos artigos do acervo e na própria pesquisa, classificados e analisados.

Parte A, acervo (artigos/, 1.304 PDFs classificados em logs_livro/artigos/analise.json):
  - texto completo extraído com pdftotext (cache em logs_livro/artigos/txt_cache/, fora do Git), sem a lista de referências;
  - cada tipo de viés é reconhecido por um léxico em inglês e português e classificado pela taxonomia do NIST SP 1270
    (Schwartz et al., 2022): sistêmico, estatístico ou computacional, e humano; e pela etapa do ciclo de vida
    (Suresh e Guttag, 2021; Mehrabi et al., 2021): dados, modelo, avaliação e uso;
  - um viés conta como identificado quando o termo específico aparece ao menos uma vez no corpo do texto; os termos genéricos
    de equidade exigem três menções;
  - o tratamento é classificado em "mede" (métricas de equidade), "mitiga" (técnicas de correção) ou "só menciona";
  - a prova de cada identificação é o arquivo, a página e o trecho (logs_livro/artigos/vieses_evidencias.csv, fora do Git).
Parte B, autoavaliação: vieses da própria pesquisa, com a prova lida dos arquivos do projeto, o efeito e a mitigação.

A identificação é automática, por léxico, e serve para mapear e priorizar a leitura; não substitui a leitura do artigo.
Uso: .venv/bin/python scripts/gerar_relatorio_vieses.py
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import relatorio_modelos_comum as RC  # noqa: E402

ART = ROOT / "logs_livro" / "artigos"
CACHE = ART / "txt_cache"
FIG = ROOT / "relatorios" / "figuras_vieses"
SAIDA = ROOT / "relatorios/principais/vieses.pdf"

# tipo: (categoria NIST, etapa do ciclo, padrões, menções mínimas)
TIPOS = {
    "Histórico": ("Sistêmico", "Dados", [r"historical bias", r"historically biased", r"historical discrimination", r"viés histórico"], 1),
    "Institucional e social": ("Sistêmico", "Dados", [r"institutional bias", r"systemic bias", r"societal bias", r"structural bias", r"viés (institucional|sistêmico|estrutural)"], 1),
    "Seleção e amostragem": ("Estatístico", "Dados", [r"selection bias", r"sampling bias", r"sample bias", r"survivorship bias", r"viés de (seleção|amostragem)"], 1),
    "Representação": ("Estatístico", "Dados", [r"representation(al)? bias", r"under-?represent\w* (groups?|populations?|minorit\w*|communities|demographic\w*|classes)", r"(groups?|populations?|minorit\w*) (are|were|is) under-?represented", r"sub-?representa\w* (de )?(grupos?|popula)"], 1),
    "Medição": ("Estatístico", "Dados", [r"measurement bias", r"viés de (medição|mensuração)"], 1),
    "Rótulo e anotação": ("Estatístico", "Dados", [r"label(l?ing)? bias", r"annotation bias", r"annotator bias", r"viés de rot"], 1),
    "Variável omitida e proxy": ("Estatístico", "Modelo", [r"omitted[- ]variable bias", r"proxy discrimination", r"confounding bias", r"proxy (variable|attribute)s? for (race|gender|sex|ethnic)"], 1),
    "Agregação": ("Estatístico", "Modelo", [r"aggregation bias", r"ecological fallacy", r"simpson'?s paradox"], 1),
    "Avaliação": ("Estatístico", "Avaliação", [r"evaluation bias", r"benchmark bias", r"viés de avaliação"], 1),
    "Temporal": ("Estatístico", "Dados", [r"temporal bias", r"look-?ahead bias", r"viés temporal"], 1),
    "Algorítmico e equidade": ("Estatístico", "Modelo", [r"algorithmic bias", r"model bias", r"biased (predictions?|outcomes?|decisions?|models?|algorithms?)", r"disparate impact", r"\bunfair(ness|ly)?\b",
                                                        r"(racial|gender|age|ethnic) (bias|discrimination)", r"discriminatory", r"discrimination against", r"\bfairness\b", r"viés algorítmico"], 3),
    "Confirmação": ("Humano", "Uso", [r"confirmation bias", r"viés de confirmação"], 1),
    "Automação e excesso de confiança": ("Humano", "Uso", [r"automation bias", r"automation complacency", r"over-?reliance on (the )?(ai|model|automat\w*|algorithm\w*|system|recommendations?|machine)", r"viés de automação"], 1),
    "Ancoragem e disponibilidade": ("Humano", "Uso", [r"anchoring (bias|effect)", r"availability (bias|heuristic)"], 1),
    "Cognitivo e implícito": ("Humano", "Uso", [r"cognitive bias", r"implicit bias", r"unconscious bias", r"viés cognitivo"], 1),
    "Implantação e retroalimentação": ("Humano", "Uso", [r"deployment bias", r"emergent bias", r"interpretation bias", r"(bias\w*|discriminat\w*|inequalit\w*)[^.]{0,80}feedback loops?", r"feedback loops?[^.]{0,80}(bias\w*|discriminat\w*|amplif\w*|perpetuat\w*)"], 1),
    "Publicação e relato": ("Humano", "Avaliação", [r"publication bias", r"reporting bias", r"viés de publicação"], 1),
}
MEDE = [r"demographic parity", r"statistical parity", r"equali[sz]ed odds", r"equal opportunity", r"disparate impact ratio", r"fairness metrics?", r"four-fifths", r"80% rule", r"\baif360\b", r"\bfairlearn\b", r"group fairness"]
MITIGA = [r"debias\w*", r"bias mitigation", r"mitigat\w* (the |these |such )?bias\w*", r"reweigh\w*", r"adversarial debiasing", r"fairness constraints?", r"fairness[- ]aware"]
RX = {t: re.compile("|".join(f"(?:{p})" for p in v[2]), re.I) for t, v in TIPOS.items()}
RX_MEDE, RX_MITIGA = re.compile("|".join(MEDE), re.I), re.compile("|".join(MITIGA), re.I)
# o próprio estudo aplica: termo na mesma frase que "we/our" (ou "este estudo"/"propomos")
_PROPRIO = r"\b(we|our|this (study|paper|work)|propomos|neste (estudo|trabalho))\b[^.]{0,120}"
RX_APLICA = re.compile(_PROPRIO + "(" + "|".join(MITIGA) + ")", re.I)
RX_MEDE_PROPRIO = re.compile(_PROPRIO + "(" + "|".join(MEDE) + ")", re.I)
TRAT = ["só menciona", "discute medida ou correção", "mede", "aplica correção"]


# ───────────────────────── extração ─────────────────────────
def _extrair(arg):
    caminho, destino = arg
    if destino.exists():
        return True
    try:
        subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", caminho, str(destino)], timeout=120, check=False)
    except subprocess.TimeoutExpired:
        return False
    return destino.exists()


def corpo(texto: str) -> str:
    m = list(re.finditer(r"\n\s*(references|bibliography|referências|referencias bibliográficas)\s*\n", texto, re.I))
    return texto[:m[-1].start()] if m and m[-1].start() > len(texto) * 0.5 else texto


def trecho(texto: str, m: re.Match, max_pal=28) -> str:
    ini = max(texto.rfind(".", 0, m.start()), texto.rfind("\n\n", 0, m.start())) + 1
    fim = texto.find(".", m.end())
    fim = len(texto) if fim == -1 else fim + 1
    s = re.sub(r"\s+", " ", texto[ini:fim]).strip()
    w = s.split()
    if len(w) > max_pal:
        pos = len(re.sub(r"\s+", " ", texto[ini:m.start()]).split())
        a = max(0, min(pos - max_pal // 2, len(w) - max_pal))
        s = ("… " if a else "") + " ".join(w[a:a + max_pal]) + (" …" if a + max_pal < len(w) else "")
    return s


def analisar_artigo(arg):
    arq, txt, cab = arg
    try:
        bruto = Path(txt).read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return arq, None
    paginas = bruto.split("\f")
    texto = corpo(bruto)
    lim = len(texto)
    res = {}
    for t, rx in RX.items():
        ms = list(rx.finditer(texto))
        if t == "Algorítmico e equidade" and len(re.findall(r"\bbias(es|ed)?\b|\bviés|\bvieses", texto, re.I)) < 3:
            continue                                     # equidade só conta quando o texto também discute viés
        if len(ms) >= TIPOS[t][3]:
            m = ms[0]
            pag = 1 + bruto[:m.start()].count("\f") if m.start() < lim else None
            res[t] = dict(n=len(ms), pagina=pag, trecho=trecho(texto, m), central=bool(rx.search(cab)))
    trat = ("aplica correção" if RX_APLICA.search(texto) else "mede" if RX_MEDE_PROPRIO.search(texto)
            else "discute medida ou correção" if (RX_MITIGA.search(texto) or RX_MEDE.search(texto)) else "só menciona") if res else ""
    return arq, dict(tipos=res, tratamento=trat, palavras=len(texto.split()), paginas=len(paginas))


# ───────────────────────── parte A ─────────────────────────
def parte_a():
    A = json.loads((ART / "analise.json").read_text(encoding="utf-8"))["artigos"]
    eixo = {Path(r["arquivo"]).name: Path(r["arquivo"]).parts[1] for r in csv.DictReader(open(ROOT / "artigos_por_eixo/INDICE.csv", encoding="utf-8-sig"), delimiter=";")}
    CACHE.mkdir(parents=True, exist_ok=True)
    alvos = [(str(ROOT / a["caminho"]), CACHE / (Path(a["arquivo"]).stem + ".txt")) for a in A if (ROOT / a["caminho"]).exists()]
    with Pool(8) as p:
        ok = sum(p.map(_extrair, alvos, chunksize=16))
    print(f"textos: {ok} de {len(A)} extraídos (cache {CACHE.relative_to(ROOT)})", flush=True)
    jobs = [(a["arquivo"], str(CACHE / (Path(a["arquivo"]).stem + ".txt")),
             " ".join(str(a.get(k) or "") for k in ("titulo", "resumo", "palavras_chave"))) for a in A if (CACHE / (Path(a["arquivo"]).stem + ".txt")).exists()]
    with Pool(8) as p:
        R = dict(p.map(analisar_artigo, jobs, chunksize=16))
    linhas, ev = [], []
    for a in A:
        r = R.get(a["arquivo"])
        if not r:
            continue
        for t, d in r["tipos"].items():
            linhas.append(dict(arquivo=a["arquivo"], titulo=a.get("titulo") or "", ano=a.get("ano"), dominio=a.get("dominio") or "",
                               eixo=eixo.get(a["arquivo"], ""), tipo=t, categoria=TIPOS[t][0], etapa=TIPOS[t][1], mencoes=d["n"],
                               central=d["central"], tratamento=r["tratamento"]))
            ev.append(dict(arquivo=a["caminho"], titulo=a.get("titulo") or "", tipo=t, categoria=TIPOS[t][0], pagina=d["pagina"], mencoes=d["n"], central=d["central"], trecho=d["trecho"]))
    df = pd.DataFrame(linhas)
    with open(ART / "vieses_evidencias.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ev[0]), delimiter=";")
        w.writeheader(); w.writerows(ev)
    art = df.groupby("arquivo").agg(tipos=("tipo", "nunique"), tratamento=("tratamento", "first"), eixo=("eixo", "first"),
                                   dominio=("dominio", "first"), ano=("ano", "first"), titulo=("titulo", "first")).reset_index()
    return dict(n_acervo=len(A), n_lidos=len(R), df=df, art=art, ev=pd.DataFrame(ev), eixo_total=Counter(eixo.values()))


# ───────────────────────── parte B ─────────────────────────
def parte_b():
    L = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    M = L("revisao_sistematica/modelo_qualidade/resultados.json")
    K = L("revisao_sistematica/picoc_resumo.json")
    h2 = L("dissertacao_frotas/resultados/logs/relatorio_h2_svr.json")
    xai = L("dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json")
    h4 = L("dissertacao_frotas/resultados/logs/relatorio_h4_fidelidade_estabilidade.json")
    milp = L("dissertacao_frotas/resultados/logs/relatorio_otimizacao_milp.json")
    ab = L("dissertacao_frotas/resultados/logs/relatorio_ablacao_h1.json")
    aud = L("dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.json")["granularidade"]
    wil = list(csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/comparacao_regressao_wilcoxon.csv", encoding="utf-8"), delimiter=";"))
    w0 = next(r for r in wil if "Mediana" in r["comparacao"])
    reg = {r["modelo"]: r for r in csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/metricas_regressao_temporal.csv", encoding="utf-8"), delimiter=";")}
    P = L("revisao_sistematica/resultados_prisma.json")
    val = list(csv.DictReader(open(ROOT / "revisao_sistematica/dados/09_validacao_avaliador.csv", encoding="utf-8-sig"), delimiter=";"))
    painel = pd.read_parquet(RC.PAINEL, columns=["ano_mes", "target_class_corretiva_t1"])
    prev = painel.loc[painel["ano_mes"] > RC.MES_CORTE, "target_class_corretiva_t1"].mean()
    co = pd.read_csv(ROOT / "revisao_sistematica/dados/04_criterios_objetivos.csv", sep=";", dtype=str).fillna("")
    ing = (co.loc[co["co_decisao"].str.startswith("aprov"), "idioma"].str.lower().str.startswith("en")).mean() if "co_decisao" in co else float("nan")
    txt_venal = (ROOT / "scripts/criar_tabela_veiculos_consolidada.py").read_text(encoding="utf-8")
    ln = lambda s: next((i + 1 for i, l in enumerate(txt_venal.splitlines()) if s in l), None)
    tcc = (ROOT / "scripts/compilar_dissertacao_mestrado_completa.py").read_text(encoding="utf-8")
    vd, Q = M["funil"]["vies_disponibilidade"]["grupo"], M["qualidade"]
    cmp = h2["comparacao_pareada_semente42"]["HistGradientBoosting"]
    eco = milp["confronto_inercial"]
    B = [
        dict(tipo="Disponibilidade dos textos", categoria="Estatístico", etapa="Dados", obj="PBS",
             prova=f"Recuperação do texto completo de {RC.pct(vd['taxa_recuperacao']['bases'])} nas bases e {RC.pct(vd['taxa_recuperacao']['outros'])} nas outras fontes; χ² = {RC.br(vd['chi2'])}, p {RC.p_fmt(vd['p'])}, V = {RC.br(vd['v_cramer'], 3)} (revisao_sistematica/modelo_qualidade/resultados.json).",
             efeito="Favorece estudos de acesso aberto e de outras fontes.", mitigacao="Declarado nas limitações; lista de textos para acesso CAFe.", situacao="declarado"),
        dict(tipo="Cobertura da busca", categoria="Estatístico", etapa="Dados", obj="PBS",
             prova=f"A frase de busca une governança e setor público com OR; só {K['setor_publico']} dos {K['n']} incluídos ({RC.pct(K['setor_publico'] / K['n'])}) são do setor público (revisao_sistematica/picoc_resumo.json).",
             efeito="O contexto público vira opcional, e a síntese reflete sobretudo saúde e finanças.", mitigacao="Desvio declarado; string revisada recomendada para a próxima execução.", situacao="declarado"),
        dict(tipo="Idioma", categoria="Estatístico", etapa="Dados", obj="PBS",
             prova=f"Só inglês e português são aceitos; {RC.pct(ing)} dos registros aprovados nos critérios objetivos estão em inglês (revisao_sistematica/dados/04_criterios_objetivos.csv).",
             efeito="Exclui literatura em outros idiomas e sub-representa estudos locais.", mitigacao="Snowballing e fontes nacionais complementares.", situacao="declarado"),
        dict(tipo="Medição da qualidade", categoria="Estatístico", etapa="Avaliação", obj="PBS",
             prova=f"A nota Q1–Q4 vem de contagem de termos e correlaciona-se com o tamanho do texto (ρ = {RC.br(Q['spearman_Q_palavras']['rho'])}); alfa de Cronbach = {RC.br(Q['alfa_cronbach'])} (resultados.json).",
             efeito="Textos longos pontuam mais; a nota mede extensão em parte.", mitigacao="Nota usada só para caracterizar; dupla avaliação humana de 30 estudos preparada.", situacao="pendente"),
        dict(tipo="Avaliador único e automação", categoria="Humano", etapa="Avaliação", obj="PBS",
             prova=f"{sum(1 for r in val if (r.get('decisao_avaliador') or '').strip())} das {P['n_incluidos']} inclusões conferidas por pessoa (revisao_sistematica/dados/09_validacao_avaliador.csv).",
             efeito="Erros sistemáticos das regras não são detectados.", mitigacao="Amostra estratificada para dois avaliadores e cálculo do kappa (revisao_sistematica/validacao_humana/).", situacao="pendente"),
        dict(tipo="Representação dos dados", categoria="Estatístico", etapa="Dados", obj="Dados da frota",
             prova=f"Um único ente, o Poder Executivo de Santa Catarina: {RC.br(aud['total_ordens_servico_unicas'], 0)} ordens de serviço de {RC.br(aud['total_veiculos_unicos'], 0)} veículos e {RC.br(aud['total_orgaos_clientes_unicos'], 0)} órgãos (relatorio_auditoria_dados_brutos.json).",
             efeito="Os resultados podem não valer para outros entes, contratos e perfis de frota.", mitigacao="Base sintética B só testa o código; replicação em outros entes prevista.", situacao="declarado"),
        dict(tipo="Imputação de dados ausentes", categoria="Estatístico", etapa="Dados", obj="Dados da frota",
             prova=f"Valores ausentes viram órgão \"PMSC - POLÍCIA MILITAR\", cidade \"FLORIANOPOLIS\" e ano \"2018\" (linhas {ln('PMSC - POLÍCIA MILITAR')}–{ln('fillna(\"2018\")')}); o valor venal é fixado por categoria, de R$ 28 mil a R$ 280 mil (linhas {ln('= 55000.0')}–{ln('= 95000.0')}) em scripts/criar_tabela_veiculos_consolidada.py.",
             efeito="Concentra registros sem informação num órgão, numa cidade e num ano, e distorce a razão gasto/valor venal usada no critério de antieconomicidade.", mitigacao="Marcar os registros imputados, usar valor FIPE real e refazer as contagens.", situacao="pendente"),
        dict(tipo="Rótulo e desbalanceamento", categoria="Estatístico", etapa="Dados", obj="Modelos",
             prova=f"O alvo \"corretiva no mês seguinte\" é positivo em {RC.pct(prev)} das instâncias de teste (painel_veiculo_mes_longitudinal.parquet).",
             efeito="Métricas como F1 e PR-AUC ficam altas mesmo para modelos fracos; a ROC-AUC e a calibração informam melhor.", mitigacao="Relato de ROC-AUC, Brier e ECE com intervalo de confiança.", situacao="mitigado"),
        dict(tipo="Variável omitida", categoria="Estatístico", etapa="Modelo", obj="Modelos",
             prova=f"Na ablação de H1, o abastecimento \"{ab['abastecimento']}\" (relatorio_ablacao_h1.json).",
             efeito="O teste de fusão de fontes não inclui uma das três fontes previstas.", mitigacao="Declarado; teste pendente com dados de abastecimento recentes.", situacao="declarado"),
        dict(tipo="Temporal e vazamento", categoria="Estatístico", etapa="Avaliação", obj="Modelos",
             prova=f"Treino até {RC.MES_CORTE} e teste a partir de 2025-01, com embargo de 30 dias na validação em dobras (04_modelos_preditivos.py; executar_validacao_temporal_5dobras.py).",
             efeito="Sem o corte temporal, o desempenho seria superestimado.", mitigacao="Validação fora do tempo com embargo.", situacao="mitigado"),
        dict(tipo="Escolha da métrica", categoria="Estatístico", etapa="Avaliação", obj="Modelos",
             prova=f"Em MAE, a mediana (R$ {RC.br(float(reg['Baseline Mediana']['mae_reais']))}) vence o HistGradientBoosting (R$ {RC.br(float(reg['HistGradientBoosting']['mae_reais']))}); em RMSE, o HistGradientBoosting vence (metricas_regressao_temporal.csv).",
             efeito="A conclusão sobre o melhor modelo depende da métrica escolhida.", mitigacao="Relatar MAE e RMSE e justificar a métrica pela decisão de gestão.", situacao="declarado"),
        dict(tipo="Confirmação", categoria="Humano", etapa="Uso", obj="Textos e saídas",
             prova=(f"O CSV de Wilcoxon registra p = {RC.br(float(w0['p_value']), 6)} e, na mesma linha, a conclusão \"{w0['conclusao']}\" (comparacao_regressao_wilcoxon.csv). "
                    f"A H2 não foi sustentada: o MAE do HistGradientBoosting é {RC.pct(cmp['dif_mae_rel_vs_svr'])} maior que o do SVR-RBF (relatorio_h2_svr.json), "
                    + ("mas o texto do TCC afirma que os ensembles \"superaram categoricamente\" o SVR-RBF." if "superaram categoricamente" in tcc else "e o texto do TCC já foi alinhado.")),
             efeito="Frases fixas no código e no texto contradizem os resultados e favorecem a hipótese.", mitigacao="Gerar conclusões a partir dos valores; alinhar o TCC à tabela oficial.", situacao="pendente" if "superaram categoricamente" in tcc else "mitigado"),
        dict(tipo="Automação e confiança na explicação", categoria="Humano", etapa="Uso", obj="Explicabilidade",
             prova=f"Concordância SHAP × LIME de {RC.br(xai['jaccard_top5_medio'] * 100, 1)}% no top-5 e Spearman de {RC.br(xai['spearman_rho_medio'], 3)}; R² local do LIME de {RC.br(h4['medidas']['F2_lime_r2_medio'], 3)} (relatorio_explicabilidade_xai.json; relatorio_h4_fidelidade_estabilidade.json).",
             efeito="Uma explicação isolada pode ser aceita como verdade, embora os métodos discordem.", mitigacao="Triangulação, medidas de fidelidade e decisão humana final.", situacao="mitigado"),
        dict(tipo="Otimismo contrafactual", categoria="Humano", etapa="Uso", obj="Prescrição",
             prova=f"A economia de R$ {RC.br(eco['economia_prescritiva_brl'])} ({RC.br(eco['economia_pct'])}%) é simulada no cenário S0; frente à heurística gulosa a diferença é de R$ {RC.br(eco['economia_vs_heuristica_brl'])} (relatorio_otimizacao_milp.json).",
             efeito="O ganho pode ser lido como economia realizada, e quase todo ele também é obtido pela heurística simples.", mitigacao="Apresentar como estimativa e destacar a comparação com a heurística.", situacao="declarado"),
    ]
    return B


# ───────────────────────── figuras ─────────────────────────
def figuras(A):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True, exist_ok=True)
    df, art = A["df"], A["art"]
    cor = {"Sistêmico": "#8e44ad", "Estatístico": "#2e6da4", "Humano": "#d35400"}
    c = df.groupby(["tipo", "categoria"]).arquivo.nunique().reset_index().sort_values("arquivo")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(c["tipo"], c["arquivo"], color=[cor[x] for x in c["categoria"]])
    for i, v in enumerate(c["arquivo"]):
        ax.text(v, i, f" {v}", va="center", fontsize=8)
    ax.set_xlabel("artigos"); ax.set_title("Artigos por tipo de viés (cor = categoria NIST)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=v, label=k) for k, v in cor.items()], loc="lower right", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "tipos.png", dpi=170); plt.close(fig)
    tipos = c.sort_values("arquivo", ascending=False)["tipo"].tolist()[:10]
    piv = pd.crosstab(df["arquivo"], df["tipo"]).clip(upper=1)[tipos]
    co = piv.T.dot(piv)
    fig, ax = plt.subplots(figsize=(7.2, 6))
    im = ax.imshow(np.log1p(co.values), cmap="Blues")
    ax.set_xticks(range(len(tipos))); ax.set_xticklabels(tipos, rotation=55, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(tipos))); ax.set_yticklabels(tipos, fontsize=7.5)
    for i in range(len(tipos)):
        for j in range(len(tipos)):
            ax.text(j, i, int(co.values[i, j]), ha="center", va="center", fontsize=6.5, color="black" if co.values[i, j] < co.values.max() / 3 else "white")
    ax.set_title("Coocorrência de tipos de viés nos mesmos artigos")
    fig.tight_layout(); fig.savefig(FIG / "coocorrencia.png", dpi=170); plt.close(fig)
    anos = art.assign(ano=pd.to_numeric(art["ano"], errors="coerce")).dropna(subset=["ano"])
    anos = anos[(anos.ano >= 2015) & (anos.ano <= 2026)]
    t = pd.crosstab(anos["ano"].astype(int), anos["tratamento"]).reindex(columns=TRAT, fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    t.plot(kind="bar", stacked=True, ax=ax, color=["#bbbbbb", "#f0ad4e", "#2e6da4", "#27ae60"])
    ax.set_xlabel("ano"); ax.set_ylabel("artigos"); ax.set_title("Artigos com viés identificado, por ano e tratamento")
    fig.tight_layout(); fig.savefig(FIG / "anos.png", dpi=170); plt.close(fig)


# ───────────────────────── relatório ─────────────────────────
def montar(A, B) -> str:
    df, art, ev = A["df"], A["art"], A["ev"]
    n_com = art.shape[0]
    cat = df.groupby("categoria").arquivo.nunique()
    trat = art["tratamento"].value_counts()
    fonte_a = "artigos do acervo (artigos/), texto completo; logs_livro/artigos/vieses_evidencias.csv."
    h = [RC.capa("Relatório de vieses", "Vieses identificados nos artigos do acervo e na própria pesquisa, classificados pela taxonomia do NIST e analisados por etapa, eixo e tratamento", "scripts/gerar_relatorio_vieses.py")]
    h += ["<h2>1. Objetivo e método</h2>",
          "<p>O relatório tem duas partes. A primeira mapeia os vieses que os artigos do acervo estudam, medem ou corrigem. A segunda avalia os vieses da própria pesquisa, com a prova tirada dos arquivos do projeto.</p>",
          "<p>A classificação segue a taxonomia do NIST SP 1270 (Schwartz et al., 2022), que separa os vieses em três categorias. Os sistêmicos vêm de instituições e da história social. "
          "Os estatísticos e computacionais vêm de dados, amostras, medidas e modelos. Os humanos vêm de como as pessoas interpretam e usam os resultados. "
          "Cada tipo também recebe a etapa do ciclo de vida em que surge, de acordo com Suresh e Guttag (2021) e Mehrabi et al. (2021): dados, modelo, avaliação ou uso.</p>",
          f"<p>Na parte A, o texto completo de cada artigo foi extraído e lido sem a lista de referências. Cada tipo de viés é reconhecido por um léxico de termos em inglês e português. "
          "Um termo específico, como <i>selection bias</i>, basta uma vez para identificar o viés; os termos genéricos de equidade, como <i>fairness</i> e <i>discrimination</i>, exigem três menções. "
          "O tratamento é classificado em quatro níveis. O artigo aplica uma técnica de correção, mede o viés com métricas de equidade, discute medidas ou correções sem aplicá-las, ou só menciona o viés. "
          "Para contar como aplicação ou medida, o termo precisa estar na mesma frase que uma referência ao próprio estudo, como <i>we</i>, <i>our</i> ou <i>this study</i>. "
          "A prova de cada identificação é o arquivo, a página e o trecho em que o termo aparece pela primeira vez.</p>",
          '<p class="nota">A identificação é automática e serve para mapear o acervo e priorizar a leitura. Um termo pode aparecer numa citação ou numa negação; por isso os números indicam onde o tema é tratado, e não um julgamento sobre cada artigo.</p>']
    h += ["<h2>2. Parte A: vieses no acervo</h2>",
          f"<p>Dos {RC.br(A['n_acervo'], 0)} artigos do acervo, {RC.br(A['n_lidos'], 0)} tiveram o texto extraído. Em {RC.br(n_com, 0)} deles ({RC.pct(n_com / A['n_lidos'])}) foi identificado ao menos um tipo de viés. "
          f"Por categoria, {cat.get('Estatístico', 0)} artigos tratam de vieses estatísticos, {cat.get('Humano', 0)} de vieses humanos e {cat.get('Sistêmico', 0)} de vieses sistêmicos.</p>",
          "<h3>2.1 Tipos de viés</h3>"]
    tt = df.groupby(["tipo", "categoria", "etapa"]).agg(art=("arquivo", "nunique"), cen=("central", "sum"), men=("mencoes", "sum")).reset_index().sort_values("art", ascending=False)
    h.append(RC.tabela(["Tipo", "Categoria NIST", "Etapa", "Artigos", "No título ou resumo", "Menções"],
                       [(RC.esc(r.tipo), r.categoria, r.etapa, str(r.art), str(int(r.cen)), RC.br(r.men, 0)) for r in tt.itertuples()],
                       "Tipos de viés identificados no acervo", fonte_a, "1"))
    top = tt.iloc[0]
    h.append(f"<p>O tipo mais frequente é {RC.esc(top.tipo.lower())}, em {top.art} artigos. Os vieses de dados que a literatura técnica descreve com nome próprio, como seleção, medição, rótulo e agregação, aparecem bem menos. "
             "Isso sugere que a maior parte do acervo discute viés no plano do resultado, como equidade entre grupos, e menos na origem dos dados.</p>")
    h.append(RC.figura(FIG / "tipos.png", "Artigos por tipo de viés", "1", fonte_a))
    h += ["<h3>2.2 Tratamento dado ao viés</h3>",
          f"<p>Entre os {n_com} artigos com viés identificado, {trat.get('só menciona', 0)} ({RC.pct(trat.get('só menciona', 0) / n_com)}) só mencionam o tema e "
          f"{trat.get('discute medida ou correção', 0)} ({RC.pct(trat.get('discute medida ou correção', 0) / n_com)}) discutem métricas ou técnicas de correção sem aplicá-las. "
          f"Só {trat.get('mede', 0)} ({RC.pct(trat.get('mede', 0) / n_com)}) medem o viés no próprio estudo e {trat.get('aplica correção', 0)} ({RC.pct(trat.get('aplica correção', 0) / n_com)}) aplicam uma correção. "
          "A maior parte do acervo, portanto, reconhece o problema sem quantificá-lo.</p>",
          RC.figura(FIG / "anos.png", "Artigos com viés identificado, por ano e tratamento", "2", fonte_a),
          "<h3>2.3 Por eixo temático e domínio</h3>"]
    ex = art.groupby("eixo").size()
    h.append(RC.tabela(["Eixo", "Artigos no eixo", "Com viés identificado", "Percentual", "Medem ou corrigem"],
                       [(RC.esc(e.replace("_", " ")), str(A["eixo_total"].get(e, 0)), str(ex.get(e, 0)), RC.pct(ex.get(e, 0) / A["eixo_total"][e]) if A["eixo_total"].get(e) else "–",
                         str(int(((art.eixo == e) & art.tratamento.isin(["mede", "aplica correção"])).sum()))) for e in sorted(A["eixo_total"])],
                       "Vieses identificados por eixo temático do acervo", fonte_a, "2"))
    dm = art[art.dominio != ""].groupby("dominio").size().sort_values(ascending=False).head(8)
    h.append("<p>Os domínios com mais artigos que tratam de viés são: " + "; ".join(f"{RC.esc(k)} ({v})" for k, v in dm.items()) + ". "
             f"No eixo de manutenção e frotas, {ex.get('04_Manutencao_Confiabilidade_e_Frotas', 0)} dos {A['eixo_total'].get('04_Manutencao_Confiabilidade_e_Frotas', 0)} artigos tratam de viés, "
             f"e no eixo de setor público, {ex.get('06_Setor_Publico_e_Governo_Digital', 0)} dos {A['eixo_total'].get('06_Setor_Publico_e_Governo_Digital', 0)}. "
             "A literatura aplicada à manutenção quase não discute viés, embora dados de oficina tenham problemas típicos de medição e de representação.</p>")
    h += ["<h3>2.4 Coocorrência</h3>",
          "<p>A matriz mostra quantos artigos tratam de dois tipos ao mesmo tempo. A diagonal é o total de artigos de cada tipo.</p>",
          RC.figura(FIG / "coocorrencia.png", "Coocorrência dos dez tipos mais frequentes", "3", fonte_a),
          "<h3>2.5 Provas: exemplos por tipo</h3>",
          "<p>Para cada tipo, o quadro traz até três artigos em que o termo aparece no título ou no resumo, ou, na falta deles, os de mais menções. O trecho é a primeira ocorrência no corpo do texto. A lista completa está no arquivo de evidências.</p>"]
    linhas = []
    for t in tt["tipo"]:
        sub = ev[ev.tipo == t].sort_values(["central", "mencoes"], ascending=[False, False]).head(3)
        for r in sub.itertuples():
            linhas.append((RC.esc(t), RC.esc((r.titulo or Path(r.arquivo).stem)[:90]), f"<code>{RC.esc(Path(r.arquivo).name[:48])}</code>, p. {r.pagina or '–'}", f"<i>“{RC.esc(r.trecho)}”</i>"))
    h.append(RC.tabela(["Tipo", "Artigo", "Arquivo e página", "Trecho"], linhas, "Provas por tipo de viés", fonte_a, "3", larguras=[13, 27, 22, 38]))
    # parte B
    h += ["<h2>3. Parte B: vieses da própria pesquisa</h2>",
          "<p>Cada viés da pesquisa recebe a mesma classificação da parte A, a prova com o arquivo de origem, o efeito provável e a mitigação. "
          "A situação indica se o viés foi mitigado no método, apenas declarado nas limitações ou se ainda está pendente de correção.</p>"]
    h.append('<div style="page-break-before: always;"></div>')
    h.append(RC.tabela(["Viés", "Categoria", "Objeto", "Prova", "Efeito", "Mitigação", "Situação"],
                       [(RC.esc(b["tipo"]), f"{b['categoria']}; {b['etapa']}", RC.esc(b["obj"]), RC.esc(b["prova"]), RC.esc(b["efeito"]), RC.esc(b["mitigacao"]), f"<b>{b['situacao']}</b>") for b in B],
                       "Vieses da pesquisa, com prova e situação", "arquivos do projeto citados em cada linha.", "4", larguras=[12, 12, 10, 28, 14, 14, 10]))
    s = Counter(b["situacao"] for b in B)
    c2 = Counter(b["categoria"] for b in B)
    h += [f"<p>Dos {len(B)} vieses identificados, {s.get('mitigado', 0)} estão mitigados no método, {s.get('declarado', 0)} estão declarados e {s.get('pendente', 0)} estão pendentes. "
          f"Por categoria, {c2.get('Estatístico', 0)} são estatísticos e {c2.get('Humano', 0)} são humanos; nenhum viés sistêmico foi avaliado, porque a pesquisa não trata de decisões sobre pessoas.</p>",
          "<h3>3.1 Prioridades</h3>",
          "<p>Os pendentes devem ser resolvidos antes da defesa, nesta ordem. Primeiro, o viés de confirmação: as frases fixas no código e no TCC que contradizem os resultados, sobretudo a da H2. "
          "Segundo, a imputação de dados ausentes, que afeta o critério de antieconomicidade e as contagens por órgão. Terceiro, a dupla avaliação humana da PBS, que resolve ao mesmo tempo o avaliador único e a medição da qualidade.</p>",
          "<h2>4. Limitações deste relatório</h2>",
          "<ul><li>A parte A usa léxico: termos em citações, negações ou trabalhos relacionados contam como identificação.</li>"
          "<li>Textos com extração ruim, como PDFs digitalizados, ficam sem identificação.</li>"
          "<li>A classificação do tratamento é feita no nível do artigo, não do viés.</li>"
          "<li>Na parte B, efeito e prioridade são julgamento do autor, apoiado nas provas citadas.</li>"
          "<li>Achado lateral, já corrigido: <code>rastreabilidade_saneamento.json</code> e outros 43 arquivos registravam outro nome como autor; a autoria foi corrigida por <code>scripts/corrigir_autoria.py</code>.</li></ul>",
          "<h2>Referências</h2>",
          "<p>MEHRABI, N. et al. A survey on bias and fairness in machine learning. <b>ACM Computing Surveys</b>, v. 54, n. 6, p. 1–35, 2021. DOI: 10.1145/3457607.</p>",
          "<p>SCHWARTZ, R. et al. <b>Towards a standard for identifying and managing bias in artificial intelligence</b>. Gaithersburg: NIST, 2022. (NIST Special Publication 1270). DOI: 10.6028/NIST.SP.1270.</p>",
          "<p>SURESH, H.; GUTTAG, J. A framework for understanding sources of harm throughout the machine learning life cycle. In: EAAMO '21. <b>Proceedings</b> [...]. New York: ACM, 2021. DOI: 10.1145/3465416.3483305.</p>"]
    return "\n".join(h)


def main():
    A = parte_a()
    B = parte_b()
    figuras(A)
    resumo = dict(n_acervo=A["n_acervo"], n_lidos=A["n_lidos"], com_vies=int(A["art"].shape[0]),
                  por_tipo=A["df"].groupby("tipo").arquivo.nunique().sort_values(ascending=False).to_dict(),
                  tratamento=A["art"]["tratamento"].value_counts().to_dict(), pesquisa=B)
    (ROOT / "relatorios" / "vieses_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1), encoding="utf-8")
    RC.gravar_pdf(montar(A, B), "Relatório de vieses", SAIDA)
    print(f"OK: {SAIDA.name}; {resumo['com_vies']} de {resumo['n_lidos']} artigos com viés; tratamento {resumo['tratamento']}; {len(B)} vieses da pesquisa")


if __name__ == "__main__":
    main()
