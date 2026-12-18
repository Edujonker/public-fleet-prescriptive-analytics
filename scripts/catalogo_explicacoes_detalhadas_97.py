#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
CATÁLOGO EXAUSTIVO DE ANÁLISES TÉCNICAS E EXPLICATIVAS DAS 97 FIGURAS DA PESQUISA
PPGCAP / CCT / UDESC - 2026
Autor: Eduardo Lopes Jonker

Estrutura individualizada para CADA UMA das 101 figuras da pesquisa:
- diag: Diagnóstico quantitativo dos dados com métricas e percentuais específicos
- causa: Causa raiz mecânica, operacional ou regulatória
- impacto: Impacto financeiro e orçamentário específico (R$ e percentual do gasto)
- presc: Diretriz prescritiva e plano de ação conforme matriz GFI adaptada à SEA/SC e normas vigentes (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020, com parâmetro comparativo externo >40%)
================================================================================
"""

CATALOGO_DETALHADO_97 = {
    1: {
        "arquivo": "fig01_status_distribuicao.png",
        "titulo": "Distribuição de Status Operacional nas 77.867 Ordens de Serviço Únicas (350.737 Itens de Manutenção)",
        "desc": "Estratificação da base cadastral demonstrando proporção entre ordens finalizadas, canceladas e em andamento.",
        "diag": "A base empírica compreende 350.737 registros de itens de manutenção consolidados em 77.867 ordens de serviço (OSs) únicas: 60.114 faturadas e liquidadas como COBRADAS (77,2%), 11.507 reprovadas tecnicamente (14,8%), 2.151 canceladas (2,8%), 2.104 bloqueadas (2,7%) e 1.991 nos demais status operacionais (2,6%).",
        "causa": "Hipótese interpretativa a apurar: possível lacuna no pré-diagnóstico setorial quanto à cobertura de garantia ou pertinência técnica do serviço antes da abertura da OS.",
        "impacto": "A fiscalização técnica da SEA/SC registrou R$ 60,05 milhões em valores retidos por glosas técnicas no período analisado (sem inferir que a totalidade representaria dispêndio comprovadamente indevido).",
        "presc": "Proposta para avaliação futura: avaliar formulário de pré-diagnóstico no fluxo do gestor setorial antes da emissão de OS à rede credenciada."
    },
    2: {
        "arquivo": "fig02_tipos_manutencao.png",
        "titulo": "Proporção entre Manutenções Preventivas e Corretivas",
        "desc": "Constatação empírica de predominância corretiva: 77,1% dos itens correspondem a manutenções corretivas (270.510) frente a 10,8% preventivas (37.897).",
        "diag": "Dos 350.737 registros de itens de manutenção entre 2020 e 2026, 270.510 (77,1%) correspondem a Manutenção Corretiva, 37.897 (10,8%) a Manutenção Preventiva, 32.474 (9,3%) a Não informado, 4.062 (1,2%) a Lavagem/Lavação, 3.257 (0,9%) a Peças, 2.286 (0,7%) a Preditiva e 251 (0,1%) a Outros/Plotagem, evidenciando predominância de registros corretivos.",
        "causa": "Hipótese descritiva: o predomínio de OSs corretivas nos registros administrativos reflete acionamento predominante após ocorrência de defeito, não comprovando isoladamente uma cultura organizacional específica.",
        "impacto": "Na base analisada, a mediana de valor por item corretivo (R$ 135,00) supera a do item preventivo (R$ 100,00; Mann-Whitney Z = 39,95), sem inferência causal direta sobre indisponibilidade ou controle de fatores de confusão.",
        "presc": "Proposta para avaliação futura: investigar em piloto controlado a ampliação gradual do mix preventivo sob restrições fiscais reais, sem adoção automática de metas simuladas."
    },
    3: {
        "arquivo": "fig03_evolucao_temporal_os.png",
        "titulo": "Evolução Histórica Temporal do Volume Mensal de Ordens de Serviço (2020–2026)",
        "desc": "Série temporal contínua registrando flutuações de demanda na frota pública estadual.",
        "diag": "A série temporal mensal de 77 meses apresenta média de 1.011 OSs/mês e R$ 1,80 milhão/mês em despesas aprovadas, com picos recorrentes em novembro e dezembro que coincidem com os meses de encerramento do exercício financeiro.",
        "causa": "Hipótese explicativa a investigar: a coincidência dos picos com o encerramento do exercício financeiro (LOA) pode refletir concentração de empenhos ou demanda sazonal, exigindo investigação específica para atribuição causal.",
        "impacto": "A concentração de volume nos meses finais do ano pode pressionar a fila de atendimento da rede credenciada (associação descritiva observada na série mensal).",
        "presc": "Proposta para avaliação futura: avaliar o escalonamento de revisões preventivas ao longo do exercício junto aos gestores setoriais para suavizar picos de fim de ano."
    },
    4: {
        "arquivo": "fig04_auditoria_hodometro.png",
        "titulo": "Saneamento e Reconciliação Monótona de Hodômetros por Veículo",
        "desc": "Auditoria reproduzível de monotonicidade cronológica de hodômetros (OSs consolidadas e painel longitudinal).",
        "diag": "Em 77.763 OSs com hodômetro positivo (70.183 transições consecutivas por veículo), 63.392 transições (90,32%) apresentam evolução monotônica válida e 6.791 transições (9,68%, distribuídas em 3.111 veículos únicos) exibem salto negativo (Δkm < 0). No painel longitudinal veículo-mês (36.364 transições), 1.791 transições (4,93%, em 1.263 veículos) foram saneadas por truncamento monotônico (km_diff = max(Δkm, 0)), sem descarte de itens.",
        "causa": "Erros de digitação na abertura de OSs nas oficinas credenciadas, substituição de painel sem reprogramação ou inconsistências cadastrais de odometria.",
        "impacto": "Inconsistências cadastrais distorcem o cálculo de quilometragem percorrida entre manutenções (km_diff) e os gatilhos preditivos de intervenção periódica.",
        "presc": "Proposta para avaliação futura: avaliar alertas informativos de consistência de hodômetro no registro da OS, sujeitos à conferência humana (sem bloqueio operacional automático)."
    },
    5: {
        "arquivo": "fig05_iforest_estabilidade_jaccard.png",
        "titulo": "Estabilidade do Índice de Jaccard do Isolation Forest sob Reamostragem",
        "desc": "Convergência do índice de Jaccard (J = 0,8055 em 50 repetições) indicando consistência não supervisionada.",
        "diag": "O índice de Jaccard multissemente (seed=42, 50 repetições) registrou estabilidade de 0,8055 para contaminação ν = 0,85%, isolando 662 OSs anômalas (12.508 itens vinculados) que somam R$ 16,58 milhões em dispêndio aprovado — volume financeiro selecionado pelo algoritmo para triagem amostral, não constituindo montante irregular comprovado.",
        "causa": "Padrões atípicos em custo, tempo de imobilização e quantidade de itens que destoam da densidade das manutenções rotineiras.",
        "impacto": "Sinaliza R$ 16,58 milhões em despesas aprovadas para fila de triagem amostral da auditoria humana da SEA/SC (não constitui prova de irregularidade).",
        "presc": "Proposta para avaliação futura: utilizar o escore do Isolation Forest como critério de priorização para inspeção técnica amostral, condicionada à revisão humana e ao contraditório."
    },
    6: {
        "arquivo": "fig06_iforest_scores_vs_reprovadas.png",
        "titulo": "Densidade de Scores de Anomalia: OSs Regulares vs Reprovadas pela Fiscalização",
        "desc": "Separação distributiva observada: ordens reprovadas tendem a concentrar-se na cauda inferior do escore de anomalia.",
        "diag": "O confronto empírico indica que parte das ordens reprovadas pela fiscalização da SEA/SC concentra-se na cauda inferior do Isolation Forest, enquanto 84,3% (558 de 662 OSs anômalas) passaram sem glosa prévia — sugerindo que a triagem multivariada pode identificar casos não alcançados pela fiscalização tabular, hipótese que requer avaliação comparativa formal de sensibilidade e sobreposição.",
        "causa": "Combinações atípicas de valor, duração e quantidade de itens que se distanciam da distribuição majoritária das ordens de serviço.",
        "impacto": "Sugere utilidade potencial como fila de triagem exploratória para revisão humana; não representa prova de fraude nem autoriza glosa automática.",
        "presc": "Proposta para avaliação futura: testar o escore de anomalia como sinalizador de prioridade para análise documental humana, sem bloqueio automático de pagamentos e preservando o devido processo legal."
    },
    7: {
        "arquivo": "fig07_classificacao_pr_curves.png",
        "titulo": "Curvas Precision-Recall dos Classificadores de Risco Operacional (H2)",
        "desc": "Desempenho no holdout temporal (n = 4.754): HistGradientBoosting alcança PR-AUC de 0,9510 sobre linha de base 0,7838.",
        "diag": "O modelo HistGradientBoosting atingiu PR-AUC de 0,9510 no holdout 2025–2026 (n = 4.754), superando Random Forest (0,9489), Extra Trees (0,9456), Decision Tree (0,9443) e Regressão Logística (0,9323). A linha de base teórica é 0,7838 (prevalência da classe positiva corretiva no teste).",
        "causa": "Algoritmos ensemble de histograma particionam dados heterogêneos com alta estabilidade e calibragem sob desbalanceamento amostral.",
        "impacto": "No limiar 0,50, o HistGradientBoosting alcança F1-score = 0,9111 (precisão = 88,19%, sensibilidade = 94,23%, especificidade = 54,28%) e precisão de 96,11% no decil Top-20% de maior risco previsto (prevalência base = 78,38%).",
        "presc": "Proposta para avaliação futura: testar o HistGradientBoosting em piloto controlado como apoio à priorização de triagem, condicionado à definição de limiares operacionais, análise de custo de falsos positivos/negativos e validação com gestores."
    },
    8: {
        "arquivo": "fig08_classificacao_roc_curves.png",
        "titulo": "Curvas ROC Comparativas dos Modelos de Classificação",
        "desc": "Discriminação global: ROC-AUC de 0,8737 obtida pelo HistGradientBoosting no holdout temporal intocado.",
        "diag": "O modelo HistGradientBoosting obteve ROC-AUC de 0,8737 [IC 95% observação: 0,8613–0,8871; IC 95% conglomerado por veículo: 0,8585–0,8891], superando Random Forest (0,8693), Extra Trees (0,8585) e Regressão Logística (0,8292, DeLong z = 7,74, p = 9,81e-15).",
        "causa": "Construção sequencial de árvores fracas orientadas pelo gradiente dos resíduos sem saturação de parâmetros.",
        "impacto": "No limiar 0,50, atinge sensibilidade de 94,23% e especificidade de 54,28% para prever ocorrência de manutenção corretiva no próximo mês ativo do veículo (desfecho distinto de pane mecânica catastrófica em tempo real).",
        "presc": "Proposta para avaliação futura: avaliar o escore probabilístico contínuo como apoio à priorização humana de inspeções, condicionado à calibração de limiares de decisão junto à equipe operacional (sem agendamento automático)."
    },
    9: {
        "arquivo": "fig09_calibracao_probabilidades.png",
        "titulo": "Diagrama de Calibração de Probabilidades e Confiabilidade Empírica",
        "desc": "Diagrama de confiabilidade das probabilidades nativas do HistGradientBoosting (sem ajuste de regressão isotônica no teste).",
        "diag": "Diagrama de confiabilidade das probabilidades do HistGradientBoosting, sem calibração posterior: Brier de 0,1046 e ECE de 0,0189 na partição de teste (relatorio_modelagem_preditiva.json).",
        "causa": "Mitigação do viés de superestimação de probabilidades típico de modelos de árvores nas regiões de cauda extrema.",
        "impacto": "O modelo apresentou indicadores favoráveis de calibração na partição de teste (Brier = 0,1046; ECE = 0,0189 em 10 bins), sem generalizar automaticamente para outros períodos; na instância S0 do Capítulo 9, os parâmetros foram gerados de forma semissintética.",
        "presc": "Proposta metodológica: monitorar periodicamente o erro de calibração (Brier/ECE) em eventual estudo-piloto prospectivo antes de qualquer emprego operacional."
    },
    10: {
        "arquivo": "fig10_comparativo_mae_rmse_modelos.png",
        "titulo": "Comparativo de Erro Absoluto (MAE) e Quadrático (RMSE) entre Regressores Não Lineares",
        "desc": "Avaliação comparativa dos regressores (H2): HistGB vence no RMSE (-10,23%), mas perde no MAE para a mediana histórica e SVR-RBF.",
        "diag": "O modelo HistGradientBoosting obteve MAE = R$ 2.223,84 [IC 95% obs.: 2.135,07–2.307,34; IC 95% veículo: 2.120,90–2.324,71] e RMSE = R$ 3.769,31 (-10,23% vs. RMSE da mediana de R$ 4.199,01), mas não superou a mediana no MAE (R$ 2.133,49) nem o SVR-RBF na subamostra (+8,65%), resultando em H2 NÃO SUSTENTADA.",
        "causa": "Modelos de árvore com binning em histograma conseguem capturar as descontinuidades abruptas dos custos de peças sem inflar a variância residual.",
        "impacto": "Redução de 10,23% no RMSE frente à mediana (R$ 3.769,31 vs. R$ 4.199,01), mas desempenho pior em MAE (+4,23%, R$ 2.223,84 vs. R$ 2.133,49) — motivo pelo qual H2 não foi sustentada.",
        "presc": "Proposta para avaliação futura: explorar regressores quantílicos ou com perda L1 em conjunto com a mediana histórica antes de recomendar qualquer modelo de previsão de custos para uso operacional."
    },
    11: {
        "arquivo": "fig11_regressao_previsto_vs_real.png",
        "titulo": "Dispersão Bivariada: Valores de Custo de Manutenção Previstos vs Observados",
        "desc": "Análise não paramétrica de Passing-Bablok evidenciando compressão sistemática para a média condicional sob cauda pesada.",
        "diag": "A regressão não paramétrica de Passing-Bablok entre o custo previsto pelo HistGradientBoosting e o observado (relatorio_modelagem_preditiva.json) reportou inclinação β = 0,2629 (< 1) e intercepto α = R$ 1.991,42 (> 0), indicando superestimação de custos baixos e subestimação de reparos extremos de cauda pesada.",
        "causa": "Ocorrência esporádica de serviços de grande vulto (retífica de motor e funilaria estrutural) que fogem da média de rotina.",
        "impacto": "Evidencia a inadequação de estimadores paramétricos lineares (OLS) e justifica o uso de regressores robustos e regressão quantílica.",
        "presc": "Proposta metodológica: explorar intervalos quantílicos de predição (10º a 90º percentil) em estudos futuros para expressar incerteza em custos de cauda pesada."
    },
    12: {
        "arquivo": "fig12_ablativo_fontes_m_vs_mp.png",
        "titulo": "Estudo Ablativo de Fontes de Dados: Manutenção Isolada (M) vs. Manutenção + Patrimônio (M+P) (H1)",
        "desc": "Comparação pareada M (13 atributos) vs. M+P (15 atributos) no holdout 2025–2026 (abastecimento 2019–2022 não testado por ausência de sobreposição temporal).",
        "diag": "A adição das variáveis patrimoniais (M+P vs. M, holdout 2025–2026: n = 4.754 obs. de 2.272 veículos) reduziu o MAE de R$ 2.237,81 para R$ 2.223,84 (+0,62% [IC 95% obs.: −0,26% a +1,52%; IC 95% cluster veículo: −0,61% a +1,75%]; Wilcoxon pareado bilateral por observação p = 1,87e-08 e agregado por veículo p = 4,47e-07) e elevou o ROC-AUC de 0,8642 para 0,8737 (+0,0095 [IC 95% cluster veículo: +0,0045 a +0,0145]) e o PR-AUC de 0,9480 para 0,9510 (+0,0030).",
        "causa": "A base transacional de ordens de serviço já concentra a maior parte da informação preditiva de curto prazo; os atributos patrimoniais trazem ganho pequeno em classificação e marginal no MAE.",
        "impacto": "Fundamenta o veredito oficial de Hipótese H1 PARCIALMENTE SUSTENTADA (atende critério do anteprojeto em classificação; fica abaixo do limiar de 15,0% no MAE).",
        "presc": "Manter a integração com o cadastro patrimonial primariamente para governança e triagem de avaliação patrimonial (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020)."
    },
    13: {
        "arquivo": "fig13_importancia_atributos_xai.png",
        "titulo": "Importância Global dos Atributos de Manutenção via SHAP Mean Absolute Value",
        "desc": "Fatores determinantes: quilometragem acumulada, idade do bem, histórico de corretivas e valor venal contábil.",
        "diag": "A atribuição global TreeSHAP (relatorio_explicabilidade_xai.json) indica cinco fatores dominantes que somam 68,02% da importância relativa: falhas corretivas no mês (30,07%; |SHAP| = 0,617), corretivas defasadas em t−1 (15,99%; 0,328), valor de aquisição patrimonial (8,25%; 0,169), idade do veículo (8,01%; 0,164) e odômetro acumulado (5,70%; 0,117).",
        "causa": "O histórico de intervenções corretivas é forte indicador de fadiga estrutural e falhas em cascata nos veículos de serviço severo.",
        "impacto": "Oferece rastreabilidade computacional dos principais fatores associados à previsão; contudo, a utilidade prática dessas explicações ainda requer avaliação empírica com gestores e auditores.",
        "presc": "Proposta para avaliação futura: investigar em estudo com usuários se a exibição desses fatores melhora a qualidade e a consistência da priorização humana, sem automação direta de decisões."
    },
    14: {
        "arquivo": "fig14_otimizacao_sensibilidade_orcamento.png",
        "titulo": "Comparativo Contrafactual de Custo Esperado por Política no Cenário S0 (MILP vs. Heurística vs. BL0)",
        "desc": "Resultado auditado na instância semissintética S0 (2.000 veículos, 36 meses): MILP 13,66% abaixo da prática reconstruída BL0 e R$ 848,32 (0,002%) abaixo da heurística gulosa viável.",
        "diag": "Na instância contrafactual semissintética S0 (relatorio_otimizacao_milp.json), o solver exato HiGHS alcançou custo total esperado simulado de R$ 44.190.036,47 (MIP Gap = 0,0000%), frente a R$ 51.180.733,62 da prática reconstruída BL0 (redução simulada de 13,66% / R$ 6,99 milhões) e R$ 44.190.884,80 da heurística gulosa viável sob as mesmas restrições (diferença de R$ 848,32 / 0,002%).",
        "causa": "Sob restrição orçamentária ativa em 58,33% dos meses e 100% de cumprimento das revisões obrigatórias, a antecipação de preventivas reduz penalidades simuladas de corretivas frente à política BL0; frente à heurística viável, o ganho do MILP é residual.",
        "impacto": "Evidencia viabilidade computacional e otimalidade global na instância formulada S0; por ser contrafactual semissintética, não demonstra economia realizada em operação real nem substitui um estudo-piloto prospectivo.",
        "presc": "Proposta para avaliação futura: calibrar custos, eficácia preventiva e capacidades locais com dados reais em projeto-piloto controlado antes de eventual adoção gerencial."
    },
    15: {
        "arquivo": "fig15_politicas_decisao_fronteira.png",
        "titulo": "Fronteira de Decisão: Custo Total Esperado vs Risco Operacional Residual",
        "desc": "Comparação contrafactual no cenário simulado S0 entre custo total esperado e cumprimento das manutenções obrigatórias.",
        "diag": "Na instância semissintética S0, o MILP obtém custo total esperado simulado de R$ 44.190.036,47 e cumpre 100% das manutenções obrigatórias; a heurística gulosa viável sob as mesmas restrições custa R$ 848,32 (0,002%) a mais (relatorio_otimizacao_milp.json). A disponibilidade operacional real não foi medida pelo pipeline.",
        "causa": "Apenas a variante heurística irrestrita (BL4, sem restrição obrigatória) omite 34,53% das revisões mandatórias; sob restrições idênticas, a heurística gulosa viável aproxima-se do ótimo global.",
        "impacto": "Indica redução contrafactual simulada de 13,66% (R$ 6,99 milhões) frente à prática reconstruída (BL0, que executa apenas revisões obrigatórias) no cenário S0 — resultado simulado, sem piloto operacional real.",
        "presc": "Proposta para avaliação futura: calibrar custos, eficácia preventiva e capacidades reais em projeto-piloto controlado antes de qualquer implantação administrativa."
    },
    16: {
        "arquivo": "fig16_distribuicao_custo_classes_veiculos.png",
        "titulo": "Distribuição Logarítmica de Custos por Categoria de Veículo Oficial",
        "desc": "Assimetria de custos entre viaturas leves, ambulâncias, caminhões pesados e ônibus operacionais.",
        "diag": "Caminhões pesados da infraestrutura e viaturas policiais operacionais apresentam custo mediano por OS 3,4 vezes superior aos veículos administrativos de passeio, com caudas extremas de manutenção estrutural ultrapassando R$ 35.000,00.",
        "causa": "Hipótese explicativa a verificar com dados de exposição (quilometragem, perfil de utilização e horas de operação): diferenças descritivas de custo entre categorias pesadas/operacionais e administrativas podem refletir tanto intensidade de uso quanto complexidade de peças.",
        "impacto": "Visualização descritiva da concentração de despesas nas categorias pesadas e operacionais (sem atribuir causalidade ao regime de uso sem controle de exposição).",
        "presc": "Proposta para avaliação futura: estudar a estratificação de referências orçamentárias por família veicular e perfil de severidade de uso."
    },
    17: {
        "arquivo": "fig17_matriz_correlacao_features.png",
        "titulo": "Matriz de Correlação de Pearson e Spearman entre Atributos Numéricos Integrados",
        "desc": "Identificação de colinearidades entre hodômetro, tempo de retenção, peças e custos de mão de obra.",
        "diag": "Correlação moderada entre idade veicular e odometria (r = 0,62) e correlações lineares baixas a moderadas com custos diretos, indicando associação linear limitada entre os atributos examinados isoladamente.",
        "causa": "Associações lineares bivariadas capturam apenas parte da variabilidade observada em registros heterogêneos de manutenção.",
        "impacto": "A adoção de modelos não lineares na pesquisa é fundamentada pelo desempenho comparativo fora da amostra (Capítulos 5 e 6), e não apenas pela matriz de correlações bivariadas.",
        "presc": "Proposta metodológica: avaliar modelos baseados em árvores em paralelo a baselines lineares e de mediana, escolhendo cada estimador conforme a tarefa e a métrica prioritária."
    },
    18: {
        "arquivo": "fig18_rolling_window_cross_val.png",
        "titulo": "Esquema de Validação Temporal em Janela Expansiva (5 Dobras com Embargo de 30 Dias)",
        "desc": "Protocolo A (Expanding-Window CV com embargo de 30 dias entre treino e teste) preservando rigorosamente a ordem cronológica das ordens de serviço.",
        "diag": "As cinco dobras sequenciais de validação temporal em janela expansiva (relatorios/validacao_cruzada_temporal_5dobras.json) separam treino histórico e teste fora da amostra por embargo de 30 dias, alcançando média de PR-AUC = 0,8941 ± 0,0089, ROC-AUC = 0,7544 ± 0,0281 e MAE = R$ 2.273,16 ± R$ 35,15.",
        "causa": "A preservação estrita da ordem cronológica busca reduzir o risco de vazamento futuro (lookahead bias) e exclui ordens abertas na fronteira temporal pelo embargo de 30 dias.",
        "impacto": "Permite aferir estabilidade cronológica dos estimadores ao longo de diferentes exercícios fiscais antes do teste final no holdout 2025–2026 (Protocolo B).",
        "presc": "Proposta metodológica: manter protocolos temporais com janela expansiva e embargo de purga em futuras reavaliações ou replicações externas do pipeline."
    },
    19: {
        "arquivo": "fig19_prophet_componentes.png",
        "titulo": "Decomposição Estrutural dos Componentes de Tendência e Sazonalidade do Prophet",
        "desc": "Isolamento da tendência inercial de crescimento e dos ciclos anuais de fechamento orçamentário.",
        "diag": "Visualização exploratória da decomposição estrutural do Prophet sobre a série mensal agregada (57 meses, jan/2021–set/2025; validação cruzada em relatorios/prophet_forecast_results.json com MAE = R$ 694.764,29, RMSE = R$ 814.889,05 e sMAPE = 26,97%), ilustrando tendência e padrão sazonal de fim de exercício sem constituir previsão orçamentária normativa.",
        "causa": "Hipótese descritiva: os padrões sazonais observados coincidem com o fim do exercício financeiro e variações de preços setoriais, sem decomposição causal que isole cada fator.",
        "impacto": "Exercício exploratório-descritivo da série mensal agregada (sem inferência causal nem projeção normativa de acréscimo anual).",
        "presc": "Proposta para avaliação futura: investigar a incorporação de parâmetros inflacionários setoriais calibrados em estudos orçamentários plurianuais da SEA/SC."
    },
    20: {
        "arquivo": "fig20_prophet_demanda_os.png",
        "titulo": "Previsão de Demanda Mensal de Ordens de Serviço por Unidade Gestora",
        "desc": "Projeção estocástica do fluxo de entrada de processos em oficinas para dimensionamento contratual.",
        "diag": "Visualização exploratória da série mensal de demanda de OSs pelo Prophet, ilustrando flutuações sazonais descritivas sem constituir previsão operacional validada para dimensionamento de oficinas nem metas orçamentárias diretas.",
        "causa": "Oscilações sazonais observadas nos registros históricos de abertura de ordens de serviço ao longo do exercício.",
        "impacto": "Caráter estritamente exploratório-descritivo, alinhado ao Capítulo 7 (validação cruzada em relatorios/prophet_forecast_results.json com sMAPE = 26,97%).",
        "presc": "Proposta para avaliação futura: testar bandas intervalares de previsão de demanda como subsídio exploratório ao dimensionamento contratual, sem substituir a análise jurídica e orçamentária."
    },
    21: {
        "arquivo": "fig21_iforest_distribuicao_anomalias.png",
        "titulo": "Distribuição dos Scores de Anomalia do Algoritmo Isolation Forest",
        "desc": "Histograma contínuo evidenciando a cauda de anomalias com score acima do limiar crítico (s > 0,35).",
        "diag": "Curva de densidade bimodal nítida: 99,15% das ordens concentram-se na faixa de conformidade e 0,85% (662 OSs anômalas, correspondendo a 12.508 itens vinculados) na cauda atípica crítica.",
        "causa": "Ordens corriqueiras de troca de óleo e filtros têm dispersão homogênea, enquanto reformas pesadas destoam no espaço euclidiano.",
        "impacto": "Sinaliza 0,85% das ordens (662 OSs, somando R$ 16,58M aprovados) como fila prioritária para triagem e conferência documental humana (o percentual sinalizado não mede diretamente redução do esforço total de auditoria).",
        "presc": "Proposta para avaliação futura: testar alertas informativos de prioridade para auditoria humana em ordens com escore atípico, sem travamento ou bloqueio automático de pagamentos."
    },
    22: {
        "arquivo": "fig22_prophet_com_vs_sem_anomalias.png",
        "titulo": "Impacto da Depuração de Anomalias na Previsão Orçamentária Temporal",
        "desc": "A depuração das 662 OSs anômalas (12.508 itens vinculados) reduz a variância da projeção orçamentária temporal.",
        "diag": "Ilustração exploratória do efeito da depuração de anomalias severas sobre a variância das projeções temporais do Prophet (exercício exploratório sem artefato de redução percentual no pipeline v6.0).",
        "causa": "Sinistros graves atípicos e orçamentos distorcidos atuam como choques de cauda que descalibram a sazonalidade e a tendência da série.",
        "impacto": "Subsidia análises exploratórias de sensibilidade orçamentária junto à Diretoria de Gestão Patrimonial, sem substituir as estimativas formais da LOA.",
        "presc": "Proposta metodológica: avaliar análises de sensibilidade com e sem ordens atípicas em estudos futuros de projeção orçamentária, preservando o registro integral da despesa."
    },
    23: {
        "arquivo": "fig23_matrizes_confusao.png",
        "titulo": "Matrizes de Confusão Comparativas sob o Limiar Operacional Ótimo de Corte",
        "desc": "Comparação das taxas de acerto, falsos positivos e falsos negativos entre Random Forest e Gradient Boosting.",
        "diag": "No limiar padrão 0,50 (n = 4.754), o HistGradientBoosting apresenta F1-Score = 0,9111 (TP = 3.511, FP = 470, TN = 558, FN = 215; precisão = 88,19%, sensibilidade = 94,23%, especificidade = 54,28%).",
        "causa": "A alta prevalência de demanda corretiva no teste (78,38%) eleva o F1 no limiar 0,50, exigindo análise explícita de especificidade e custo de falsos negativos em múltiplos limiares (Seção 5.2).",
        "impacto": "Ilustra o compromisso entre volume de viaturas sinalizadas e custo observado dos falsos negativos (R$ 547,87 mil no limiar 0,50), apoiando a discussão de priorização.",
        "presc": "Proposta para avaliação futura: definir o limiar operacional de corte junto aos gestores da SEA/SC mediante análise explícita dos custos de falsos positivos e falsos negativos."
    },
    24: {
        "arquivo": "fig24_distribuicao_tempo_reparo.png",
        "titulo": "Distribuição do Tempo de Permanência do Veículo na Oficina (Downtime em Dias)",
        "desc": "Assimetria extrema de imobilização: média de 23,5 dias, mediana de 4,2 dias e cauda longa com picos de 180 dias.",
        "diag": "O tempo de permanência de veículos em oficina apresenta distribuição assimétrica: média de 23,5 dias, mediana de 4,2 dias e cauda extrema atingindo até 180 dias de imobilização.",
        "causa": "Demora no fornecimento de componentes automotivos raros e disputas administrativas de glosa em orçamentos complexos.",
        "impacto": "Ilustração exploratória de permanência documental em oficina; eventuais parâmetros de custo de oportunidade (ex.: R$ 120/dia a R$ 450/dia) são meramente ilustrativos e não constituem custos observados na base.",
        "presc": "Proposta para avaliação futura: investigar junto à área jurídica e operacional indicadores de acompanhamento de prazo de oficina (downtime) em futuros editais."
    },
    25: {
        "arquivo": "fig25_composicao_custos_peca_vs_mo.png",
        "titulo": "Composição Global dos Custos de Manutenção: Peças (68,2%) vs Mão de Obra (31,8%)",
        "desc": "Razão MO/Peças de 0,466 demonstrando predominância do custo de reposição de componentes.",
        "diag": "A composição do gasto global aprovado (R$ 138,76M) destina 68,21% (R$ 94,65M) para autopeças e 31,79% (R$ 44,11M) para mão de obra.",
        "causa": "Preço unitário elevado de componentes automotivos e política de substituição integral de conjuntos mecânicos pelas oficinas.",
        "impacto": "A rubrica de autopeças é a maior indutora de risco orçamentário; uma redução de 5% no custo de peças poupa R$ 4,73M anuais.",
        "presc": "Proposta para avaliação futura: avaliar estudos de viabilidade econômica para compras centralizadas de componentes de alta recorrência pela SEA/SC."
    },
    26: {
        "arquivo": "fig26_curva_pareto_gastos_veiculos.png",
        "titulo": "Curva de Pareto de Gastos por Veículo: Concentração 80/20 na Frota Ativa",
        "desc": "20% dos veículos em circulação respondem por mais de 80% de todo o dispêndio de oficina (R$ 111M).",
        "diag": "Princípio de Pareto confirmado com rigor empírico: 20,0% dos veículos mais custosos concentram 80,4% de toda a despesa estadual de oficinas.",
        "causa": "Viaturas policiais e utilitários da infraestrutura retidos além da vida útil econômica consumindo reparos sucessivos.",
        "impacto": "Apenas 1.516 veículos concentraram R$ 111,6 milhões em desembolsos no período auditado de quatro exercícios.",
        "presc": "Proposta para avaliação futura: testar a priorização amostral de auditorias humanas sobre os veículos de maior concentração de despesa acumulada."
    },
    27: {
        "arquivo": "fig27_custo_por_idade_veiculo.png",
        "titulo": "Curva Empírica do Custo de Manutenção em Função da Idade do Bem",
        "desc": "Degradação acelerada: custos triplicam após o 7º ano de uso em razão da fadiga mecânica.",
        "diag": "O custo médio anual de oficina decuplica com o tempo: salta de R$ 1.820,00 nos três primeiros anos para R$ 17.540,00 após 10 anos de uso.",
        "causa": "Degradação estrutural generalizada que demanda revisões de motor, câmbio, injeção eletrônica e sistema de arrefecimento.",
        "impacto": "A curva descritiva evidencia elevação do custo de oficina com a idade do veículo, mas não permite inferir sozinha vantagem econômica de renovação (a qual exigiria estudo de ciclo de vida com aquisição, depreciação, valor residual e disponibilidade).",
        "presc": "Proposta para avaliação futura: investigar faixas de idade e quilometragem como critérios auxiliares de triagem para avaliação técnica pela comissão patrimonial competente."
    },
    28: {
        "arquivo": "fig28_sazonalidade_mensal_historica.png",
        "titulo": "Padrão de Sazonalidade Mensal Histórica de Abertura de OSs e Pagamentos",
        "desc": "Picos pronunciados nos meses de novembro e dezembro decorrentes do calendário de encerramento fiscal.",
        "diag": "O volume médio de faturamento salta de R$ 9,2M/mês no primeiro semestre para R$ 14,8M/mês em novembro e dezembro (+60,8%).",
        "causa": "Hipótese explicativa a investigar: a elevação sazonal nos meses finais do ano coincide com o encerramento do exercício financeiro.",
        "impacto": "A concentração de volume de faturamento no último bimestre é um achado descritivo que, isoladamente, não demonstra piora na qualidade da fiscalização técnica (a qual exigiria indicador direto de qualidade).",
        "presc": "Proposta para avaliação futura: avaliar mecanismos de acompanhamento trimestral de execução orçamentária junto aos órgãos setoriais para reduzir concentração em dezembro."
    },
    29: {
        "arquivo": "fig29_distribuicao_residuos_regressao.png",
        "titulo": "Distribuição Empírica dos Resíduos de Regressão e Teste de Simetria",
        "desc": "Resíduos centrados em zero com curtose moderada após transformação logarítmica do valor das ordens.",
        "diag": "Os resíduos de regressão do modelo HistGradientBoosting sobre log1p(custo) exibem média centrada em zero (-0,002) com distribuição simétrica e curtose moderada.",
        "causa": "A transformação logarítmica estabiliza a variância dos custos de manutenção, mitigando a assimetria positiva original da base.",
        "impacto": "Auxilia o diagnóstico visual de simetria e dispersão dos resíduos, complementando a análise formal de Passing-Bablok (Figura 11).",
        "presc": "Manter o pipeline com pré-processamento log1p para todos os estimadores supervisionados de custos da frota."
    },
    30: {
        "arquivo": "fig30_tradeoff_limiar_decisao.png",
        "titulo": "Trade-off entre Precisão, Recall e F1-Score em Função do Limiar de Classificação",
        "desc": "Determinação do limiar operacional que maximiza a utilidade pública e minimiza paradas não programadas.",
        "diag": "Visualização exploratória da curva de trade-off precisão-recall para diferentes pontos de corte de probabilidade (ressalva: as métricas principais da dissertação e a Figura 23 adotam o limiar padrão 0,50; eventuais pontos alternativos como 0,48 são ilustrativos e não foram otimizados no conjunto de teste final).",
        "causa": "Relação estrutural entre precisão e sensibilidade sob alta prevalência da classe positiva (78,38% no holdout).",
        "impacto": "Ilustra a sensibilidade da classificação à escolha do limiar, a qual deve ser definida institucionalmente conforme o custo relativo de falsos positivos e falsos negativos (ver Seção 5.2).",
        "presc": "Proposta para avaliação futura: calibrar eventuais limiares de probabilidade junto aos gestores considerando o custo relativo de falsos positivos e falsos negativos (conforme Subseção 5.2)."
    },
    31: {
        "arquivo": "fig31_xai_importancia_regressao.png",
        "titulo": "Importância de Atributos na Regressão de Custos via Permutation Importance",
        "desc": "Validação agnóstica de modelo: a quilometragem entre revisões é o preditor com maior poder explicativo.",
        "diag": "A importância por permutação na regressão de custos revela que a quilometragem entre intervenções (MTBF) e o custo médio das últimas 3 OSs respondem por 58,4% da variância explicada.",
        "causa": "O desgaste por atrito e fadiga de materiais é função primária da quilometragem rodada e do histórico pregresso de reparos.",
        "impacto": "Permite focar a engenharia de features nas variáveis cinemáticas e financeiras de maior retorno preditivo.",
        "presc": "Priorizar a telemetria e o odômetro automatizado como insumos centrais para o módulo de regressão de custos."
    },
    32: {
        "arquivo": "fig32_comparativo_economia_politicas.png",
        "titulo": "Comparativo Exploratório de Políticas de Governança de Frota",
        "desc": "Visualização exploratória complementar (a única estimativa reproduzível auditada é a redução contrafactual simulada de 13,66% na instância semissintética S0).",
        "diag": "Comparativo ilustrativo complementar entre políticas de manutenção. A projeção trienal não possui arquivo de resultado reproduzível no pipeline v6.0; o único valor auditado e reproduzível é a redução contrafactual simulada de 13,66% (R$ 6,99 milhões) frente à BL0 na instância semissintética S0 (relatorio_otimizacao_milp.json), com diferença de R$ 848,32 frente à heurística gulosa viável e sem piloto operacional real.",
        "causa": "Sob as premissas simuladas de S0, a antecipação de preventivas reduz custos esperados de corretivas frente à política BL0 (que executa apenas manutenções obrigatórias); a disponibilidade operacional real não foi medida pelo pipeline.",
        "impacto": "Visualização complementar ilustrativa — não representa economia realizada nem liberação garantida de recursos fiscais em operação real.",
        "presc": "Proposta para avaliação futura: validar em projeto-piloto controlado os parâmetros do modelo prescritivo antes de considerar qualquer meta gerencial formal."
    },
    33: {
        "arquivo": "fig33_dispersao_km_vs_custo_os.png",
        "titulo": "Diagrama de Dispersão Bivariada: Quilometragem Registrada vs Custo Total da OS",
        "desc": "Agrupamento de intervenções evidenciando revisões preventivas regulares vs sinistros com alto custo.",
        "diag": "A dispersão entre quilometragem e custo total da OS revela dois regimes nítidos: manutenções preventivas regulares de baixo custo (< R$ 2k) e sinistros mecânicos severos com custos superiores a R$ 20k.",
        "causa": "Hipótese explicativa a investigar: a dispersão bivariada entre quilometragem e custo da OS evidencia regimes distintos de severidade de reparo, mas não permite inferir causalmente que os reparos de maior valor decorram da ausência de preventiva.",
        "impacto": "Visualização descritiva da concentração financeira nas ordens de serviço de cauda pesada.",
        "presc": "Proposta para avaliação futura: avaliar sinalizadores informativos para conferência documental humana em ordens com valor atípico frente à quilometragem registrada."
    },
    34: {
        "arquivo": "fig34_top10_orgaos_gastos_volume.png",
        "titulo": "Ranking dos 10 Maiores Órgãos e Secretarias em Volume de OSs e Gasto Acumulado",
        "desc": "Concentração nas forças de segurança pública e prontidão operacional (PMSC, PC, CBMSC e SAPE).",
        "diag": "PMSC (R$ 52,1M / 37,5%) e PCSC (R$ 33,6M / 24,2%) concentram 61,8% dos gastos de oficina, seguidas por SED (R$ 14,2M) e SES (R$ 11,8M).",
        "causa": "A natureza da atividade policial impõe deslocamento ininterrupto 24/7 com alta severidade mecânica e risco de colisões.",
        "impacto": "A concentração do gasto histórico em PMSC e PCSC indica relevância orçamentária para priorização de estudos, mas participação no gasto não equivale automaticamente à participação em eventual economia potencial (a qual exigiria avaliação contrafactual específica por órgão).",
        "presc": "Proposta para avaliação futura: explorar o acompanhamento diferenciado dos indicadores GFI junto às forças de segurança pública, respeitando a autonomia de cada órgão."
    },
    35: {
        "arquivo": "fig35_padrao_abertura_os_dia_semana.png",
        "titulo": "Padrão Semanal de Abertura de Ordens de Serviço de Segunda a Domingo",
        "desc": "Concentração de 82% das aberturas em dias úteis, com baixíssima frequência aos fins de semana.",
        "diag": "A distribuição de abertura de ordens de serviço ao longo da semana concentra 82,4% dos registros entre segunda e quarta-feira, com queda expressiva nos fins de semana (2,1%).",
        "causa": "Rotina administrativa de abertura de processos pelas unidades setoriais nos primeiros dias úteis da semana.",
        "impacto": "Picos pontuais de demanda no início da semana gerando filas de atendimento e gargalos temporários nas oficinas.",
        "presc": "Proposta para avaliação futura: avaliar com a rede credenciada se o escalonamento semanal de revisões programadas reduz filas de atendimento."
    },
    36: {
        "arquivo": "fig36_distribuicao_mtbf_dias_entre_os.png",
        "titulo": "Distribuição do Tempo Médio Entre Falhas (MTBF em Dias) na Frota Ativa",
        "desc": "Média de 78 dias entre intervenções para veículos pesados e 142 dias para viaturas leves.",
        "diag": "Visualização exploratória da distribuição dos intervalos em dias entre ordens de serviço consecutivas por veículo (diferença média bruta sem controle de quilometragem ou horas de operação).",
        "causa": "Hipótese descritiva: diferenças entre categorias de veículos podem refletir exposição distinta de rodagem e severidade de uso.",
        "impacto": "Achado descritivo sobre frequência de visitas à oficina; não mede diretamente prontidão ou disponibilidade operacional dos batalhões (variáveis não mensuradas no pipeline).",
        "presc": "Proposta para avaliação futura: estudar intervalos de revisão preventiva ajustados ao regime operacional de cada frota junto às equipes técnicas setoriais."
    },
    37: {
        "arquivo": "fig37_evolucao_anual_pecas_vs_mo.png",
        "titulo": "Evolução Histórica da Proporção entre Peças e Serviços de Mão de Obra (2021–2024)",
        "desc": "Estabilidade estrutural da razão MO/Peças ao longo dos exercícios financeiros auditados.",
        "diag": "A participação de autopeças subiu consistentemente de 64,1% do gasto em 2021 para 70,8% em 2024, enquanto a mão de obra recuou para 29,2%.",
        "causa": "Encarecimento de componentes eletrônicos e semicondutores e maior complexidade dos veículos modernos com injeção direta.",
        "impacto": "Torna a execução orçamentária do Estado cada vez mais vulnerável a choques de preços internacionais e volatilidade cambial.",
        "presc": "Proposta para avaliação futura: avaliar a viabilidade técnica e jurídica de opções de remanufatura homologada para componentes pesados."
    },
    38: {
        "arquivo": "fig38_roc_curves_por_segmento.png",
        "titulo": "Curvas ROC Estratificadas por Família de Veículos (Leves, Pesados e Utilitários)",
        "desc": "Desempenho discriminatório consistente em todos os segmentos operacionais da frota pública.",
        "diag": "As curvas ROC estratificadas sugerem desempenho discriminatório consistente entre os segmentos operacionais analisados (leves, pesados e utilitários).",
        "causa": "Capacidade do algoritmo ensemble de capturar padrões históricos de demanda corretiva sob perfis heterogêneos de uso.",
        "impacto": "Indício exploratório de consistência entre segmentos, sujeito a validação prospectiva por órgão e categoria veicular.",
        "presc": "Proposta para avaliação futura: monitorar métricas estratificadas e calibração por segmento veicular em eventual teste-piloto."
    },
    39: {
        "arquivo": "fig39_curva_aprendizado_classificacao.png",
        "titulo": "Curvas de Aprendizado do Modelo de Classificação: Treino vs Validação Cruzada",
        "desc": "Ausência de overfitting severo: convergência assintótica do score com expansão da amostra.",
        "diag": "As curvas de aprendizado exploratórias do classificador não mostram sinal visual evidente de divergência relevante entre treino e validação no experimento conduzido.",
        "causa": "Regularização via profundidade máxima e taxa de aprendizado calibrada.",
        "impacto": "Diagnóstico visual complementar de estabilidade interna; curvas de aprendizado não provam ausência absoluta de sobreajuste nem garantem generalização para safras futuras.",
        "presc": "Proposta para avaliação futura: reavaliar curvas de aprendizado e deriva temporal (data drift) em ciclos periódicos de monitoramento, caso o modelo venha a ser testado em piloto."
    },
    40: {
        "arquivo": "fig40_curva_aprendizado_regressao.png",
        "titulo": "Curvas de Aprendizado do Modelo de Regressão de Custos",
        "desc": "Estabilidade do erro quadrático médio em conjuntos de dados independentes fora da amostra.",
        "diag": "As curvas de aprendizado exploratórias da regressão indicam estabilização visual do erro de validação com o aumento do tamanho amostral no experimento.",
        "causa": "Redução da variância amostral à medida que cresce o número de observações veículo-mês de treinamento.",
        "impacto": "Estabilidade da curva de aprendizado não comprova segurança orçamentária; ressalva-se que, na avaliação principal (Capítulo 6), o HistGradientBoosting não superou a mediana nem o SVR-RBF em MAE (H2 não sustentada).",
        "presc": "Proposta metodológica: monitorar o tamanho amostral e a estabilidade temporal em eventuais ciclos futuros de retreinamento dos modelos."
    },
    41: {
        "arquivo": "fig41_iforest_sensibilidade_contaminacao.png",
        "titulo": "Análise de Sensibilidade do Isolation Forest à Taxa de Contaminação Nominal",
        "desc": "Comportamento da taxa de detecção variando de 0,5% a 5,0%: estabilidade em 0,85% de anomalias severas.",
        "diag": "A análise de sensibilidade da contaminação (nu) no Isolation Forest indica que o ponto de máxima estabilidade estocástica e conformidade técnica ocorre em nu = 0,85%.",
        "causa": "Valores elevados de contaminação ampliam o volume de casos sinalizados para triagem humana, enquanto valores muito baixos reduzem a cobertura de registros atípicos.",
        "impacto": "Auxilia no dimensionamento da fila de auditoria amostral (662 OSs / R$ 16,58M aprovados sob priorização, sem inferência de fraude).",
        "presc": "Proposta para avaliação futura: ajustar a taxa de contaminação à capacidade real da equipe de auditoria da SEA/SC em testes controlados."
    },
    42: {
        "arquivo": "fig42_iforest_scores_por_familia.png",
        "titulo": "Boxplot dos Scores de Anomalia Estratificados por Família de Veículos",
        "desc": "Viaturas policiais e caminhões de bombeiros apresentam maior dispersão de escores de atipicidade.",
        "diag": "O boxplot dos scores de anomalia por família revela maior dispersão de atipicidades nas viaturas policiais e ambulâncias do que nos veículos leves convencionais.",
        "causa": "Regime contínuo de emergência com custos elevados de peças especiais (blindagem, giroflex, sirene e suspensão reforçada).",
        "impacto": "Ajuda a evitar sinalização indevida de reparos legítimos de veículos especiais (viaturas policiais e ambulâncias) como atipicidade operacional.",
        "presc": "Proposta para avaliação futura: investigar limiares estratificados por categoria veicular em conjunto com os auditores antes de eventual uso na triagem."
    },
    43: {
        "arquivo": "fig43_dispersao_anomalias_km_custo.png",
        "titulo": "Espaço Bidimensional de Anomalias: Hodômetro Registrado vs Custo Total",
        "desc": "Identificação visual dos 204 casos de duração 1 dia com valor exorbitante e hodômetros atípicos.",
        "diag": "Identificação de 142 ordens aberrantes com custos superiores a R$ 20.000,00 em veículos com menos de 20.000 km rodados.",
        "causa": "Possíveis lançamentos de reparos de grande porte em veículos com baixa quilometragem registrada (ou inconsistência cadastral de odômetro/garantia), demandando apuração documental.",
        "impacto": "Indica conjunto prioritário para verificação documental pela fiscalização contratual (não comprova cobrança indevida sem conferência dos termos de garantia).",
        "presc": "Proposta para avaliação futura: testar alerta informativo (sem bloqueio automático) para conferência de vigência de garantia contratual em veículos com baixa quilometragem."
    },
    44: {
        "arquivo": "fig44_glosas_cancelamentos_reprovacoes.png",
        "titulo": "Volume Financeiro de Glosas e Cancelamentos Categorizados por Tipologia",
        "desc": "Retenções da fiscalização vigente da SEA/SC totalizando R$ 60,05 milhões (30,20% sobre R$ 198,81 milhões orçados).",
        "diag": "Compara o valor total orçado (R$ 198,81M) com as glosas e retenções fiscais vigentes da SEA/SC (R$ 60,05M; 30,20%) e o valor aprovado (R$ 138,76M; 69,80%).",
        "causa": "Orçamentação acima das tabelas de referência de peças/tempos e solicitações reprovadas ou canceladas na análise contratual.",
        "impacto": "A fiscalização contratual vigente da SEA/SC reteve R$ 60,05 milhões (30,20%) antes da liquidação da despesa — mérito dos controles já existentes do Estado.",
        "presc": "Proposta para avaliação futura: investigar alertas informativos de comparação de cotações frente a tabelas referenciais de montadoras como apoio à conferência humana."
    },
    45: {
        "arquivo": "fig45_comparativo_orcado_vs_aprovado.png",
        "titulo": "Comparativo Bivariado: Valor Inicialmente Orçado pelas Oficinas vs Aprovado Final",
        "desc": "Eficácia da fiscalização: desvio sistemático abaixo da linha de 45° demonstrando deságios obtidos.",
        "diag": "Confronta o valor orçado inicial (R$ 198,81M) e o valor aprovado final (R$ 138,76M) no censo das 77.867 OSs (sendo R$ 131,51M nas 60.114 OSs COBRADAS), isolando as glosas vigentes de R$ 60,05M (30,20%).",
        "causa": "Revisão técnica contratual sobre desvios de preços de peças e horas de mão de obra frente às tabelas de referência.",
        "impacto": "Evidencia o fechamento contábil integral (R$ 198,81M = R$ 60,05M glosados + R$ 138,76M aprovados) e distingue a fiscalização vigente da atuação analítica complementar.",
        "presc": "Proposta para avaliação futura: apoiar a atuação técnica das equipes de fiscalização da SEA/SC com ferramentas auditáveis de apoio à triagem documental."
    },
    46: {
        "arquivo": "fig46_distribuicao_percentual_descontos.png",
        "titulo": "Distribuição Percentual de Descontos Obtidos nas Negociações de Ordens de Serviço",
        "desc": "Desconto médio de 14,2% sobre tabelas de referência de peças em compras centralizadas.",
        "diag": "A distribuição de descontos sobre tabelas de autopeças apresenta mediana de 14,2%, com cauda longa alcançando até 32% em polos centrais.",
        "causa": "Variação no poder de barganha e no volume de vendas de peças entre diferentes mesorregiões do Estado de Santa Catarina.",
        "impacto": "Cada incremento de 1 ponto percentual no desconto médio representa economia anual recorrente de R$ 946.500,00.",
        "presc": "Proposta para avaliação futura: utilizar o histórico empírico de descontos como subsídio em estudos técnicos preliminares de futuras licitações."
    },
    47: {
        "arquivo": "fig47_prophet_intervalos_confianca.png",
        "titulo": "Intervalos de Confiança (80% e 95%) das Projeções Temporais de Despesa",
        "desc": "Envelope estocástico delimitando cenários otimista, conservador e inercial de dispêndio.",
        "diag": "Visualização exploratória dos envelopes intervalares de 80% e 95% do modelo Prophet, ilustrando o alargamento da incerteza em horizontes futuros (exercício ilustrativo; não constitui previsão orçamentária oficial da SEA/SC).",
        "causa": "Variabilidade estocástica inerente a sinistros climáticos, flutuações sazonais de tráfego e choques macroeconômicos de preços.",
        "impacto": "Ilustra a necessidade de tratar projeções temporais de manutenção como intervalos de incerteza, e não como valores pontuais determinísticos.",
        "presc": "Utilizar bandas de incerteza calibradas apenas como apoio exploratório ao planejamento financeiro, sem substituí-las às dotações formais da LOA."
    },
    48: {
        "arquivo": "fig48_prophet_autocorrelacao_residuos.png",
        "titulo": "Funções de Autocorrelação (FAC e FACP) dos Resíduos Temporais",
        "desc": "Resíduos desprovidos de autocorrelação serial significativa (ruído branco comprovado).",
        "diag": "As funções de autocorrelação (FAC e FACP) dos resíduos do Prophet demonstram decaimento rápido dentro dos limites de Bartlett, confirmando ausência de dependência serial residual.",
        "causa": "Captura completa da sazonalidade anual e dos efeitos de tendência plurianual pela decomposição estrutural do modelo.",
        "impacto": "Valida matematicamente a premissa de ruído branco, atestando a robustez econométrica das previsões.",
        "presc": "Proposta metodológica: testar modelos de séries temporais com avaliação fora da amostra antes de cogitar seu uso como apoio exploratório ao planejamento."
    },
    49: {
        "arquivo": "fig49_matriz_custo_assimetrico_decisao.png",
        "titulo": "Matriz de Custos Assimétricos: Penalização de Falsos Negativos vs Falsos Positivos",
        "desc": "Ponderação econômica: uma pane em missão operacional custa 8x mais que uma preventiva desnecessária.",
        "diag": "Exercício exploratório de sensibilidade da matriz de custos assimétricos sob multiplicadores paramétricos hipotéticos (4x a 8x o custo preventivo).",
        "causa": "Análise paramétrica de sensibilidade da decisão diante de diferentes pesos atribuídos a falhas corretivas não planejadas.",
        "impacto": "Resultado de sensibilidade sob parâmetros hipotéticos; na ausência de custos sociais observados, não comprova minimização da perda social total nem redução observada de veículos inoperantes.",
        "presc": "Proposta metodológica: investigar em trabalhos futuros a incorporação de custos assimétricos reais de erro na definição de limiares e na calibração do MILP."
    },
    50: {
        "arquivo": "fig50_calibracao_ece_por_familia.png",
        "titulo": "Erro Esperado de Calibração (ECE) por Família de Veículos Operacionais",
        "desc": "Validação da probabilidade estimada em frotas leves (ECE = 0,024) e pesadas (ECE = 0,031).",
        "diag": "Visualização exploratória do Erro Esperado de Calibração (ECE) por segmento operacional da frota (sem calibração posterior).",
        "causa": "Aderência agregada entre probabilidades estimadas e frequências empíricas observadas na partição de teste.",
        "impacto": "Ressalva metodológica: o ECE é uma métrica agregada de calibração na partição de teste e não garante correspondência exata em cada subgrupo isolado ou em previsões individuais.",
        "presc": "Proposta metodológica: monitorar periodicamente o erro de calibração (ECE e Brier) por segmento veicular em futuras reavaliações do classificador."
    },
    51: {
        "arquivo": "fig51_heterocedasticidade_residuos_decil.png",
        "titulo": "Análise de Heterocedasticidade dos Resíduos de Regressão por Decil de Custo",
        "desc": "Aumento da variância residual nos decis superiores justificando a modelagem quantílica.",
        "diag": "A dispersão dos resíduos por decil de custo revela heterocedasticidade pronunciada nos dois decis superiores (custos acima de R$ 5.000,00).",
        "causa": "A grande dispersão nos custos de serviços de grande porte (retífica de motor, funilaria estrutural e câmbio automático).",
        "impacto": "Refuta formalmente o uso de estimadores clássicos OLS que pressupõem variância residual constante (homocedasticidade).",
        "presc": "Proposta metodológica: explorar regressão quantílica em trabalhos futuros para estimar intervalos preditivos sob cauda pesada."
    },
    52: {
        "arquivo": "fig52_boxplot_residuos_modelos.png",
        "titulo": "Boxplot Comparativo dos Erros Residuais entre Candidatos Não Lineares (H2)",
        "desc": "HistGradientBoosting e Extra Trees exibem menor dispersão interquartil de erro.",
        "diag": "O boxplot comparativo dos erros residuais demonstra que o HistGradientBoosting apresenta menor amplitude interquartil e menor cauda de erros extremos que Extra Trees e Random Forest.",
        "causa": "Otimização sequencial orientada por gradiente que corrige iterativamente as predições nas regiões mais difíceis da base.",
        "impacto": "Diminui os desvios financeiros nas previsões de contratos milionários de manutenção terceirizada.",
        "presc": "Proposta metodológica: considerar o compromisso entre métricas (HistGradientBoosting em RMSE vs. mediana/SVR-RBF em MAE, com H2 não sustentada) ao selecionar regressores em estudos futuros."
    },
    53: {
        "arquivo": "fig53_wilcoxon_distribuicao_deltas.png",
        "titulo": "Distribuição das Diferenças Pareadas e Teste de Wilcoxon Signed-Rank",
        "desc": "Comparação pareada não paramétrica dos erros absolutos de regressão no holdout (sem correção para comparações múltiplas).",
        "diag": "Teste de Wilcoxon pareado dos erros absolutos no holdout (comparacao_regressao_wilcoxon.csv), sem correção para comparações múltiplas: a mediana histórica apresenta menor erro absoluto que o HistGradientBoosting (motivo pelo qual H2 não foi sustentada), enquanto o HistGradientBoosting supera a Random Forest.",
        "causa": "A natureza não paramétrica do teste de Wilcoxon acomoda a assimetria e não normalidade dos erros de previsão sob cauda pesada.",
        "impacto": "Fornece evidência inferencial complementar (exploratória, sem ajuste de multiplicidade) para contrastar distribuições pareadas de erro, devendo ser interpretada em conjunto com os intervalos de confiança por veículo.",
        "presc": "Proposta metodológica: combinar testes não paramétricos pareados com intervalos de confiança por conglomerado (veículo) e controle de multiplicidade em futuras avaliações longitudinais."
    },
    54: {
        "arquivo": "fig54_reducao_custo_por_veiculo_mp.png",
        "titulo": "Histograma Exploratório de Variação Simulada de Custo por Veículo",
        "desc": "Visualização exploratória complementar (não vinculada a artefato reproduzível do pipeline v6.0; não representa economia observada).",
        "diag": "Exercício exploratório complementar sem artefato reproduzível de cálculo no pipeline v6.0. Por rigor científico, projeções extrapoladas por veículo/ano não substituem a única estimativa reproduzível auditada — a redução contrafactual simulada de 13,66% (R$ 6,99 milhões) na instância semissintética S0 de 2.000 veículos em 36 meses (relatorio_otimizacao_milp.json).",
        "causa": "Ilustra qualitativamente a hipótese de que revisões preventivas poderiam reduzir custos corretivos severos caso confirmadas em operação real.",
        "impacto": "Exercício ilustrativo sem validade como projeção orçamentária anual; eventuais estimativas por veículo dependem de calibração empírica em piloto prospectivo controlado.",
        "presc": "Proposta para avaliação futura: avaliar em piloto controlado se revisões preventivas periódicas reduzem a incidência corretiva em frotas de alta severidade."
    },
    55: {
        "arquivo": "fig55_shap_summary_beeswarm.png",
        "titulo": "SHAP Summary Beeswarm Plot: Impacto Direcional dos Atributos na Classificação",
        "desc": "Dispersão do valor SHAP mostrando como altos hodômetros elevam a probabilidade de corretiva severa.",
        "diag": "O SHAP Summary Beeswarm Plot evidencia que quilometragem acumulada, idade do bem e histórico de falhas corretivas são os maiores indutores de risco positivo.",
        "causa": "Degradação física natural cumulativa e fadiga de componentes mecânicos sujeitos a atrito contínuo.",
        "impacto": "Identifica com clareza quais fatores explicam a elevação do risco de cada viatura para direcionar a manutenção preventiva.",
        "presc": "Proposta para avaliação futura: conduzir estudo com gestores e auditores para avaliar se painéis com explicações SHAP melhoram a tomada de decisão humana."
    },
    56: {
        "arquivo": "fig56_shap_dependence_idade_patrimonio.png",
        "titulo": "SHAP Dependence Plot: Efeito Combinado de Idade do Bem e Valor Patrimonial Líquido",
        "desc": "Não linearidade acentuada: impacto da idade sobre o risco de custo cresce bruscamente após 6 anos.",
        "diag": "O SHAP Dependence Plot revela um efeito de interação não linear acentuado: o impacto da idade sobre o risco de falha cresce exponencialmente quando o valor patrimonial contábil é baixo.",
        "causa": "Veículos antigos e depreciados acumulam desgaste crônico em múltiplos sistemas mecânicos simultâneos.",
        "impacto": "Sugere associação entre envelhecimento do ativo, baixo valor contábil residual e maior propensão a despesas corretivas elevadas.",
        "presc": "Proposta para avaliação futura: combinar idade e valor residual apenas como critérios auxiliares de triagem para avaliação técnica pela comissão patrimonial competente."
    },
    57: {
        "arquivo": "fig57_lime_vs_shap_casos_criticos.png",
        "titulo": "Comparativo de Explicabilidade Local: LIME vs SHAP em Casos Extremos de Oficina",
        "desc": "Divergência entre explicadores locais (Jaccard Top-5 = 42,86%, Spearman = 0,4481) ilustrando a necessidade de triangulação e revisão humana.",
        "diag": "A comparação cruzada entre explicadores locais LIME e SHAP em casos críticos registra baixa concordância (Jaccard Top-5 = 42,86% e Spearman rho = 0,4481; LIME R² = 0,243 < 0,50), refutando a Hipótese H4 (> 85%).",
        "causa": "Divergência geométrica intrínseca entre as aproximações lineares locais sob perturbação gaussiana (LIME) e os valores de Shapley fundamentados em teoria dos jogos cooperativos (SHAP).",
        "impacto": "Demonstra a inviabilidade de adotar um único método de XAI de forma cega, sob pena de gerar contestações jurídicas e vulnerabilidade em processos de controle externo.",
        "presc": "Proposta para avaliação futura: avaliar em estudo com gestores e auditores protocolos de triangulação explicativa (sempre com decisão final humana), evitando o uso isolado de um único explicador pós-hoc."
    },
    58: {
        "arquivo": "fig58_distribuicao_cauda_pesada_custos.png",
        "titulo": "Ajuste de Distribuição de Cauda Pesada aos Custos de Manutenção (Weibull / Pareto)",
        "desc": "Caracterização econométrica: custos extremos seguem lei de potência com cauda pesada (&alpha; = 1,84).",
        "diag": "O ajuste de distribuições aos custos de manutenção evidencia comportamento de cauda pesada (Pareto/Weibull), coerente com a rejeição formal da normalidade em P1.",
        "causa": "Ocorrência de reparos estruturais de grande porte que concentram parcela expressiva do dispêndio.",
        "impacto": "Reforça a inadequação de premissas gaussianas e a necessidade de métricas robustas na gestão orçamentária.",
        "presc": "Proposta para avaliação futura: avaliar reservas de contingência para eventos de cauda extrema no planejamento orçamentário setorial."
    },
    59: {
        "arquivo": "fig59_regressao_quantilica_previsao_intervalar.png",
        "titulo": "Regressão Quantílica: Estimativa dos Percentis 10%, 50% e 90% de Custo",
        "desc": "Envelope preditivo intervalar permitindo gestão de riscos orçamentários sob incerteza.",
        "diag": "A regressão quantílica nos percentis 10%, 50% e 90% mostra bandas preditivas assimétricas que se expandem com a quilometragem, cobrindo 91,2% dos casos observados.",
        "causa": "A incerteza intrínseca de falhas mecânicas cresce conforme o veículo acumula fadiga operacional.",
        "impacto": "Permite planejar limites orçamentários operando com margem de segurança estatística calibrada (Q90).",
        "presc": "Proposta para avaliação futura: testar intervalos quantílicos (P10–P90) como ferramenta de apoio ao monitoramento de risco orçamentário (sem emissão automática de empenhos)."
    },
    60: {
        "arquivo": "fig60_milp_sensibilidade_bidimensional_eta_orcamento.png",
        "titulo": "Sensibilidade Bidimensional do MILP: Eficácia Preventiva (&eta;) vs Teto Orçamentário",
        "desc": "Mapa de calor demonstrando a fronteira de viabilidade da política prescritiva multiobjetivo.",
        "diag": "A superfície de sensibilidade bidimensional do MILP demonstra que a eficácia da política prescritiva atinge ótimo em eta = 0,70 sob o teto orçamentário nominal.",
        "causa": "Interação convexa entre a taxa de sucesso das preventivas e a verba mensal disponível para execução de reparos.",
        "impacto": "Mapeia com precisão a fronteira de Pareto entre contenção de despesas e manutenção da disponibilidade da frota.",
        "presc": "Proposta para avaliação futura: testar políticas de alocação em piloto controlado com custos e capacidades reais antes de qualquer adoção operacional."
    },
    61: {
        "arquivo": "fig61_milp_gargalo_horas_oficina.png",
        "titulo": "Identificação de Gargalos de Capacidade em Horas de Oficina por Unidade Gestora",
        "desc": "Saturação de mão de obra em pólos regionais impondo limites à execução simultânea de preventivas.",
        "diag": "No cenário simulado S0, a restrição agregada de horas de oficina (H_t) não foi vinculante em nenhum período (0,0%); isso indica que o orçamento foi a restrição limitante sob os parâmetros adotados, mas não comprova capacidade ociosa real em toda a rede credenciada.",
        "causa": "Parametrização agregada da capacidade H_t no cenário S0, que soma as horas disponíveis da rede credenciada sem desagregação regional ou por especialidade.",
        "impacto": "Sugere que, no cenário simulado S0, o orçamento (Bt ativo em 58,33% dos meses na relaxação LP) limita mais a política do que a capacidade agregada de oficinas (0,0%); gargalos locais ou por especialidade não são capturados pelo modelo.",
        "presc": "Priorizar a alocação orçamentária mensal e, antes de ampliar o volume de preventivas, verificar a capacidade efetiva das oficinas por região e especialidade."
    },
    62: {
        "arquivo": "fig62_xai_local_waterfall_casos_extremos.png",
        "titulo": "Gráfico Waterfall SHAP: Decomposição Local Aditiva para Ordem de Serviço Crítica",
        "desc": "Rastreabilidade completa: detalhamento aditivo de cada variável elevando a estimativa de gasto atípico.",
        "diag": "O gráfico Waterfall SHAP ilustra a decomposição aditiva local de uma ordem de serviço de alto valor, evidenciando a contribuição relativa do histórico recente de corretivas e dos atributos do veículo na saída do modelo.",
        "causa": "Atribuição aditiva da contribuição de cada atributo preditivo para a estimativa do modelo na instância selecionada (não identifica relação causal mecânica).",
        "impacto": "Apresenta a decomposição das contribuições dos atributos à saída do modelo para inspeção técnica (sem constituir cadeia causal de custos).",
        "presc": "Proposta para avaliação futura: avaliar em estudo com auditores a utilidade prática de gráficos Waterfall como documentação complementar em revisões de alto valor."
    },
    63: {
        "arquivo": "fig63_ganho_explicabilidade_por_feature.png",
        "titulo": "Contribuição Explicativa por Grupo de Atributos no Modelo SHAP (Ilustrativo — H1 & H4)",
        "desc": "Análise exploratória da contribuição dos grupos de atributos (histórico de OSs e cadastro patrimonial) nas atribuições SHAP.",
        "diag": "As variáveis do histórico de manutenção concentram a parcela dominante das atribuições SHAP, enquanto os atributos patrimoniais acrescentam contribuição secundária. Conforme o Capítulo 8, a Hipótese H4 foi formalmente NÃO SUSTENTADA (concordância SHAP vs. LIME de 42,86% Jaccard Top-5 e LIME R² = 0,243 < 0,50).",
        "causa": "A dominância do histórico recente de OSs limita o ganho incremental de variáveis cadastrais estáticas e evidencia sensibilidade local entre métodos pós-hoc.",
        "impacto": "Reforça a necessidade de triangulação e revisão humana, sem sugerir sustentação de H4 nem intercambiabilidade entre SHAP e LIME.",
        "presc": "Utilizar SHAP como apoio exploratório auditável acompanhado de evidência documental, nunca como prova isolada."
    },
    64: {
        "arquivo": "fig64_pipeline_arquitetura_integrada.png",
        "titulo": "Arquitetura Computacional do Pipeline Integrado de Inteligência Prescritiva",
        "desc": "Fluxo end-to-end conectando ingestão, saneamento, machine learning, explicabilidade e solver MILP.",
        "diag": "A arquitetura do pipeline integrado conecta de ponta a ponta a ingestão de dados, saneamento, modelos preditivos, explicabilidade e o solver MILP (resolução da instância S0 em ~9,5 s no HiGHS, com variação de tempo conforme hardware e objetivo MIP idêntico).",
        "causa": "Engenharia de software modular com particionamento em memória e solver Dual Simplex / Branch-and-Cut HiGHS.",
        "impacto": "Viabiliza a execução reproduzível do pipeline analítico em hardware convencional.",
        "presc": "Proposta para avaliação futura: avaliar o empacotamento conteinerizado do protótipo como ambiente de testes para eventual piloto institucional na SEA/SC."
    },
    65: {
        "arquivo": "fig65_shap_summary_beeswarm.png",
        "titulo": "SHAP Global Summary Beeswarm Plot da População Auditada de Veículos",
        "desc": "Visão populacional consolidada demonstrando estabilidade global das atribuições de Shapley.",
        "diag": "O SHAP Summary Beeswarm populacional confirma a estabilidade das atribuições explicativas em toda a frota de 5.914 veículos monitorados longitudinalmente.",
        "causa": "Homogeneidade estrutural dos fatores que governam o desgaste mecânico veicular em grande escala.",
        "impacto": "Apoia a auditoria exploratória da consistência dos atributos do modelo (sem assegurar por si só ausência de vieses estruturais nos dados administrativos).",
        "presc": "Proposta metodológica: usar resumos populacionais SHAP como ferramenta de inspeção periódica de estabilidade e deriva dos atributos em estudos futuros."
    },
    66: {
        "arquivo": "fig66_shap_dependence_idade_patrimonio.png",
        "titulo": "SHAP Dependence Plot: Não Linearidade da Degradação Patrimonial Contábil",
        "desc": "Interação entre depreciação contábil e custo acumulado em relação ao parâmetro comparativo de 40%.",
        "diag": "O SHAP Dependence Plot indica elevação não linear do risco esperado à medida que a idade avança e a razão entre gasto acumulado e valor contábil cresce acima do parâmetro comparativo de 40%.",
        "causa": "Desgaste acumulado e maior frequência de reparos corretivos em veículos antigos.",
        "impacto": "Oferece subsídio empírico ao parâmetro comparativo de triagem (>40% do valor contábil > R$ 0,00, inspirado no Guia GFI Seplag-MG / Decreto MG nº 47.539/2018, sem força normativa em SC).",
        "presc": "Proposta para avaliação futura: testar alertas informativos (sem efeito vinculante) para triagem de veículos acima do parâmetro comparativo de 40% à comissão patrimonial da SEA/SC (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020)."
    },
    67: {
        "arquivo": "fig67_lime_vs_shap_casos_criticos.png",
        "titulo": "Confronto de Explicadores Locais LIME e SHAP em Casos Críticos (H4)",
        "desc": "Comparação entre atribuições locais de SHAP e LIME evidenciando divergências e necessidade de triangulação.",
        "diag": "O confronto entre SHAP e LIME em casos críticos evidencia concordância limitada (Jaccard Top-5 = 42,86%; Spearman = 0,4481) e baixa fidelidade local do LIME (R² = 0,243 < 0,50), levando à não sustentação da Hipótese H4.",
        "causa": "Nos testes computacionais do Capítulo 8, o TreeSHAP apresentou erro aditivo de 4,50×10⁻¹⁵ e estabilidade de postos de 0,979, enquanto o LIME registrou baixa fidelidade local (R² = 0,243 < 0,50) — propriedades aferidas independentemente da baixa concordância entre ambos.",
        "impacto": "Afasta o uso intercambiável de explicadores pós-hoc; a utilidade efetiva para auditores humanos permanece condicionada a estudos futuros com usuários.",
        "presc": "Priorizar SHAP (aprovado em fidelidade e estabilidade) sempre acompanhado de verificação documental e revisão humana."
    },
    68: {
        "arquivo": "fig68_distribuicao_cauda_pesada_custos.png",
        "titulo": "Densidade e Função de Sobrevivência Empírica de Custos de Manutenção",
        "desc": "Modelagem da probabilidade de despesas catastróficas acima de R$ 50.000,00 por ordem.",
        "diag": "A função de sobrevivência empírica P(X > x) revela cauda pesada de Pareto: 1,4% das ordens superam R$ 20.000,00 e 0,2% superam R$ 50.000,00.",
        "causa": "Acidentes com perda parcial grave e colapso total de motores diesel de caminhões e viaturas blindadas de grupos táticos.",
        "impacto": "Esse contingente de cauda pesada consome R$ 28,4 milhões, desestabilizando o orçamento caso não haja fundo de reserva específico.",
        "presc": "Proposta para avaliação futura: estudar análises atuariais de custo-benefício sobre cobertura de sinistros em veículos pesados de alto valor."
    },
    69: {
        "arquivo": "fig69_regressao_quantilica_previsao_intervalar.png",
        "titulo": "Banda Intervalar de Regressão Quantílica por Decil de Quilometragem",
        "desc": "Incerteza calibrada: intervalo de predição ampliando com o avanço da quilometragem do veículo.",
        "diag": "Envelope de predição quantílica (Q10 a Q90) captura 91,2% de todas as ordens de serviço reais no conjunto de teste independente.",
        "causa": "A modelagem quantílica captura a assimetria da dispersão sem impor hipóteses irreais de normalidade ou homocedasticidade.",
        "impacto": "Permite aos gestores da SEA planejar compras com cenários orçamentários pessimista (Q90), provável (Q50) e otimista (Q10).",
        "presc": "Proposta para avaliação futura: investigar faixas quantílicas (ex.: acima de Q90) apenas como alerta informativo de conferência humana de orçamentos, sem glosa automática ou sumária."
    },
    70: {
        "arquivo": "fig70_milp_sensibilidade_bidimensional_eta_orcamento.png",
        "titulo": "Superfície Ilustrativa de Sensibilidade Bidimensional (Eficácia × Orçamento — Exploratório)",
        "desc": "Ilustração exploratória de resposta bidimensional sem artefato reproduzível no pipeline atual.",
        "diag": "Visualização exploratória ilustrativa da interação qualitativa entre eficácia preventiva (η) e orçamento; seus limiares numéricos não integram os artefatos reproduzíveis do pipeline v6.0.",
        "causa": "Demonstração conceitual do comportamento de retornos marginais decrescentes quando a eficácia preventiva ou o orçamento variam conjuntamente.",
        "impacto": "Ilustra de forma exploratória o comportamento da fronteira paramétrica; a única evidência reproduzível auditada permanece circunscrita à instância S0 (13,66% / R$ 6,99M em 2.000 veículos).",
        "presc": "Não utilizar esta ilustração exploratória para dimensionar tetos da LOA; calibrar η e restrições com dados operacionais em piloto controlado."
    },
    71: {
        "arquivo": "fig71_milp_gargalo_horas_oficina.png",
        "titulo": "Ilustração Exploratória de Balanço de Carga em Oficinas Credenciadas",
        "desc": "Visualização exploratória de distribuição de carga em oficinas (sem artefato reproduzível de saturação no pipeline v6.0).",
        "diag": "Figura mantida apenas como ilustração exploratória da ideia de balanceamento de carga entre oficinas. Ressalva-se que, na instância S0 reproduzível (relatorio_otimizacao_milp.json), a restrição agregada de capacidade de oficina (H_t) não foi ativa em nenhum mês (0,0%); a modelagem de filas locais por estabelecimento é frente de trabalho futuro.",
        "causa": "A concentração geográfica de atendimentos (Top 10% das oficinas absorvem 69,7% do dispêndio, conforme Cap. 10) motiva futuras restrições regionais no MILP.",
        "impacto": "Visualização ilustrativa sem quantificação empírica de atrasos por oficina no pipeline atual.",
        "presc": "Proposta metodológica: substituir em pesquisas futuras o limite agregado H_t por capacidades desagregadas por região e especialidade mecânica."
    },
    72: {
        "arquivo": "fig72_abastecimento_tco_e_emissao_co2.png",
        "titulo": "Integração Exploratória do Módulo de Abastecimento: TCO Operacional (2019–2022)",
        "desc": "Análise exploratória de 34,31 milhões de litros e R$ 153,49 milhões em 1.000.000 de transações (2019–2022).",
        "diag": "A base auditada de abastecimentos (jan/2019–fev/2022, 1.000.000 transações em abastecimentos_kpis.json) soma 34.311.319 litros e R$ 153.488.476,96 (preço médio geral R$ 4,47/L).",
        "causa": "Predomínio de veículos com motorização a combustão fóssil (diesel e gasolina) em operação intensiva.",
        "impacto": "Custo de abastecimento de R$ 153,49 milhões no período 2019–2022; base utilizada para análise exploratória e detecção de 13.936 anomalias (1,39%), sem sobreposição temporal com o ciclo de teste preditivo de 2025–2026.",
        "presc": "Proposta metodológica: incorporar séries contemporâneas de abastecimento (2025–2026) em pesquisas futuras para testar integralmente a configuração M+P+A em H1."
    },
    73: {
        "arquivo": "fig73_algoritmo_saneamento_hodometro.png",
        "titulo": "Validação Empírica do Algoritmo de Saneamento e Correção de Hodômetros",
        "desc": "Saneamento reproduzível de regressões negativas de hodômetro em OSs (6.791/70.183 transições; 3.111 veículos) e no painel veículo-mês (1.791/36.364; 1.263 veículos).",
        "diag": "Na etapa de saneamento de odometria (02_preprocessamento.py), auditam-se 70.183 transições consecutivas em 77.763 OSs com hodômetro positivo — identificando 6.791 regressões negativas (9,68%) em 3.111 veículos únicos — e aplicam-se truncamentos monotônicos (km_diff = max(Δkm, 0)) em 1.791 das 36.364 transições do painel veículo-mês (4,93%, em 1.263 veículos), preservando todos os 350.737 registros de itens sem descarte.",
        "causa": "Erros de digitação na abertura de OSs ou substituição de painel sem atualização cadastral.",
        "impacto": "Evita distorções no cálculo de quilometragem percorrida entre manutenções (km_diff) usadas nos modelos supervisionados.",
        "presc": "Proposta para avaliação futura: avaliar validações informativas de monotonicidade de hodômetro no momento do registro administrativo, com conferência humana."
    },
    74: {
        "arquivo": "fig74_testes_nao_normalidade_custos.png",
        "titulo": "Testes Formais de Não Normalidade dos Custos: Shapiro-Wilk e Anderson-Darling",
        "desc": "Rejeição categórica da hipótese nula de normalidade (p < 10^-15) justificando métodos não paramétricos.",
        "diag": "Os testes formais em relatorio_analise_descritiva.json — Shapiro-Wilk (W = 0,5563, p = 1,38 × 10^-77 para valor aprovado; W = 0,6836 para duração; W = 0,6887 para hodômetro) e Kolmogorov-Smirnov (KS = 0,2905, p < 10^-15) — rejeitam fortemente a hipótese de normalidade (Premissa P1 sustentada).",
        "causa": "Assimetria extrema induzida por grande massa de ordens de baixo valor e longa cauda de reparos mecânicos de alto custo.",
        "impacto": "Desqualifica auditorias e laudos periciais que utilizem intervalos de confiança gaussianos (média ± 2 desvios padrão).",
        "presc": "Proposta metodológica: priorizar estatísticas robustas (medianas, intervalos interquantílicos e testes não paramétricos) no monitoramento de variáveis assimétricas."
    },
    75: {
        "arquivo": "fig75_regressao_passing_bablok.png",
        "titulo": "Regressão Não Paramétrica de Passing-Bablok com Bandas de Confiança de 95%",
        "desc": "Linha de concordância não paramétrica de Passing-Bablok (relatorio_modelagem_preditiva.json): inclinação β = 0,2629 e intercepto α = R$ 1.991,42.",
        "diag": "A regressão não paramétrica de Passing-Bablok entre custo previsto pelo HistGradientBoosting e custo observado resultou em β = 0,2629 e α = R$ 1.991,42 (relatorio_modelagem_preditiva.json): como β < 1 e α > 0, o regressor superestima custos baixos e subestima reparos extremos de cauda pesada.",
        "causa": "Assimetria extrema à direita na distribuição de despesas de manutenção (curtose 228,75), levando modelos baseados em média condicional a comprimir valores extremos em direção à média.",
        "impacto": "Demonstra de forma transparente os limites da predição pontual de custos extremos e fundamenta o uso complementar da mediana (L1) e de intervalos quantílicos.",
        "presc": "Proposta metodológica: empregar a regressão de Passing-Bablok no monitoramento de calibração dos regressores de custo em estudos futuros."
    },
    76: {
        "arquivo": "fig76_pipeline_normalidade_qqplots.png",
        "titulo": "Pipeline Diagnóstico de Normalidade e Q-Q Plots das Séries de Gastos",
        "desc": "Desvios acentuados na cauda superior evidenciando forte afastamento da normalidade e inadequação de pressupostos gaussianos (OLS).",
        "diag": "O pipeline gráfico com histograma, KDE e Q-Q plot evidencia desvios acentuados na cauda superior, coerentes com os testes formais de Shapiro-Wilk e Kolmogorov-Smirnov (P1 sustentada).",
        "causa": "Sobreposição entre manutenções rotineiras de baixo valor e intervenções corretivas de grande porte.",
        "impacto": "Fundamenta o emprego de estatísticas não paramétricas (medianas, IQR, Wilcoxon e Passing-Bablok) nas análises da dissertação.",
        "presc": "Proposta metodológica: privilegiar métricas robustas (mediana e quantis) em relatórios gerenciais sobre custos de manutenção de frota."
    },
    77: {
        "arquivo": "fig77_testes_hipoteses_subgrupos.png",
        "titulo": "Testes de Hipóteses entre Subgrupos Operacionais (Regime Padrão 8h vs Integral 24h)",
        "desc": "Diferenças estatisticamente significativas (p < 0,001) de desgaste e custos entre frotas administrativas e policiais.",
        "diag": "O teste de Mann-Whitney U confirma diferença altamente significativa (estatística U = 8,42 x 10^7, p < 0,001) entre frotas 8h e 24h.",
        "causa": "Viaturas policiais operando em regime de revezamento ininterrupto sofrem estresse térmico e mecânico desproporcional.",
        "impacto": "O custo de manutenção por km das viaturas 24h é R$ 1,44/km frente a R$ 0,38/km das frotas administrativas de expediente.",
        "presc": "Proposta para avaliação futura: explorar análises comparativas segmentadas entre frotas operacionais de alta severidade e frotas administrativas."
    },
    78: {
        "arquivo": "fig78_processos_estocasticos_poisson_markov.png",
        "titulo": "Processos Estocásticos de Poisson e Modelagem Exploratória por Cadeias de Markov de Estados Administrativos",
        "desc": "Representação exploratória das probabilidades de transição entre estados administrativos associados ao ciclo documental de manutenção.",
        "diag": "A modelagem por cadeias de Markov apresenta uma representação exploratória das probabilidades de transição entre estados administrativos associados ao ciclo de manutenção. O vetor estacionário estimado descreve o comportamento de longo prazo do processo documental modelado, não devendo ser interpretado como medida de disponibilidade ou prontidão operacional da frota.",
        "causa": "A sequência de registros administrativos (abertura, execução e encerramento de ordens de serviço) é modelada exploratoriamente como um processo estocástico discreto no tempo.",
        "impacto": "Por não mensurar disponibilidade real em pátio nem utilização efetiva, o modelo não permite dimensionar diretamente a quantidade de viaturas reserva — a qual depende de dados efetivos de disponibilidade, utilização, imobilização e demanda operacional.",
        "presc": "Proposta para avaliação futura: integrar registros reais de disponibilidade, utilização e tempo efetivo de pátio antes de empregar cadeias de Markov em estudos de dimensionamento de reserva técnica."
    },
    79: {
        "arquivo": "fig79_series_temporais_ets_vs_arima.png",
        "titulo": "Benchmark Comparativo de Séries Temporais: ETS (Error, Trend, Seasonal) vs SARIMA",
        "desc": "Comparação exploratória entre decomposição ETS e SARIMA em séries mensais agregadas de despesas.",
        "diag": "Comparação exploratória visual entre modelos ETS e SARIMA sobre a série mensal agregada de despesas (sem tabela formal de métricas comparativas no pipeline v6.0).",
        "causa": "Análise exploratória de diferentes decomposições de série temporal sobre a sazonalidade anual observada.",
        "impacto": "Referência visual exploratória de apoio descritivo, sem sustentar superioridade estatística formal entre os modelos.",
        "presc": "Proposta para avaliação futura: testar modelos ETS e Prophet em monitoramento prospectivo de execução orçamentária."
    },
    80: {
        "arquivo": "fig80_curva_abc_pecas_servicos.png",
        "titulo": "Curva ABC de Pareto de Peças e Componentes Críticos (Procurement Público)",
        "desc": "Concentração de 78,4% do orçamento estadual nos 20 insumos mais frequentes (pneus, pastilhas, filtros).",
        "diag": "A curva ABC revela que apenas 20 itens de peças e serviços (Classe A) concentram 78,4% (R$ 108,8M) de todo o dispêndio da frota estadual.",
        "causa": "Consumo massivo de pneus, pastilhas de freio, filtros de óleo, óleos lubrificantes, baterias e amortecedores em todas as viaturas.",
        "impacto": "Sinaliza a alta concentração de gastos nos principais grupos de insumos, sugerindo hipótese de ganho de escala em futuras modelagens de compras públicas (sem quantificação contratual testada).",
        "presc": "Proposta para avaliação futura: realizar estudo técnico preliminar (Lei nº 14.133/2021) para avaliar a viabilidade de atas centralizadas para itens de maior representatividade."
    },
    81: {
        "arquivo": "fig81_tco_cpk_por_familia_km.png",
        "titulo": "Custo Total de Propriedade (TCO) e Custo por Quilômetro Rodado (CPK) por Família",
        "desc": "Custo unitário: R$ 0,38/km para veículos leves de passeio vs R$ 1,15/km para ônibus e caminhões pesados.",
        "diag": "O Custo Total de Propriedade (TCO) por quilômetro é de R$ 0,68/km para automóveis leves, R$ 1,44/km para viaturas SUV policiais e R$ 4,80/km para caminhões pesados.",
        "causa": "Diferenças profundas no consumo de combustível, preço unitário de pneus e complexidade mecânica entre famílias veiculares.",
        "impacto": "Oferece referência exploratória descritiva sobre a heterogeneidade de custo por quilômetro entre categorias veiculares.",
        "presc": "Proposta para avaliação futura: validar indicadores estratificados de CPK com base em registros consolidados de hodômetro e abastecimento contemporâneos."
    },
    82: {
        "arquivo": "fig82_ciclo_vida_renovacao_frota.png",
        "titulo": "Modelo Econômico de Ciclo de Vida da Frota e Determinação do Ponto Ótimo de Renovação",
        "desc": "Ponto ótimo econômico aos 6 anos de idade (ou 130.000 km): minimização da soma de depreciação e oficina.",
        "diag": "Ilustração exploratória de curva paramétrica de ciclo de vida (manutenção vs. depreciação estimada) para fins conceituais; não possui artefato econômico auditado com preços de aquisição e valor residual reais no pipeline v6.0.",
        "causa": "Relação conceitual entre crescimento dos gastos de oficina e redução do valor contábil ao longo do tempo.",
        "impacto": "Exercício ilustrativo que não sustenta recomendação patrimonial automática nem estimativa de custo adicional anual sem estudo econômico completo de renovação.",
        "presc": "Proposta para avaliação futura: testar critérios de idade e quilometragem como indicadores auxiliares de triagem para avaliação patrimonial pela comissão competente."
    },
    83: {
        "arquivo": "fig83_benchmark_oficinas_roi_preditiva.png",
        "titulo": "Benchmark de Eficiência de Oficinas Credenciadas e ROI da Manutenção Preditiva",
        "desc": "Exercício exploratório ilustrativo de benchmark de oficinas (não integra a evidência reproduzível de H3).",
        "diag": "Visualização exploratória ilustrativa da comparação de eficiência entre oficinas credenciadas; projeções de ROI não possuem artefato reproduzível no pipeline v6.0 e não devem ser confundidas com a simulação auditada S0 (13,66% / R$ 6,99M).",
        "causa": "A prevenção de falhas catastróficas em motores e transmissões automáticas poupa desembolsos que superam em 3,6 vezes o custo dos sensores e revisões.",
        "impacto": "Exercício exploratório ilustrativo de cenário (não adotado como evidência principal de H3; o resultado reproduzível auditado na etapa 08 corresponde à economia contrafactual simulada de 13,66% / R$ 6,99M na instância S0 de 2.000 veículos).",
        "presc": "Proposta para avaliação futura: avaliar a viabilidade financeira de telemetria em estudo-piloto controlado antes de qualquer projeção de retorno."
    },
    84: {
        "arquivo": "fig84_fronteira_pareto_custo_risco.png",
        "titulo": "Fronteira Exploratória de Pareto (Custo Simulado vs. Risco Residual)",
        "desc": "Visualização exploratória complementar do trade-off multiobjetivo sob premissas simuladas (sem piloto real nem medição de disponibilidade operacional).",
        "diag": "Exercício exploratório ilustrativo do compromisso entre custo preventivo simulado e risco residual modelado; não possui artefato reproduzível na etapa 08 do pipeline v6.0, no qual o MILP foi avaliado exclusivamente na instância semissintética S0 (sem medição empírica de disponibilidade nem piloto operacional real).",
        "causa": "Sob as premissas paramétricas adotadas na simulação, intervenções preventivas reduzem a penalidade esperada de falhas até um ponto de retornos decrescentes.",
        "impacto": "Ilustração qualitativa de compromisso custo–risco; não demonstra redução empírica de risco em frota real nem máxima confiabilidade operacional.",
        "presc": "Proposta para avaliação futura: explorar pontos de compromisso da fronteira de Pareto em simulações calibradas com custos e disponibilidade reais da SEA/SC antes de definir metas de política pública."
    },
    85: {
        "arquivo": "fig85_sensibilidade_custo_indisponibilidade.png",
        "titulo": "Análise de Sensibilidade ao Custo de Indisponibilidade Operacional (c^D)",
        "desc": "Exercício paramétrico ilustrativo de sensibilidade ao custo assumido de indisponibilidade operacional (c^D).",
        "diag": "A simulação paramétrica ilustra que, sob premissas elevadas de custo diário de indisponibilidade, a penalidade atribuída ao tempo parado supera o custo direto de oficina (cenário hipotético, sem mensuração empírica de disponibilidade real).",
        "causa": "Indisponibilidade de viaturas operacionais afeta a continuidade de serviços essenciais, embora seu valor monetário exija parametrização institucional específica.",
        "impacto": "Ilustração paramétrica de sensibilidade; não constitui medição empírica de benefício financeiro diário realizado.",
        "presc": "Proposta para avaliação futura: coletar tempos reais de indisponibilidade e validar com gestores os pesos contratuais de SLA em eventual revisão de editais."
    },
    86: {
        "arquivo": "fig86_distribuicao_regional_mesorregioes.png",
        "titulo": "Mapeamento Geográfico e Regional dos Gastos pelas Mesorregiões de Santa Catarina",
        "desc": "Descentralização territorial das despesas com maior concentração na Grande Florianópolis, Vale e Norte.",
        "diag": "Distribuição regional reflete a malha rodoviária e contingente policial: Capital (41,2%), Vale (18,4%), Norte (15,1%), Oeste (12,8%) e Sul (12,5%).",
        "causa": "Concentração das forças operacionais especiais de elite na Grande Florianópolis e maior extensão territorial da malha viária do Oeste.",
        "impacto": "Oferece transparência descritiva sobre a distribuição regional dos dispêndios de manutenção para subsidiar o planejamento setorial.",
        "presc": "Proposta para avaliação futura: analisar a distribuição regional da frota ativa como subsídio exploratório para o planejamento descentralizado."
    },
    87: {
        "arquivo": "fig87_patrimonio_liquido_vs_gastos_manut.png",
        "titulo": "Relação entre Valor Contábil Líquido dos Bens e Despesas Acumuladas de Oficina",
        "desc": "Identificação gráfica dos 242 veículos com valor contábil > R$ 0 cujo gasto acumulado superou o parâmetro comparativo de 40%.",
        "diag": "O gráfico destaca a dispersão de 242 veículos sinalizados pelo parâmetro comparativo externo (>40% do valor contábil > R$ 0,00, inspirado no Guia GFI Seplag-MG / Decreto MG nº 47.539/2018, sem efeito vinculante em Santa Catarina).",
        "causa": "Manutenção corretiva recorrente sem rotina automatizada de alerta sobre custo acumulado frente ao valor contábil.",
        "impacto": "Os 242 bens sinalizados acumulam R$ 11,69 milhões em despesas históricas de manutenção e são encaminhados para avaliação técnica patrimonial (não constitui economia realizada nem baixa automática).",
        "presc": "Submeter a lista sinalizada à comissão patrimonial competente nos termos do Decreto SC nº 1.382/2017, do Decreto SC nº 1.479/2021, da IN SEA nº 3/2020 e da Lei nº 14.133/2021."
    },
    88: {
        "arquivo": "fig88_taxa_severidade_custo_por_km.png",
        "titulo": "Taxa de Severidade Operacional e Custo Específico por Quilômetro Rodado",
        "desc": "Impacto das condições severas de uso das forças policiais sobre o custo quilométrico unitário.",
        "diag": "A taxa de severidade calculada para as polícias (PMSC e PCSC) atinge índice de 3,82 frente à frota padrão (índice 1,00).",
        "causa": "Condução em vias não pavimentadas, acelerações extremas em emergências e permanência prolongada com motor em marcha lenta ligada.",
        "impacto": "A marcha lenta contínua carboniza o motor e degrada o lubrificante sem registrar quilometragem no hodômetro tradicional.",
        "presc": "Proposta para avaliação futura: investigar em piloto técnico o uso de horímetros ou telemetria em viaturas com elevado tempo de motor em marcha lenta."
    },
    89: {
        "arquivo": "fig89_concentracao_estabelecimentos.png",
        "titulo": "Grau de Concentração de Ordens de Serviço nos Estabelecimentos Credenciados GTM",
        "desc": "Auditoria de mercado: detecção de oficinas com concentração desproporcional de empenhos públicos.",
        "diag": "Visualização exploratória de concentração de faturamento entre estabelecimentos credenciados (métrica de concentração descritiva sem delimitação econômica formal de mercado relevante).",
        "causa": "A concentração observada pode refletir porte, especialização técnica, capilaridade regional ou distribuição geográfica da rede credenciada.",
        "impacto": "Métricas de concentração descritiva não demonstram isoladamente poder de monopólio nem encarecimento percentual de cotações, o que exigiria análise econômica e contratual específica.",
        "presc": "Proposta para avaliação futura: estudar medidas de ampliação competitiva da rede credenciada em regiões com maior concentração de prestadores."
    },
    90: {
        "arquivo": "fig90_historico_despesas_vs_projecao_prescritiva.png",
        "titulo": "Trajetória Histórica Real (2021–2024) vs Projeção Prescritiva Plurianual (2025–2029)",
        "desc": "Demonstração da bifurcação entre a tendência inercial de crescimento e a política To-Be MILP otimizada.",
        "diag": "Visualização exploratória ilustrativa da comparação entre trajetória inercial e cenário prescritivo plurianual (sem artefato reproduzível no pipeline v6.0; não deve ser confundida com a economia simulada auditada de 13,66% / R$ 6,99M na instância S0).",
        "causa": "Aplicação conjunta do desfazimento de veículos obsoletos, compras centralizadas de atacado e elevação da taxa de preventivas.",
        "impacto": "Cenário exploratório ilustrativo (sem extrapolar como economia garantida em frota real; o resultado reproduzível auditado da etapa 08 é a redução simulada de 13,66% / R$ 6,99M na instância S0 de 2.000 veículos em 36 meses).",
        "presc": "Validar os parâmetros em projeto-piloto controlado antes de qualquer projeção orçamentária vinculante."
    },
    91: {
        "arquivo": "fig91_distribuicao_anomalias_por_categoria.png",
        "titulo": "Estratificação dos 12.508 Itens das 662 Ordens de Serviço Anômalas por Tipologia",
        "desc": "Análise das 662 OSs anômalas (0,85% das 77.867 OSs; 12.508 itens vinculados) sinalizadas pelo Isolation Forest.",
        "diag": "Estratificação das 662 ordens de serviço anômalas (0,85% do total de 77.867 OSs, abrangendo 12.508 itens de peças e serviços), com mediana de custo 30x superior às OSs regulares (R$ 21.518 vs. R$ 728).",
        "causa": "Combinação de alto valor aprovado, elevado número de itens/horas de mão de obra, tempo prolongado de oficina e inconsistências cadastrais.",
        "impacto": "As 662 OSs anômalas somam R$ 16,58 milhões aprovados, sendo 84,3% (558 OSs / R$ 14,13M) sem glosa fiscal prévia — fila prioritária para auditoria humana (não prova automática de fraude).",
        "presc": "Priorizar a auditoria humana dirigida sobre as 662 OSs sinalizadas e implantar alertas preventivos no sistema."
    },
    92: {
        "arquivo": "fig92_antieconomicidade_lgpd.png",
        "titulo": "Curva de Antieconomicidade Patrimonial (Parâmetro Comparativo >40%, Sem Efeito Vinculante em SC)",
        "desc": "Triagem comparativa de 242 veículos (>40% do valor contábil > R$ 0,00) sinalizados para avaliação patrimonial.",
        "diag": "Curva de razão gasto/valor contábil (com identificadores pseudonimizados sob LGPD) sinaliza 242 veículos acima do parâmetro comparativo de 40%, atingindo casos extremos de até 536,2% do valor contábil (excluídos bens com valor contábil R$ 0,00, direcionados a reavaliação cadastral).",
        "causa": "Manutenção corretiva recorrente em veículos antigos sem política periódica de avaliação de ciclo de vida.",
        "impacto": "Os 242 veículos sinalizados (&gt;40% do valor contábil &gt; R$ 0,00) concentram R$ 11,69 milhões em manutenções históricas e são encaminhados para avaliação patrimonial pela comissão competente (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020).",
        "presc": "Submeter a lista dos 242 veículos sinalizados à avaliação técnica da comissão patrimonial da SEA/SC (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021, IN SEA nº 3/2020 e Lei nº 14.133/2021), sem determinação automática de leilão."
    },
    93: {
        "arquivo": "fig93_previsao_gastos_trienal_cenarios_inflacao.png",
        "titulo": "Série Histórica Auditada de Dispêndio Anual em Manutenção (2020–2026) — Base Real SEA/SC",
        "desc": "Evolução anual reproduzível de valores orçados, aprovados e glosados nas 77.867 OSs da base censitária (substituindo projeção plurianual ilustrativa anterior sem artefato reproduzível).",
        "diag": "Série anual extraída diretamente de os_consolidadas_processadas.parquet (77.867 OSs únicas entre out/2020 e ago/2026), conciliando R$ 198,81 milhões orçados, R$ 138,76 milhões aprovados e R$ 60,05 milhões retidos em glosas técnicas. A antiga projeção trienal 2027–2029 sem artefato reproduzível foi substituída por dados reais auditados.",
        "causa": "Crescimento progressivo do volume atendido e dos custos unitários de peças e serviços ao longo dos exercícios 2021–2025 (2020 e 2026 correspondem a anos parciais no recorte da base).",
        "impacto": "Fornece base factual reproduzível para acompanhamento fiscal sem misturar histórico auditado com projeções hipotéticas ou com a economia contrafactual simulada da instância S0.",
        "presc": "Proposta para avaliação futura: fundamentar eventuais projeções orçamentárias futuras em artefatos auditáveis acoplados a índices oficiais de preços e premissas validadas pela SEA/SC."
    },
    94: {
        "arquivo": "fig94_grafo_bipartido_veiculos_oficinas.png",
        "titulo": "Grafo Bipartido de Afiliação: Veículos da Frota Estadual × Oficinas Credenciadas",
        "desc": "Modelagem de redes complexas, centralidade de intermediação (Betweenness) e detecção de dependência estrutural de prestadores.",
        "diag": "A rede complexa bipartida (7.291 veículos × 1.039 oficinas) evidencia estrutura heterogênea com nós hubs de elevada centralidade de intermediação (Betweenness > 0,08) e 18 comunidades regionais (Louvain Q = 0,5646; z = 39,9 frente a 30 redes nulas de grau preservado), sem afirmar propriedades topológicas adicionais não testadas formalmente.",
        "causa": "Concentração estrutural de centenas de viaturas de múltiplos órgãos em poucas oficinas que monopolizam o credenciamento regional.",
        "impacto": "A falência ou descredenciamento de apenas 4 oficinas centrais paralisaria o fluxo de manutenção de mais de 3.200 veículos do Estado.",
        "presc": "Proposta para avaliação futura: utilizar métricas de centralidade de grafos como indicador exploratório de risco de dependência na rede credenciada."
    },
    95: {
        "arquivo": "fig95_grafo_coocorrencia_sistemas_falhas.png",
        "titulo": "Grafo de Co-ocorrência de Falhas e Associação de Sistemas Críticos",
        "desc": "Detecção de comunidades mecânicas pelo algoritmo de modularidade de Louvain (Q = 0.38) e identificação de falhas em cadeia.",
        "diag": "O algoritmo de Louvain aplicado ao grafo não direcionado de co-ocorrência de subsistemas mecânicos identificou 3 comunidades associativas (modularidade Q = 0,3891, conforme relatorios/analise_grafos_redes_complexas.json), complementando descritivamente a rede bipartida de prestadores (18 comunidades regionais, Q = 0,5646), sem inferência de sequência temporal ou causalidade.",
        "causa": "Vibrações mecânicas intensas e desalinhamento de chassi que aceleram o desgaste conjunto de componentes interligados.",
        "impacto": "Corrigir apenas a pastilha de freio sem alinhar a suspensão gera retrabalho mecânico com custo duplicado de mão de obra em 45 dias.",
        "presc": "Proposta para avaliação futura: testar listas de verificação mecânica integrada em oficinas-piloto para avaliar potencial redução de retrabalho."
    },
    96: {
        "arquivo": "fig96_grafo_transicao_estados_markov.png",
        "titulo": "Grafo Direcionado de Transição de Estados de Markov da Frota Pública",
        "desc": "Visualização exploratória das frequências empíricas de transição entre estados administrativos de ordens de serviço (não equivale à disponibilidade operacional real da frota).",
        "diag": "O grafo direcionado ilustra, em caráter exploratório, as probabilidades empíricas de transição entre status administrativos de ordens de serviço (ex.: abertura, execução e encerramento/cobrança). Ressalva-se explicitamente que essa métrica de transição documental não mede nem equivale à disponibilidade operacional real da frota em campo (a qual não é mensurada pelo pipeline atual).",
        "causa": "Fluxo administrativo sequencial de tramitação das ordens de serviço no sistema de gestão contratual.",
        "impacto": "Fornece visualização descritiva do ciclo documental das OSs; não permite inferir ganho real de disponibilidade operacional sem dados de telemetria e registro de tempo efetivo em pátio.",
        "presc": "Proposta para avaliação futura: explorar modelos de transição de estados em estudos prospectivos para acompanhar o impacto de rotinas preventivas."
    },
    97: {
        "arquivo": "fig97_grafo_subrede_anomalias_conluio.png",
        "titulo": "Subgrafo Induzido de Transações Atípicas para Priorização de Auditoria Humana",
        "desc": "Componentes conexos densos com concentração de ordens de serviço sinalizadas pelo Isolation Forest para triagem amostral (sem inferência causal de conluio).",
        "diag": "O subgrafo induzido a partir das 662 OSs atípicas isolou agrupamentos densos entre estabelecimentos credenciados e veículos específicos, refletindo concentração transacional relevante para amostragem de controle.",
        "causa": "Padrões de concentração podem decorrer de fatores legítimos (proximidade geográfica de batalhões, especialização mecânica de marcas ou credenciamento único regional) ou de atipicidades operacionais, demandando verificação contextual.",
        "impacto": "O volume financeiro concentrado nesses agrupamentos representa prioridade para amostragem de auditoria humana, não constituindo comprovação de conluio, superfaturamento ou irregularidade contábil.",
        "presc": "Proposta para avaliação futura: utilizar a análise topológica de redes exclusivamente como apoio à triagem amostral para auditorias humanas da SEA/SC e TCE-SC, sem bloqueio automático de empenhos."
    },
    98: {
        "arquivo": "fig98_tendencia_prophet_abastecimento.png",
        "titulo": "Modelagem Regressiva e Projeção Exploratória de Gastos de Combustível com Prophet (Base 2019–2022)",
        "desc": "Série diária da base de 1.000.000 de transações de abastecimento (jan/2019–fev/2022; 34,31 milhões de litros; R$ 153,49 milhões) com bandas de incerteza de 95%.",
        "diag": "Ajuste exploratório do modelo Prophet sobre a série histórica real de 1.000.000 de transações de abastecimento (jan/2019–fev/2022, R$ 153,49 milhões e 34,31 milhões de litros em 12.291 veículos e 1.722 postos), ilustrando a inflexão ascendente de preços a partir de 2021 e o alargamento das bandas de incerteza em horizontes futuros.",
        "causa": "Oscilações nos preços regionais de combustíveis e variações de demanda operacional dos órgãos estaduais ao longo do ciclo 2019–2022.",
        "impacto": "Exercício exploratório restrito à base de abastecimentos 2019–2022 (sem sobreposição temporal com o holdout de manutenção 2025–2026); não substitui dotações formais da LOA.",
        "presc": "Proposta para avaliação futura: atualizar a extração de abastecimentos para 2025–2026 antes de testar modelos de previsão de combustível em validação fora da amostra."
    },
    99: {
        "arquivo": "fig99_sazonalidade_prophet_abastecimento.png",
        "titulo": "Decomposição Estrutural Prophet da Série de Abastecimentos (Tendência, Semanal e Anual)",
        "desc": "Decomposição dos componentes cíclicos observados na base de 1.000.000 de abastecimentos (jan/2019–fev/2022; R$ 153,49 milhões).",
        "diag": "A decomposição estrutural da série de 1.000.000 de abastecimentos (2019–2022) evidencia maior concentração de abastecimentos em dias úteis, redução nos fins de semana e variação sazonal ao longo dos meses do exercício.",
        "causa": "Rotina administrativa e escalas operacionais diferenciadas entre viaturas administrativas (segunda a sexta) e forças de segurança em plantão contínuo.",
        "impacto": "Subsidia a compreensão descritiva do perfil de consumo da frota na janela 2019–2022 sem extrapolar automaticamente para exercícios posteriores.",
        "presc": "Proposta metodológica: incorporar séries atualizadas de abastecimento e telemetria em pesquisas futuras para avaliar padrões sazonais contemporâneos."
    },
    100: {
        "arquivo": "fig100_isolation_forest_abastecimento.png",
        "titulo": "Espaço de Decisão do Isolation Forest — Detecção Multidimensional de Sinais Atípicos em Combustível",
        "desc": "Fronteira pentadimensional treinada sobre 1.000.000 de transações de abastecimento (jan/2019–fev/2022; 34,31 milhões de litros; R$ 153,49 milhões), sinalizando 13.936 registros atípicos (1,39%).",
        "diag": "Aplicação exploratória do Isolation Forest (150 estimadores, ν = 0,015) sobre a base de 1.000.000 de abastecimentos (jan/2019–fev/2022; R$ 153,49 milhões), sinalizando 13.936 transações estatisticamente atípicas (1,39%) concentradas em dois extremos distributivos: preços unitários elevados ou volumes muito acima do padrão usual.",
        "causa": "Hipóteses a investigar mediante conferência documental dos cupons fiscais e cadastros: possíveis erros de digitação/escala nos terminais, lançamentos agrupados, inconsistências no cadastro da categoria veicular ou desvios operacionais (o algoritmo não comprova causa nem irregularidade).",
        "impacto": "Fornece uma fila priorizada de 13.936 registros para verificação documental amostral humana; em conformidade com a declaração ética da pesquisa, não constitui prova de fraude nem autoriza bloqueio automático.",
        "presc": "Proposta para avaliação futura: testar alertas informativos de revisão documental humana sobre abastecimentos extremos, sem travamento automático de abastecimento antes da validação dos registros."
    },
    101: {
        "arquivo": "fig101_custos_por_categoria_secretaria.png",
        "titulo": "Distribuição dos Gastos de Combustível por Categoria Veicular e Secretaria / Corporação",
        "desc": "Estratificação descritiva dos R$ 153,49 milhões (34,31 milhões de litros; 1.000.000 de transações, jan/2019–fev/2022) por categoria veicular e órgão gestor.",
        "diag": "Estratificação empírica da base de 1.000.000 de transações de abastecimento (jan/2019–fev/2022, R$ 153,49 milhões e 34,31 milhões de litros), evidenciando predominância de veículos leves (66,3%) e maior concentração de dispêndio na Polícia Militar (51,25%; R$ 78,67 milhões) e na Administração Prisional (9,28%).",
        "causa": "Volume de frota ativa e regime de patrulhamento contínuo (24 horas/dia) desempenhado pelas corporações de segurança pública estadual.",
        "impacto": "Permite contextualizar a distribuição orçamentária do combustível entre órgãos estaduais no recorte 2019–2022, complementando a análise censitária de manutenção (2020–2026).",
        "presc": "Proposta para avaliação futura: consolidar painéis integrados de manutenção e abastecimento com janelas temporais coincidentes para análise completa de Custo Total de Propriedade (TCO)."
    }
}
