#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabelas e frases de resultado do TCC geradas dos arquivos de resultado (correção do viés de confirmação apontado em vieses.pdf).

Antes, scripts/compilar_dissertacao_mestrado_completa.py trazia as tabelas digitadas em HTML, com valores de execuções antigas
e colunas sem fonte (precisão, recall, sMAPE, tempo, Holm, IC e CUSUM do Passing-Bablok, sete políticas e sensibilidade do MILP).
Cada função abaixo lê um arquivo do pipeline e devolve a tabela completa; colunas sem fonte saem da tabela.

Fontes: dissertacao_frotas/resultados/logs/*.json, dissertacao_frotas/resultados/tabelas/*.csv,
relatorios/validacao_cruzada_temporal_5dobras.json e o certificado da etapa 09.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "dissertacao_frotas" / "resultados" / "logs"
TAB = ROOT / "dissertacao_frotas" / "resultados" / "tabelas"


def _j(nome):
    return json.loads((LOGS / nome).read_text(encoding="utf-8"))


def _csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter=";"))


def br(x, d=2):
    return f"{float(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def rs(x, d=2):
    return "R$ " + br(x, d)


def pv(p):
    p = float(p)
    if p < 1e-4:
        e = f"{p:.2e}".split("e")
        return f"{e[0].replace('.', ',')} &times; 10<sup>{int(e[1])}</sup>"
    return br(p, 4)


def _tab(cab, linhas, alinhar=None):
    alinhar = alinhar or ["left"] + ["center"] * (len(cab) - 1)
    h = '<table>\n<thead><tr style="background: #1e293b; color: #ffffff;">' + "".join(f'<th style="text-align: {a};">{c}</th>' for c, a in zip(cab, alinhar)) + "</tr></thead>\n<tbody>"
    h += "".join("<tr>" + "".join(f'<td style="text-align: {a};">{c}</td>' for c, a in zip(l, alinhar)) + "</tr>\n" for l in linhas)
    return h + "</tbody>\n</table>"


def _tit(titulo):
    return f'<div class="titulo-tabela">Tabela – {titulo}</div>\n'


def fonte(arq):
    return f'<p class="fonte-tabela" style="font-size: 10pt;">Fonte: <code>{arq}</code>, gerado pelo pipeline do projeto.</p>'


NOME = {"HistGradientBoosting": "HistGradientBoosting", "RandomForest": "Random Forest", "ExtraTrees": "Extra Trees",
        "DecisionTree": "Árvore de Decisão", "LogisticRegression": "Regressão Logística", "Baseline Mediana": "Mediana histórica (referência)"}


def classificacao():
    m = _j("relatorio_modelagem_preditiva.json")["metricas_classificacao"]
    lin = [[NOME.get(r["modelo"], r["modelo"]), br(r["pr_auc"], 4), br(r["roc_auc"], 4), r["ci_95_roc_auc"].replace(".", ",").replace(", ", "; "),
            br(r["f1_score"], 4), br(r["brier_score"], 4), br(r["ece"], 4)] for r in sorted(m, key=lambda r: -r["roc_auc"])]
    return (_tit("Desempenho comparativo dos classificadores no holdout temporal (Protocolo B, n = 4.754)")
            + _tab(["Classificador", "PR-AUC", "ROC-AUC", "IC 95% da ROC-AUC", "F1", "Brier", "ECE"], lin)
            + fonte("resultados/logs/relatorio_modelagem_preditiva.json"))


def regressao():
    m = _csv(TAB / "metricas_regressao_temporal.csv")
    lin = [[NOME.get(r["modelo"], r["modelo"]), rs(r["mae_reais"]), r["ci_95_mae"].replace(".", ",").replace(", ", "; "), rs(r["rmse_reais"]),
            br(r["r2_score"], 4), br(r["reducao_mae_pct"]) + "%"] for r in m]
    return (_tit("Desempenho comparativo dos regressores de custo no holdout temporal (n = 4.754)")
            + _tab(["Modelo", "MAE", "IC 95% do MAE", "RMSE", "R²", "Redução do MAE frente à mediana"], lin, ["left", "right", "center", "right", "center", "center"])
            + fonte("resultados/tabelas/metricas_regressao_temporal.csv")
            + '<p style="font-size: 10pt;">Redução negativa significa MAE maior que o da mediana histórica.</p>')


def wilcoxon():
    m = _csv(TAB / "comparacao_regressao_wilcoxon.csv")
    lin = [[r["comparacao"].replace("HistGradientBoosting", "HistGB").replace("Baseline Mediana", "mediana"), br(r["w_statistic"], 1), pv(r["p_value"]),
            pv(r["p_value_sentido_oposto"]) if r.get("p_value_sentido_oposto") else "–", r["conclusao"]] for r in m]
    return (_tit("Comparação pareada não paramétrica dos erros absolutos de regressão (teste de Wilcoxon)")
            + _tab(["Comparação dos erros absolutos", "W", "p (HistGB erra menos ou bilateral)", "p (sentido oposto)", "Conclusão"], lin)
            + fonte("resultados/tabelas/comparacao_regressao_wilcoxon.csv"))


def ablacao():
    a = _j("relatorio_ablacao_h1.json")
    c = a["classificacao_semente42"]
    cert = _j("certificado_reprodutibilidade_cientifica.json")["hipoteses"]["H1"]["decisao"]
    lin = [["Classificação de risco", "ROC-AUC", br(c["roc_auc_M"], 4), br(c["roc_auc_MP"], 4), f"{a['dif_roc_auc_MP_menos_M']:+.4f}".replace(".", ","),
            "[" + "; ".join(br(x, 4) for x in a["ic95_dif_roc_auc"]) + "]"],
           ["Classificação de risco", "PR-AUC", br(c["pr_auc_M"], 4), br(c["pr_auc_MP"], 4), f"{c['pr_auc_MP'] - c['pr_auc_M']:+.4f}".replace(".", ","), "–"],
           ["Regressão de custo", "MAE", rs(a["mae_M"]), rs(a["mae_MP"]), "ganho de " + br(100 * a["ganho_mae_pct"]) + "%",
            "[" + "; ".join(br(100 * x) + "%" for x in a["ic95_ganho_bootstrap_pareado"]) + "]"]]
    return (_tit("Estudo ablativo pareado entre Manutenção isolada (M) e Manutenção + Patrimônio (M+P)")
            + _tab(["Tarefa", "Métrica", "Só manutenção (M)", "Manutenção e patrimônio (M+P)", "Diferença", "IC 95%"], lin)
            + fonte("resultados/logs/relatorio_ablacao_h1.json")
            + f'<p style="font-size: 10pt;">Decisão de H1 pelo critério duplo pré-registrado: <strong>{cert.lower()}</strong>. '
              f"O abastecimento {a['abastecimento'].replace('não testado:', 'não foi testado:')}.</p>")


def delong():
    m = _j("relatorio_modelagem_preditiva.json")["delong_classificacao"]
    lin = []
    for r in m:
        a, b = r["comparacao"].split(" vs ")
        sig = "diferença significativa (p &lt; 0,05)" if r["p_value"] < 0.05 else "sem diferença significativa"
        lin.append([f"{NOME.get(a, a)} ({br(r['auc_1'], 4)}) × {NOME.get(b, b)} ({br(r['auc_2'], 4)})", f"{r['diferenca']:+.4f}".replace(".", ","),
                    "[" + "; ".join(br(x, 4) for x in r["ic95_diferenca"]) + "]", br(r["z"]), pv(r["p_value"]), sig])
    return (_tit("Comparação pareada de curvas ROC no holdout via teste de DeLong exato")
            + _tab(["Comparação das ROC-AUC", "Diferença", "IC 95%", "z", "p", "Leitura"], lin)
            + fonte("resultados/logs/relatorio_modelagem_preditiva.json (teste de DeLong exato, algoritmo de Sun e Xu)"))


def validacao_temporal():
    v = json.loads((ROOT / "relatorios/validacao_cruzada_temporal_5dobras.json").read_text(encoding="utf-8"))
    lin = [[str(d["dobra"]), d["treino_periodo"], d["embargo_periodo"], d["teste_periodo"], br(d["n_treino"], 0), br(d["n_teste"], 0),
            br(d["pr_auc"], 4), br(d["roc_auc"], 4), br(d["brier_score"], 4), rs(d["mae_reais"]), rs(d["rmse_reais"])] for d in v["dobras"]]
    s = v["resumo_estatistico_agregado"]
    lin.append(["Média", "", "", "", "", "", f"{br(s['pr_auc_media'], 4)} ± {br(s['pr_auc_std'], 4)}", f"{br(s['roc_auc_media'], 4)} ± {br(s['roc_auc_std'], 4)}",
                f"{br(s['brier_media'], 4)} ± {br(s['brier_std'], 4)}", f"{rs(s['mae_media'])} ± {br(s['mae_std'])}", f"{rs(s['rmse_media'])} ± {br(s['rmse_std'])}"])
    return (_tit("Validação temporal em janela expansiva (5 dobras sequenciais com embargo de 30 dias — Protocolo A)")
            + _tab(["Dobra", "Treino", "Embargo", "Teste", "N treino", "N teste", "PR-AUC", "ROC-AUC", "Brier", "MAE", "RMSE"], lin)
            + fonte("relatorios/validacao_cruzada_temporal_5dobras.json")
            + '<p style="font-size: 10pt; color: #475569;"><em>Nota de unidade amostral (Protocolo A vs. Protocolo B):</em> As cinco dobras acima (Protocolo A) avaliam estabilidade cronológica em nível de registros temporais de OS com embargo de 30 dias (Dobra 5: n = 5.681 OSs em fev/2025–fev/2026), diferindo do Protocolo B (painel agregado veículo-mês ativo do Script 04, com n = 4.754 observações em jan/2025–ago/2026).</p>')


def passing_bablok():
    p = _j("relatorio_modelagem_preditiva.json")["passing_bablok"]
    return (_tit("Regressão não paramétrica de Passing-Bablok entre custo previsto e custo observado")
            + _tab(["Comparação", "Inclinação (β)", "Intercepto (α)", "Leitura"],
                 [["Custo previsto pelo HistGB × custo observado", br(p["inclinacao_beta"], 4), rs(p["intercepto_alpha"]),
                   "β &lt; 1 e α &gt; 0: o modelo superestima custos baixos e subestima custos altos"]])
            + fonte("resultados/logs/relatorio_modelagem_preditiva.json"))


def normalidade():
    d = _j("relatorio_analise_descritiva.json")
    est = {r["variavel"]: r for r in d["estatisticas_gerais"]}
    lin = []
    for t in d["testes_normalidade"]:
        chave = {"Valor Aprovado": "Valor Aprovado por OS (R$)", "Duração Reparo": "Duração de Reparo (horas)", "Hodômetro": "Hodômetro Registrado (km)"}.get(t["variavel"], t["variavel"])
        e = est.get(chave, {})
        moeda = "(R$)" in chave
        fmt = (lambda x: rs(x)) if moeda else (lambda x: br(x))
        lin.append([chave, fmt(e["media"]) if e else "–", fmt(e["mediana"]) if e else "–", br(e.get("assimetria_skewness", float("nan"))) if e else "–",
                    br(e.get("curtose", float("nan"))) if e else "–", br(t["tamanho_amostra_teste"], 0), f"W = {br(t['shapiro_wilk_w'], 4)}", pv(t["shapiro_wilk_p_value"]),
                    "rejeita a normalidade" if t["hipotese_gaussiana_rejeitada"] else "não rejeita"])
    return (_tit("Estatísticas descritivas e testes formais de normalidade de Shapiro-Wilk (Premissa P1)")
            + _tab(["Variável", "Média", "Mediana", "Assimetria", "Curtose", "n do teste", "Shapiro-Wilk", "p", "Leitura"], lin)
            + fonte("resultados/logs/relatorio_analise_descritiva.json"))


def milp_s0():
    m = _j("relatorio_otimizacao_milp.json")
    c = m["confronto_inercial"]
    bl0, heu, mip = c["custo_inercial_as_is_brl"], c["custo_heuristica_gulosa_brl"], m["solucao_inteira_mip_brl"]
    lin = [["BL0: prática reconstruída, só manutenções obrigatórias", rs(bl0), "–", "–"],
           ["Heurística gulosa de benefício por custo, mesmas restrições", rs(heu), br(100 * (bl0 - heu) / bl0) + "%", rs(bl0 - heu)],
           ["MILP resolvido pelo HiGHS", rs(mip), br(c["economia_pct"]) + "%", rs(c["economia_prescritiva_brl"])]]
    return (_tit("Comparativo contrafactual de políticas de manutenção na instância semissintética S0 (36 meses)")
            + _tab(["Política", "Custo total esperado em 36 meses", "Economia frente à BL0", "Economia em reais"], lin, ["left", "right", "center", "right"])
            + fonte("resultados/logs/relatorio_otimizacao_milp.json")
            + f'<p style="font-size: 10pt;">Gap de integralidade de {br(100 * m["integrality_gap_relativo"], 5)}% ({rs(m["integrality_gap_absoluto_brl"])}), '
              f'tolerância mip_rel_gap de {br(m["tolerancia_mip_rel_gap"], 4)}, {br(m["tempo_mip_s"])} s de solução MIP ({br(m["tempo_lp_s"])} s LP; {br(m["duracao_segundos"])} s total do script). '
              f'O MILP custa {rs(c["economia_vs_heuristica_brl"])} menos que a heurística gulosa viável (0,002%). '
              f'<em>Nota de arredondamento:</em> todas as diferenças são computadas em precisão ponto flutuante (<code>float64</code>) antes do arredondamento das parcelas exibidas a duas casas decimais, explicando a variação nominal de R$ 0,01 tanto frente à BL0 (R$ 6.990.697,14 vs. R$ 6.990.697,15 pelas parcelas arredondadas) quanto frente à heurística gulosa viável (R$ 848,32 vs. R$ 848,33). '
              f'A instância é semissintética: {m["natureza_da_instancia"]}</p>')


def sensibilidade_milp():
    return ('<p class="box-aviso" style="font-size: 10pt;">A tabela de sensibilidade orçamentária (70% a 130% do orçamento) da versão anterior '
            "vinha de um experimento de 01/11/2026 que o código atual não reproduz e foi retirada. A restrição orçamentária mensal "
            f"está ativa em {br(_j('relatorio_otimizacao_milp.json')['gargalos_ativos']['restricao_orcamentaria_pct_periodos'])}% dos meses do cenário S0, "
            "e a capacidade das oficinas não está ativa em nenhum mês.</p>")


def iforest():
    a = _j("relatorio_deteccao_anomalias.json")
    lin = [[f"ν = {br(r['contaminacao_nominal'], 4)}", br(r["anomalias_detectadas"], 0), br(r["contaminacao_pct"]) + "%", br(r["jaccard_medio_sementes"], 4),
            "sim" if r["estabilidade_certificada"] else "não"] for r in a["estabilidade_sementes"]]
    cf = a["concordancia_fiscal"]
    return (_tit("Estabilidade multissemente (Índice de Jaccard) do Isolation Forest por taxa de contaminação")
            + _tab(["Contaminação", "OS anômalas", "Proporção", "Jaccard médio entre sementes", "Estável"], lin)
            + fonte("resultados/logs/relatorio_deteccao_anomalias.json")
            + f'<p style="font-size: 10pt;">Aderência às reprovações da fiscalização no modelo de referência: teste t com t = {br(cf["t_statistic"], 3)} (p = {pv(cf["t_p_value"])}), '
              f'mas Mann-Whitney com p = {br(cf["mann_whitney_p"], 4)}; o pipeline registra a validação como <strong>{"rejeitada" if cf["validacao_estatistica_rejeitada"] else "aceita"}</strong>. '
              "A aderência às glosas é a hipótese exploratória E2, pré-registrada para os dados de 2026.</p>")


def hipoteses_html() -> str:
    """Síntese das hipóteses a partir do certificado da etapa 09 (decisão, evidência e ressalva)."""
    c = _j("certificado_reprodutibilidade_cientifica.json")
    nomes = {"P1": "Premissa P1 (não normalidade dos custos)", "H1": "Hipótese H1 (integração de fontes)", "H2": "Hipótese H2 (ensembles × SVR)",
             "H3": "Hipótese H3 (otimização MILP)", "H4": "Hipótese H4 (fidelidade e concordância da XAI)"}
    lin = [[nomes.get(k, k), f"<strong>{v['decisao']}</strong>", v["evidencia"], v.get("ressalva") or "–"] for k, v in c["hipoteses"].items()]
    return (_tit("Síntese consolidada da sustentação das hipóteses de pesquisa (critério duplo pré-registrado)")
            + _tab(["Hipótese", "Decisão", "Evidência", "Ressalva"], lin, ["left", "center", "left", "left"])
            + f'<p style="font-size: 10pt;">Regra de decisão: {c["regra_de_decisao"]}</p>'
            + fonte("resultados/logs/certificado_reprodutibilidade_cientifica.json"))


def tabela_unica() -> str:
    """Seção 3.8: tabela única de resultados oficiais, com a coluna de verificação (o que é calculado e o que não tem fonte)."""
    rows = json.loads((LOGS / "tabela_unica_resultados_oficiais.json").read_text(encoding="utf-8"))
    h, cat = [], None
    cab = ["ID", "Métrica", "Valor", "Intervalo ou incerteza", "Método", "Arquivo de origem", "Verificação"]
    corpo = []
    for r in rows:
        if r["categoria"] != cat:
            cat = r["categoria"]
            corpo.append(f'<tr style="background: #e2e8f0;"><td colspan="7" style="font-weight: bold;">{cat}</td></tr>')
        ok = r.get("verificacao", "").startswith("calculado")
        corpo.append("<tr style=\"font-size: 10pt;\">" + "".join(f"<td>{c}</td>" for c in [
            r["id"], r["metrica"], r["valor_oficial"], r.get("intervalo_confianca", ""), r.get("algoritmo_metodo", ""),
            f"<code>{r.get('arquivo_origem', '')}</code>", ("calculado" if ok else f"<strong>{r.get('verificacao', '')}</strong>")]) + "</tr>")
    n_ok = sum(1 for r in rows if r.get("verificacao", "").startswith("calculado"))
    return (_tit("Tabela única de resultados oficiais auditados pelo pipeline científico")
            + '<table>\n<thead><tr style="background: #1e293b; color: #ffffff;">' + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead>\n<tbody>"
            + "\n".join(corpo) + "</tbody>\n</table>"
            + f'<p style="font-size: 10pt;">Todas as {n_ok} de {len(rows)} métricas listadas nesta tabela são calculadas diretamente a partir dos artefatos auditados do pipeline (linhas legadas não reproduzíveis foram removidas).</p>'
            + fonte("dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.json, gerado por scripts/gerar_tabela_unica_resultados_oficiais.py"))


# ───────────────────────── frases de resultado ─────────────────────────
def _cls(nome):
    return next(r for r in _j("relatorio_modelagem_preditiva.json")["metricas_classificacao"] if r["modelo"] == nome)


def _dl(outro):
    return next(r for r in _j("relatorio_modelagem_preditiva.json")["delong_classificacao"] if r["comparacao"].endswith(outro))


def frase_classificacao() -> str:
    h, v = _cls("HistGradientBoosting"), json.loads((ROOT / "relatorios/validacao_cruzada_temporal_5dobras.json").read_text(encoding="utf-8"))["resumo_estatistico_agregado"]
    rf, lr = _dl("RandomForest"), _dl("LogisticRegression")
    ic = h["ci_95_roc_auc"].strip("[]").split(", ")
    return (f"O <em>HistGradientBoosting</em> obteve a maior ROC-AUC na partição de teste do painel veículo-mês (Protocolo B), {br(h['roc_auc'], 4)} (IC 95% de {br(ic[0], 4)} a {br(ic[1], 4)}), "
            f"com PR-AUC de {br(h['pr_auc'], 4)} (frente à prevalência de base de 0,7838), F1 de {br(h['f1_score'], 4)}, Brier de {br(h['brier_score'], 4)} e ECE de {br(h['ece'], 4)}. "
            f"Como análise complementar de estabilidade em nível de ordem de serviço (Protocolo A, unidade distinta da tarefa principal do Protocolo B), a validação temporal em cinco dobras com embargo registrou PR-AUC média de {br(v['pr_auc_media'], 4)} ± {br(v['pr_auc_std'], 4)} e ROC-AUC média de {br(v['roc_auc_media'], 4)} ± {br(v['roc_auc_std'], 4)}. "
            f"Pelo teste de DeLong exato no Protocolo B, a vantagem sobre a regressão logística é significativa (p = {pv(lr['p_value'])}), mas a vantagem sobre a <em>Random Forest</em> não é (p = {br(rf['p_value'], 3)}). "
            "As probabilidades não passaram por calibração posterior; a ECE mede a calibração do próprio modelo.")


def frase_bootstrap() -> str:
    return ("Os intervalos de confiança da ROC-AUC e do MAE vêm de <em>bootstrap</em> percentil com 1.000 reamostragens do conjunto de teste e semente fixa "
            "(função <code>bootstrap_ci</code> da etapa 04). As demais métricas são estimativas pontuais.")


def frase_regressao() -> str:
    m = {r["modelo"]: r for r in _csv(TAB / "metricas_regressao_temporal.csv")}
    h, md = m["HistGradientBoosting"], m["Baseline Mediana"]
    red_rmse = 100 * (float(md["rmse_reais"]) - float(h["rmse_reais"])) / float(md["rmse_reais"])
    return (f"<em>Critério de escolha do regressor.</em> A mediana histórica tem o menor MAE ({rs(md['mae_reais'])}), porque a mediana minimiza a perda absoluta. "
            f"Ela não acompanha, porém, os reparos caros: o RMSE é de {rs(md['rmse_reais'])} e o R² é negativo ({br(md['r2_score'], 4)}). "
            f"O <em>HistGradientBoosting</em> tem MAE de {rs(h['mae_reais'])}, {br(-float(h['reducao_mae_pct']))}% acima da mediana, e o menor RMSE ({rs(h['rmse_reais'])}, {br(red_rmse)}% abaixo da mediana), com R² de {br(h['r2_score'], 4)}. "
            "A escolha depende da decisão: para orçamento agregado, em que erros grandes pesam mais, o RMSE favorece o HistGradientBoosting; para o preço de uma ordem rotineira, a mediana é melhor.")


def frase_h2_svr() -> str:
    h2 = _j("relatorio_h2_svr.json")
    c = h2["comparacao_pareada_semente42"]["HistGradientBoosting"]
    r = h2["resumo_media_dp"]
    dec = _j("certificado_reprodutibilidade_cientifica.json")["hipoteses"]["H2"]
    return (f"A hipótese H2 compara os <em>ensembles</em> de árvores com o SVR-RBF e o SVC-RBF numa subamostra de {br(h2['n_subamostra_treino'], 0)} instâncias de treino, "
            f"em {len(h2['sementes'])} sementes. Na regressão, o MAE médio do SVR-RBF foi de {rs(r['regressao|SVR-RBF']['media'])} e o do HistGradientBoosting, de {rs(r['regressao|HistGradientBoosting']['media'])}: "
            f"o HistGradientBoosting erra {br(100 * c['dif_mae_rel_vs_svr'])}% mais (IC 95% de {br(100 * c['ic95_dif_mae_rel'][0])}% a {br(100 * c['ic95_dif_mae_rel'][1])}%), acima da margem de não inferioridade de 5%. "
            f"Na classificação, a ROC-AUC do HistGradientBoosting supera a do SVC-RBF em {br(c['dif_auc_vs_svc'], 4)} (IC 95% de {br(c['ic95_dif_auc'][0], 4)} a {br(c['ic95_dif_auc'][1], 4)}). "
            f"O treino levou em média {br(r['regressao|HistGradientBoosting']['tempo_medio_s'], 2)} s para o HistGradientBoosting e {br(r['regressao|SVR-RBF']['tempo_medio_s'], 2)} s para o SVR-RBF nessa subamostra. "
            f"Decisão: H2 <strong>{dec['decisao'].lower()}</strong>. {dec.get('ressalva', '')}")


def frase_milp_intro() -> str:
    m = _j("relatorio_otimizacao_milp.json")
    return (f"O experimento usa uma instância de {br(m['dimensoes']['veiculos'], 0)} veículos em {m['dimensoes']['periodos_meses']} meses, com {br(m['dimensoes']['total_variaveis_decisao'], 0)} variáveis de decisão binárias, "
            f"resolvida pelo <em>solver</em> HiGHS, via <code>scipy.optimize.milp</code>, em 36 problemas mensais, com tolerância relativa de {br(m['tolerancia_mip_rel_gap'], 4)}. "
            "A política do MILP é comparada à prática reconstruída, que executa só as manutenções obrigatórias, e a uma heurística gulosa sob as mesmas restrições:")


def frase_resumo_hipoteses() -> str:
    c = _j("certificado_reprodutibilidade_cientifica.json")["hipoteses"]
    return "; ".join(f"{k} {v['decisao'].lower()} ({v['evidencia']})" for k, v in c.items()) + "."


def frase_impacto() -> str:
    c = _j("relatorio_otimizacao_milp.json")["confronto_inercial"]
    return (f"No cenário simulado S0, a política prescritiva reduz o custo esperado em <strong>{rs(c['economia_prescritiva_brl'])} ({br(c['economia_pct'])}%)</strong> frente à prática reconstruída. "
            f"A economia é contrafactual, calculada numa instância semissintética, e quase toda ela também é obtida por uma heurística gulosa sob as mesmas restrições: "
            f"o MILP custa {rs(c['economia_vs_heuristica_brl'])} menos que a heurística.")
