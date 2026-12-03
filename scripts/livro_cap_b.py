# -*- coding: utf-8 -*-
"""Capítulos 8 a 15: métodos analíticos aplicados à gestão de frotas."""

CAPITULOS_B = []


def cap(**kw):
    CAPITULOS_B.append(kw)


cap(id="c08", parte="III", titulo="Estatística descritiva e dados não normais", figs=r"distribuicao_custo|pareto|dispersao_km|correlacao|boxplot|percentual_descontos|sazonalidade_mensal",
    scripts=["dissertacao_frotas/src/03_analise_descritiva.py", "scripts/executar_metodologias_nao_parametricas.py", "scripts/pipeline_metodologico_estatistico.py"],
    perguntas=["Por que média e desvio-padrão enganam em custos com cauda pesada?",
               "Quando Spearman supera Pearson, o que isso sugere?",
               "O que a curva de Pareto mostra sobre concentração de gasto?"],
    html="""
<p>Estatística descritiva resume um conjunto de dados em poucos números. Em frotas, o primeiro cuidado é verificar o <em>formato</em> da
distribuição, porque ele decide quais resumos e quais testes fazem sentido.</p>

<h3>8.1 Custos têm cauda pesada</h3>
<p>Poucas intervenções muito caras (motor, câmbio, sinistro) coexistem com muitas pequenas. A distribuição fica assimétrica à
direita, com média bem acima da mediana. Nesse cenário, a média é puxada pelos extremos e o desvio-padrão perde o sentido
usual. Resumos robustos são a mediana, os quartis e os percentis 90 e 95.</p>
<p>Duas medidas quantificam o formato. A <strong>assimetria</strong> (<em>skewness</em>) é zero em uma distribuição simétrica e positiva quando a
cauda direita é longa. A <strong>curtose</strong> mede o peso das caudas; valores muito acima de 3 indicam extremos frequentes
(na forma de excesso de curtose, acima de 0).</p>

<h3>8.2 Testes de normalidade e o que fazer depois</h3>
<p>Shapiro–Wilk, Lilliefors (Kolmogorov–Smirnov com parâmetros estimados) e D’Agostino–Pearson testam se os dados são normais.
Com amostras grandes, esses testes rejeitam por diferenças pequenas, então se deve olhar também a assimetria, a curtose e o
gráfico. Rejeitada a normalidade, adotam-se testes baseados em postos (Wilcoxon, Mann–Whitney, Kruskal–Wallis), correlações de
postos (Spearman, Kendall) e regressão quantílica.</p>

<h3>8.3 Concentração: o princípio de Pareto</h3>
<p>Em muitas frotas, uma pequena parte dos veículos, órgãos ou oficinas responde por grande parte da despesa. A curva de Pareto
ordena as unidades por gasto e mostra a fração acumulada. A ação gerencial segue a concentração: auditar primeiro onde o
dinheiro está.</p>

<h3>8.4 Correlação não é só Pearson</h3>
<p>Pearson mede relação linear e é sensível a outliers. Spearman e Kendall medem se as variáveis crescem juntas, sem exigir
linearidade. Uma grande diferença entre Spearman e Pearson aponta relação monotônica que os extremos escondem.</p>
<div class="caso"><h4>Estudo de caso – o formato do custo</h4>
<p>A premissa de que os custos não são normais foi testada por Kolmogorov–Smirnov com correção de Lilliefors: KS = 0,2905 (p &lt; 10<sup>−15</sup>),
assimetria de 9,83 e curtose de 228,75, o que atende ao critério pré-registrado. Em amostras de 5.000 registros, o Shapiro–Wilk de
valor aprovado dá W = 0,5563 (p ≈ 10<sup>−77</sup>). Entre os grupos, as medianas de custo de corretiva e preventiva são próximas (R$ 1.274,60 e
R$ 1.227,13), mas pesados e leves diferem muito (R$ 2.017,18 e R$ 992,94). O Capítulo 17 detalha esses testes.</p></div>
""")

cap(id="c09", parte="III", titulo="Detecção de anomalias", figs=r"iforest|isolation|anomalia|glosas|abastecimento_isolation|fig100",
    scripts=["dissertacao_frotas/src/05_deteccao_anomalias.py", "src/02_treinar_iforest_prophet.py", "scripts/gerar_relatorio_anomalias_e_prescricao.py"],
    perguntas=["Por que o escore de anomalia não é verdade de campo?",
               "O que significa um Jaccard médio de 0,86 entre sementes?",
               "Como a taxa de contaminação altera o número de ordens sinalizadas?"],
    html="""
<p>Detectar anomalias é encontrar observações que se afastam do padrão. Em frotas, a pergunta típica é: “quais ordens de serviço ou
abastecimentos merecem olhar humano antes de serem pagos?”. O detector funciona como <strong>triagem</strong>; a conclusão sobre irregularidade
pertence à fiscalização.</p>

<h3>9.1 Isolation Forest</h3>
<p>O Isolation Forest constrói muitas árvores que particionam o espaço dos atributos por cortes aleatórios. Observações
raras ficam isoladas com poucos cortes; observações comuns exigem muitos. O comprimento médio do caminho vira um escore de
anomalia. Duas vantagens: não supõe distribuição e funciona com várias variáveis ao mesmo tempo (no estudo, oito: custo aprovado total, valor orçado, custo aprovado em peças e em
mão de obra, quilometragem, duração do reparo, idade do veículo e número de itens).</p>

<h3>9.2 Parâmetro de contaminação</h3>
<p>O usuário informa a fração esperada de anomalias. Esse parâmetro é uma decisão de capacidade: quantos casos a equipe de
fiscalização consegue analisar. Valores maiores sinalizam mais ordens e reduzem o risco de perder casos, ao custo de mais falsos alarmes.</p>

<h3>9.3 Estabilidade e a armadilha do rótulo</h3>
<p>O algoritmo usa aleatoriedade; sementes diferentes podem apontar ordens diferentes. A <strong>similaridade de Jaccard</strong> entre os
conjuntos sinalizados em execuções distintas mede essa estabilidade (1 = idênticos). Outra armadilha é usar o próprio escore
não supervisionado como “verdade” para avaliar o modelo: isso é circular. Compara-se, em vez disso, o escore com um desfecho
administrativo independente, como as reprovações da fiscalização.</p>
<div class="caso"><h4>Estudo de caso – sensibilidade à contaminação</h4>
<p>@@TABELA_IF@@</p>
<p>A comparação com a fiscalização não confirmou o detector como preditor de glosa: o teste t de Welch deu t = 26,08 e o Mann–Whitney
unilateral deu p = 1,00, o que indica que as ordens com glosa têm escores <em>menos</em> atípicos que as demais. A leitura é que o
Isolation Forest aponta atipicidade multivariada de custo, duração e quilometragem, enquanto a glosa decorre de desconformidades formais.
Por isso o texto o trata como apoio à triagem, e não como previsor de glosa.</div>
""")

cap(id="c10", parte="III", titulo="Classificação do risco de manutenção", figs=r"classificacao|roc|pr_curves|calibra|confusao|aprendizado_classificacao|limiar|custo_assimetrico",
    scripts=["dissertacao_frotas/src/04_modelos_preditivos.py", "scripts/executar_validacao_temporal_5dobras.py"],
    perguntas=["Por que PR-AUC informa mais que ROC-AUC com classes desbalanceadas?",
               "O que o ECE mede e por que a calibração importa na otimização?",
               "Como o limiar de decisão muda o custo esperado quando os erros custam valores diferentes?"],
    html="""
<p>A classificação prevê uma categoria. Aqui, a pergunta é: “o veículo terá manutenção corretiva no próximo mês?”. A saída
útil não é apenas sim ou não, e sim a <strong>probabilidade</strong>, que alimenta decisões como priorizar a preventiva.</p>

<h3>10.1 Modelos comparados</h3>
<p>O estudo compara regressão logística (linha de base interpretável), árvore de decisão, Random Forest, Extra Trees e
Gradient Boosting com histograma. Modelos de árvores em conjunto (<em>ensembles</em>) capturam interações e não linearidades, e
costumam vencer em dados tabulares.</p>

<h3>10.2 Métricas</h3>
<ul>
<li><strong>ROC-AUC</strong>: probabilidade de o modelo atribuir risco maior a um caso positivo do que a um negativo, escolhidos ao acaso.</li>
<li><strong>PR-AUC</strong>: resume o equilíbrio entre precisão e revocação; é mais sensível quando a classe de interesse é rara ou quando se quer evitar falsos alarmes.</li>
<li><strong>F1</strong>: média harmônica de precisão e revocação em um limiar.</li>
<li><strong>Brier</strong>: erro quadrático médio da probabilidade. Menor é melhor.</li>
<li><strong>ECE</strong> (erro de calibração esperado): diferença média entre a probabilidade prevista e a frequência observada, por faixas.</li>
</ul>

<h3>10.3 Calibração e limiar</h3>
<p>Um modelo pode ordenar bem (AUC alta) e ainda assim errar o nível das probabilidades. Se a probabilidade entra em um cálculo de
custo esperado, a calibração é essencial. Técnicas como Platt e regressão isotônica a corrigem. No pipeline deste estudo, a calibração é <em>medida</em> (Brier e ECE), mas
não há recalibração aplicada no script de modelagem principal; ela é um passo a acrescentar. O <strong>limiar de decisão</strong> deve
refletir a matriz de custos: perder uma falha costuma custar mais que uma preventiva desnecessária, e o limiar ótimo fica abaixo de 0,5.</p>

<h3>10.4 Validação</h3>
<p>Aplica-se validação temporal em cinco dobras, com embargo, e relatam-se intervalos de confiança. A comparação pareada de AUC usa o
teste de DeLong; a comparação entre modelos em várias dobras usa Wilcoxon com correção de Holm (Capítulo 17).</p>
<div class="caso"><h4>Estudo de caso – desempenho de referência</h4>
<p>@@TABELA_CLASSIFICACAO@@</p>
<p>Esses valores vêm do controle de reprodutibilidade (repetição r = 0), que reproduziu as etapas originais. Com 1.000
reamostragens, o Gradient Boosting teve ROC-AUC média de 0,8664 (desvio-padrão 0,0029; faixa 2,5%–97,5% de 0,8606 a 0,8718),
PR-AUC média de 0,9481 e ECE médio de 0,0177.</p></div>
""")

cap(id="c11", parte="III", titulo="Regressão de custos", figs=r"regressao|residuos|mae_rmse|heterocedast|quantil|wilcoxon|aprendizado_regressao|ablativo|passing|ols",
    scripts=["dissertacao_frotas/src/04_modelos_preditivos.py", "dissertacao_frotas/src/04b_ablacao_h1.py", "dissertacao_frotas/src/04c_comparacao_svr_h2.py"],
    perguntas=["Por que a mediana histórica é uma linha de base honesta em custos assimétricos?",
               "O que um estudo de ablação mede?",
               "Como a regressão quantílica entrega faixas de custo?"],
    html="""
<p>A regressão prevê um valor numérico: o custo de manutenção do mês seguinte por veículo. O objetivo gerencial é
orçar com mais precisão e identificar veículos cujo custo esperado foge do padrão da família.</p>

<h3>11.1 Métricas de erro</h3>
<ul>
<li><strong>MAE</strong> (erro absoluto médio): erro típico em reais. Robusto a extremos.</li>
<li><strong>RMSE</strong>: penaliza mais os erros grandes, por elevar ao quadrado.</li>
<li><strong>R²</strong>: fração da variância explicada em relação à média. Pode ser negativo fora da amostra.</li>
<li><strong>sMAPE</strong>: erro percentual simétrico; instável quando os valores reais são próximos de zero.</li>
</ul>

<h3>11.2 Linha de base e dificuldade do problema</h3>
<p>Todo modelo deve vencer uma linha de base simples. Para custos assimétricos, prever sempre a mediana histórica da classe do
veículo é uma referência exigente. Se um modelo sofisticado quase não melhora o MAE, a conclusão honesta é que o custo mensal individual
é difícil de prever com os atributos disponíveis.</p>

<h3>11.3 Estudo de ablação</h3>
<p>Ablação remove ou adiciona uma fonte de informação e mede a diferença. Aqui, compara-se o modelo com dados de manutenção (M) ao
modelo que também usa dados patrimoniais (M+P). O teste relevante é se o intervalo de confiança do ganho exclui zero e se o ganho
supera a meta fixada no pré-registro.</p>

<h3>11.4 Resíduos e heterocedasticidade</h3>
<p>Os resíduos (real menos previsto) devem ser examinados. Quando o erro cresce com o valor previsto, há heterocedasticidade: o
modelo erra mais justamente nos casos caros. A regressão quantílica trata esse problema ao prever faixas (por exemplo, percentis 10, 50 e 90).</p>
<div class="caso"><h4>Estudo de caso – H1 e H2</h4>
<p>Na ablação (H1), o patrimônio melhorou a ROC-AUC em +0,0095, mas o MAE caiu apenas 0,62%, abaixo da meta de 15%, e a
hipótese foi <em>parcialmente sustentada</em>. Na comparação com o SVR-RBF (H2), os ensembles erraram 8,65% a mais, e a hipótese
<em>não foi sustentada</em>. O teste de Passing–Bablok entre custo real e previsto pelo Gradient Boosting, no experimento oficial, deu inclinação 0,2629 e
intercepto de R$ 1.991,42, distantes de 1 e 0: as previsões não concordam em escala com o real, e o modelo comprime a variação dos custos.</p></div>
""")

cap(id="c12", parte="III", titulo="Séries temporais e previsão orçamentária", figs=r"prophet|sazonal|serie|intervalos|autocorrelacao|projecao|historico_despesas",
    scripts=["src/02_treinar_iforest_prophet.py", "scripts/previsao_orcamentaria_inflacao.py", "scripts/planejamento_loa_pca_2026.py"],
    perguntas=["O que a decomposição em tendência e sazonalidade revela para o fechamento do orçamento?",
               "Por que resíduos autocorrelacionados comprometem o intervalo de confiança?",
               "Qual o risco de extrapolar a série além do que se observou?"],
    html="""
<p>Uma série temporal registra uma grandeza ao longo do tempo (gasto mensal, número de ordens por dia). Prever a série apoia o
orçamento anual e o dimensionamento da equipe e da rede de oficinas.</p>

<h3>12.1 Componentes</h3>
<p>Uma série típica combina <strong>tendência</strong> (crescimento ou queda de longo prazo), <strong>sazonalidade</strong> (padrão que se repete,
como semana de trabalho ou fim de ano) e <strong>ruído</strong>. No setor público, o fim do exercício concentra despesas por causa do fechamento
de dotações, e o efeito aparece como pico nos últimos meses.</p>

<h3>12.2 Prophet, SARIMA e ETS</h3>
<p>O Prophet ajusta um modelo aditivo com tendência, sazonalidades e feriados, e entrega bandas de incerteza. SARIMA e suavização
exponencial (ETS) são alternativas clássicas. A escolha deve ser feita comparando erro fora da amostra, e não pela
aparência do ajuste.</p>

<h3>12.3 Diagnóstico</h3>
<ul>
<li><strong>Estacionariedade</strong>: ADF e KPSS têm hipóteses nulas opostas; usar ambos reduz a chance de decisão errada.</li>
<li><strong>Resíduos</strong>: se são autocorrelacionados (teste de Ljung–Box), o modelo deixou padrão sem capturar, e os intervalos ficam estreitos demais.</li>
<li><strong>Anomalias na série</strong>: outliers distorcem a tendência. Comparar o modelo com e sem eles mostra a sensibilidade.</li>
</ul>

<h3>12.4 Projeção com inflação</h3>
<p>Para o orçamento, a projeção em reais deve incorporar a inflação setorial (peças e mão de obra costumam subir mais que o IPCA)
e o envelhecimento da frota. Cenários (inercial, estresse e prescritivo) mostram a faixa de resultados possíveis.</p>
<div class="caso"><h4>Estudo de caso – projeção do gasto anual</h4>
<p>@@TABELA_PROJECAO@@</p>
<p>O experimento usa só dados observados até set/2025 e compara três modelos em dois testes retrospectivos (treino até dez/2023 e até dez/2024).
O SARIMA em escala logarítmica teve o menor erro médio no total (7,05%), contra 9,53% do sazonal ingênuo com crescimento e 41,27% do ETS amortecido.
O intervalo de 80% é largo, e a lição é a de sempre: o ajuste de um modelo se mede fora da amostra, e a previsão deve ser lida como faixa.</p></div>
""")

cap(id="c13", parte="III", titulo="Explicabilidade: SHAP, LIME e a medida da fidelidade", figs=r"xai|lime|shap|waterfall|explicabilidade|importancia",
    scripts=["dissertacao_frotas/src/07_explicabilidade_xai.py", "dissertacao_frotas/src/07b_fidelidade_estabilidade_xai.py"],
    perguntas=["Qual a diferença entre explicação global e local?",
               "Por que SHAP e LIME podem discordar para o mesmo modelo?",
               "O que mede o R² local do LIME?"],
    html="""
<p>Explicabilidade responde “por que o modelo previu isso?”. A necessidade é regulatória e prática: o gestor precisa justificar
uma decisão, e o analista precisa verificar se o modelo usa razões plausíveis [4].</p>

<h3>13.1 Global e local</h3>
<p>A explicação <strong>global</strong> resume quais atributos mais influenciam o modelo em geral (importância por permutação,
média de |SHAP|). A explicação <strong>local</strong> detalha uma previsão individual: quanto cada atributo empurrou o risco deste veículo
para cima ou para baixo.</p>

<h3>13.2 SHAP e LIME</h3>
<p>O SHAP atribui a cada atributo uma contribuição aditiva baseada em valores de Shapley, da teoria dos jogos: a soma das
contribuições mais o valor base reproduz a saída do modelo [9]. O LIME ajusta, em torno da instância, um modelo linear simples a
partir de perturbações e usa seus coeficientes como explicação [12]. O SHAP tem garantia de aditividade; o LIME depende da
vizinhança escolhida e da semente.</p>

<h3>13.3 Medir a explicação</h3>
<p>Mostrar um gráfico não valida a explicação. Medem-se:</p>
<ul>
<li><strong>Fidelidade</strong>: o SHAP deve satisfazer a aditividade (erro máximo &lt; 10<sup>−3</sup>); o LIME deve ter R² local de pelo menos 0,50.</li>
<li><strong>Estabilidade</strong>: o LIME, repetido com sementes diferentes, deve manter o mesmo top-5 (Jaccard ≥ 0,80); o SHAP global deve manter o ranking entre modelos retreinados (Spearman ≥ 0,80).</li>
<li><strong>Concordância</strong> entre SHAP e LIME: aqui, limiar de 0,85.</li>
</ul>
<p>Essas medidas, fixadas antes da execução, evitam julgar a explicação apenas por aparência. A literatura aponta que a
avaliação com usuários ainda é minoritária [17].</p>
<div class="caso"><h4>Estudo de caso – H4 não sustentada</h4>
<p>O SHAP foi exato e estável (estabilidade 0,979). O LIME teve R² local médio de 0,243, abaixo de 0,50, e a concordância
SHAP×LIME ficou em Spearman 0,4481 e Jaccard 42,86%, abaixo de 0,85. Conclusão: para este modelo e estes dados, o SHAP é o
instrumento confiável de explicação, e o LIME serve, no máximo, como apoio visual. A importância global dos atributos é medida
em outro ponto do pipeline (etapa 07) e aparece nas figuras 13, 31 e 63.</p></div>
""")

cap(id="c14", parte="III", titulo="Otimização prescritiva (MILP)", figs=r"milp|pareto|orcamento|politicas|indisponibilidade|economia|sensibilidade",
    scripts=["dissertacao_frotas/src/08_otimizacao_milp.py", "scripts/analisar_matematica_milp_avancada.py"],
    perguntas=["Quais são as variáveis, o objetivo e as restrições do modelo?",
               "O que significa gap de integralidade próximo de zero?",
               "Por que a economia calculada na instância S0 não é uma economia observada?"],
    html="""
<p>A analítica prescritiva fecha o ciclo: depois de descrever e prever, ela recomenda a ação [8]. Em manutenção, a pergunta é: “com este
orçamento e esta capacidade de oficinas, quais veículos devem ir à preventiva em cada mês?”.</p>

<h3>14.1 O modelo</h3>
<p>A programação linear inteira mista (MILP) decide variáveis binárias x<sub>it</sub> (1 se o veículo <em>i</em> entra em preventiva no mês <em>t</em>).</p>
<div class="eq">minimizar  Z = ∑<sub>t</sub> ∑<sub>i</sub> [ α · c<sub>it</sub> · x<sub>it</sub> + β · r<sub>it</sub> · (1 − x<sub>it</sub>) ]</div>
<ul>
<li><strong>c<sub>it</sub></strong>: custo da preventiva. <strong>r<sub>it</sub></strong>: custo esperado do risco se a preventiva não ocorrer (probabilidade de falha vezes custo do reparo emergencial).</li>
<li><strong>Orçamento</strong>: ∑<sub>i</sub> c<sub>it</sub> x<sub>it</sub> ≤ B<sub>t</sub> em cada mês.</li>
<li><strong>Capacidade de oficina</strong>: ∑<sub>i</sub> h<sub>it</sub> x<sub>it</sub> ≤ H<sub>t</sub>, com h as horas de serviço.</li>
<li><strong>Obrigatórias</strong>: x<sub>it</sub> ≥ m<sub>it</sub>, quando a manutenção é exigida (por exemplo, por prazo).</li>
</ul>
<p>O desenho pretendido liga o custo de risco r<sub>it</sub> à probabilidade do modelo de classificação do Capítulo 10, e por isso a calibração das probabilidades
seria parte da qualidade da prescrição. <strong>Na instância S0 desse estudo, porém, a probabilidade de falha é gerada por uma fórmula</strong> (ciclo mensal e quilometragem do veículo), e
não pelo classificador. O elo entre previsão e prescrição é, portanto, um trabalho futuro, e a economia calculada vale apenas sob essas premissas. O código resolve 36 problemas
mensais independentes, com o objetivo c − r por veículo.</p>

<h3>14.2 Como avaliar a solução</h3>
<ul>
<li><strong>Linha de base</strong>: uma prática reconstruída (fazer apenas as obrigatórias) e uma heurística simples (guloso por benefício/custo).</li>
<li><strong>Gap de integralidade</strong>: diferença entre a solução inteira e a relaxação linear. Gap pequeno indica formulação justa.</li>
<li><strong>Restrições ativas e preços-sombra</strong>: mostram o gargalo (orçamento ou oficina) e quanto vale um real a mais.</li>
<li><strong>Sensibilidade</strong>: como a solução muda com o orçamento e com o custo de indisponibilidade; fronteira de Pareto entre custo e risco.</li>
</ul>

<h3>14.3 Cuidado com a natureza dos dados</h3>
<p>Quando os parâmetros do modelo são gerados por simulação, a economia obtida é <strong>contrafactual</strong>: mostra o que a política faria
sob aquelas premissas, e não o que ocorreu. A conclusão é válida como demonstração de método e como estimativa condicional, mas não
como medida de economia realizada.</p>
<div class="caso"><h4>Estudo de caso – instância S0</h4>
<p>@@TABELA_MILP@@</p>
<p>A economia de 13,66% sobre a prática reconstruída é grande, mas a heurística gulosa chega a R$ 848,32 do ótimo. Ou seja, quase
todo o ganho vem de decidir com base em risco e custo, e quase nenhum de resolver o problema de forma exata. A instância é semissintética:
usa 2.000 veículos reais sorteados, com custos e probabilidades gerados por fórmulas com semente fixa.</p></div>
""")

cap(id="c15", parte="III", titulo="Grafos de veículos e oficinas", figs=r"concentracao|estabelecimentos|grafo|oficina|regional|mesorregi",
    scripts=["dissertacao_frotas/src/06_teoria_grafos.py", "scripts/analise_grafos_frotas.py", "graphdb/load_graph.py", "graphdb/queries.cypher"],
    perguntas=["Que nós e arestas formam o grafo bipartido veículo–oficina?",
               "Por que a projeção exige dois veículos compartilhados?",
               "O que a modularidade de Louvain precisa superar para ser significativa?"],
    html="""
<p>Grafos representam relações. Em frotas, os nós são veículos e oficinas, e uma aresta liga o veículo à oficina que o atendeu. A estrutura
revela o que tabelas escondem: oficinas que atendem os mesmos veículos, concentração de gasto e padrões de relacionamento
atípicos.</p>

<h3>15.1 Grafo bipartido e projeção</h3>
<p>O grafo <strong>bipartido</strong> tem dois tipos de nó (veículo e oficina), e as arestas só ligam tipos diferentes. A
<strong>projeção</strong> sobre as oficinas liga duas oficinas quando atenderam veículos em comum, com peso igual ao número de veículos
compartilhados. Exigir ao menos dois veículos compartilhados filtra coincidências.</p>

<h3>15.2 Medidas</h3>
<ul>
<li><strong>Centralidade</strong>: importância estrutural de uma oficina (por exemplo, grau ou intermediação).</li>
<li><strong>Comunidades (Louvain)</strong>: grupos de oficinas mais conectadas entre si do que com o resto, medidos pela modularidade Q.</li>
<li><strong>Significância</strong>: compara-se Q com redes nulas de mesma sequência de graus (troca dupla de arestas). Um Q observado muito acima do nulo indica estrutura real.</li>
<li><strong>Concentração (HHI)</strong>: soma dos quadrados das participações de cada oficina no gasto.</li>
<li><strong>Estabilidade</strong>: Louvain repetido com várias sementes, comparado por ARI e NMI.</li>
</ul>

<h3>15.3 Uso gerencial e limites</h3>
<p>Centralidade e comunidades dirigem a auditoria: onde há concentração e relação incomum, vale uma amostra de conferência. Não são prova de
conluio; são hipóteses para checagem. Além disso, o grafo precisa ser <strong>pseudonimizado</strong>: identificadores de veículos e oficinas viram códigos
HMAC-SHA-256, e placas, nomes, CPF/CNPJ e notas livres não entram no banco de grafos. O serviço de grafo roda localmente, vinculado a 127.0.0.1.</p>
<div class="caso"><h4>Estudo de caso – o que os testes do grafo garantem</h4>
<p>O carregador de grafos tem três testes automatizados (Capítulo 16), que verificam a contagem de nós e arestas, o limiar de dois veículos
na projeção e as propriedades do pseudônimo. O script de análise verifica três coisas contra o Neo4j: integridade (T1), projeção idêntica
à recalculada (T2) e reprodução do Louvain com semente 42 (T3). Em seguida mede estabilidade com 30 sementes, significância contra 30
redes nulas, concentração por HHI e a relação entre centralidade da oficina e taxa de glosa (Spearman).</p>
<p>@@TABELA_GRAFO@@</p></div>
""")
