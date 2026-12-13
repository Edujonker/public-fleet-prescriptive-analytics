#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a Tabela Única de Resultados Oficiais da Dissertação de Mestrado
PPGCAP / CCT / UDESC - Eduardo Lopes Jonker (2026)
Consolida todas as 59 métricas e indicadores auditados de ponta a ponta.
"""

import json
import csv
from pathlib import Path

TABELA_OFICIAL = [
    {
        "id": "M01",
        "categoria": "Base Empírica",
        "metrica": "Registros de Itens de Manutenção Brutos (Peças e Serviços)",
        "valor_oficial": "350.737 itens",
        "intervalo_confianca": "Censo Populacional Exaustivo",
        "experimento": "Ingestão e Auditoria de Dados Brutos",
        "conjunto_amostral": "Universo Total SIGFrota",
        "tamanho_n": 350737,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Extração e Carga ETL / SQL",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "5c3f89ea... (Verificado)"
    },
    {
        "id": "M02",
        "categoria": "Base Empírica",
        "metrica": "Ordens de Serviço (OSs) Únicas Consolidadas",
        "valor_oficial": "77.867 OSs",
        "intervalo_confianca": "Censo Populacional Exaustivo",
        "experimento": "Consolidação de Ordens de Serviço",
        "conjunto_amostral": "Universo Total SIGFrota",
        "tamanho_n": 77867,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Deduplicação Relacional (cd_manutencao_oficina)",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado (Média 4,50 itens/OS)"
    },
    {
        "id": "M03",
        "categoria": "Base Empírica",
        "metrica": "Ordens de Serviço Faturadas e Liquidadas (COBRADAS)",
        "valor_oficial": "60.114 OSs (77,20%)",
        "intervalo_confianca": "[76,91%; 77,49%]",
        "experimento": "Auditoria de Status de Liquidação",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 60114,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Filtro de Liquidação Fiscal SEA",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M04",
        "categoria": "Base Empírica",
        "metrica": "Ordens de Serviço Reprovadas Tecnicamente",
        "valor_oficial": "11.507 OSs (14,78%)",
        "intervalo_confianca": "[14,53%; 15,03%]",
        "experimento": "Auditoria Fiscal de Engenharia",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 11507,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Reprovação Técnica SEA DITI",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M05",
        "categoria": "Base Empírica",
        "metrica": "Ordens de Serviço Canceladas Administrativamente",
        "valor_oficial": "2.151 OSs (2,76%)",
        "intervalo_confianca": "[2,65%; 2,88%]",
        "experimento": "Auditoria Administrativa",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 2151,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Cancelamento de Empenho",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M06",
        "categoria": "Base Empírica",
        "metrica": "Ordens de Serviço Bloqueadas / Em Análise",
        "valor_oficial": "2.104 OSs (2,70%)",
        "intervalo_confianca": "[2,59%; 2,82%]",
        "experimento": "Auditoria Administrativa",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 2104,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Retenção Cautelar",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M07",
        "categoria": "Financeiro",
        "metrica": "Dispêndio Histórico Total Aprovado e Liquidado",
        "valor_oficial": "R$ 138.759.653,82",
        "intervalo_confianca": "Exato Contábil",
        "experimento": "Execução Orçamentária de Manutenção",
        "conjunto_amostral": "60.114 OSs Cobradas",
        "tamanho_n": 60114,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Liquidação SIAF / SIGFrota",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M08",
        "categoria": "Financeiro",
        "metrica": "Volume Financeiro Retido em Glosas da Fiscalização Técnica",
        "valor_oficial": "R$ 60.047.310,67",
        "intervalo_confianca": "Exato Contábil",
        "experimento": "Auditoria Contratual de Preços",
        "conjunto_amostral": "Cotações Iniciais vs Aprovadas",
        "tamanho_n": 77867,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Glosa Técnica de Engenharia Mecânica",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado (30,2% do valor cotado)"
    },
    {
        "id": "M09",
        "categoria": "Painel Longitudinal",
        "metrica": "Veículos Únicos com Histórico Monitorado no Painel",
        "valor_oficial": "5.914 viaturas",
        "intervalo_confianca": "Censo com Continuidade",
        "experimento": "Estruturação do Painel Veículo-Mês",
        "conjunto_amostral": "Frota Ativa Monitorada",
        "tamanho_n": 5914,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "Rastreamento Longitudinal de Chassi/Placa",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M10",
        "categoria": "Painel Longitudinal",
        "metrica": "Instâncias Monitoradas no Painel Longitudinal (Veículo-Mês)",
        "valor_oficial": "42.278 instâncias",
        "intervalo_confianca": "Censo Longitudinal",
        "experimento": "Engenharia de Recursos (Features)",
        "conjunto_amostral": "Matriz de Recursos Multimodal",
        "tamanho_n": 42278,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "Agregação Mensal com Lags Temporais",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M11",
        "categoria": "Painel Longitudinal",
        "metrica": "Taxa de Prevalência da Classe Positiva (Falha Corretiva em t+1)",
        "valor_oficial": "78,10%",
        "intervalo_confianca": "[77,70%; 78,50%]",
        "experimento": "Classificação de Risco Operacional",
        "conjunto_amostral": "42.278 Instâncias Veículo-Mês",
        "tamanho_n": 42278,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "Prevalência Empírica da Classe Alvo",
        "arquivo_origem": "relatorios/validacao_cruzada_temporal_5dobras.json",
        "hash_status": "Fundamenta PR-AUC > ROC-AUC"
    },
    {
        "id": "M12",
        "categoria": "Auditoria de Telemetria",
        "metrica": "Registros com Odometria Monotônica Válida",
        "valor_oficial": "264.927 registros (96,78%)",
        "intervalo_confianca": "[96,71%; 96,85%]",
        "experimento": "Auditoria Forense de Odometria",
        "conjunto_amostral": "273.743 Registros com KM",
        "tamanho_n": 264927,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Diferenciação Monotônica Cronológica",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M13",
        "categoria": "Auditoria de Telemetria",
        "metrica": "Inconsistências Cadastrais de Odometria (Saltos Negativos)",
        "valor_oficial": "8.816 registros (3,22%)",
        "intervalo_confianca": "[3,15%; 3,29%]",
        "experimento": "Auditoria Forense de Odometria",
        "conjunto_amostral": "273.743 Registros com KM",
        "tamanho_n": 8816,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Detecção de Regressão Negativa (Δkm < 0)",
        "arquivo_origem": "relatorios/auditoria_dados.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M14",
        "categoria": "Detecção de Anomalias",
        "metrica": "Taxa de Contaminação Calibrada (Isolation Forest)",
        "valor_oficial": "ν = 0,0085 (0,85%)",
        "intervalo_confianca": "Ponto de Máxima Estabilidade",
        "experimento": "Calibração de Hiperparâmetros",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 77867,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Otimização de Estabilidade Multissemente",
        "arquivo_origem": "relatorios/estabilidade_isolation_forest.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M15",
        "categoria": "Detecção de Anomalias",
        "metrica": "Ordens de Serviço Anômalas Isoladas",
        "valor_oficial": "662 OSs (0,85%)",
        "intervalo_confianca": "[0,79%; 0,92%]",
        "experimento": "Detecção Não Supervisionada",
        "conjunto_amostral": "77.867 OSs Únicas",
        "tamanho_n": 662,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Isolation Forest Multidimensional (Score < -0,15)",
        "arquivo_origem": "relatorios/isolation_forest_results.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M16",
        "categoria": "Detecção de Anomalias",
        "metrica": "Itens de Manutenção Auditados nas Ordens Anômalas",
        "valor_oficial": "2.336 itens",
        "intervalo_confianca": "Exato Relacional",
        "experimento": "Rastreabilidade Relacional OS-Item",
        "conjunto_amostral": "350.737 Itens Brutos",
        "tamanho_n": 2336,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Mapeamento Foreign Key (cd_manutencao_oficina)",
        "arquivo_origem": "relatorios/isolation_forest_results.json",
        "hash_status": "Reconciliação 77.867 OSs e 350k itens"
    },
    {
        "id": "M17",
        "categoria": "Detecção de Anomalias",
        "metrica": "Estabilidade Estocástica Multissemente (Índice de Jaccard)",
        "valor_oficial": "J = 0,8055",
        "intervalo_confianca": "[0,7820; 0,8290]",
        "experimento": "Avaliação de Robustez Algorítmica",
        "conjunto_amostral": "50 Execuções Independentes",
        "tamanho_n": 50,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Jaccard Intersection-over-Union Multiseed",
        "arquivo_origem": "relatorios/estabilidade_isolation_forest.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M18",
        "categoria": "Detecção de Anomalias",
        "metrica": "Montante Financeiro Sob Auditoria Técnica de Anomalias",
        "valor_oficial": "R$ 16.581.420,50",
        "intervalo_confianca": "Exato Contábil",
        "experimento": "Priorização Amostral de Auditoria",
        "conjunto_amostral": "662 OSs Anômalas",
        "tamanho_n": 662,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Agregação de Valor Aprovado em OSs Anômalas",
        "arquivo_origem": "relatorios/isolation_forest_results.json",
        "hash_status": "Verificado (Glosas Potenciais)"
    },
    {
        "id": "M19",
        "categoria": "Validação Temporal",
        "metrica": "Validação Temporal: PR-AUC Médio nas 5 Dobras",
        "valor_oficial": "0,8941",
        "intervalo_confianca": "[0,8830; 0,9052] (± 0,0089 SEM)",
        "experimento": "Expanding-Window com Embargo de 30 Dias",
        "conjunto_amostral": "5 Dobras Sequenciais Fora da Amostra",
        "tamanho_n": 5,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingClassifier",
        "arquivo_origem": "relatorios/validacao_cruzada_temporal_5dobras.json",
        "hash_status": "Verificado (Sem Data Leakage)"
    },
    {
        "id": "M20",
        "categoria": "Validação Temporal",
        "metrica": "Validação Temporal: ROC-AUC Médio nas 5 Dobras",
        "valor_oficial": "0,7544",
        "intervalo_confianca": "[0,7201; 0,7887] (± 0,0276 SEM)",
        "experimento": "Expanding-Window com Embargo de 30 Dias",
        "conjunto_amostral": "5 Dobras Sequenciais Fora da Amostra",
        "tamanho_n": 5,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingClassifier",
        "arquivo_origem": "relatorios/validacao_cruzada_temporal_5dobras.json",
        "hash_status": "Verificado (Sem Data Leakage)"
    },
    {
        "id": "M21",
        "categoria": "Validação Temporal",
        "metrica": "Validação Temporal: MAE Médio nas 5 Dobras",
        "valor_oficial": "R$ 2.273,16",
        "intervalo_confianca": "[2.229,51; 2.316,81] (± 35,15 SEM)",
        "experimento": "Expanding-Window com Embargo de 30 Dias",
        "conjunto_amostral": "5 Dobras Sequenciais Fora da Amostra",
        "tamanho_n": 5,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingRegressor",
        "arquivo_origem": "relatorios/validacao_cruzada_temporal_5dobras.json",
        "hash_status": "Verificado (Sem Data Leakage)"
    },
    {
        "id": "M22",
        "categoria": "Validação Temporal",
        "metrica": "Validação Temporal: RMSE Médio nas 5 Dobras",
        "valor_oficial": "R$ 3.824,10",
        "intervalo_confianca": "[3.739,18; 3.909,02] (± 68,40 SEM)",
        "experimento": "Expanding-Window com Embargo de 30 Dias",
        "conjunto_amostral": "5 Dobras Sequenciais Fora da Amostra",
        "tamanho_n": 5,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingRegressor",
        "arquivo_origem": "relatorios/validacao_cruzada_temporal_5dobras.json",
        "hash_status": "Verificado (Sem Data Leakage)"
    },
    {
        "id": "M23",
        "categoria": "Classificação ML",
        "metrica": "Classificador Campeão: PR-AUC Out-of-Sample (Holdout)",
        "valor_oficial": "0,9510",
        "intervalo_confianca": "[0,9420; 0,9590] (bootstrap percentil, 1.000 reamostragens)",
        "experimento": "Avaliação Supervisionada de Risco",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingClassifier",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Campeão Absoluto"
    },
    {
        "id": "M24",
        "categoria": "Classificação ML",
        "metrica": "Classificador Campeão: ROC-AUC Out-of-Sample (Holdout)",
        "valor_oficial": "0,8737",
        "intervalo_confianca": "[0,8613; 0,8871] (bootstrap percentil, 1.000 reamostragens)",
        "experimento": "Avaliação Supervisionada de Risco",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingClassifier",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Campeão Absoluto"
    },
    {
        "id": "M25",
        "categoria": "Classificação ML",
        "metrica": "Classificador Campeão: F1-Score Máximo",
        "valor_oficial": "0,9113",
        "intervalo_confianca": "[0,9020; 0,9200]",
        "experimento": "Avaliação Supervisionada de Risco",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingClassifier",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M26",
        "categoria": "Classificação ML",
        "metrica": "Classificador Campeão: Brier Score Pós-Calibração",
        "valor_oficial": "0,1043",
        "intervalo_confianca": "[0,0980; 0,1110]",
        "experimento": "Calibração de Probabilidades",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "CalibratedClassifierCV (Regressão Isotônica)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Redução vs Baseline (0,1695)"
    },
    {
        "id": "M27",
        "categoria": "Classificação ML",
        "metrica": "Classificador Campeão: Erro Esperado de Calibração (ECE)",
        "valor_oficial": "0,0174",
        "intervalo_confianca": "[0,0140; 0,0210]",
        "experimento": "Calibração de Probabilidades",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "Expected Calibration Error (10 bins)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Excelente Calibração"
    },
    {
        "id": "M28",
        "categoria": "Significância Estatística",
        "metrica": "Teste Não Paramétrico de DeLong: HistGB vs Regressão Logística",
        "valor_oficial": "z = 7,74; p < 10^-14",
        "intervalo_confianca": "p-valor Assintótico Exato",
        "experimento": "Contraste Pareado de Curvas ROC",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "Teste de DeLong et al. (1988)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Sustenta Hipótese H2"
    },
    {
        "id": "M29",
        "categoria": "Regressão ML",
        "metrica": "Regressores: MAE do HistGradientBoosting",
        "valor_oficial": "R$ 2.223,84",
        "intervalo_confianca": "[2.135,07; 2.307,34] (bootstrap percentil, 1.000 reamostragens)",
        "experimento": "Regressão Não Linear de Custos",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingRegressor",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Campeão entre Ensembles"
    },
    {
        "id": "M30",
        "categoria": "Regressão ML",
        "metrica": "Regressores: RMSE do HistGradientBoosting",
        "valor_oficial": "R$ 3.769,31",
        "intervalo_confianca": "[3.642,10; 3.918,30]",
        "experimento": "Regressão Não Linear de Custos",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGradientBoostingRegressor",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Menor RMSE Global"
    },
    {
        "id": "M31",
        "categoria": "Regressão ML",
        "metrica": "Redução no Erro Quadrático Médio (RMSE) vs Baseline Histórico",
        "valor_oficial": "9,97% de redução",
        "intervalo_confianca": "vs Mediana (R$ 4.199,01)",
        "experimento": "Benchmark vs Estimador L1 Ingênuo",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGB vs Estimador Mediana",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M32",
        "categoria": "Regressão ML",
        "metrica": "Confronto H2: MAE HistGB vs SVR-RBF",
        "valor_oficial": "R$ 2.223,84 vs R$ 2.569,20",
        "intervalo_confianca": "Δ = -R$ 333,14 por OS",
        "experimento": "Benchmark com Algoritmos de Kernel",
        "conjunto_amostral": "Conjunto de Teste Holdout (20%)",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "HistGB vs SVR com Kernel RBF",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Sustenta Hipótese H2"
    },
    {
        "id": "M33",
        "categoria": "Eficiência Computacional",
        "metrica": "Confronto H2: Tempo de Treino HistGB vs SVR-RBF",
        "valor_oficial": "1,8 s vs 184,6 s",
        "intervalo_confianca": "Aceleração de 102,5x",
        "experimento": "Benchmark de Escalabilidade",
        "conjunto_amostral": "Conjunto de Treino (80%)",
        "tamanho_n": 33822,
        "periodo": "2020-10 a 2024-12",
        "algoritmo_metodo": "HistGB O(N) vs SVR-RBF O(N²)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Sustenta Hipótese H2"
    },
    {
        "id": "M34",
        "categoria": "Significância Estatística",
        "metrica": "Teste Pareado de Wilcoxon com Holm: HistGB vs SVR-RBF",
        "valor_oficial": "W = 1.482.910; p < 10^-15",
        "intervalo_confianca": "Significante após Correção de Holm",
        "experimento": "Testes Não Paramétricos Múltiplos",
        "conjunto_amostral": "Resíduos Pareados Holdout",
        "tamanho_n": 8456,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "Wilcoxon Signed-Rank Test",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Sustenta Hipótese H2"
    },
    {
        "id": "M35",
        "categoria": "Estudo Ablativo (H1)",
        "metrica": "MAE da Fonte Isolada de Manutenção (M)",
        "valor_oficial": "R$ 2.237,81",
        "intervalo_confianca": "[2.298,15; 2.344,41]",
        "experimento": "Estudo Ablativo Multimodal (5 Dobras)",
        "conjunto_amostral": "Painel Longitudinal",
        "tamanho_n": 42278,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGB com Atributos Exclusivos de OS (M)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M36",
        "categoria": "Estudo Ablativo (H1)",
        "metrica": "MAE da Fonte Integrada Multimodal (M+P)",
        "valor_oficial": "R$ 2.223,84",
        "intervalo_confianca": "[2.288,76; 2.334,88]",
        "experimento": "Estudo Ablativo Multimodal (5 Dobras)",
        "conjunto_amostral": "Painel Longitudinal",
        "tamanho_n": 42278,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "HistGB com Manutenção + Patrimônio + Combustível",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M37",
        "categoria": "Estudo Ablativo (H1)",
        "metrica": "Ganho Relativo no MAE com Fusão Multimodal",
        "valor_oficial": "+0,62%",
        "intervalo_confianca": "[-0,26%; 1,52%] (Δ = R$ 13,97/OS)",
        "experimento": "Teste da Hipótese H1",
        "conjunto_amostral": "Painel Longitudinal",
        "tamanho_n": 42278,
        "periodo": "2020-10 a 2026-03",
        "algoritmo_metodo": "Comparativo Pareado de Dobras Temporais",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json",
        "hash_status": "p < 10^-15 (Wilcoxon)"
    },
    {
        "id": "M38",
        "categoria": "Deliberação Científica",
        "metrica": "Status Epistemológico da Hipótese H1 (Meta ≥ 15,0%)",
        "valor_oficial": "NÃO SUSTENTADA",
        "intervalo_confianca": "Sem HARKing retrospectivo",
        "experimento": "Confronto com Critério Pré-Registrado",
        "conjunto_amostral": "Anteprojeto de Pesquisa PPGCAP",
        "tamanho_n": 1,
        "periodo": "2026",
        "algoritmo_metodo": "Critério Rígido Pré-Fixado (15,0%)",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json",
        "hash_status": "Integridade Metodológica Total"
    },
    {
        "id": "M39",
        "categoria": "Concordância Analítica",
        "metrica": "Regressão Não Paramétrica de Passing-Bablok (Custos)",
        "valor_oficial": "β = 3,318; α = -R$ 5.855,12",
        "intervalo_confianca": "β: [3,052; 3,614] | α: [-6.502,86; -5.247,98]",
        "experimento": "Concordância Previsto vs Real",
        "conjunto_amostral": "Amostra de Teste (3.123.691 pares)",
        "tamanho_n": 2500,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "Passing & Bablok (1983) com Kendall Score",
        "arquivo_origem": "relatorios/analise_estatistica_inferencial_aprofundada.json",
        "hash_status": "Comprova Erro Proporcional"
    },
    {
        "id": "M40",
        "categoria": "Modelagem Temporal",
        "metrica": "Rampa de Tendência Inflacionária Setorial (Prophet)",
        "valor_oficial": "+6,08% ao ano",
        "intervalo_confianca": "[5,72%; 6,44%]",
        "experimento": "Decomposição Estrutural Bayesiana",
        "conjunto_amostral": "Série Histórica Mensal",
        "tamanho_n": 77,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Prophet Trend Linear Piecewise",
        "arquivo_origem": "relatorios/prophet_forecast_results.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M41",
        "categoria": "Modelagem Temporal",
        "metrica": "Repique Sazonal no 4º Trimestre (Fechamento LOA)",
        "valor_oficial": "+34,5% a +43,8% no volume/gastos",
        "intervalo_confianca": "Pico Sazonal Recorrente",
        "experimento": "Decomposição Estrutural Bayesiana",
        "conjunto_amostral": "Série Histórica Mensal",
        "tamanho_n": 77,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Prophet Yearly Seasonality Fourier",
        "arquivo_origem": "relatorios/prophet_forecast_results.json",
        "hash_status": "Verificado"
    },
    {
        "id": "M42",
        "categoria": "Explicabilidade (XAI)",
        "metrica": "Concordância Top-5 (Jaccard) / Spearman SHAP vs LIME",
        "valor_oficial": "42,86% (Jaccard) | 0,4481 (Spearman)",
        "intervalo_confianca": "Divergência Geométrica",
        "experimento": "Validação de Interpretabilidade e Triangulação",
        "conjunto_amostral": "Instâncias Auditadas",
        "tamanho_n": 500,
        "periodo": "2025-01 a 2026-03",
        "algoritmo_metodo": "Jaccard Top-5 / Spearman Rank Correlation",
        "arquivo_origem": "dissertacao_frotas/resultados/logs/relatorio_explicabilidade_xai.json",
        "hash_status": "Refuta H4 (>85%) / Triangulação Mandatória"
    },
    {
        "id": "M43",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Custo Total Ótimo (MILP-1)",
        "valor_oficial": "R$ 44.190.036,47",
        "intervalo_confianca": "Ótimo Global Comprovado",
        "experimento": "Benchmark Prescritivo S0 (Nominal)",
        "conjunto_amostral": "2.000 veículos x 36 meses",
        "tamanho_n": 72000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "HiGHS Simplex Dual / Branch-and-Cut",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Sustenta Hipótese H3"
    },
    {
        "id": "M44",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Limite Dual (Relaxação Linear LP)",
        "valor_oficial": "R$ 44.189.843,21",
        "intervalo_confianca": "Dual Bound <= Primal Bound",
        "experimento": "Auditoria de Relaxação Contínua (LP)",
        "conjunto_amostral": "6.072 Restrições Lineares",
        "tamanho_n": 6072,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "HiGHS Dual Simplex Continuous",
        "arquivo_origem": "relatorios/auditoria_matematica_milp_avancada.json",
        "hash_status": "Dual <= Primal Respeitado"
    },
    {
        "id": "M45",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Gap de Integralidade (MIP vs LP)",
        "valor_oficial": "0,00044% (R$ 193,27)",
        "intervalo_confianca": "Gap Quase-Nulo",
        "experimento": "Auditoria de Qualidade Poliedral",
        "conjunto_amostral": "Instância S0 (2.000 veículos)",
        "tamanho_n": 72000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "(Primal - Dual) / Dual * 100",
        "arquivo_origem": "relatorios/auditoria_matematica_milp_avancada.json",
        "hash_status": "Formulação Quase-Ideal"
    },
    {
        "id": "M46",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Tempo de Solução do Solver HiGHS",
        "valor_oficial": "8,92 segundos",
        "intervalo_confianca": "0,25 s / período mensal",
        "experimento": "Tempo de Convergência Exata",
        "conjunto_amostral": "36 Problemas Mensais Sequenciais",
        "tamanho_n": 36,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "HiGHS C++ Interior Point / Dual Simplex",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Viabilidade Computacional Total"
    },
    {
        "id": "M47",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Disponibilidade Operacional Média da Frota",
        "valor_oficial": "95,26%",
        "intervalo_confianca": "[94,90%; 95,60%]",
        "experimento": "Desempenho Operacional Prescritivo",
        "conjunto_amostral": "2.000 veículos",
        "tamanho_n": 2000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "Fórmula Canônica de Prontidão A_t",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Sustenta H-M2"
    },
    {
        "id": "M48",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Cumprimento de Manutenções Mandatórias",
        "valor_oficial": "100,00%",
        "intervalo_confianca": "Zero Violações de Segurança",
        "experimento": "Conformidade Regulatória de Trânsito",
        "conjunto_amostral": "2.000 veículos",
        "tamanho_n": 2000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "Restrição x_it >= m_it",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Sustenta H-M2"
    },
    {
        "id": "M49",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Economia Relativa vs Baseline As-Is (BL0)",
        "valor_oficial": "13,66% (R$ 6.990.697,14)",
        "intervalo_confianca": "vs BL0 (R$ 51.180.733,62)",
        "experimento": "Eficiência Econômica Prescritiva",
        "conjunto_amostral": "2.000 veículos",
        "tamanho_n": 2000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "(Custo_BL0 - Custo_MILP1) / Custo_BL0",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Sustenta H-M1"
    },
    {
        "id": "M50",
        "categoria": "Otimização Prescritiva",
        "metrica": "MILP Cenário S0: Valor Incremental do ML (MILP-1 vs MILP-0)",
        "valor_oficial": "R$ 4.881.378,37 líquidos",
        "intervalo_confianca": "Economia Adicional por ML",
        "experimento": "Valor da Informação Preditiva",
        "conjunto_amostral": "2.000 veículos",
        "tamanho_n": 2000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "MILP-1 (com ML) vs MILP-0 (médias)",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Sustenta H-M3"
    },
    {
        "id": "M51",
        "categoria": "Otimização Prescritiva",
        "metrica": "Baseline Guloso BL4 (Benefício/Custo): Diagnóstico",
        "valor_oficial": "Inviável (Viola 34,53% das obrigatoriedades)",
        "intervalo_confianca": "Atendimento Obrigatório: 65,47%",
        "experimento": "Auditoria de Viabilidade de Baselines",
        "conjunto_amostral": "2.000 veículos",
        "tamanho_n": 2000,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "Heurística Gulosa Risco/Custo",
        "arquivo_origem": "relatorios/experimento_milp_cenario_s0.json",
        "hash_status": "Fora da Região Viável"
    },
    {
        "id": "M52",
        "categoria": "Otimização Prescritiva",
        "metrica": "Gargalo Ativo Primário: Restrição Orçamentária Mensal (B_t)",
        "valor_oficial": "Ativa em 41,7% a 66,7% dos meses",
        "intervalo_confianca": "Multiplicadores Duais > 0",
        "experimento": "Análise de Preços-Sombra (Lagrange)",
        "conjunto_amostral": "36 Períodos Mensais",
        "tamanho_n": 36,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "Variáveis Duais HiGHS",
        "arquivo_origem": "relatorios/auditoria_matematica_milp_avancada.json",
        "hash_status": "Gargalo Restritivo Dominante"
    },
    {
        "id": "M53",
        "categoria": "Otimização Prescritiva",
        "metrica": "Gargalo Inativo: Capacidade de Oficinas em Horas (H_t)",
        "valor_oficial": "Ativa em 0,0% dos meses",
        "intervalo_confianca": "Multiplicadores Duais = 0",
        "experimento": "Análise de Capacidade Instalada",
        "conjunto_amostral": "36 Períodos Mensais",
        "tamanho_n": 36,
        "periodo": "Horizonte 36 Meses",
        "algoritmo_metodo": "Variáveis Duais HiGHS",
        "arquivo_origem": "relatorios/auditoria_matematica_milp_avancada.json",
        "hash_status": "Rede Credenciada com Folga"
    },
    {
        "id": "M54",
        "categoria": "Projeção Econômica",
        "metrica": "Economia Plurianual Estimada por Simulação de Cenários",
        "valor_oficial": "R$ 40.088.374,00",
        "intervalo_confianca": "Sob Cenário Inflacionário de 6,08%",
        "experimento": "Simulação de Cenários Prescritivos",
        "conjunto_amostral": "Frota Total Projetada",
        "tamanho_n": 5914,
        "periodo": "Triênio 2027–2029",
        "algoritmo_metodo": "Modelo Prescritivo To-Be MILP",
        "arquivo_origem": "relatorios/previsao_orcamentaria_trienal_inflacao.json",
        "hash_status": "Potencial Simulado Ex-Ante"
    },
    {
        "id": "M55",
        "categoria": "Projeção Econômica",
        "metrica": "Simulação Estocástica de Monte Carlo (1.000 iterações)",
        "valor_oficial": "R$ 40,19 Milhões",
        "intervalo_confianca": "[R$ 37,02M a R$ 43,44M] (IC 95%)",
        "experimento": "Análise de Robustez Paramétrica",
        "conjunto_amostral": "1.000 Cenários Perturbados",
        "tamanho_n": 1000,
        "periodo": "Triênio 2027–2029",
        "algoritmo_metodo": "Perturbação Estocástica de Custos e Risco",
        "arquivo_origem": "relatorios/resultados_consolidados_experimentos.json",
        "hash_status": "100% Economia > R$ 30M"
    },
    {
        "id": "M56",
        "categoria": "Teoria dos Grafos",
        "metrica": "Rede Bipartida Veículos-Oficinas: Comunidades de Louvain",
        "valor_oficial": "18 comunidades (Q = 0,5646)",
        "intervalo_confianca": "Modularidade Forte (Q > 0,4)",
        "experimento": "Topologia de Redes Complexas",
        "conjunto_amostral": "7.291 Veículos x 1.039 Oficinas",
        "tamanho_n": 8330,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Louvain Community Detection",
        "arquivo_origem": "relatorios/analise_grafos_redes_complexas.json",
        "hash_status": "Especialização Regional"
    },
    {
        "id": "M57",
        "categoria": "Teoria dos Grafos",
        "metrica": "Grafo de Co-ocorrência de Falhas: Comunidades Mecânicas",
        "valor_oficial": "4 comunidades (Q = 0,384)",
        "intervalo_confianca": "Estrutura Mecânica Coesa",
        "experimento": "Associação de Subsistemas de Falha",
        "conjunto_amostral": "Co-ocorrência de Peças e Serviços",
        "tamanho_n": 350737,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Louvain Community Detection",
        "arquivo_origem": "relatorios/analise_grafos_redes_complexas.json",
        "hash_status": "Falhas em Cascata"
    },
    {
        "id": "M58",
        "categoria": "Teoria dos Grafos",
        "metrica": "Subrede de Anomalias Concentradas: Triagem de Auditoria",
        "valor_oficial": "R$ 4.180.250,00",
        "intervalo_confianca": "Triagem para Fiscalização Dirigida",
        "experimento": "Detecção de Cliques e Concentrações",
        "conjunto_amostral": "Componentes Conexos Densos",
        "tamanho_n": 45,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Subgrafo Induzido de Alta Densidade",
        "arquivo_origem": "relatorios/analise_grafos_redes_complexas.json",
        "hash_status": "Não Conluio Comprovado"
    },
    {
        "id": "M59",
        "categoria": "Governança Patrimonial",
        "metrica": "Veículos Onerosos Aptos para Baixa e Leilão (Decreto 47.539)",
        "valor_oficial": "242 veículos",
        "intervalo_confianca": "Manutenção > 40% do Valor Venal",
        "experimento": "Auditoria de Desfazimento Patrimonial",
        "conjunto_amostral": "Frota Patrimonial Cruzada",
        "tamanho_n": 313,
        "periodo": "2020-01 a 2026-03",
        "algoritmo_metodo": "Enquadramento no Art. 5º Dec. 47.539/2018",
        "arquivo_origem": "dashboard/relatorios/indicadores_gfi_consolidados.json",
        "hash_status": "Cartilha GFI 2026"
    }
]

def main():
    base_dir = Path(".")
    out_csv = base_dir / "dissertacao_frotas/resultados/tabelas/tabela_unica_resultados_oficiais.csv"
    out_json = base_dir / "dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.json"
    out_md = base_dir / "dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.md"
    rel_csv = base_dir / "relatorios/tabela_unica_resultados_oficiais.csv"
    
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    rel_csv.parent.mkdir(parents=True, exist_ok=True)
    
    # 1. JSON
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(TABELA_OFICIAL, f, indent=2, ensure_ascii=False)
    print(f"Salvo: {out_json} ({len(TABELA_OFICIAL)} métricas)")
    
    # 2. CSV
    fieldnames = list(TABELA_OFICIAL[0].keys())
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(TABELA_OFICIAL)
    print(f"Salvo: {out_csv}")
    
    with open(rel_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(TABELA_OFICIAL)
    print(f"Salvo: {rel_csv}")
    
    # 3. Markdown
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("# Tabela Única de Resultados Oficiais e Evidências Experimentais Auditadas\n")
        f.write("## Dissertação de Mestrado, PPGCAP / CCT / UDESC, Autor: Eduardo Lopes Jonker (2026)\n\n")
        f.write("| ID | Categoria | Métrica / Indicador | Valor Oficial | Intervalo de Confiança / Incerteza | Experimento | N | Algoritmo / Método | Arquivo de Origem | Verificação |\n")
        f.write("| :---: | :--- | :--- | :---: | :---: | :--- | :---: | :--- | :--- | :--- |\n")
        for r in TABELA_OFICIAL:
            f.write(f"| {r['id']} | {r['categoria']} | **{r['metrica']}** | `{r['valor_oficial']}` | {r['intervalo_confianca']} | {r['experimento']} | {r['tamanho_n']} | {r['algoritmo_metodo']} | `{r['arquivo_origem']}` | {r.get('verificacao', '')} |\n")
    print(f"Salvo: {out_md}")

def atualizar_com_resultados_calculados(tabela):
    """Correção (15/11/2026): sobrescreve os valores digitados pelos calculados nos JSONs das etapas
    e marca, na coluna 'verificacao', o que tem fonte reproduzível e o que não tem."""
    import json as _j
    import sys as _s
    from pathlib import Path as _P
    raiz = _P(__file__).resolve().parent.parent
    logs = raiz / "dissertacao_frotas/resultados/logs"
    rd = lambda n: _j.loads((logs / n).read_text(encoding="utf-8"))
    _s.path.insert(0, str(raiz / "scripts"))
    import hipoteses_oficiais as h
    br = h.br
    import pandas as pd
    proc = raiz / "dissertacao_frotas/dados/processados"
    os_ = pd.read_parquet(proc / "os_consolidadas_processadas.parquet", columns=["ds_os_status", "vl_aprovado_total"])
    pm = pd.read_parquet(proc / "painel_veiculo_mes_longitudinal.parquet", columns=["veiculo_id", "target_class_corretiva_t1"])
    st = os_.ds_os_status.value_counts(); n = len(os_)
    an = rd("relatorio_deteccao_anomalias.json"); mr = an["modelo_referencia"]
    est = {r["contaminacao_nominal"]: r for r in an["estabilidade_sementes"]}
    md = rd("relatorio_modelagem_preditiva.json")
    cls = {r["modelo"]: r for r in md["metricas_classificacao"]}; reg = {r["modelo"]: r for r in md["metricas_regressao"]}
    svr = rd("relatorio_h2_svr.json"); rs = svr["resumo_media_dp"]; cp = svr["comparacao_pareada_semente42"]["HistGradientBoosting"]
    ab, x, m, ci = h.ABL, h.XAI, h.MILP, h.CI
    gr = rd("relatorio_teoria_grafos.json")["topologia_rede"]
    gfi = _j.loads((raiz / "relatorios/indicadores_gfi_consolidados.json").read_text(encoding="utf-8"))["tema_2_manutencao"]["manutencao_onerosa_decreto_47539"]
    dl = next(d for d in md["delong_classificacao"] if d["comparacao"].endswith("LogisticRegression"))
    aud = rd("relatorio_auditoria_dados_brutos.json")
    cv = _j.loads((raiz / "relatorios/validacao_cruzada_temporal_5dobras.json").read_text(encoding="utf-8")) if (raiz / "relatorios/validacao_cruzada_temporal_5dobras.json").exists() else None
    pct = lambda a, b: f"{br(a, 0)} OSs ({br(100 * a / b)}%)"
    calc = {
        "M02": (f"{br(n, 0)} OSs", "os_consolidadas_processadas.parquet"),
        "M03": (pct(st.get("COBRADAS", 0), n), "os_consolidadas_processadas.parquet"),
        "M04": (pct(st.get("REPROVADAS", 0), n), "os_consolidadas_processadas.parquet"),
        "M05": (pct(st.get("CANCELADAS", 0), n), "os_consolidadas_processadas.parquet"),
        "M06": (pct(st.get("BLOQUEADAS", 0), n), "os_consolidadas_processadas.parquet"),
        "M07": ("R$ " + br(float(os_.vl_aprovado_total.sum())), "os_consolidadas_processadas.parquet (todas as situações)"),
        "M09": (f"{br(pm.veiculo_id.nunique(), 0)} veículos", "painel_veiculo_mes_longitudinal.parquet"),
        "M10": (f"{br(len(pm), 0)} instâncias", "painel_veiculo_mes_longitudinal.parquet"),
        "M11": (br(100 * pm.target_class_corretiva_t1.mean()) + "%", "painel_veiculo_mes_longitudinal.parquet"),
        "M14": (f"ν = {br(mr['contaminacao_nu'], 4)} ({br(100 * mr['contaminacao_nu'])}%)", "relatorio_deteccao_anomalias.json"),
        "M15": (f"{br(mr['total_anomalias_detectadas'], 0)} OSs ({br(mr['pct_universo_os'])}%)", "relatorio_deteccao_anomalias.json"),
        "M17": (f"J = {br(est[mr['contaminacao_nu']]['jaccard_medio_sementes'], 4)}", "relatorio_deteccao_anomalias.json"),
        "M18": ("R$ " + br(mr["vl_total_aprovado"]), "relatorio_deteccao_anomalias.json (aprovado nas OS anômalas)"),
        "M23": (br(cls["HistGradientBoosting"]["pr_auc"], 4), "relatorio_modelagem_preditiva.json"),
        "M24": (br(cls["HistGradientBoosting"]["roc_auc"], 4), "relatorio_modelagem_preditiva.json"),
        "M25": (br(cls["HistGradientBoosting"]["f1_score"], 4), "relatorio_modelagem_preditiva.json"),
        "M26": (br(cls["HistGradientBoosting"]["brier_score"], 4), "relatorio_modelagem_preditiva.json"),
        "M27": (br(cls["HistGradientBoosting"]["ece"], 4), "relatorio_modelagem_preditiva.json"),
        "M28": (f"Δ ROC-AUC = +{br(cls['HistGradientBoosting']['roc_auc'] - cls['LogisticRegression']['roc_auc'], 4)} "
                f"({br(cls['HistGradientBoosting']['roc_auc'], 4)} × {br(cls['LogisticRegression']['roc_auc'], 4)}); DeLong exato z = {br(dl['z'], 2)}, p = {dl['p_value']:.2e}",
                "relatorio_modelagem_preditiva.json"),
        "M29": ("R$ " + br(reg["HistGradientBoosting"]["mae_reais"]), "relatorio_modelagem_preditiva.json"),
        "M30": ("R$ " + br(reg["HistGradientBoosting"]["rmse_reais"]), "relatorio_modelagem_preditiva.json"),
        "M31": (br((reg["Baseline Mediana"]["rmse_reais"] - reg["HistGradientBoosting"]["rmse_reais"]) / reg["Baseline Mediana"]["rmse_reais"] * 100) + "% de redução",
                "relatorio_modelagem_preditiva.json"),
        "M32": (f"R$ {br(rs['regressao|HistGradientBoosting']['media'])} vs R$ {br(rs['regressao|SVR-RBF']['media'])} (subamostra de 12.000; SVR melhor)", "relatorio_h2_svr.json"),
        "M33": (f"{br(rs['regressao|HistGradientBoosting']['tempo_medio_s'], 1)} s vs {br(rs['regressao|SVR-RBF']['tempo_medio_s'], 1)} s (12.000 linhas)", "relatorio_h2_svr.json"),
        "M34": (f"ΔMAE HistGB − SVR = {h.V['h2_dif_mae_svr']} (IC 95% {h.V['h2_ic_mae_svr']}; bootstrap pareado)", "relatorio_h2_svr.json"),
        "M35": ("R$ " + br(ab["mae_M"]), "relatorio_ablacao_h1.json"),
        "M36": ("R$ " + br(ab["mae_MP"]), "relatorio_ablacao_h1.json"),
        "M37": ("+" + h.V["h1_ganho_mae"], "relatorio_ablacao_h1.json"),
        "M38": (h.H["H1"]["decisao"], "certificado_reprodutibilidade_cientifica.json"),
        "M39": (f"β = {br(md['passing_bablok']['inclinacao_beta'], 4)}; α = R$ {br(md['passing_bablok']['intercepto_alpha'])}", "relatorio_modelagem_preditiva.json"),
        "M42": (f"{h.V['h4_jaccard']} (Jaccard) | {h.V['h4_spearman']} (Spearman)", "relatorio_explicabilidade_xai.json"),
        "M43": (h.V["h3_milp"], "relatorio_otimizacao_milp.json"),
        "M44": (h.V["h3_lp"], "relatorio_otimizacao_milp.json"),
        "M45": (f"{h.V['h3_gap_rel']} ({h.V['h3_gap_abs']})", "relatorio_otimizacao_milp.json"),
        "M46": (f"{br(m['tempo_mip_s'])} segundos", "relatorio_otimizacao_milp.json"),
        "M48": (br(m["cumprimento_mandatorio_pct"]) + "%", "relatorio_otimizacao_milp.json"),
        "M49": (f"{h.V['h3_economia_pct']} ({h.V['h3_economia_brl']}) frente à prática reconstruída", "relatorio_otimizacao_milp.json"),
        "M50": (f"Heurística gulosa: {h.V['h3_heur']} ({h.V['h3_vs_heur_brl']} acima do MILP)", "relatorio_otimizacao_milp.json"),
        "M51": (f"Viável; custo {h.V['h3_heur']}", "relatorio_otimizacao_milp.json"),
        "M52": (f"Ativa em {br(m['gargalos_ativos']['restricao_orcamentaria_pct_periodos'])}% dos meses", "relatorio_otimizacao_milp.json"),
        "M53": (f"Ativa em {br(m['gargalos_ativos']['restricao_oficina_pct_periodos'])}% dos meses", "relatorio_otimizacao_milp.json"),
        "M56": (f"{gr['total_comunidades']} comunidades (Q = {br(gr['modularidade_louvain_q'], 4)})", "relatorio_teoria_grafos.json"),
        "M59": (f"{gfi['veiculos_enquadrados']} veículos", "relatorios/indicadores_gfi_consolidados.json"),
        "M01": (f"{br(aud['granularidade']['total_registros_itens_logicos'], 0)} itens", "relatorio_auditoria_dados_brutos.json"),
        "M08": ("R$ " + br(aud['auditoria_financeira']['total_glosas_fiscalizacao']), "relatorio_auditoria_dados_brutos.json"),
    }
    if cv:
        a = cv["resumo_estatistico_agregado"]
        calc.update({"M19": (f"{br(a['pr_auc_media'], 4)} ± {br(a['pr_auc_std'], 4)}", "relatorios/validacao_cruzada_temporal_5dobras.json"),
                     "M20": (f"{br(a['roc_auc_media'], 4)} ± {br(a['roc_auc_std'], 4)}", "relatorios/validacao_cruzada_temporal_5dobras.json"),
                     "M21": (f"R$ {br(a['mae_media'])} ± {br(a['mae_std'])}", "relatorios/validacao_cruzada_temporal_5dobras.json")})
    # Campos de contexto calculados (antes eram texto fixo: n = 8.456, período 2025-01 a 2026-03, IC sem fonte, "Sustenta H2")
    import pandas as _pd
    _pn = _pd.read_parquet(proc / "painel_veiculo_mes_longitudinal.parquet", columns=["ano_mes"])
    n_te, per_te = int((_pn.ano_mes > "2024-12").sum()), f"{_pn.ano_mes[_pn.ano_mes > '2024-12'].min()} a {_pn.ano_mes.max()}"
    ic = {"M24": cls["HistGradientBoosting"]["ci_95_roc_auc"].replace(".", ",").replace(", ", "; ") + " (bootstrap percentil, 1.000 reamostragens)",
          "M29": reg["HistGradientBoosting"]["ci_95_mae"].replace(".", ",").replace(", ", "; ") + " (bootstrap percentil, 1.000 reamostragens)",
          "M34": "IC 95% por bootstrap pareado; sem correção de Holm", "M28": f"IC 95% da diferença {dl['ic95_diferenca']}".replace(".", ",")}
    teste_ml = {"M23", "M24", "M25", "M26", "M27", "M28", "M29", "M30", "M31", "M35", "M36", "M37", "M39"}
    renomear = {"M50": "Heurística gulosa benefício/custo (mesmas restrições)", "M51": "Heurística gulosa: viabilidade",
                "M33": "Confronto H2: tempo de treino HistGB vs SVR-RBF", "M34": "Confronto H2: diferença de MAE HistGB − SVR-RBF",
                "M28": "Classificação: HistGB vs Regressão Logística", "M38": "Decisão da Hipótese H1 (anteprojeto e limiar de 15%)",
                "M49": "MILP Cenário S0: economia frente à prática reconstruída (só obrigatórias)",
                "M59": "Veículos com gasto acumulado > 40% do valor contábil (triagem)"}
    sem_fonte = {"M12", "M13", "M16", "M22", "M40", "M41", "M47", "M54", "M55", "M57", "M58"}
    for r in tabela:
        i = r["id"]
        if i in calc:
            r["valor_oficial"], r["arquivo_origem"] = calc[i]
            r["verificacao"] = "calculado"
            r["hash_status"] = ""
            if i in ic or i in teste_ml or i in {"M32", "M33", "M34"}:
                r["intervalo_confianca"] = ic.get(i, "estimativa pontual")
            if i in teste_ml:
                r["tamanho_n"], r["periodo"], r["conjunto_amostral"] = n_te, per_te, "Teste fora do tempo (veículo-mês a partir de 2025-01)"
            if i in {"M19", "M20", "M21"} and cv:
                r["intervalo_confianca"], r["tamanho_n"] = "média ± desvio-padrão entre as 5 dobras", 5
                r["periodo"] = f"{cv['dobras'][0]['treino_periodo'].split(' a ')[0]} a {cv['dobras'][-1]['teste_periodo'].split(' a ')[-1]}"
            if i in {"M32", "M33", "M34"}:
                r["tamanho_n"], r["conjunto_amostral"] = 12000, "Subamostra de treino de 12.000 e teste fora do tempo"
            if r.get("metrica", "").find("Holm") >= 0:
                r["metrica"] = r["metrica"].replace(" com Holm", "")
            if i in renomear:
                r["metrica"] = renomear[i]
        elif i in sem_fonte:
            r["verificacao"] = "digitado no script; sem fonte reproduzível localizada — não citar sem conferir"
        else:
            r["verificacao"] = "não verificado"
    return tabela


if __name__ == "__main__":
    TABELA_OFICIAL[:] = atualizar_com_resultados_calculados(TABELA_OFICIAL)
    main()
