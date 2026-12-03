# -*- coding: utf-8 -*-
"""Capítulos 22 a 24: guia para o leitor leigo.

22  Fundamentos: dados, modelos, treino e teste, como medir sem se enganar.
23  Os algoritmos do estudo, um a um, com analogia, passo a passo e exemplo numérico pequeno.
24  O que os resultados dizem, em linguagem simples.

Os exemplos numéricos são calculados com código ao gerar o livro (dados inventados e rotulados como tais).
Os números do estudo de caso vêm dos arquivos de resultado.
"""
from __future__ import annotations
import csv
import hashlib
import hmac
import html
import itertools
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(x, d=2):
    return "R$ " + num(x, d)


def jload(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def tab(cab, linhas, classe="tab pequena", legenda=None, fonte=None):
    h = ['<div class="tabwrap">']
    if legenda:
        h.append(f'<p class="cap">{legenda}</p>')
    h.append(f'<table class="{classe}"><tr>' + "".join(f"<th>{c}</th>" for c in cab) + "</tr>")
    h += ["<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas]
    h.append("</table>")
    if fonte:
        h.append(f'<p class="fonte">Fonte: {fonte}</p>')
    return "".join(h) + "</div>"


def algo(titulo, uma, analogia, passos, exemplo, projeto, leitura, cuidado, extra=""):
    ol = "<ol>" + "".join(f"<li>{p}</li>" for p in passos) + "</ol>"
    return (f'<section class="algo"><h3>{titulo}</h3><p class="uma"><strong>Em uma frase.</strong> {uma}</p>'
            f'<p><strong>Uma analogia.</strong> {analogia}</p><p><strong>Como funciona, passo a passo.</strong></p>{ol}'
            f'<div class="exemplo"><h4>Exemplo com números pequenos</h4>{exemplo}</div>{extra}'
            f'<div class="projeto"><h4>No estudo de caso</h4>{projeto}</div>'
            f"<p><strong>Como ler o resultado.</strong> {leitura}</p><p><strong>Cuidado.</strong> {cuidado}</p></section>")


# ───────────────────────── exemplos numéricos (calculados) ─────────────────────────
def toy() -> dict:
    from scipy import stats
    from sklearn.ensemble import IsolationForest
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor, export_text
    import networkx as nx
    T = {}
    # 1. média e mediana
    custos = [800, 950, 1000, 1100, 1200, 1250, 48000]
    T["custos"] = custos
    T["media"], T["mediana"] = float(np.mean(custos)), float(np.median(custos))
    # 2. acurácia enganosa
    T["acc_ingenua"] = 95.0
    # 3. AUC
    pos, neg = [0.9, 0.7, 0.4], [0.8, 0.3, 0.2]
    vit = sum(1 for p in pos for n in neg if p > n)
    T["auc_vit"], T["auc_pares"] = vit, len(pos) * len(neg)
    T["auc"] = float(roc_auc_score([1] * 3 + [0] * 3, pos + neg))
    assert abs(T["auc"] - vit / (len(pos) * len(neg))) < 1e-9
    # 4. árvore de decisão
    X = np.array([[2, 30, 0], [3, 40, 0], [4, 55, 0], [5, 70, 0], [6, 80, 0], [7, 90, 1], [8, 100, 0], [9, 120, 1], [11, 160, 0], [12, 170, 0], [10, 150, 1], [4, 60, 1]])
    y = np.array([0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1])
    nomes = ["idade_anos", "km_mil", "corretivas_mes_anterior"]
    arv = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
    T["arvore_txt"] = export_text(arv, feature_names=nomes)
    T["arvore_raiz"] = (nomes[arv.tree_.feature[0]], float(arv.tree_.threshold[0]))
    T["arvore_acerto"] = float(arv.score(X, y))
    # 5. Isolation Forest
    v = np.array([900, 950, 1000, 1020, 1050, 1100, 1150, 1200, 1250, 9800], float)
    rng = np.random.default_rng(0)

    def prof(x, d):
        d = np.array(d, float); n = 0
        while len(d) > 1 and d.min() < d.max():
            c = rng.uniform(d.min(), d.max())
            d = d[d <= c] if x <= c else d[d > c]
            n += 1
        return n
    T["prof_outlier"] = float(np.mean([prof(9800, v) for _ in range(3000)]))
    T["prof_normal"] = float(np.mean([prof(1050, v) for _ in range(3000)]))
    iso = IsolationForest(n_estimators=200, contamination=0.1, random_state=0).fit(v.reshape(-1, 1))
    T["iso_flag"] = [float(a) for a in v[iso.predict(v.reshape(-1, 1)) == -1]]
    # 6. boosting manual
    xs = np.array([[1], [2], [8], [9], [1.5], [8.5]]); ys = np.array([100, 120, 300, 320, 110, 310], float)
    pred = np.full(len(ys), ys.mean()); maes = [float(np.mean(np.abs(ys - pred)))]
    for _ in range(3):
        t = DecisionTreeRegressor(max_depth=1).fit(xs, ys - pred)
        pred = pred + 0.5 * t.predict(xs); maes.append(float(np.mean(np.abs(ys - pred))))
    T["boost_mae"] = maes; T["boost_ini"] = float(ys.mean())
    # 7. logística
    z = -3 + 0.4 * 2 + 0.1 * 8
    T["log_z"], T["log_p"] = z, 1 / (1 + math.exp(-z))
    # 8. sazonal ingênuo com crescimento
    a1 = np.array([100, 90, 110, 120, 130, 125, 115, 140, 150, 145, 135, 160], float)
    a2 = np.array([108, 99, 118, 130, 141, 134, 124, 151, 163, 158, 146, 173], float)
    cr = a2.sum() / a1.sum()
    T["cresc"] = float(cr); T["prev3"] = [float(a2[i] * cr) for i in (0, 1, 2)]; T["a2_3"] = [float(a2[i]) for i in (0, 1, 2)]
    # 9. quantis
    cs = np.array([300, 420, 500, 560, 610, 700, 760, 820, 900, 1000, 1100, 1250, 1400, 1650, 1900, 2300, 2900, 3600, 4800, 7200, 11000], float)
    T["q"] = [float(np.percentile(cs, p)) for p in (10, 50, 90)]
    # 10. Shapley exato
    base = 20.0

    def f(S):
        v = base
        if "idade" in S: v += 15
        if "corretiva" in S: v += 25
        if "km" in S: v += 5
        if "idade" in S and "corretiva" in S: v += 10
        return v
    players = ["idade", "corretiva", "km"]; shap = {}
    for p in players:
        tot = 0.0
        for r in range(3):
            for S in itertools.combinations([q for q in players if q != p], r):
                w = math.factorial(len(S)) * math.factorial(2 - len(S)) / math.factorial(3)
                tot += w * (f(set(S) | {p}) - f(set(S)))
        shap[p] = tot
    T["shap"] = shap; T["shap_total"] = f(set(players)); T["shap_base"] = base
    assert abs(sum(shap.values()) - (T["shap_total"] - base)) < 1e-9
    # 11. LIME: reta local de sen(x) em x=3
    g = np.random.default_rng(1)
    def ajuste(larg):
        x = 3 + g.uniform(-larg, larg, 400); yv = np.sin(x)
        m = LinearRegression().fit(x.reshape(-1, 1), yv)
        return float(m.coef_[0]), float(m.score(x.reshape(-1, 1), yv))
    T["lime_estreita"], T["lime_larga"] = ajuste(0.3), ajuste(3.0)
    # 12. mochila / MILP
    itens = [(6, 7), (5, 5), (5, 5)]; B = 10
    melhor = max((sum(r for (c, r), s in zip(itens, sel) if s), sel) for sel in itertools.product([0, 1], repeat=3) if sum(c for (c, r), s in zip(itens, sel) if s) <= B)
    ordem = sorted(range(3), key=lambda i: itens[i][1] / itens[i][0], reverse=True); gasto = ben = 0
    for i in ordem:
        if gasto + itens[i][0] <= B:
            gasto += itens[i][0]; ben += itens[i][1]
    from scipy.optimize import linprog, milp, LinearConstraint, Bounds
    c = [-r for _, r in itens]; A = [[cc for cc, _ in itens]]
    lp = linprog(c, A_ub=A, b_ub=[B], bounds=[(0, 1)] * 3)
    mi = milp(c=c, constraints=LinearConstraint(A, -np.inf, B), integrality=np.ones(3), bounds=Bounds(0, 1))
    T["knap"] = dict(otimo=melhor[0], guloso=ben, lp=-float(lp.fun), mip=-float(mi.fun))
    assert T["knap"]["otimo"] == round(T["knap"]["mip"])
    # 13. grafos
    G = nx.Graph([("A", "B"), ("B", "C"), ("A", "C"), ("D", "E"), ("E", "F"), ("D", "F"), ("C", "D")])
    com = nx.community.louvain_communities(G, seed=1)
    T["louv"] = [sorted(c) for c in com]; T["louv_q"] = float(nx.community.modularity(G, com))
    vei = {"V1": {"X", "Y"}, "V2": {"X", "Y"}, "V3": {"Y", "Z"}, "V4": {"Z"}}
    pares = {}
    for a, b in itertools.combinations(["X", "Y", "Z"], 2):
        pares[(a, b)] = sum(1 for s in vei.values() if a in s and b in s)
    T["proj"] = pares
    # 14. Jaccard
    A_, B_ = {1, 2, 3, 4}, {3, 4, 5}
    T["jac"] = len(A_ & B_) / len(A_ | B_)
    # 15. HMAC
    def h(chave, txt): return hmac.new(chave.encode(), txt.encode(), hashlib.sha256).hexdigest()[:14]
    T["hmac"] = dict(a=h("segredo-exemplo", "ABC1D23"), b=h("segredo-exemplo", "ABC1D23"), c=h("outro-segredo", "ABC1D23"), d=h("segredo-exemplo", "ABC1D24"))
    # 16. p-valor
    T["p60"] = float(stats.binomtest(60, 100, 0.5).pvalue); T["p70"] = float(stats.binomtest(70, 100, 0.5).pvalue)
    # 17. bootstrap
    am = np.array([800, 950, 1000, 1100, 1200, 1250, 1400, 1600, 2100, 3900], float)
    r3 = np.random.default_rng(2)
    med = [r3.choice(am, len(am), replace=True).mean() for _ in range(4000)]
    T["boot"] = (float(am.mean()), float(np.percentile(med, 2.5)), float(np.percentile(med, 97.5)))
    return T


# ───────────────────────── Capítulo 22 ─────────────────────────
def fundamentos_html() -> str:
    T = toy()
    h = ["""
<p>Este capítulo é para quem nunca estudou estatística nem programação. Ele explica, com exemplos do dia a dia, as poucas ideias de que o resto do livro depende. Quem as dominar consegue ler qualquer resultado
da pesquisa sem precisar de fórmula. Os exemplos com números são calculados por programa na hora de gerar o livro, e todos os dados dos exemplos são <strong>inventados</strong>, para ilustrar a ideia.</p>
<h3>22.1 Algoritmo, modelo e inteligência artificial</h3>
<p>Um <strong>algoritmo</strong> é uma receita: uma sequência de passos que, seguida à risca, leva a um resultado. Uma receita de bolo é um algoritmo. Em muitos algoritmos, quem escreve a receita decide cada passo. Em outros,
a receita é <em>aprendida</em>: o programador entrega ao computador milhares de exemplos do que aconteceu no passado e o computador descobre sozinho que padrões se repetem. O resultado dessa aprendizagem é o <strong>modelo</strong>.
Chama-se <strong>inteligência artificial</strong> (IA), neste livro, o conjunto de técnicas que aprendem com exemplos. Nem tudo o que um computador calcula é IA: uma regra como “se o gasto passar de 40% do valor do veículo, marque-o” é um algoritmo, mas ninguém precisou ensiná-lo.</p>
<h3>22.2 A planilha: exemplos, atributos e o que se quer prever</h3>
<p>Quase tudo neste livro parte de uma planilha. Cada <strong>linha</strong> é um <em>exemplo</em>: no estudo de caso, um veículo em um mês. Cada <strong>coluna</strong> é um <em>atributo</em>: a idade do veículo, os quilômetros rodados, quantas
manutenções corretivas ele teve no mês anterior. Uma coluna especial é a <em>resposta</em> que se quer prever, por exemplo “o veículo teve manutenção corretiva no mês seguinte? (sim ou não)”. O modelo aprende a relação entre os atributos e a resposta.</p>
<h3>22.3 Aprender é como estudar para uma prova</h3>
<p>Para saber se um aluno aprendeu, não basta perguntar o que ele já viu. Aplica-se uma <strong>prova nova</strong>. Com modelos é igual: os exemplos antigos servem de <em>treino</em> e uma parte que o modelo nunca viu serve de <em>teste</em>. Um modelo que só decorou o treino
(<em>overfitting</em>) vai bem nos exemplos conhecidos e mal nos novos, como o aluno que decora o gabarito.</p>
<div class="alerta"><h4>O erro que mais engana: olhar o futuro sem perceber</h4><p>Quando os dados têm data, a prova só vale se o teste vier <em>depois</em> do treino. Sortear linhas ao acaso mistura passado e futuro e é como corrigir a prova com o gabarito na mão: o resultado parece ótimo e não vale nada.
Por isso o estudo treina com o passado e testa no período seguinte, e deixa um <strong>intervalo de 30 dias</strong> entre os dois (o <em>embargo</em>), para que nada do teste “vaze” para o treino.</p></div>
<h3>22.4 Os tipos de pergunta e o algoritmo de cada um</h3>
"""]
    h.append(tab(["Pergunta de gestão", "Tipo de tarefa", "Exemplos de algoritmos do livro", "Onde está explicado"],
                 [["Esta ordem de serviço é estranha?", "Detectar o atípico (sem resposta conhecida)", "Isolation Forest", "23.2"],
                  ["Este veículo vai precisar de conserto corretivo no mês que vem?", "Classificar (sim ou não, com probabilidade)", "Árvore, floresta, boosting, regressão logística, SVM", "23.3 a 23.7"],
                  ["Quanto vai custar a manutenção deste veículo?", "Prever um número", "Mesmos modelos em versão de regressão; regressão quantílica", "23.3 a 23.8"],
                  ["Quanto vamos gastar no ano que vem?", "Prever uma série no tempo", "Sazonal ingênuo, ETS, SARIMA, Prophet", "23.9"],
                  ["Por que o sistema recomendou isso?", "Explicar", "SHAP, LIME", "23.10 e 23.11"],
                  ["Que veículos levar para a oficina neste mês?", "Decidir sob limites", "Otimização (MILP), heurística gulosa", "23.12"],
                  ["Que oficinas atendem os mesmos veículos?", "Achar grupos em uma rede", "Grafos e Louvain", "23.13"],
                  ["Como usar os dados sem expor pessoas?", "Proteger", "Pseudonimização, anonimização", "23.14"]],
                 "tab pequena", "Quadro 22.1 – Da pergunta ao algoritmo"))
    h.append(f"""<h3>22.5 Medir sem se enganar</h3>
<h4>Acertar muito pode não significar nada</h4>
<p>Suponha 100 veículos, dos quais 5 vão falhar. Um “modelo” que sempre responde <em>“ninguém falha”</em> acerta {T['acc_ingenua']:.0f}% e não serve para nada, pois não encontra nenhuma das 5 falhas. Por isso se medem coisas diferentes:
a <strong>revocação</strong> (das falhas que existem, quantas o modelo achou) e a <strong>precisão</strong> (dos alertas que ele deu, quantos eram falhas de verdade). No estudo de caso acontece o inverso: cerca de 84% dos veículos-mês têm corretiva (indicador M11 da tabela oficial de resultados),
então o modelo ingênuo “todos terão” já acertaria mais de 8 em cada 10. É contra essa régua que o resultado precisa ser lido.</p>
<h4>A AUC: o sorteio de pares</h4>
<p>A <strong>ROC-AUC</strong> responde: se eu sortear um veículo que falhou e outro que não falhou, com que frequência o modelo dá risco maior ao que falhou? Vale 1 se acerta sempre, 0,5 se é um palpite. Exemplo com seis veículos inventados: três falharam (riscos 0,9, 0,7 e 0,4) e três não (0,8, 0,3 e 0,2).
Há 9 pares possíveis, e o modelo ordena certo em <strong>{T['auc_vit']} de {T['auc_pares']}</strong>: AUC = {num(T['auc'], 3)}.</p>
<h4>O erro em reais: MAE, RMSE e R²</h4>
<p>Para prever um valor em reais, o <strong>MAE</strong> é o erro médio, em reais, ignorando se foi para mais ou para menos. O <strong>RMSE</strong> também é em reais, mas pune mais os erros grandes. O <strong>R²</strong> diz que fração das diferenças entre os veículos o modelo explica: 0 é nada, 1 é tudo,
e valores negativos significam pior que chutar a média. Um bom hábito é sempre perguntar: <em>comparado com o quê?</em> A comparação mais honesta é um palpite simples, como a mediana do tipo de veículo.</p>
<div class="exemplo"><h4>Média ou mediana?</h4><p>Sete custos inventados: {', '.join(num(c, 0) for c in T['custos'])}. A <strong>média</strong> é {brl(T['media'], 0)}, puxada pelo único valor de {brl(48000, 0)}.
A <strong>mediana</strong> (o valor do meio) é {brl(T['mediana'], 0)}, e descreve melhor o custo típico. Custos de manutenção têm esse formato: muitos serviços pequenos e poucos muito caros.</p></div>
<h3>22.6 Probabilidade e calibração</h3>
<p>Quando a previsão do tempo diz “30% de chance de chuva”, espera-se que, em 100 dias com esse aviso, chova em cerca de 30. Se chover em 60, a previsão pode até <em>ordenar</em> bem os dias (os mais chuvosos recebem números mais altos), mas está <strong>mal calibrada</strong>.
Para quem usa a probabilidade em uma conta de custo, a calibração importa tanto quanto a ordem. O <strong>ECE</strong> mede essa diferença média, em pontos percentuais. O <strong>Brier</strong> mede o erro da probabilidade, e quanto menor, melhor.</p>
<h3>22.7 Incerteza: a faixa em vez do número</h3>
<p>Todo resultado vem de uma amostra de dados e mudaria um pouco com outra amostra. Para mostrar isso, usa-se um <strong>intervalo de confiança</strong>: uma faixa que provavelmente contém o valor verdadeiro. Uma técnica comum é o <strong>bootstrap</strong>:
sorteia-se, com reposição, uma nova amostra do mesmo tamanho a partir da original, calcula-se o resultado, e repete-se milhares de vezes. A faixa em que ficam 95% dos resultados é o intervalo. Exemplo inventado com dez custos: a média é {brl(T['boot'][0], 0)}, e o
bootstrap dá uma faixa de {brl(T['boot'][1], 0)} a {brl(T['boot'][2], 0)}. Regra de leitura: <em>se a faixa de uma diferença inclui o zero, a diferença pode ser acaso</em>.</p>
<h3>22.8 Significativo não é o mesmo que importante</h3>
<p>O <strong>p-valor</strong> responde a uma pergunta estreita: se nada de especial estivesse acontecendo, quão raro seria ver um resultado como este? Ao lançar uma moeda 100 vezes, ver 60 caras dá p = {num(T['p60'], 3)}, e ver 70 caras dá p = {num(T['p70'], 5)}.
Um p pequeno diz que o resultado dificilmente é acaso. Não diz que ele é grande nem útil. Com milhares de registros, até diferenças minúsculas ficam “significativas”. Por isso o estudo fixa, antes de ver os dados, um <strong>limiar de relevância prática</strong> (por exemplo, o ganho tem de ser de pelo menos 15%).</p>
<h3>22.9 Correlação não é causa</h3>
<p>Dois números que sobem juntos não provam que um causa o outro. Veículos com mais corretivas no mês anterior tendem a ter corretiva no mês seguinte, mas o modelo não diz que <em>fazer</em> uma preventiva reduz a corretiva. Para afirmar causa seria preciso um experimento com grupo de comparação, o que o estudo declara não ter feito.</p>
<h3>22.10 Glossário de bolso</h3>
""")
    h.append(tab(["Termo", "Em português simples"],
                 [["Atributo", "Uma coluna da planilha, como a idade do veículo."], ["Treino e teste", "Dados para aprender e dados guardados para a prova."], ["Overfitting", "Decorar o treino e ir mal em dados novos."],
                  ["Baseline (linha de base)", "Um palpite simples contra o qual o modelo precisa ganhar."], ["Calibração", "As probabilidades batem com o que acontece na vida."], ["Intervalo de confiança", "A faixa que provavelmente contém o valor verdadeiro."],
                  ["Contrafactual", "O que teria acontecido se a decisão fosse outra, calculado em simulação."], ["Pré-registro", "Combinar as regras do jogo antes de ver o resultado."], ["Triagem", "Separar casos para olhar de perto, sem concluir nada ainda."],
                  ["Pseudonimizar", "Trocar um nome ou placa por um código que só se reverte com um segredo."]], "tab", "Quadro 22.2 – Glossário de bolso"))
    return "".join(h)


# ───────────────────────── Capítulo 23 ─────────────────────────
def algoritmos_html() -> str:
    T = toy()
    try:
        ranking = list(csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/xai_ranking_importancia_shap.csv", encoding="utf-8")))
        top = [(r["feature_label"], float(r["importancia_relativa_pct"])) for r in ranking[:4]]
    except Exception:
        top = []
    anom = jload("dissertacao_frotas/resultados/logs/relatorio_deteccao_anomalias.json")
    ref = anom["modelo_referencia"]
    grafo = {r["metrica"]: float(r["valor"]) for r in csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/metricas_rede_grafos_oficinas.csv", encoding="utf-8"), delimiter=";")}
    cl = {m["modelo"]: m for m in jload("dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")["metricas_classificacao"]}
    rg = {m["modelo"]: m for m in jload("dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")["metricas_regressao"]}
    milp = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")
    loa = jload("resultados_loa_pca_2026/resultado_experimento.json")
    import hipoteses_oficiais as H
    V = H.V
    k = T["knap"]
    a, b = T["arvore_raiz"]
    S = []
    S.append("""<p>Este capítulo apresenta, um a um, os tipos de algoritmo usados no estudo. Cada seção segue o mesmo roteiro: a ideia em uma frase, uma analogia, o passo a passo, um exemplo com números pequenos (inventados e calculados por programa), o que aconteceu no estudo de caso,
como ler o resultado e o cuidado a tomar. Não é preciso ler na ordem; cada seção se sustenta sozinha.</p>""")
    S.append(algo("23.1 Resumos e regras simples", "Resumir os dados em poucos números e aplicar regras claras é a primeira e a mais explicável das ferramentas.",
        "É como o extrato do banco: antes de qualquer análise, o primeiro passo é saber quanto entrou, quanto saiu e quais lançamentos fogem do normal.",
        ["Contar e somar (ordens, veículos, valores).", "Resumir o custo típico pela <strong>mediana</strong> e pelos <strong>percentis</strong> (o valor abaixo do qual ficam 10%, 50% ou 90% dos casos).", "Aplicar regras escritas por pessoas, como “gasto acumulado ≥ 40% do valor de referência”."],
        f"<p>Com os sete custos do Capítulo 22, a média é {brl(T['media'], 0)} e a mediana é {brl(T['mediana'], 0)}. A regra de 40% é só uma divisão: se um veículo vale R$ 50.000 e já recebeu R$ 21.000 de manutenção, a razão é 0,42, e ele é marcado.</p>",
        "<p>A base tem 350.737 itens, 77.867 ordens e 7.580 veículos. Os custos são tão assimétricos (assimetria de 9,83) que a média engana, e a mediana de uma corretiva (R$ 1.274,60) é parecida com a de uma preventiva (R$ 1.227,13), enquanto a de veículos pesados (R$ 2.017,18) é o dobro da de leves (R$ 992,94).</p>",
        "Quando a média e a mediana divergem muito, há poucos casos muito caros, e a conversa de gestão deve ser sobre eles.", "Uma regra clara é fácil de explicar, mas só vale se o critério for o certo. Regras de outro estado, por exemplo, exigem validação local."))
    S.append(algo("23.2 Detecção de anomalias: Isolation Forest", "Encontra os casos estranhos medindo quão rápido cada um se isola do resto.",
        "É o jogo das vinte perguntas. Para descobrir uma pessoa comum em uma multidão, são necessárias muitas perguntas; para descobrir a única pessoa de fantasia, basta uma ou duas (“está de fantasia?”). Quem se isola com poucas perguntas é o estranho.",
        ["Sorteia-se um atributo (por exemplo, o custo) e um ponto de corte aleatório, e a multidão se divide em dois grupos.", "Repete-se em cada grupo até que cada caso fique sozinho; conta-se quantos cortes foram necessários.", "Faz-se isso em centenas de árvores diferentes e tira-se a média.", "Quanto menor a média de cortes, mais atípico é o caso."],
        f"<p>Dez custos inventados: nove entre R$ 900 e R$ 1.250 e um de R$ 9.800. Em uma simulação simples de 3.000 sorteios, o valor de R$ 9.800 se isola em média com <strong>{num(T['prof_outlier'], 1)} cortes</strong>, e um valor comum, como R$ 1.050, precisa de <strong>{num(T['prof_normal'], 1)} cortes</strong>. "
        f"O algoritmo real (200 árvores) marcou como anômalo: {', '.join(brl(x, 0) for x in T['iso_flag'])}.</p>",
        f"<p>O estudo usou 8 atributos por ordem de serviço (custo aprovado total, valor orçado, custo aprovado em peças e em mão de obra, quilometragem, duração do reparo, idade do veículo e número de itens) e aceitou marcar {num(ref['pct_universo_os'], 2)}% das ordens: <strong>{num(ref['total_anomalias_detectadas'], 0)} das 77.867</strong>, "
        f"que somam {brl(ref['vl_total_aprovado'], 0)} aprovados. Repetido com três sementes diferentes, o algoritmo apontou em grande parte as mesmas ordens (similaridade de Jaccard de 0,8055, ver abaixo).</p>",
        "Uma ordem marcada é uma ordem a <em>conferir</em>, não uma ordem errada.", "O estudo testou se as ordens estranhas eram as que a fiscalização cortou (glosas) e encontrou que não: elas são estranhas por outros motivos, como custo ou duração, e a glosa decorre de desconformidades formais. O detector é uma triagem; nada mais.",
        extra=f"""<div class="exemplo"><h4>Jaccard: o quanto duas listas coincidem</h4><p>Se uma execução aponta as ordens {{1, 2, 3, 4}} e outra aponta {{3, 4, 5}}, há 2 em comum entre 5 diferentes no total: Jaccard = 2/5 = <strong>{num(T['jac'], 1)}</strong>. Vale 1 quando as listas são idênticas e 0 quando não têm nada em comum.</p></div>"""))
    S.append(algo("23.3 Árvore de decisão", "Um fluxograma de perguntas de sim ou não que termina em uma previsão.",
        "É a ficha de triagem de um pronto-socorro: “tem febre? sim: tem tosse? não: ...”. Cada resposta leva a uma nova pergunta, até chegar a uma conduta.",
        ["O algoritmo testa todos os atributos e pontos de corte possíveis.", "Escolhe a pergunta que melhor separa os veículos que falharam dos que não falharam.", "Repete em cada ramo, até um limite de profundidade.", "Para um veículo novo, basta seguir as respostas até a folha."],
        f"<p>Doze veículos inventados, com idade, quilômetros (em mil) e corretivas no mês anterior. A árvore, limitada a duas perguntas, escreveu o fluxograma abaixo. A pergunta mais importante, a da raiz, foi <strong>{a.replace('_', ' ')} ≤ {num(b, 1)}</strong>. A árvore acerta {num(T['arvore_acerto'] * 100, 0)}% dos doze exemplos de treino.</p><pre class=\"code\">{e(T['arvore_txt'])}</pre>",
        f"<p>A árvore de decisão foi o modelo mais simples de classificação do estudo, com ROC-AUC de {num(cl['DecisionTree']['roc_auc'], 4)}. Serve de referência: se um modelo complexo não a superar com folga, a complexidade não se justifica.</p>",
        "Cada caminho da árvore é uma regra que um gestor consegue ler. Por isso árvores são ótimas para explicar e fracas para prever sozinhas.", "Uma árvore profunda decora o treino (overfitting). Pequenas mudanças nos dados podem mudar a árvore inteira.")) 
    S.append(algo("23.4 Floresta aleatória e Extra Trees", "Treina muitas árvores diferentes e deixa que votem.",
        "É consultar cem médicos que viram versões ligeiramente diferentes dos casos. Um pode errar, mas a maioria tende a acertar, e erros individuais se cancelam.",
        ["Cada árvore recebe uma amostra sorteada dos exemplos e, a cada pergunta, só uma parte dos atributos.", "As árvores crescem de forma independente.", "A previsão final é a votação (ou a média) de todas.", "No Extra Trees, os pontos de corte também são sorteados, o que acelera e acrescenta mais aleatoriedade."],
        "<p>Imagine 5 árvores. Para um veículo, elas dizem: sim, sim, não, sim, não. A floresta responde <strong>sim</strong>, com probabilidade de 3/5 = 0,6.</p>",
        f"<p>A floresta aleatória teve ROC-AUC de {num(cl['RandomForest']['roc_auc'], 4)} e o Extra Trees, {num(cl['ExtraTrees']['roc_auc'], 4)}, ambos melhores que a árvore única ({num(cl['DecisionTree']['roc_auc'], 4)}).</p>",
        "A votação suaviza erros individuais e costuma melhorar muito sobre uma árvore só.", "A floresta é mais difícil de explicar que uma árvore: já não há um fluxograma único para mostrar.", ))
    S.append(algo("23.5 Gradient Boosting", "Uma equipe de árvores pequenas em que cada nova árvore corrige os erros das anteriores.",
        "É um time de revisores. O primeiro dá uma estimativa; o segundo olha só onde o primeiro errou e corrige; o terceiro corrige o que sobrou. Ninguém é brilhante sozinho, mas o conjunto é preciso.",
        ["Começa-se com um palpite simples (por exemplo, a média).", "Calculam-se os <strong>erros</strong> (resíduos) de cada exemplo.", "Treina-se uma árvore pequena para prever esses erros.", "Soma-se uma fração (a <em>taxa de aprendizado</em>) da correção ao palpite.", "Repete-se dezenas ou centenas de vezes."],
        f"<p>Seis custos inventados (de R$ 100 a R$ 320) e a idade do veículo. O palpite inicial é a média, {brl(T['boost_ini'], 0)}, e o erro médio é {brl(T['boost_mae'][0], 1)}. Depois de 1, 2 e 3 rodadas de correção, o erro médio cai para <strong>{brl(T['boost_mae'][1], 1)}, {brl(T['boost_mae'][2], 1)} e {brl(T['boost_mae'][3], 1)}</strong>.</p>",
        f"<p>O <em>HistGradientBoosting</em> foi o melhor classificador: ROC-AUC de {num(cl['HistGradientBoosting']['roc_auc'], 4)} (intervalo de 95%: {e(cl['HistGradientBoosting']['ci_95_roc_auc'])}), ECE de {num(cl['HistGradientBoosting']['ece'], 4)} e Brier de {num(cl['HistGradientBoosting']['brier_score'], 4)}. "
        f"Em palavras simples: se sortearmos um veículo-mês com corretiva e outro sem, o modelo dá risco maior ao primeiro em cerca de {num(cl['HistGradientBoosting']['roc_auc'] * 100, 0)} de cada 100 sorteios, e, quando diz uma probabilidade, ela erra, em média, apenas {num(cl['HistGradientBoosting']['ece'] * 100, 1)} pontos percentuais.</p>",
        "É a escolha-padrão para tabelas de dados, e foi a de melhor desempenho do estudo.", "Mais rodadas melhoram o treino e podem piorar o teste. Por isso o estudo valida no futuro, com embargo, e não no treino."))
    S.append(algo("23.6 Regressão logística e linear", "Dá pontos a cada atributo e soma tudo em uma pontuação, que vira probabilidade.",
        "É a conta de um painel de pontos de crédito: cada característica soma ou subtrai pontos, e a soma final diz se a chance é alta ou baixa.",
        ["Multiplica-se cada atributo por um peso aprendido nos dados.", "Somam-se os resultados, mais um valor inicial.", "A soma passa por uma curva em S, que a transforma em uma probabilidade entre 0 e 1.", "Na versão linear (para prever valores em reais), a soma já é o valor previsto."],
        f"<p>Suponha pontuação = −3 + 0,4 × (corretivas no mês anterior) + 0,1 × (idade em anos). Para um veículo com 2 corretivas e 8 anos: −3 + 0,8 + 0,8 = <strong>{num(T['log_z'], 1)}</strong>, e a curva em S converte isso em <strong>{num(T['log_p'] * 100, 1)}%</strong> de chance de falha.</p>",
        f"<p>A regressão logística foi o modelo mais simples e fácil de explicar, com ROC-AUC de {num(cl['LogisticRegression']['roc_auc'], 4)}, o menor dos cinco comparados.</p>",
        "Os pesos mostram a direção de cada atributo (aumenta ou diminui o risco), o que ajuda a explicar.", "Só captura efeitos que somam em linha reta. Se o risco muda de forma brusca ou depende da combinação de atributos, falha."))
    S.append(algo("23.7 Máquinas de vetores de suporte (SVR e SVC)", "Procura a fronteira mais folgada entre dois grupos; a versão para valores (SVR) acompanha os dados com uma faixa de tolerância.",
        "É traçar uma rua entre dois bairros de modo que a rua seja a mais larga possível. Se os bairros se misturam, o algoritmo “dobra o mapa” (o <em>kernel</em> RBF) até que dê para separá-los com uma rua reta.",
        ["Cada exemplo é um ponto no espaço dos atributos.", "O algoritmo busca a fronteira com a maior folga entre os grupos.", "Com o kernel RBF, ele mede a semelhança entre pontos e permite fronteiras curvas.", "Na regressão (SVR), erros menores que uma tolerância não são punidos."],
        "<p>Sem exemplo numérico: o interessante é entender o papel. No estudo, o SVR-RBF é o <em>adversário</em> escolhido para a hipótese H2.</p>",
        f"<p>O SVR-RBF foi usado com uma subamostra de 12.000 exemplos, porque o custo de cálculo cresce rápido. Na regressão de custos, os ensembles erraram {V['h2_dif_mae_svr']} a mais que ele (intervalo de 95%: {V['h2_ic_mae_svr']}); na classificação, os ensembles foram melhores que o SVC, com diferença de {V['h2_dif_auc_svc']} na AUC.</p>",
        "A comparação com um modelo de família diferente serve para testar se a escolha do ensemble foi uma boa aposta.", "É mais lento em bases grandes, e seus resultados dependem de ajustes finos."))
    S.append(algo("23.8 Regressão quantílica", "Em vez de prever um número, prevê uma faixa: o que é provável no caso baixo, no típico e no alto.",
        "É a previsão do tempo que diz “máxima entre 24 e 31 graus”, e não apenas “28”. Para quem planeja, a faixa vale mais.",
        ["Escolhem-se os percentis de interesse (por exemplo, 10, 50 e 90).", "O modelo é ajustado para que, nos dados, cerca de 10% dos casos fiquem abaixo da primeira linha, 50% abaixo da segunda e 90% abaixo da terceira.", "O resultado é uma faixa de custo por veículo ou por classe."],
        f"<p>Vinte e um custos inventados. Os percentis 10, 50 e 90 são <strong>{brl(T['q'][0], 0)}, {brl(T['q'][1], 0)} e {brl(T['q'][2], 0)}</strong>: metade dos casos custa até {brl(T['q'][1], 0)}, mas 1 em cada 10 passa de {brl(T['q'][2], 0)}.</p>",
        "<p>O estudo ajustou a regressão quantílica (<em>QuantReg</em>) e uma versão com Gradient Boosting para os percentis 10, 25, 50, 75 e 90, e conferiu se a cobertura observada batia com a esperada.</p>",
        "Se a faixa de 10% a 90% é larga, a mensagem é de incerteza: o orçamento precisa de folga.", "Faixas estreitas demais, que não cobrem o que dizem cobrir, dão falsa segurança. Por isso confere-se a cobertura."))
    S.append(algo("23.9 Previsão de séries no tempo", "Usa o histórico mês a mês para projetar os próximos meses, respeitando tendência e estações do ano.",
        "É prever o consumo de energia da casa: sobe no verão, desce no inverno, e vem crescendo ano a ano porque a família aumentou.",
        ["Separa-se o histórico em <strong>tendência</strong> (o nível geral), <strong>sazonalidade</strong> (o padrão que se repete a cada ano) e o que sobra (ruído).", "Cada método faz isso de um jeito: o <em>sazonal ingênuo</em> repete o mesmo mês do ano anterior com um fator de crescimento; o <em>ETS</em> faz médias que dão mais peso ao recente; o <em>SARIMA</em> usa as relações entre meses; o <em>Prophet</em> soma tendência, estações e feriados.", "Escolhe-se o método que errou menos <strong>fora da amostra</strong>, e não o que parece melhor no gráfico."],
        f"<p>Gastos mensais inventados (em R$ mil) em dois anos. O segundo ano é {num((T['cresc'] - 1) * 100, 1)}% maior que o primeiro. Pelo método sazonal ingênuo com crescimento, os três primeiros meses do terceiro ano são "
        f"<strong>{', '.join(num(x, 1) for x in T['prev3'])}</strong>, ou seja, o mesmo mês do ano anterior ({', '.join(num(x, 0) for x in T['a2_3'])}) vezes {num(T['cresc'], 3)}.</p>",
        f"<p>O experimento de orçamento treinou os modelos com dados até 2023 e até 2024, previu o ano seguinte e comparou com o realizado. O erro médio no total foi de {num(loa['erro_medio_abs_total']['SARIMA (log)'] * 100)}% para o SARIMA, {num(loa['erro_medio_abs_total']['SNg (sazonal ingênuo com crescimento)'] * 100)}% para o sazonal ingênuo e {num(loa['erro_medio_abs_total']['ETS amortecido (log)'] * 100)}% para o ETS. "
        f"O SARIMA foi o escolhido e previu {brl(loa['total_2026'] / 1e6, 2)} milhões para 2026.</p>",
        "A previsão é uma faixa: o intervalo de 80% do SARIMA para 2026 vai de "
        f"{brl(loa['incerteza_2026']['SARIMA (log)']['10'] / 1e6, 2)} a {brl(loa['incerteza_2026']['SARIMA (log)']['90'] / 1e6, 2)} milhões.", "Previsões longas viram ordem de grandeza. Um bom ajuste ao passado não garante bom desempenho no futuro."))
    sh = T["shap"]
    S.append(algo("23.10 SHAP: quem contribuiu quanto", "Reparte a previsão do modelo entre os atributos, de modo justo e somando exatamente o total.",
        "É dividir a conta do táxi entre amigos que dividiram a corrida, levando em conta o trecho de cada um. A divisão justa olha todas as combinações possíveis de quem entrou e saiu do carro.",
        ["Parte-se do risco médio do modelo (o valor base).", "Para cada atributo, calcula-se quanto ele muda a previsão ao entrar em cada combinação possível dos demais.", "A média ponderada dessas mudanças é a contribuição do atributo (o <em>valor de Shapley</em>).", "A soma das contribuições mais o valor base é exatamente a previsão."],
        f"<p>Um modelo inventado dá risco-base de {T['shap_base']:.0f}. A idade avançada soma 15, a corretiva recente soma 25, o quilômetro alto soma 5, e a combinação de idade e corretiva soma mais 10. O risco total do veículo é <strong>{T['shap_total']:.0f}</strong>. "
        f"A repartição de Shapley, calculada pelo programa, é: idade <strong>{sh['idade']:.1f}</strong>, corretiva <strong>{sh['corretiva']:.1f}</strong>, quilômetro <strong>{sh['km']:.1f}</strong>. A soma é {sum(sh.values()):.1f}, igual a {T['shap_total']:.0f} − {T['shap_base']:.0f}. O bônus de 10 da combinação foi dividido ao meio entre idade e corretiva.</p>",
        "<p>No modelo de risco do estudo, o que mais pesou foi, em ordem: " + "; ".join(f"{e(n)} ({num(p, 1)}% da importância)" for n, p in top) + f". A estabilidade do SHAP entre modelos retreinados foi de {V['h4_shap_estab']} (1 é o máximo).</p>",
        "Atributos com contribuição grande para cima empurram o risco para cima, e vice-versa. A explicação vale para <em>este</em> modelo.", "SHAP explica o modelo, e não o mundo. Dizer que “corretivas no mês anterior” pesam na previsão não é dizer que elas causam a falha."))
    S.append(algo("23.11 LIME: uma lupa sobre um caso", "Ajusta uma reta simples apenas ao redor de um caso, para dizer quais atributos pesam ali.",
        "É a lupa sobre um pedaço de mapa: perto de um ponto, a Terra parece plana, e uma reta descreve bem o terreno. Longe, a curva aparece e a reta mente.",
        ["Escolhe-se um caso a explicar.", "Criam-se variações aleatórias em torno dele e pergunta-se ao modelo o que ele diria para cada uma.", "Ajusta-se uma reta (modelo linear) a essas respostas, dando mais peso às variações próximas.", "Os pesos da reta são a explicação. O <strong>R² local</strong> mede o quanto a reta imita o modelo ali."],
        f"<p>Considere uma curva ondulada, f(x) = sen(x), observada no ponto x = 3. Em uma vizinhança estreita (±0,3), a reta tem inclinação {num(T['lime_estreita'][0], 2)} e R² = <strong>{num(T['lime_estreita'][1], 3)}</strong>: a lupa é fiel. Em uma vizinhança larga (±3), a inclinação é {num(T['lime_larga'][0], 2)} e o R² cai para <strong>{num(T['lime_larga'][1], 3)}</strong>: a reta já não representa a curva.</p>",
        f"<p>Em 25 casos de maior risco, o R² local médio do LIME foi de apenas <strong>{V['h4_lime_r2']}</strong> (o critério era 0,50 ou mais). A explicação do LIME se repetiu entre sementes (estabilidade {V['h4_lime_estab']}), mas repetir não é ser fiel: o LIME deu sempre a mesma resposta, e ela não imitava bem o modelo.</p>",
        "Só use a explicação do LIME junto com o seu R² local. Um R² baixo significa que a explicação descreve mal o comportamento do modelo.", "O LIME depende do tamanho da vizinhança e do sorteio das variações. Dois analistas podem obter explicações diferentes."))
    k = T["knap"]
    S.append(algo("23.12 Otimização (MILP) e heurística gulosa", "Escolhe a melhor combinação de ações dentro de limites, em vez de prever o que vai acontecer.",
        "É o orçamento de uma reforma: há uma lista de obras, cada uma custa e traz um benefício, e o dinheiro é limitado. O problema é escolher a combinação que traga mais benefício sem estourar o caixa, com algumas obras (as de segurança) obrigatórias.",
        ["Define-se, para cada veículo e mês, uma decisão de sim ou não (fazer a preventiva ou não).", "Define-se o que se quer maximizar ou minimizar: o custo total esperado, somando a preventiva e o risco de falha evitado.", "Escrevem-se as <strong>restrições</strong>: o teto de orçamento, a capacidade das oficinas e as manutenções obrigatórias.", "Um programa (<em>solver</em>) procura a combinação ótima.", "Compara-se com a <strong>heurística gulosa</strong>, que escolhe o que tem melhor razão benefício/custo até acabar o dinheiro, e com a <strong>relaxação linear</strong>, que permite escolher frações de obras para obter um limite superior."],
        f"<p>Três obras inventadas, com (custo, benefício): (6, 7), (5, 5) e (5, 5), e orçamento de 10. A heurística gulosa pega primeiro a obra de melhor razão (6, 7), e já não cabe mais nada: benefício <strong>{k['guloso']}</strong>. A combinação ótima é pegar as duas obras de 5: benefício <strong>{k['otimo']}</strong>. "
        f"A relaxação linear, que permite frações, chega a {num(k['lp'], 1)}. A diferença entre o limite fracionário e o ótimo inteiro ({num(k['lp'], 1)} contra {k['otimo']}) é o <strong>gap de integralidade</strong>: quanto menor, mais “justa” é a formulação.</p>",
        f"<p>A instância de referência tem 2.000 veículos reais sorteados e 36 meses. O custo da política otimizada é {V['h3_milp']}; o da prática reconstruída (só as obrigatórias) é {V['h3_bl0']}; a economia é de {V['h3_economia_brl']} ({V['h3_economia_pct']}). A heurística gulosa chega a {V['h3_vs_heur_brl']} do ótimo, e o gap de integralidade é de {V['h3_gap_rel']}.</p>",
        "A economia é o que a política <em>teria</em> poupado sob premissas simuladas, e não dinheiro economizado.", "Nesta instância, custos e probabilidades de falha são gerados por fórmulas. O modelo é um instrumento para decidir melhor; só um piloto real mostraria a economia verdadeira."))
    S.append(algo("23.13 Grafos e comunidades (Louvain)", "Representa as relações entre veículos e oficinas como uma rede e procura grupos que se conhecem mais entre si.",
        "É o mapa de amizades de uma festa: mesmo sem ouvir as conversas, dá para ver quem forma rodinhas. Duas oficinas “são amigas” se atenderam os mesmos veículos.",
        ["Cada veículo e cada oficina é um <strong>nó</strong>; uma <strong>aresta</strong> liga o veículo às oficinas que o atenderam.", "Projeta-se a rede só sobre as oficinas: duas oficinas se ligam se atenderam pelo menos dois veículos em comum.", "O algoritmo de Louvain agrupa os nós de modo a maximizar a <strong>modularidade</strong>, uma nota de 0 a 1 que mede o quanto as ligações se concentram dentro dos grupos.", "Para saber se os grupos são reais, compara-se com redes aleatórias de mesmo grau."],
        f"<p>Seis oficinas inventadas formam dois triângulos (A–B–C e D–E–F) ligados por uma única aresta (C–D). O Louvain acha <strong>{len(T['louv'])} comunidades</strong>: {'; '.join('{' + ', '.join(c) + '}' for c in T['louv'])}, com modularidade {num(T['louv_q'], 3)}. "
        f"Para a projeção: com quatro veículos e três oficinas, as ligações por veículos em comum são X–Y: {T['proj'][('X','Y')]}, Y–Z: {T['proj'][('Y','Z')]}, X–Z: {T['proj'][('X','Z')]}; só as de peso 2 ou mais viram aresta.</p>",
        f"<p>A rede de oficinas do estudo tem {num(grafo['Nós de Oficinas (Grafo Monopartito)'], 0)} nós e {num(grafo['Arestas de Compartilhamento Veicular'], 0)} ligações, e o Louvain encontrou {num(grafo['Total de Comunidades Identificadas'], 0)} comunidades, com modularidade {num(grafo['Modularidade de Louvain Q'], 4)}.</p>",
        "Uma modularidade alta indica que o mercado de oficinas se organiza em grupos, o que pode orientar onde fiscalizar.", "Estar na mesma comunidade não é conluio: oficinas próximas, na mesma região, atendem os mesmos veículos. A comunidade é uma pista, e não uma acusação."))
    S.append(algo("23.14 Privacidade: pseudonimização e anonimização", "Troca nomes e placas por códigos para que os dados possam ser analisados sem expor ninguém.",
        "É o crachá com número em vez de nome em um evento: dá para saber que o “participante 482” esteve em três salas, sem saber quem é, e só quem tem a lista guardada a sete chaves consegue reverter.",
        ["Para cada identificador (placa, oficina), calcula-se um código com uma função matemática de mão única (<strong>HMAC-SHA-256</strong>) e um <strong>segredo</strong> guardado localmente.", "O mesmo identificador sempre gera o mesmo código, o que permite ligar registros; outro segredo gera códigos diferentes.", "Em textos livres, um modelo treinado para reconhecer nomes e documentos em texto (Presidio e spaCy) encobre os dados pessoais."],
        f"<p>Placa inventada ABC1D23 com o segredo fictício “segredo-exemplo”: código <strong>{T['hmac']['a']}…</strong>. Repetindo: <strong>{T['hmac']['b']}…</strong> (igual). Com outro segredo: <strong>{T['hmac']['c']}…</strong>. Mudando um só caractere da placa: <strong>{T['hmac']['d']}…</strong>. Sem o segredo, não há como voltar ao ABC1D23.</p>",
        "<p>As placas e as oficinas do estudo foram pseudonimizadas antes da análise de grafos; placas, nomes, CPF/CNPJ e observações livres não entram no banco de grafos.</p>",
        "A pseudonimização protege porque o segredo fica fora do repositório.", "Se o segredo vazar ou for curto demais, o código pode ser revertido por tentativa. E uma combinação rara de atributos (família, órgão, idade) pode identificar um veículo mesmo sem placa."))
    S.append(algo("23.15 Testes estatísticos usados", "Dão uma régua para dizer se uma diferença é maior que o acaso.",
        "É o juiz de uma disputa por pontos: mesmo que um time ganhe de 2 a 1, o juiz pergunta se o placar prova que ele é melhor ou se foi sorte de um dia.",
        ["<strong>Teste de normalidade</strong> (Shapiro–Wilk, Lilliefors): pergunta se os dados têm o formato de sino. Os custos não têm.", "<strong>Wilcoxon e Mann–Whitney</strong>: comparam dois grupos pelas posições dos valores, sem supor formato de sino.", "<strong>DeLong</strong>: compara duas AUC no mesmo conjunto de dados.", "<strong>Correção de Holm</strong>: ajusta os p-valores quando muitas comparações são feitas, para não “encontrar” diferenças por sorte.", "<strong>Bootstrap</strong>: dá a faixa de incerteza (ver Capítulo 22)."],
        f"<p>Com 100 lançamentos de moeda, 60 caras dão p = {num(T['p60'], 3)} (pode ser acaso) e 70 caras dão p = {num(T['p70'], 5)} (muito improvável por acaso).</p>",
        f"<p>Em uma amostra de 5.000 custos, o teste Shapiro–Wilk deu W = 0,5563 (W = 1 seria um sino perfeito) e rejeitou a normalidade. Por isso o estudo usa medianas e testes por posição.</p>",
        "O p-valor pequeno diz que a diferença provavelmente não é acaso; o tamanho da diferença é outra pergunta.", "Em amostras grandes, tudo fica significativo. Sempre olhe o tamanho do efeito e o intervalo."))
    return "".join(S)


# ───────────────────────── Capítulo 24 ─────────────────────────
def resultados_html() -> str:
    import hipoteses_oficiais as H
    V = H.V
    aud = jload("dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.json")
    f, g = aud["auditoria_financeira"], aud["granularidade"]
    cl = {m["modelo"]: m for m in jload("dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")["metricas_classificacao"]}
    rg = {m["modelo"]: m for m in jload("dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json")["metricas_regressao"]}
    anom = jload("dissertacao_frotas/resultados/logs/relatorio_deteccao_anomalias.json")
    ref, cf = anom["modelo_referencia"], anom["concordancia_fiscal"]
    mw = {r["comparacao"]: r for r in csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/comparacao_nao_parametrica_mannwhitney.csv", encoding="utf-8"), delimiter=";")}
    grafo = {r["metrica"]: float(r["valor"]) for r in csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/metricas_rede_grafos_oficinas.csv", encoding="utf-8"), delimiter=";")}
    milp = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")
    loa = jload("resultados_loa_pca_2026/resultado_experimento.json")
    rob = jload("resultados_robustez_100/resultado_robustez.json")
    hgb = rob["niveis"]["1000"]["matriz_desempenho"]["cls"]["HistGradientBoosting"]["roc_auc"]
    ctrl = rob["controle_r0"]
    p1 = e(H.H["P1"]["evidencia"])
    corr, prev = mw["Corretiva vs Preventiva (Custo Aprovado)"], None
    pes = mw["Pesados vs Leves (Custo Aprovado)"]
    hb, bl = rg["HistGradientBoosting"], rg["Baseline Mediana"]
    h = ["""<p>Este capítulo conta o que o estudo encontrou, sem fórmulas e sem pressa, e diz com franqueza o que cada resultado permite concluir e o que não permite. Para cada tema há quatro movimentos: o que se perguntou, o que se encontrou, o que isso quer dizer na prática e o que
<em>não</em> se pode concluir. No fim, há uma reflexão sobre os resultados que decepcionaram.</p>
<h3>24.1 Cinco perguntas para ler qualquer resultado</h3><ol>
<li><strong>De onde vêm os dados?</strong> São reais, completos, de que período?</li>
<li><strong>Comparado com o quê?</strong> Um número só tem sentido ao lado de um palpite simples.</li>
<li><strong>Quão incerto é?</strong> Há uma faixa? Ela inclui o zero?</li>
<li><strong>Vale na prática?</strong> A diferença é grande o bastante para mudar uma decisão?</li>
<li><strong>Quem decide, e com que registro?</strong> O resultado apoia uma pessoa ou a substitui?</li></ol>
<h3>24.2 Quadro-resumo em linguagem simples</h3>"""]
    linhas = [
        ["Os dados", f"{num(g['total_registros_itens_logicos'], 0)} itens, {num(g['total_ordens_servico_unicas'], 0)} ordens, {num(g['total_veiculos_unicos'], 0)} veículos; {brl(f['total_aprovado_bruto_itens'], 0)} aprovados.", "Uma base real e completa do período, não uma amostra.", "Que os dados sejam perfeitos: há hodômetros com regressão e status ambíguos."],
        ["Os custos são “normais”?", f"Não: {p1}.", "Poucos serviços muito caros puxam a média; a mediana descreve o típico.", "Que a média sirva para planejar."],
        ["Que ordens são estranhas?", f"{num(ref['total_anomalias_detectadas'], 0)} ordens (0,85%), com estabilidade 0,8055.", "O detector aponta quase as mesmas ordens ao mudar o sorteio.", "Que sejam irregulares, ou que coincidam com as glosas."],
        ["Quem terá corretiva no mês seguinte?", f"ROC-AUC {num(cl['HistGradientBoosting']['roc_auc'], 4)}; ECE {num(cl['HistGradientBoosting']['ece'], 4)}.", "O modelo ordena bem o risco e acerta a probabilidade com erro de cerca de 2 pontos percentuais.", "Que antecipar a preventiva reduza a corretiva."],
        ["Quanto custará a manutenção do veículo no mês?", f"Erro médio de {brl(hb['mae_reais'])} contra {brl(bl['mae_reais'])} do palpite pela mediana; RMSE {brl(hb['rmse_reais'], 0)} contra {brl(bl['rmse_reais'], 0)}.", "O modelo não é melhor que a mediana no erro médio, mas erra menos nos casos extremos.", "Que dê para orçar por veículo com precisão."],
        ["H1: os dados de patrimônio ajudam?", f"MAE de {V['h1_mae_m']} para {V['h1_mae_mp']} (ganho de {V['h1_ganho_mae']}, faixa {V['h1_ic_mae']}); AUC {V['h1_dif_roc']} (faixa {V['h1_ic_roc']}).", "Ajudam um pouco a ordenar o risco e quase nada em reais.", "Que justifiquem integrar as bases por si só (meta de 15% não atingida)."],
        ["H2: os ensembles bastam?", f"Erram {V['h2_dif_mae_svr']} a mais que o SVR (faixa {V['h2_ic_mae_svr']}) em custo; superam o SVC em AUC ({V['h2_dif_auc_svc']}).", "Depende da tarefa: bons para risco, não para custo.", "Que um modelo sirva para tudo."],
        ["H3: a otimização reduz custo?", f"{V['h3_economia_pct']} sobre a prática reconstruída ({V['h3_economia_brl']}); a heurística gulosa fica a {V['h3_vs_heur_brl']} do ótimo.", "Decidir por risco e custo vale mais que o refinamento da conta.", "Que a economia seja real: é simulada."],
        ["H4: as explicações são confiáveis?", f"SHAP estável ({V['h4_shap_estab']}); LIME com R² local de {V['h4_lime_r2']}; concordância entre os dois de {V['h4_spearman']} (Spearman) e {V['h4_jaccard']} (Jaccard).", "O SHAP é confiável; o LIME descreve mal o modelo e os dois discordam.", "Que dê para trocar um método pelo outro."],
        ["A rede de oficinas", f"{num(grafo['Nós de Oficinas (Grafo Monopartito)'], 0)} oficinas, {num(grafo['Total de Comunidades Identificadas'], 0)} comunidades, modularidade {num(grafo['Modularidade de Louvain Q'], 2)}.", "O mercado forma grupos regionais ou de atendimento.", "Que haja conluio."],
        ["O orçamento", f"Erro de {num(loa['erro_medio_abs_total']['SARIMA (log)'] * 100)}% no total; 2026: {brl(loa['total_2026'] / 1e6, 2)} milhões.", "Dá para propor o orçamento com um erro conhecido.", "Que 2026 caia exatamente nesse valor."],
        ["Os resultados se repetem?", f"1.000 repetições: ROC-AUC média de {num(hgb['media'], 4)} (desvio de {num(hgb['dp'], 4)}); {ctrl['aprovadas']} de {ctrl['verificacoes']} conferências do controle aprovadas.", "O desempenho é estável e reprodutível.", "Que valha em outra frota."]]
    h.append(tab(["Tema", "O que se encontrou", "Em português simples", "O que não se pode concluir"], linhas, "tab pequena", "Quadro 24.1 – Os resultados do estudo, lidos sem fórmulas"))
    h.append(f"""<h3>24.3 Discussão, tema por tema</h3>
<h4>Os dados: uma base grande, com defeitos conhecidos</h4>
<p>O estudo trabalha com todas as ordens de serviço do período, e não com uma amostra. Isso é uma força: não há dúvida sobre se um sorteio de casos distorceu o quadro. O valor orçado pelas oficinas foi de {brl(f['total_orcado_bruto_itens'], 0)}, e o aprovado, {brl(f['total_aprovado_bruto_itens'], 0)};
a diferença de {brl(f['total_glosas_fiscalizacao'], 0)} ({num(f['taxa_glosa_percentual'], 1)}% do orçado) reúne glosas e correções. Os dados também têm defeitos: aprovações registradas antes da entrada do veículo, quilometragens que diminuem entre ordens e itens sem código de tipo.
O que isso quer dizer: toda conclusão depende de uma limpeza, e cada limpeza foi registrada.</p>
<h4>Custos de cauda longa</h4>
<p>Na média, uma preventiva custa quase o mesmo que uma corretiva (medianas de {brl(float(corr['mediana_2']), 2)} e {brl(float(corr['mediana_1']), 2)}), mas a diferença entre veículos pesados e leves é grande ({brl(float(pes['mediana_1']), 2)} contra {brl(float(pes['mediana_2']), 2)}). A lição prática: antes de comparar custos, separe por tipo de veículo.
A premissa de que os custos não são “normais” foi confirmada ({p1}), e por isso o estudo usa medianas, testes por posição e faixas, e não médias.</p>
<h4>Anomalias: um bom detetive, mas não um juiz</h4>
<p>O detector aponta {num(ref['total_anomalias_detectadas'], 0)} ordens que, somadas, têm {brl(ref['vl_total_aprovado'], 0)} aprovados. A estabilidade entre sorteios é boa (0,8055). Uma esperança natural era que as ordens estranhas fossem as que a fiscalização cortou. O teste mostrou o contrário: as ordens com glosa têm escores menos atípicos que as demais
(estatística t = {num(cf['t_statistic'], 2)}, e teste unilateral com p = {num(cf['mann_whitney_p'], 2)}). A explicação é que o detector enxerga o <em>incomum</em> (custo, duração, quilometragem), enquanto a glosa nasce de falhas <em>formais</em>, como item fora do contrato ou preço acima da tabela. São dois olhares diferentes, e o detector não substitui a fiscalização.</p>
<h4>Risco de corretiva: bom para ordenar, cuidado com a régua</h4>
<p>A ROC-AUC de {num(cl['HistGradientBoosting']['roc_auc'], 4)} diz que, em cerca de 87 de cada 100 sorteios de um veículo-mês com corretiva e outro sem, o modelo acerta quem tem maior risco. O ECE de {num(cl['HistGradientBoosting']['ece'], 4)} diz que as probabilidades erram, em média, menos de 2 pontos percentuais.
Mas é preciso lembrar da régua: cerca de 84% dos veículos-mês têm corretiva, de modo que um palpite “todos terão” já acertaria mais de 8 em 10. O ganho do modelo está em <em>ordenar</em> quem está mais ou menos exposto, e não em prever algo raro.</p>
<h4>Custo do mês: o modelo perde da mediana no erro médio</h4>
<p>Este é um dos resultados mais honestos do estudo. Prever o custo mensal de um veículo é difícil. O melhor modelo erra, em média, {brl(hb['mae_reais'])}, e simplesmente chutar a mediana do tipo de veículo erra {brl(bl['mae_reais'])}: o modelo é {num(abs(hb['reducao_mae_pct']), 1)}% <em>pior</em> no erro médio.
No erro que pune mais os casos extremos (RMSE), ele é melhor ({brl(hb['rmse_reais'], 0)} contra {brl(bl['rmse_reais'], 0)}), e o R² de {num(hb['r2_score'], 2)} diz que explica cerca de 12% das diferenças entre os veículos. Na prática: o modelo ajuda a achar os casos muito caros, mas não serve para fixar o orçamento de cada veículo.
Para o orçamento total do ano, a previsão de série (SARIMA) é a ferramenta mais adequada.</p>
<h4>H1 e H2: nem tudo que se agrega ou se complica melhora</h4>
<p>Juntar os dados de patrimônio (valor do bem, ano) melhorou um pouco a ordenação do risco ({V['h1_dif_roc']} de AUC, com a faixa {V['h1_ic_roc']} longe do zero) e quase nada o erro em reais ({V['h1_delta_mae']} por veículo-mês, ou {V['h1_ganho_mae']}, com a faixa {V['h1_ic_mae']} incluindo o zero). A meta era 15%. Resultado: a hipótese ficou <strong>parcialmente sustentada</strong>.
Na hipótese H2, os modelos de árvores em conjunto ganharam do SVC na classificação, mas perderam {V['h2_dif_mae_svr']} para o SVR na regressão. Conclusão: não existe um modelo “melhor para tudo”, e a escolha depende da pergunta. A hipótese ficou <strong>não sustentada</strong>.</p>
<h4>H3: o ganho está em decidir por risco e custo</h4>
<p>A política otimizada custa {V['h3_economia_pct']} menos que a prática reconstruída. Mas uma regra simples (a heurística gulosa) chega a {V['h3_vs_heur_brl']} do ótimo, o que diz que quase todo o ganho vem de <em>decidir por risco e custo</em>, e não de resolver a conta com requinte matemático. Como a instância é simulada, a economia é um indício, e a hipótese ficou <strong>sustentada</strong> apenas sob essas premissas.</p>
<h4>H4: o SHAP convence; o LIME, não</h4>
<p>O SHAP deu a mesma resposta ao retreinar o modelo (estabilidade {V['h4_shap_estab']}). O LIME deu respostas repetíveis (estabilidade {V['h4_lime_estab']}), mas com R² local de {V['h4_lime_r2']}, bem abaixo dos 0,50 esperados: a explicação é estável e pouco fiel. E os dois discordam (concordância {V['h4_spearman']} em Spearman e {V['h4_jaccard']} em Jaccard, contra a meta de 0,85).
O que isso quer dizer para o gestor: para justificar uma recomendação, use o SHAP; o LIME, sozinho, não basta. A hipótese ficou <strong>não sustentada</strong>.</p>
<h4>Oficinas: a rede tem grupos</h4>
<p>A rede de {num(grafo['Nós de Oficinas (Grafo Monopartito)'], 0)} oficinas se organiza em {num(grafo['Total de Comunidades Identificadas'], 0)} comunidades, com modularidade {num(grafo['Modularidade de Louvain Q'], 2)}, valor considerado alto. Em português simples: as oficinas tendem a atender conjuntos próprios de veículos. Isso ajuda a planejar a fiscalização por grupo. Não indica irregularidade.</p>
<h4>Orçamento: uma faixa, e não um número</h4>
<p>O SARIMA errou, em média, {num(loa['erro_medio_abs_total']['SARIMA (log)'] * 100)}% no total anual nos dois testes retrospectivos, bem menos que o ETS ({num(loa['erro_medio_abs_total']['ETS amortecido (log)'] * 100)}%). A previsão de {brl(loa['total_2026'] / 1e6, 2)} milhões para 2026 tem faixa de 80% de {brl(loa['incerteza_2026']['SARIMA (log)']['10'] / 1e6, 2)} a {brl(loa['incerteza_2026']['SARIMA (log)']['90'] / 1e6, 2)} milhões. Uma boa prática de orçamento é propor o valor central e reservar parte da faixa como margem.</p>
<h4>Robustez: o resultado não é sorte</h4>
<p>Repetir o experimento 1.000 vezes com reamostragem mostrou que o desempenho do melhor classificador quase não muda (ROC-AUC média de {num(hgb['media'], 4)} e desvio de {num(hgb['dp'], 4)}). A repetição de controle, que usa a configuração oficial, reproduziu {ctrl['aprovadas']} de {ctrl['verificacoes']} números das etapas anteriores.</p>
<h3>24.4 Os resultados que decepcionaram, e por que isso ajuda</h3>
<p>Duas hipóteses não foram sustentadas (H2 e H4) e uma foi só parcialmente sustentada (H1). O modelo de custo mensal perdeu da mediana no erro médio. O detector de anomalias não prevê as glosas. Poderia parecer um fracasso. Não é, por quatro razões:</p>
<ul>
<li><strong>Evita compras erradas.</strong> Saber que o LIME é pouco fiel impede que ele seja usado como justificativa em uma auditoria.</li>
<li><strong>Dá a régua certa.</strong> Saber que o modelo de custo não bate a mediana evita que alguém use o número por veículo para negar ou conceder verba.</li>
<li><strong>Foi combinado antes.</strong> Os limiares foram fixados antes de ver os dados, então ninguém ajustou a régua para parecer bem.</li>
<li><strong>Aponta o próximo passo.</strong> O resultado negativo do custo mensal sugere concentrar a previsão no total e em faixas; o do LIME sugere medir sempre a fidelidade.</li></ul>
<h3>24.5 O que um gestor pode levar para a segunda-feira</h3><ol>
<li><strong>Use o risco para priorizar, não para decidir sozinho.</strong> A ordenação é boa; a decisão continua sendo da pessoa responsável.</li>
<li><strong>Use o orçamento por faixa.</strong> O total anual é previsível com erro de cerca de 7%; o valor por veículo, não.</li>
<li><strong>Trate a anomalia como convite à conferência.</strong> Ela aponta o incomum, e quem decide se há irregularidade é a fiscalização, com contraditório.</li>
<li><strong>Peça sempre a explicação, e a medida da explicação.</strong> Prefira o SHAP; desconfie de explicações sem fidelidade medida.</li>
<li><strong>Rotule o que é simulado.</strong> A economia do estudo é um indício; confirme em um piloto com grupo de comparação.</li></ol>
<h3>24.6 Exercícios</h3><ol>
<li>Por que 95% de acerto pode ser um péssimo resultado? Dê um exemplo com os números de veículos que falham.</li>
<li>O que significa o intervalo de ganho do H1 incluir o zero?</li>
<li>Por que o modelo de custo mensal ajuda a achar casos extremos mesmo perdendo da mediana no erro médio?</li>
<li>Explique, com suas palavras, a diferença entre um explicador estável e um explicador fiel.</li>
<li>Em que sentido a economia de {V['h3_economia_pct']} é “contrafactual”?</li></ol>""")
    return "".join(h)


CAP_D = [
    dict(id="c22", parte="VIII", titulo="Fundamentos para o leitor leigo", figs=r"^$", html=fundamentos_html,
         scripts=["dissertacao_frotas/src/04_modelos_preditivos.py"], perguntas=["Por que a prova do modelo precisa vir depois do treino?", "Por que acertar 95% pode não significar nada?", "Qual a diferença entre um resultado significativo e um resultado importante?"]),
    dict(id="c23", parte="VIII", titulo="Os algoritmos, um a um", figs=r"iforest|isolation|roc|calibra|xai|lime|shap|milp|grafo|prophet|quantil", html=algoritmos_html,
         scripts=["dissertacao_frotas/src/05_deteccao_anomalias.py", "dissertacao_frotas/src/04_modelos_preditivos.py", "dissertacao_frotas/src/07_explicabilidade_xai.py", "dissertacao_frotas/src/08_otimizacao_milp.py", "dissertacao_frotas/src/06_teoria_grafos.py"],
         perguntas=["Que algoritmo do estudo é, na prática, um fluxograma de perguntas?", "Por que o LIME pode ser estável e, ainda assim, pouco fiel?", "O que o gap de integralidade mede?"]),
    dict(id="c24", parte="VIII", titulo="O que os resultados dizem, em linguagem simples", figs=r"matriz_desempenho|convergencia|distribuicoes_hipoteses|regressao_previsto|calibracao_prob", html=resultados_html,
         scripts=["docs/hipoteses/resumo_hipoteses.md", "docs/hipoteses/desvios_do_protocolo.md", "scripts/hipoteses_oficiais.py"],
         perguntas=["Por que o modelo de custo mensal perde para a mediana no erro médio e mesmo assim é útil?", "Que decisão prática o resultado de H4 apoia?", "Que parte da economia do MILP é simulada?"]),
]
