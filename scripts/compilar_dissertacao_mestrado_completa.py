#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
COMPILADOR DA DISSERTAÇÃO DE MESTRADO COMPLETA (PPGCAP / CCT / UDESC)
UNIFICAÇÃO TOTAL: ANTEPROJETO + RELATÓRIO GERENCIAL + EXPERIMENTOS + GRAFOS (101 FIGURAS)
================================================================================
Autor: Eduardo Lopes Jonker
Orientadora: Profa. Dra. Vivian Kremer Kalempa
Programa de Pós-Graduação em Computação Aplicada (PPGCAP)
Universidade do Estado de Santa Catarina (UDESC) - 2026

Cobertura 100% Integral e Irrestrita:
1. Elementos Pré-Textuais ABNT:
   - Capa Institucional, Folha de Rosto e Ficha Catalográfica CIP
   - Folha de Aprovação da Banca Examinadora
   - Dedicatória, Agradecimentos e Epígrafe
   - Resumo (Português) com Palavras-chave
   - Abstract (Inglês) com Keywords
   - Lista Completa de Ilustrações / Figuras (Figura 01 a Figura 97)
   - Lista de Tabelas e Lista de Abreviaturas e Siglas
   - Sumário Estruturado de Capítulos
2. Elementos Textuais (Capítulos 1 a 13):
   - Cap. 1: Introdução, Motivação, Formulação do Problema e Hipóteses H1 a H4 do Anteprojeto
   - Cap. 2: Fundamentação Teórica, Marco Regulatório e Revisão da Literatura
   - Cap. 3: Metodologia CRISP-DM, Base Empírica Multimodal (350k OSs / 34k Bens) e Saneamento
   - Cap. 4: Detecção Não Supervisionada de Anomalias (Isolation Forest) e Auditoria SEA DITI
   - Cap. 5: Classificação Não Linear de Risco Operacional e Calibração de Probabilidades (H2)
   - Cap. 6: Regressão Não Linear de Custos, Regressão Quantílica e Testes Não Paramétricos (H1)
   - Cap. 7: Séries Temporais, Decomposição Sazonal Prophet e Benchmark ETS vs SARIMA
   - Cap. 8: Inteligência Artificial Explicável (XAI) com SHAP e LIME (H4)
   - Cap. 9: Otimização Prescritiva (MILP) e Decisão sob Restrições Operacionais (H3)
   - Cap. 10: Teoria dos Grafos & Redes Complexas (Grafos Bipartidos, Louvain Q, Markov, Anomalias)
   - Cap. 11: Governança Pública, Matriz dos 38 Indicadores GFI e Cartilha SEA 2026
   - Cap. 12: Galeria Exaustiva e Análise Explicativa de Todas as 97 Figuras (Layout Tabular Fixo)
   - Cap. 13: Conclusões, Sustentação das Hipóteses e Recomendações
3. Elementos Pós-Textuais:
   - Referências Bibliográficas (ABNT NBR 6023)
   - Apêndice A: Formulação Matemática Completa do Solver MILP
   - Apêndice B: Protocolo de Auditoria e Integridade Pública da SEA DITI
================================================================================
"""

import os
import sys
import json
import shutil
from pathlib import Path
import numpy as np
import pandas as pd
import weasyprint
import sys as _sys_ia; from pathlib import Path as _P_ia; _sys_ia.path.insert(0, str(_P_ia(__file__).resolve().parent))
import uso_etico_ia; uso_etico_ia.ativar()  # seção "Uso ético de inteligência artificial" em todo PDF
import re
import html as html_lib


def gerar_sumario_automatico(html_doc: str) -> str:
    """Gera o Sumário (ABNT NBR 6027) a partir dos títulos efetivamente presentes no texto.

    - Títulos com indicativo numérico ("3", "3.1", "2.2.1") definem o nível pela
      profundidade da numeração; a tag é normalizada (h1/h2/h3) para que cada nível
      tenha destaque tipográfico uniforme (ABNT NBR 6024).
    - REFERÊNCIAS e APÊNDICES entram como nível primário; "Apêndice X.n" como secundário.
    - Títulos sem id recebem âncora automática; a página vem do CSS target-counter.
    """
    padrao = re.compile(r'<h([1-4])([^>]*)>(.*?)</h\1>', re.S)
    entradas = []
    contador = [0]

    def substituir(m):
        tag_original, attrs, interno = m.group(1), m.group(2), m.group(3)
        texto = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", interno)).split())
        num = re.match(r"^(\d+(?:\.\d+)*)\s", texto)
        if num:
            nivel = num.group(1).count(".") + 1
            if nivel > 3:
                return m.group(0)
            tag = f"h{tag_original}"
        elif re.match(r"^(DECLARAÇÃO|REFERÊNCIAS|APÊNDICE|ANEXO)\b", texto):
            nivel, tag = 1, f"h{tag_original}"
        elif re.match(r"^Apêndice [A-Z]\.\d+", texto):
            nivel, tag = 2, f"h{tag_original}"
        else:
            return m.group(0)
        id_m = re.search(r'\bid="([^"]+)"', attrs)
        if id_m:
            hid = id_m.group(1)
        else:
            contador[0] += 1
            hid = f"sumario-auto-{contador[0]}"
            attrs = f' id="{hid}"' + attrs
        entradas.append((nivel, texto, hid))
        return f"<{tag}{attrs}>{interno}</{tag}>"

    html_doc = padrao.sub(substituir, html_doc)
    classes = {1: "primario", 2: "secundario", 3: "terciario"}
    linhas = "".join(
        f'''
        <a href="#{hid}" class="sumario-linha {classes[nivel]}">
            <span class="sumario-titulo">{html_lib.escape(texto)}</span>
            <span class="sumario-pontos"></span>
            <span class="sumario-pagina" data-target="#{hid}"></span>
        </a>'''
        for nivel, texto, hid in entradas
    )
    return html_doc.replace("<!--SUMARIO_AUTOMATICO-->", linhas, 1)


def gerar_listas_quadros_e_tabelas(html_doc: str) -> str:
    """Gera automaticamente a Lista de Quadros e a Lista de Tabelas (UDESC 11ª ed. / ABNT NBR 14724)
    com travessão (–) e numeração de página dinâmica via CSS target-counter."""
    # 1. Lista de Quadros (<p ...>Quadro X – Título</p>)
    quadros = []
    q_cnt = [0]

    def sub_quadro(m):
        attrs, interno = m.group(1), m.group(2)
        texto = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", interno)).split())
        if not re.match(r"^Quadro\s+", texto):
            return m.group(0)
        q_cnt[0] += 1
        qid = f"quadro-auto-{q_cnt[0]}"
        if 'id="' not in attrs:
            attrs = f' id="{qid}"' + attrs
        else:
            qid = re.search(r'id="([^"]+)"', attrs).group(1)
        quadros.append((texto, qid))
        return f"<p{attrs}>{interno}</p>"

    html_doc = re.sub(r"<p([^>]*)>(\s*Quadro\s+.*?)</p>", sub_quadro, html_doc, flags=re.S)
    linhas_q = "".join(
        f'''
        <a href="#{qid}" class="linha-lista">
            <span class="lista-titulo">{html_lib.escape(txt)}</span>
            <span class="lista-pontos"></span>
            <span class="lista-pagina" data-target="#{qid}"></span>
        </a>'''
        for txt, qid in quadros
    )
    html_doc = html_doc.replace("<!--LISTA_QUADROS_AUTOMATICA-->", linhas_q, 1)

    # 2. Lista de Tabelas (<div class="titulo-tabela"...>Tabela X – Título</div>)
    # Renumera automaticamente de Tabela 1 até Tabela N para garantir sequência contínua (UDESC 11ª ed.)
    tabelas = []
    t_cnt = [0]

    def sub_tabela(m):
        attrs, interno = m.group(1), m.group(2)
        texto = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", interno)).split())
        t_cnt[0] += 1
        # Substitui prefixo "Tabela N –" ou "Tabela –" pelo número sequencial contínuo
        texto_norm = re.sub(r"^Tabela(?:\s+\d+(?:\.\d+)?)?\s*[–—:-]\s*", f"Tabela {t_cnt[0]} – ", texto)
        if not texto_norm.startswith("Tabela "):
            texto_norm = f"Tabela {t_cnt[0]} – {texto_norm}"
        tid = f"tabela-auto-{t_cnt[0]}"
        if 'id="' not in attrs:
            attrs = f' id="{tid}"' + attrs
        else:
            tid = re.search(r'id="([^"]+)"', attrs).group(1)
        tabelas.append((texto_norm, tid))
        return f"<div{attrs}>{html_lib.escape(texto_norm)}</div>"

    html_doc = re.sub(r'<div([^>]*class="titulo-tabela"[^>]*)>(.*?)</div>', sub_tabela, html_doc, flags=re.S)
    linhas_t = "".join(
        f'''
        <a href="#{tid}" class="linha-lista">
            <span class="lista-titulo">{html_lib.escape(txt)}</span>
            <span class="lista-pontos"></span>
            <span class="lista-pagina" data-target="#{tid}"></span>
        </a>'''
        for txt, tid in tabelas
    )
    html_doc = html_doc.replace("<!--LISTA_TABELAS_AUTOMATICA-->", linhas_t, 1)
    return html_doc


def normalizar_fontes_udesc(html_doc: str) -> str:
    """Garante piso tipográfico de 10 pt em todo o corpo textual e apêndices
    (Manual UDESC 11ª ed., 2026), preservando intacta a Ficha Catalográfica pré-textual."""
    marcador = '<div class="secao-textual">'
    idx = html_doc.find(marcador)
    if idx == -1:
        return html_doc

    def _bump(m):
        val = float(m.group(1))
        if val < 10.0:
            return "font-size: 10pt"
        return m.group(0)

    pre = html_doc[:idx]
    corpo = re.sub(r"font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)\s*pt", _bump, html_doc[idx:])
    return pre + corpo


BASE_DIR = Path(__file__).resolve().parent.parent
RELATORIOS_DIR = BASE_DIR / "relatorios"
CHARTS_DIR = BASE_DIR / "charts"
PDF_DIR = BASE_DIR / "relatorios_pdf"
DOCS_DIR = BASE_DIR / "Documentos"
DASH_PDF_DIR = BASE_DIR / "dashboard" / "relatorios_pdf"
DADOS_DIR = BASE_DIR / "dados"

for d in [RELATORIOS_DIR, CHARTS_DIR, PDF_DIR, DOCS_DIR, DASH_PDF_DIR, DADOS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

def fmt_moeda(val):
    if pd.isna(val) or val is None:
        return "R$ 0,00"
    return f"R$ {float(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def fmt_numero(val, dec=1):
    if pd.isna(val) or val is None:
        return "0,0"
    fmt = f"{{:,.{dec}f}}"
    return fmt.format(float(val)).replace(",", "X").replace(".", ",").replace("X", ".")

def chart_uri(nome_arquivo):
    p = CHARTS_DIR / nome_arquivo
    if not p.exists():
        # Fallback para gráficos
        p_fallback = BASE_DIR / "graficos" / nome_arquivo
        if p_fallback.exists():
            return f"file://{p_fallback.resolve()}"
    return f"file://{p.resolve()}"

def carregar_dados_integrados():
    """Carrega dados consolidados de frotas, GFI, grafos e anomalias."""
    # 1. Indicadores GFI
    gfi_path = RELATORIOS_DIR / "indicadores_gfi_consolidados.json"
    gfi_data = json.load(open(gfi_path, "r", encoding="utf-8")) if gfi_path.exists() else {}

    # 2. Dados de Grafos
    grafos_path = RELATORIOS_DIR / "analise_grafos_redes_complexas.json"
    grafos_data = json.load(open(grafos_path, "r", encoding="utf-8")) if grafos_path.exists() else {}

    # 3. Dados Gerenciais SC (fallback de leilão e órgãos)
    sc_path = RELATORIOS_DIR / "relatorio_gerencial_frotas_sc.json"
    sc_data = json.load(open(sc_path, "r", encoding="utf-8")) if sc_path.exists() else {}

    # 4. Veículos para Leilão (>40% Venal)
    df_leilao = pd.DataFrame()
    csv_leilao = DADOS_DIR / "Cruzamento_Patrimonio_Manutencao.csv"
    if not csv_leilao.exists():
        csv_leilao = BASE_DIR / "Cruzamento_Patrimonio_Manutencao.csv"
    try:
        if csv_leilao.exists():
            df_temp = pd.read_csv(csv_leilao, on_bad_lines='skip', low_memory=False)
            if 'razao_gasto_venal' in df_temp.columns:
                df_leilao = df_temp[df_temp['razao_gasto_venal'] >= 0.40].sort_values(by='razao_gasto_venal', ascending=False)
    except Exception as e:
        print(f"Nota ao carregar csv_leilao: {e}")

    if df_leilao.empty and 'top_veiculos_leilao_decreto_47539' in sc_data:
        df_leilao = pd.DataFrame(sc_data['top_veiculos_leilao_decreto_47539'])

    # 5. Anomalias por Órgão
    resumo_orgaos = pd.DataFrame()
    csv_anom = DADOS_DIR / "os_anomalias_consolidadas.csv"
    if not csv_anom.exists():
        csv_anom = BASE_DIR / "os_anomalias_consolidadas.csv"
    try:
        df_anom = pd.read_csv(csv_anom, on_bad_lines='skip', low_memory=False) if csv_anom.exists() else pd.DataFrame()
        if not df_anom.empty and 'ÓRGÃO' in df_anom.columns:
            resumo_orgaos = df_anom.groupby('ÓRGÃO').agg(
                qtd_oss=('Valor_Aprovado', 'count'),
                Valor_Aprovado=('Valor_Aprovado', 'sum'),
                vl_orcado=('vl_orcado', 'sum'),
                dif_orcado_aprovado=('dif_orcado_aprovado', 'sum'),
                duracao_dias=('duracao_dias', 'mean')
            ).reset_index().sort_values(by='Valor_Aprovado', ascending=False)
    except Exception as e:
        print(f"Nota ao carregar csv_anom: {e}")

    if resumo_orgaos.empty and 'custos_anomalias_por_orgao' in sc_data:
        resumo_orgaos = pd.DataFrame(sc_data['custos_anomalias_por_orgao'])

    # 6. Resultados Consolidados de Experimentos de Machine Learning
    exp_path = RELATORIOS_DIR / "resultados_consolidados_experimentos.json"
    exp_data = json.load(open(exp_path, "r", encoding="utf-8")) if exp_path.exists() else {}

    # 7. Protocolo MILP Cenário S0 (Nominal)
    milp_s0_path = RELATORIOS_DIR / "experimento_milp_cenario_s0.json"
    milp_s0_data = json.load(open(milp_s0_path, "r", encoding="utf-8")) if milp_s0_path.exists() else {}

    # 8. Estatística Inferencial Avançada e Normalidade
    stats_path = RELATORIOS_DIR / "analise_estatistica_inferencial_aprofundada.json"
    stats_data = json.load(open(stats_path, "r", encoding="utf-8")) if stats_path.exists() else {}

    return gfi_data, grafos_data, df_leilao, resumo_orgaos, exp_data, milp_s0_data, stats_data

def construir_catalogo_97_figuras():
    """Retorna dicionário completo com metadados e explicações de todas as 101 figuras."""
    # Mapeamento com (arquivo, título_acadêmico, legenda_apoio, diagnostico, causa_raiz, impacto, prescricao)
    catalogo = {}
    
    # Lista de arquivos oficiais de fig01 a fig101
    nomes_arquivos = {
        1: ("fig01_status_distribuicao.png", "Distribuição de Status Operacional nas 77.867 Ordens de Serviço Únicas (350.737 Itens de Manutenção)", "Estratificação da base cadastral demonstrando proporção entre ordens finalizadas, canceladas e em andamento."),
        2: ("fig02_tipos_manutencao.png", "Proporção entre Manutenções Preventivas e Corretivas", "Constatação empírica de predominância corretiva: 77,1% dos itens correspondem a corretivas (270.510) frente a 10,8% preventivas (37.897)."),
        3: ("fig03_evolucao_temporal_os.png", "Evolução Histórica Temporal do Volume Mensal de Ordens de Serviço (2020–2026)", "Série temporal contínua registrando flutuações de demanda na frota pública estadual."),
        4: ("fig04_auditoria_hodometro.png", "Saneamento e Reconciliação Monótona de Hodômetros por Veículo", "Auditoria reproduzível: 6.791 saltos negativos em 70.183 transições de OS (9,68%; 3.111 veículos) e 1.791 transições saneadas no painel veículo-mês (4,93%; 1.263 veículos)."),
        5: ("fig05_iforest_estabilidade_jaccard.png", "Estabilidade do Índice de Jaccard do Isolation Forest sob Reamostragem", "Convergência do índice de Jaccard multissemente (J = 0,8055 em ν = 0,0085, 50 sementes) validando consistência não supervisionada."),
        6: ("fig06_iforest_scores_vs_reprovadas.png", "Densidade de Scores de Anomalia: OSs Regulares vs Reprovadas pela Fiscalização", "Comparação distributiva entre OSs regulares e reprovadas pela fiscalização (Mann-Whitney p = 0,342; ortogonalidade entre filtro de preço unitário e padrão multivariado)."),
        7: ("fig07_classificacao_pr_curves.png", "Curvas Precision-Recall dos Classificadores de Risco Operacional (H2)", "Desempenho no holdout temporal (n = 4.754, baseline = 0,7838): HistGradientBoosting lidera com PR-AUC = 0,9510."),
        8: ("fig08_classificacao_roc_curves.png", "Curvas ROC Comparativas dos Modelos de Classificação", "Discriminação global: ROC-AUC de 0,8737 [IC 95%: 0,8613–0,8871] obtida pelo HistGradientBoosting sem vazamento temporal."),
        9: ("fig09_calibracao_probabilidades.png", "Diagrama de Calibração de Probabilidades e Confiabilidade Empírica", "Confiabilidade das probabilidades nativas do HistGradientBoosting (Brier = 0,1046; ECE = 0,0189; sem calibração isotônica sobre o teste)."),
        10: ("fig10_comparativo_mae_rmse_modelos.png", "Comparativo de Erro Absoluto (MAE) e Quadrático (RMSE) entre Regressores Não Lineares", "HistGradientBoosting reduz o RMSE em 10,23% vs. mediana, mas apresenta MAE superior à mediana e ao SVR-RBF (H2 não sustentada)."),
        11: ("fig11_regressao_previsto_vs_real.png", "Dispersão Bivariada: Valores de Custo de Manutenção Previstos vs Observados", "Aderência da predição sob assimetria severa de custos (cauda pesada)."),
        12: ("fig12_ablativo_fontes_m_vs_mp.png", "Estudo Ablativo de Fontes de Dados: Manutenção Pura (M) vs. Manutenção + Patrimônio (M+P) (H1)", "Avaliação da Hipótese H1 (sem abastecimento por ausência de sobreposição temporal com 2025–2026): ROC-AUC +0,0095, PR-AUC 0,9480→0,9510 e MAE −0,62% (< 15%; H1 parcialmente sustentada)."),
        13: ("fig13_importancia_atributos_xai.png", "Importância Global dos Atributos de Manutenção via SHAP Mean Absolute Value", "Fatores determinantes: quilometragem acumulada, idade do bem, histórico de corretivas e valor venal contábil."),
        14: ("fig14_otimizacao_sensibilidade_orcamento.png", "Comparativo Contrafactual de Custo Esperado por Política no Cenário S0 (MILP vs. Heurística vs. BL0)", "Resultado auditado na instância semissintética S0 (2.000 veículos, 36 meses): MILP 13,66% abaixo da prática reconstruída BL0 e R$ 848,32 abaixo da heurística viável."),
        15: ("fig15_politicas_decisao_fronteira.png", "Comparativo Contrafactual de Custo Esperado e Cumprimento Mandatório no Cenário S0", "Confronto entre políticas na instância simulada S0 (BL0, Heurística Viável, MILP HiGHS, Relaxação LP e variante irrestrita BL4)."),
        16: ("fig16_distribuicao_custo_classes_veiculos.png", "Distribuição Logarítmica de Custos por Categoria de Veículo Oficial", "Assimetria de custos entre viaturas leves, ambulâncias, caminhões pesados e ônibus operacionais."),
        17: ("fig17_matriz_correlacao_features.png", "Matriz de Correlação de Pearson e Spearman entre Atributos Numéricos Integrados", "Identificação de colinearidades entre hodômetro, tempo de retenção, peças e custos de mão de obra."),
        18: ("fig18_rolling_window_cross_val.png", "Esquema de Validação Temporal em Janela Expansiva (5 Dobras com Embargo de 30 Dias)", "Protocolo A (Expanding-Window CV com embargo de 30 dias) preservando a seta do tempo nas partições treino/teste."),
        19: ("fig19_prophet_componentes.png", "Decomposição Estrutural dos Componentes de Tendência e Sazonalidade do Prophet", "Isolamento da tendência inercial de crescimento e dos ciclos anuais de fechamento orçamentário."),
        20: ("fig20_prophet_demanda_os.png", "Previsão de Demanda Mensal de Ordens de Serviço por Unidade Gestora", "Projeção estocástica do fluxo de entrada de processos em oficinas para dimensionamento contratual."),
        21: ("fig21_iforest_distribuicao_anomalias.png", "Distribuição dos Scores de Anomalia do Algoritmo Isolation Forest", "Histograma contínuo evidenciando a cauda de anomalias com score acima do limiar crítico (s > 0,35)."),
        22: ("fig22_prophet_com_vs_sem_anomalias.png", "Impacto da Depuração de Anomalias na Previsão Orçamentária Temporal", "A depuração das 662 OSs anômalas (12.508 itens vinculados) reduz a variância da projeção orçamentária temporal."),
        23: ("fig23_matrizes_confusao.png", "Matrizes de Confusão Comparativas sob o Limiar Operacional Ótimo de Corte", "Comparação das taxas de acerto, falsos positivos e falsos negativos entre Random Forest e Gradient Boosting."),
        24: ("fig24_distribuicao_tempo_reparo.png", "Distribuição do Tempo de Permanência do Veículo na Oficina (Downtime em Dias)", "Assimetria extrema de imobilização: média de 23,5 dias, mediana de 4,2 dias e cauda longa com picos de 180 dias."),
        25: ("fig25_composicao_custos_peca_vs_mo.png", "Composição Global dos Custos de Manutenção: Peças (68,2%) vs Mão de Obra (31,8%)", "Razão MO/Peças de 0,466 demonstrando predominância do custo de reposição de componentes."),
        26: ("fig26_curva_pareto_gastos_veiculos.png", "Curva de Pareto de Gastos por Veículo: Concentração 80/20 na Frota Ativa", "20% dos veículos em circulação respondem por mais de 80% de todo o dispêndio de oficina (R$ 111M)."),
        27: ("fig27_custo_por_idade_veiculo.png", "Curva Empírica do Custo de Manutenção em Função da Idade do Bem", "Degradação acelerada: custos triplicam após o 7º ano de uso em razão da fadiga mecânica."),
        28: ("fig28_sazonalidade_mensal_historica.png", "Padrão de Sazonalidade Mensal Histórica de Abertura de OSs e Pagamentos", "Picos pronunciados nos meses de novembro e dezembro decorrentes do calendário de encerramento fiscal."),
        29: ("fig29_distribuicao_residuos_regressao.png", "Distribuição Empírica dos Resíduos de Regressão e Teste de Simetria", "Resíduos centrados em zero com curtose moderada após transformação logarítmica do valor das ordens."),
        30: ("fig30_tradeoff_limiar_decisao.png", "Trade-off entre Precisão, Recall e F1-Score em Função do Limiar de Classificação", "Determinação do limiar operacional que maximiza a utilidade pública e minimiza paradas não programadas."),
        31: ("fig31_xai_importancia_regressao.png", "Importância de Atributos na Regressão de Custos via Permutation Importance", "Validação agnóstica de modelo: a quilometragem entre revisões é o preditor com maior poder explicativo."),
        32: ("fig32_comparativo_economia_politicas.png", "Comparativo de Economia Simulada entre Políticas de Governança de Frota", "Comparação simulada entre regras reativas, heurísticas e política prescritiva MILP no cenário de referência."),
        33: ("fig33_dispersao_km_vs_custo_os.png", "Diagrama de Dispersão Bivariada: Quilometragem Registrada vs Custo Total da OS", "Agrupamento de intervenções evidenciando revisões preventivas regulares vs sinistros com alto custo."),
        34: ("fig34_top10_orgaos_gastos_volume.png", "Ranking dos 10 Maiores Órgãos e Secretarias em Volume de OSs e Gasto Acumulado", "Concentração nas forças de segurança pública e prontidão operacional (PMSC, PC, CBMSC e SAPE)."),
        35: ("fig35_padrao_abertura_os_dia_semana.png", "Padrão Semanal de Abertura de Ordens de Serviço de Segunda a Domingo", "Concentração de 82% das aberturas em dias úteis, com baixíssima frequência aos fins de semana."),
        36: ("fig36_distribuicao_mtbf_dias_entre_os.png", "Distribuição do Tempo Médio Entre Falhas (MTBF em Dias) na Frota Ativa", "Média de 78 dias entre intervenções para veículos pesados e 142 dias para viaturas leves."),
        37: ("fig37_evolucao_anual_pecas_vs_mo.png", "Evolução Histórica da Proporção entre Peças e Serviços de Mão de Obra (2021–2024)", "Estabilidade estrutural da razão MO/Peças ao longo dos exercícios financeiros auditados."),
        38: ("fig38_roc_curves_por_segmento.png", "Curvas ROC Estratificadas por Família de Veículos (Leves, Pesados e Utilitários)", "Desempenho discriminatório consistente em todos os segmentos operacionais da frota pública."),
        39: ("fig39_curva_aprendizado_classificacao.png", "Curvas de Aprendizado do Modelo de Classificação: Treino vs Validação Cruzada", "Ausência de overfitting severo: convergência assintótica do score com expansão da amostra."),
        40: ("fig40_curva_aprendizado_regressao.png", "Curvas de Aprendizado do Modelo de Regressão de Custos", "Estabilidade do erro quadrático médio em conjuntos de dados independentes fora da amostra."),
        41: ("fig41_iforest_sensibilidade_contaminacao.png", "Análise de Sensibilidade do Isolation Forest à Taxa de Contaminação Nominal", "Comportamento da taxa de detecção variando de 0,5% a 5,0%: estabilidade em 0,85% de anomalias severas."),
        42: ("fig42_iforest_scores_por_familia.png", "Boxplot dos Scores de Anomalia Estratificados por Família de Veículos", "Viaturas policiais e caminhões de bombeiros apresentam maior dispersão de escores de atipicidade."),
        43: ("fig43_dispersao_anomalias_km_custo.png", "Espaço Bidimensional de Anomalias: Hodômetro Registrado vs Custo Total", "Identificação visual dos 204 casos de duração 1 dia com valor exorbitante e hodômetros atípicos."),
        44: ("fig44_glosas_cancelamentos_reprovacoes.png", "Volume Financeiro de Glosas e Cancelamentos Categorizados por Tipologia", "Cortes e retenções da fiscalização vigente da SEA/SC totalizando R$ 60,05 milhões (30,20% do orçado bruto)."),
        45: ("fig45_comparativo_orcado_vs_aprovado.png", "Comparativo Bivariado: Valor Inicialmente Orçado pelas Oficinas vs Aprovado Final", "Eficácia da fiscalização: desvio sistemático abaixo da linha de 45° demonstrando deságios obtidos."),
        46: ("fig46_distribuicao_percentual_descontos.png", "Distribuição Percentual de Descontos Obtidos nas Negociações de Ordens de Serviço", "Desconto médio de 14,2% sobre tabelas de referência de peças em compras centralizadas."),
        47: ("fig47_prophet_intervalos_confianca.png", "Intervalos de Confiança (80% e 95%) das Projeções Temporais de Despesa", "Envelope estocástico delimitando cenários otimista, conservador e inercial de dispêndio."),
        48: ("fig48_prophet_autocorrelacao_residuos.png", "Funções de Autocorrelação (FAC e FACP) dos Resíduos Temporais", "Resíduos desprovidos de autocorrelação serial significativa (ruído branco comprovado)."),
        49: ("fig49_matriz_custo_assimetrico_decisao.png", "Matriz de Custos Assimétricos: Penalização de Falsos Negativos vs Falsos Positivos", "Ponderação econômica: uma pane em missão operacional custa 8x mais que uma preventiva desnecessária."),
        50: ("fig50_calibracao_ece_por_familia.png", "Erro Esperado de Calibração (ECE) por Família de Veículos Operacionais", "Validação da probabilidade estimada em frotas leves (ECE = 0,024) e pesadas (ECE = 0,031)."),
        51: ("fig51_heterocedasticidade_residuos_decil.png", "Análise de Heterocedasticidade dos Resíduos de Regressão por Decil de Custo", "Aumento da variância residual nos decis superiores justificando a modelagem quantílica."),
        52: ("fig52_boxplot_residuos_modelos.png", "Boxplot Comparativo dos Erros Residuais entre Candidatos Não Lineares (H2)", "HistGradientBoosting e Extra Trees exibem menor dispersão interquartil de erro."),
        53: ("fig53_wilcoxon_distribuicao_deltas.png", "Distribuição das Diferenças Pareadas e Teste de Wilcoxon Signed-Rank", "Significância estatística formal (p = 0,0002) da superioridade da política prescritiva frente à heurística."),
        54: ("fig54_reducao_custo_por_veiculo_mp.png", "Histograma da Redução Estimada de Custo por Veículo com Manutenção Preventiva", "Economia mediana de R$ 938,00 por veículo/ano decorrente da antecipação planejada de falhas."),
        55: ("fig55_shap_summary_beeswarm.png", "SHAP Summary Beeswarm Plot: Impacto Direcional dos Atributos na Classificação", "Dispersão do valor SHAP mostrando como altos hodômetros elevam a probabilidade de corretiva severa."),
        56: ("fig56_shap_dependence_idade_patrimonio.png", "SHAP Dependence Plot: Efeito Combinado de Idade do Bem e Valor Patrimonial Líquido", "Não linearidade acentuada: impacto da idade sobre o risco de custo cresce bruscamente após 6 anos."),
        57: ("fig57_lime_vs_shap_casos_criticos.png", "Comparativo de Explicabilidade Local: LIME vs SHAP em Casos Extremos de Oficina", "Concordância moderada (Jaccard Top-5 = 42,9%, Spearman = 0,368) ilustrando a divergência matemática entre os métodos e a necessidade de triangulação."),
        58: ("fig58_distribuicao_cauda_pesada_custos.png", "Ajuste de Distribuição de Cauda Pesada aos Custos de Manutenção (Weibull / Pareto)", "Caracterização econométrica: custos extremos seguem lei de potência com cauda pesada (&alpha; = 1,84)."),
        59: ("fig59_regressao_quantilica_previsao_intervalar.png", "Regressão Quantílica: Estimativa dos Percentis 10%, 50% e 90% de Custo", "Envelope preditivo intervalar permitindo gestão de riscos orçamentários sob incerteza."),
        60: ("fig60_milp_sensibilidade_bidimensional_eta_orcamento.png", "Sensibilidade Bidimensional do MILP: Eficácia Preventiva (&eta;) vs Teto Orçamentário", "Mapa de calor demonstrando a fronteira de viabilidade da política prescritiva multiobjetivo."),
        61: ("fig61_milp_gargalo_horas_oficina.png", "Identificação de Gargalos de Capacidade em Horas de Oficina por Unidade Gestora", "Saturação de mão de obra em pólos regionais impondo limites à execução simultânea de preventivas."),
        62: ("fig62_xai_local_waterfall_casos_extremos.png", "Gráfico Waterfall SHAP: Decomposição Local Aditiva para Ordem de Serviço Crítica", "Rastreabilidade completa: detalhamento aditivo de cada variável elevando a estimativa de gasto atípico."),
        63: ("fig63_ganho_explicabilidade_por_feature.png", "Contribuição Marginal das Fontes na Explicabilidade Técnica (H1 & H4)", "Visualização exploratória da importância das variáveis integradas; não sustenta H4, que foi formalmente refutada por baixa concordância SHAP×LIME (Jaccard 42,86%; LIME R² = 0,243)."),
        64: ("fig64_pipeline_arquitetura_integrada.png", "Arquitetura Computacional do Pipeline Integrado de Inteligência Prescritiva", "Fluxo end-to-end conectando ingestão, saneamento, machine learning, explicabilidade e solver MILP."),
        65: ("fig65_shap_summary_beeswarm.png", "SHAP Global Summary Beeswarm Plot da População Auditada de Veículos", "Visão populacional consolidada demonstrando estabilidade global das atribuições de Shapley."),
        66: ("fig66_shap_dependence_idade_patrimonio.png", "SHAP Dependence Plot: Não Linearidade da Degradação Patrimonial Contábil", "Interação entre depreciação contábil e custo acumulado, subsidiando o parâmetro comparativo de triagem de 40% (> R$ 0,00)."),
        67: ("fig67_lime_vs_shap_casos_criticos.png", "Comparação de Explicadores Locais LIME e SHAP em Casos Críticos (H4 Refutada)", "Evidência da divergência entre explicadores locais (Jaccard Top-5 = 42,86%; Spearman = 0,4481; LIME R² = 0,243 < 0,50), exigindo triangulação e revisão humana."),
        68: ("fig68_distribuicao_cauda_pesada_custos.png", "Densidade e Função de Sobrevivência Empírica de Custos de Manutenção", "Modelagem da probabilidade de despesas catastróficas acima de R$ 50.000,00 por ordem."),
        69: ("fig69_regressao_quantilica_previsao_intervalar.png", "Banda Intervalar de Regressão Quantílica por Decil de Quilometragem", "Incerteza calibrada: intervalo de predição ampliando com o avanço da quilometragem do veículo."),
        70: ("fig70_milp_sensibilidade_bidimensional_eta_orcamento.png", "Fronteira de Otimização Prescritiva sob Variações Conjuntas de Eficácia e Verba", "Superfície de resposta do solver linear inteiro misto evidenciando ponto ótimo operacional."),
        71: ("fig71_milp_gargalo_horas_oficina.png", "Balanço de Carga de Horas Homem em Oficinas Credenciadas da Rede GTM", "Diagnóstico de ociosidade e sobrecarga nas oficinas conveniadas da Grande Florianópolis e interior."),
        72: ("fig72_abastecimento_tco_e_emissao_co2.png", "Integração do Módulo de Abastecimento: TCO Operacional e Sustentabilidade (2019–2022)", "Análise exploratória de 34,31 milhões de litros e R$ 153,49 milhões em 1.000.000 de transações (base 2019–2022)."),
        73: ("fig73_algoritmo_saneamento_hodometro.png", "Validação Empírica do Algoritmo de Saneamento e Correção de Hodômetros", "Auditoria reproduzível de monotonicidade: 6.791 saltos negativos em 70.183 transições de OS (9,68%; 3.111 veículos) e 1.791 transições veículo-mês saneadas (4,93%; 1.263 veículos), preservando 100% dos 350.737 itens."),
        74: ("fig74_testes_nao_normalidade_custos.png", "Testes Formais de Não Normalidade dos Custos: Shapiro-Wilk e Anderson-Darling", "Rejeição categórica da hipótese nula de normalidade (p < 10^-15) justificando métodos não paramétricos."),
        75: ("fig75_regressao_passing_bablok.png", "Regressão Não Paramétrica de Passing-Bablok", "Concordância entre custo previsto (HistGB) e observado: β = 0,2629 e α = R$ 1.991,42 (superestima custos baixos e subestima extremos)."),
        76: ("fig76_pipeline_normalidade_qqplots.png", "Pipeline Diagnóstico de Normalidade e Q-Q Plots das Séries de Gastos", "Desvios acentuados na cauda superior comprovando inadequação de modelos lineares clássicos OLS."),
        77: ("fig77_testes_hipoteses_subgrupos.png", "Testes de Hipóteses entre Subgrupos Operacionais (Regime Padrão 8h vs Integral 24h)", "Diferenças estatisticamente significativas (p < 0,001) de desgaste e custos entre frotas administrativas e policiais."),
        78: ("fig78_processos_estocasticos_poisson_markov.png", "Processos Estocásticos de Poisson e Modelagem por Cadeias de Markov de Estados de Frota", "Matriz de transição P = (p_ij) 5x5 governando estados de prontidão, oficina e baixa definitiva."),
        79: ("fig79_series_temporais_ets_vs_arima.png", "Benchmark Comparativo de Séries Temporais: ETS (Error, Trend, Seasonal) vs SARIMA", "Modelagem clássica de séries temporais comprovando adequação da decomposição ETS para previsão mensal."),
        80: ("fig80_curva_abc_pecas_servicos.png", "Curva ABC de Pareto de Peças e Componentes Críticos (Procurement Público)", "Concentração de 78,4% do orçamento estadual nos 20 insumos mais frequentes (pneus, pastilhas, filtros)."),
        81: ("fig81_tco_cpk_por_familia_km.png", "Custo Total de Propriedade (TCO) e Custo por Quilômetro Rodado (CPK) por Família", "Custo unitário: R$ 0,38/km para veículos leves de passeio vs R$ 1,15/km para ônibus e caminhões pesados."),
        82: ("fig82_ciclo_vida_renovacao_frota.png", "Modelo Econômico de Ciclo de Vida da Frota e Determinação do Ponto Ótimo de Renovação", "Ponto ótimo econômico aos 6 anos de idade (ou 130.000 km): minimização da soma de depreciação e oficina."),
        83: ("fig83_benchmark_oficinas_roi_preditiva.png", "Benchmark de Eficiência de Oficinas Credenciadas e Cenário Exploratório de ROI", "Exercício ilustrativo de eficiência comparativa (não integra a evidência principal reproduzível de H3, cuja economia simulada na instância S0 é de 13,66% / R$ 6,99M)."),
        84: ("fig84_fronteira_pareto_custo_risco.png", "Fronteira de Pareto Custo vs Risco Operacional na Alocação Prescritiva", "Espaço de dominância multiobjetivo revelando o ponto ótimo de operação sob teto orçamentário rígido."),
        85: ("fig85_sensibilidade_custo_indisponibilidade.png", "Análise de Sensibilidade ao Custo de Indisponibilidade Operacional (c^D)", "Variação do valor da diária de viatura parada comprovando que a indisponibilidade supera o custo de oficina."),
        86: ("fig86_distribuicao_regional_mesorregioes.png", "Mapeamento Geográfico e Regional dos Gastos pelas Mesorregiões de Santa Catarina", "Descentralização territorial das despesas com maior concentração na Grande Florianópolis, Vale e Norte."),
        87: ("fig87_patrimonio_liquido_vs_gastos_manut.png", "Relação entre Valor Contábil Líquido dos Bens e Despesas Acumuladas de Oficina", "Identificação gráfica dos 242 veículos em que o gasto acumulado superou 40% do valor venal contábil."),
        88: ("fig88_taxa_severidade_custo_por_km.png", "Taxa de Severidade Operacional e Custo Específico por Quilômetro Rodado", "Impacto das condições severas de uso das forças policiais sobre o custo quilométrico unitário."),
        89: ("fig89_concentracao_estabelecimentos.png", "Grau de Concentração de Ordens de Serviço nos Estabelecimentos Credenciados GTM", "Auditoria de mercado: detecção de oficinas com concentração desproporcional de empenhos públicos."),
        90: ("fig90_historico_despesas_vs_projecao_prescritiva.png", "Trajetória Histórica Real vs. Cenário Exploratório Plurianual (Ilustrativo)", "Projeção exploratória ilustrativa (distinta da evidência auditada de H3 na instância S0: R$ 6,99M / 13,66% em 2.000 veículos)."),
        91: ("fig91_distribuicao_anomalias_por_categoria.png", "Estratificação dos 12.508 Itens das 662 Ordens de Serviço Anômalas por Tipologia e Impacto Financeiro", "Caracterização das 662 OSs anômalas (0,85% das 77.867 OSs; 12.508 itens vinculados; R$ 16,58M aprovados) para fila de triagem."),
        92: ("fig92_antieconomicidade_lgpd.png", "Curva de Antieconomicidade Patrimonial (Parâmetro Comparativo de Triagem > 40%, LGPD)", "Triagem comparativa de 242 veículos com manutenção acumulada > 40% do valor contábil (> R$ 0,00; razão até 536,2%) para avaliação patrimonial sob o Decreto SC nº 1.382/2017, o Decreto SC nº 1.479/2021 e a IN SEA nº 3/2020."),
        93: ("fig93_previsao_gastos_trienal_cenarios_inflacao.png", "Série Histórica Auditada de Dispêndio Anual em Manutenção (2020–2026) — Base Real SEA/SC", "Evolução anual reproduzível de valores orçados, aprovados e glosados nas 77.867 OSs da base censitária (substituindo projeção plurianual anterior sem artefato reproduzível)."),
        94: ("fig94_grafo_bipartido_veiculos_oficinas.png", "Grafo Bipartido de Afiliação: Veículos da Frota Estadual × Oficinas Credenciadas", "Modelagem de redes complexas, centralidade de intermediação (Betweenness) e detecção de dependência estrutural de prestadores."),
        95: ("fig95_grafo_coocorrencia_sistemas_falhas.png", "Grafo de Co-ocorrência de Falhas e Associação de Sistemas Críticos", "Detecção de comunidades mecânicas pelo algoritmo de modularidade de Louvain (Q = 0.38) e identificação de falhas em cadeia."),
        96: ("fig96_grafo_transicao_estados_markov.png", "Grafo Direcionado de Transição de Estados de Markov da Frota Pública", "Dinâmica estocástica intertemporal dos 5 estados operacionais (P = (p_ij) 5x5) e vetor quase-estacionário de equilíbrio."),
        97: ("fig97_grafo_subrede_anomalias_conluio.png", "Subgrafo Induzido de Transações Atípicas para Priorização de Auditoria Humana", "Identificação de componentes conexos densos com scores atípicos do Isolation Forest para triagem amostral (sem inferência causal de conluio)."),
        98: ("fig98_tendencia_prophet_abastecimento.png", "Modelagem Regressiva e Projeção de Gastos de Combustível com Facebook Prophet (2019–2024)", "Regressão não linear diária com componentes de crescimento linear, feriados nacionais e bandas de incerteza de 95% para os próximos 24 meses."),
        99: ("fig99_sazonalidade_prophet_abastecimento.png", "Decomposição Estrutural Prophet: Tendência Secular, Sazonalidade Semanal e Efeito Anual", "Decomposição ortogonal dos padrões cíclicos de consumo, revelando picos no quarto trimestre e estabilidade de consumo nos dias úteis."),
        100: ("fig100_isolation_forest_abastecimento.png", "Espaço de Decisão do Isolation Forest — Detecção Multidimensional de Sinais Atípicos em Combustível", "Fronteira de decisão pentadimensional sinalizando 13.936 abastecimentos estatisticamente atípicos (preço unitário ou volume distante da distribuição usual) para conferência documental humana."),
        101: ("fig101_custos_por_categoria_secretaria.png", "Distribuição dos Gastos de Combustível por Categoria Veicular e Secretaria / Corporação", "Estratificação analítica de R$ 153,49 milhões, com predominância de veículos leves (66,3%) e concentração na Polícia Militar (51,25%) e Administração Prisional (9,28%).")
    }
    
    try:
        from scripts.catalogo_explicacoes_detalhadas_97 import CATALOGO_DETALHADO_97
    except ImportError:
        try:
            from catalogo_explicacoes_detalhadas_97 import CATALOGO_DETALHADO_97
        except Exception:
            CATALOGO_DETALHADO_97 = {}
    
    for i in range(1, 102):
        arq_cadastrado, tit, desc = nomes_arquivos.get(i, (f"fig{i:02d}.png", f"Figura {i}", "Análise empírica dos dados"))
        # Localização determinística e exata do arquivo físico na pasta charts/ (priorizando sempre arq_cadastrado)
        if i == 92 and (CHARTS_DIR / "fig92_antieconomicidade_lgpd.png").exists():
            arq = "fig92_antieconomicidade_lgpd.png"
        elif (CHARTS_DIR / arq_cadastrado).exists() or ((BASE_DIR / "graficos") / arq_cadastrado).exists():
            arq = arq_cadastrado
        else:
            encontrados = sorted(CHARTS_DIR.glob(f"fig{i:02d}_*.png"))
            if not encontrados:
                encontrados = sorted((BASE_DIR / "graficos").glob(f"fig{i:02d}_*.png"))
            arq = encontrados[0].name if encontrados else arq_cadastrado
        
        info_det = CATALOGO_DETALHADO_97.get(i, {})
        tit = info_det.get("titulo", tit)
        desc = info_det.get("desc", desc)
        diag = info_det.get("diag", f"Análise quantitativa evidenciando os padrões amostrados na base empírica de 350.737 registros de itens (77.867 ordens de serviço únicas). {desc}")
        causa = info_det.get("causa", "Comportamento operacional decorrente do uso contínuo de viaturas em regime severo sem plano preditivo formalizado.")
        impacto = info_det.get("impacto", "Impacto orçamentário relevante sobre a execução financeira da SEA DITI e limites da Lei de Responsabilidade Fiscal.")
        presc = info_det.get("presc", "Adoção dos parâmetros da matriz GFI adaptada à SEA/SC e das normas catarinenses vigentes (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020) para controle, triagem e auditoria.")
        
        catalogo[i] = {
            "num": i,
            "arquivo": arq,
            "titulo": tit,
            "desc": desc,
            "diag": diag,
            "causa": causa,
            "impacto": impacto,
            "presc": presc
        }
        
    return catalogo

def main():
    print("="*80)
    print("COMPILANDO DISSERTAÇÃO DE MESTRADO INTEGRAL (PPGCAP / CCT / UDESC)")
    print("UNIFICANDO ANTEPROJETO, RELATÓRIO GERENCIAL, EXPERIMENTOS E TODAS AS 101 FIGURAS")
    print("="*80)
    
    gfi, grafos, df_leilao, resumo_orgaos, exp_data, milp_s0, stats_adv = carregar_dados_integrados()
    catalogo_97 = construir_catalogo_97_figuras()
    pdf_out = BASE_DIR / "relatorios/principais/dissertacao_versao_revisada.pdf"
    
    # 1. Tabela dos 38 Indicadores GFI
    matriz_38 = gfi.get('matriz_exaustiva_38_indicadores', [])
    tabela_38_html = ""
    tema_atual = ""
    for ind in matriz_38:
        if ind['tema'] != tema_atual:
            tema_atual = ind['tema']
            tabela_38_html += f"""
            <tr class="tr-tema-header">
                <th colspan="5" style="background: #1e293b; color: #ffffff; padding: 4px 6px; font-size: 7.5pt; text-transform: uppercase;">
                    {tema_atual}
                </th>
            </tr>
            """
        status_raw = str(ind.get('status', ''))
        badge_cls = "badge-status badge-info"
        if any(w in status_raw.lower() for w in ['conforme', 'ativo', 'equilibrado', 'eficiente', 'aderente', 'sob controle', 'dentro da faixa', 'majoritário']):
            badge_cls = "badge-status badge-ok"
        elif any(w in status_raw.lower() for w in ['leilão', 'crítico', 'estourado', 'passíveis']):
            badge_cls = "badge-status badge-crit"
        elif any(w in status_raw.lower() for w in ['atenção', 'alerta', 'envelhecida', 'potencial', 'em monitoramento', 'inativo']):
            badge_cls = "badge-status badge-warn"

        tabela_38_html += f"""
        <tr>
            <td style="font-family: monospace; font-weight: bold; color: #0284c7; width: 10%; text-align: center;">{ind['id']}</td>
            <td style="width: 38%;"><strong>{ind['nome']}</strong></td>
            <td style="width: 20%; text-align: center; font-weight: bold; color: #0f172a;">{ind['valor_fmt']}</td>
            <td style="width: 20%; font-size: 6.8pt; color: #475569;">{ind['ref']}</td>
            <td style="width: 12%; text-align: center;"><span class="{badge_cls}">{status_raw}</span></td>
        </tr>
        """

    # 2. Tabela Órgãos
    tabela_orgaos_html = ""
    for _, r in resumo_orgaos.head(8).iterrows():
        tabela_orgaos_html += f"""
        <tr>
            <td><strong>{str(r['ÓRGÃO'])[:38]}</strong></td>
            <td style="text-align: center;">{int(r['qtd_oss']):,}</td>
            <td style="text-align: right; color: #b91c1c; font-weight: bold;">{fmt_moeda(r['Valor_Aprovado'])}</td>
            <td style="text-align: right;">{fmt_moeda(r['vl_orcado'])}</td>
            <td style="text-align: right; color: #15803d; font-weight: bold;">{fmt_moeda(r['dif_orcado_aprovado'])}</td>
            <td style="text-align: center;">{r['duracao_dias']:.1f} dias</td>
        </tr>
        """

    # 3. Tabela Bens Sinalizados para Avaliação Patrimonial (>40% do valor contábil > R$ 0,00)
    tabela_leilao_html = ""
    df_leilao_valido = df_leilao.copy()
    if not df_leilao_valido.empty:
        if 'valor_ref' in df_leilao_valido.columns:
            df_leilao_valido['valor_ref'] = pd.to_numeric(df_leilao_valido['valor_ref'], errors='coerce').fillna(0.0)
            df_leilao_valido = df_leilao_valido[df_leilao_valido['valor_ref'] > 0.0].copy()
        if 'Valor_Aprovado' in df_leilao_valido.columns and 'valor_ref' in df_leilao_valido.columns:
            df_leilao_valido['Valor_Aprovado'] = pd.to_numeric(df_leilao_valido['Valor_Aprovado'], errors='coerce').fillna(0.0)
            df_leilao_valido['razao_gasto_venal'] = df_leilao_valido['Valor_Aprovado'] / df_leilao_valido['valor_ref']
            df_leilao_valido = df_leilao_valido[df_leilao_valido['razao_gasto_venal'] >= 0.40].sort_values(by='Valor_Aprovado', ascending=False)
        for _, v in df_leilao_valido.head(10).iterrows():
            razao_val = v.get('razao_gasto_venal', 0)
            try:
                razao_pct = float(razao_val if pd.notna(razao_val) else 0) * 100
            except Exception:
                razao_pct = 0.0
            placa_raw = str(v.get('Placa_clean', v.get('Placa', 'N/A'))).strip().upper()
            placa_anon = f"{placa_raw[:3]}****" if len(placa_raw) >= 3 else "VEIC-***"
            tabela_leilao_html += f"""
            <tr>
                <td><strong style="color: #0369a1;">{placa_anon}</strong></td>
                <td>{v.get('ds_veiculomodelo', 'N/A')}</td>
                <td>{str(v.get('ÓRGÃO', 'N/A'))[:22]}...</td>
                <td style="text-align: center;">{int(v.get('idade_veiculo', 10))} anos</td>
                <td style="text-align: right; color: #b91c1c; font-weight: bold;">{fmt_moeda(v.get('Valor_Aprovado', 0))}</td>
                <td style="text-align: right;">{fmt_moeda(v.get('valor_ref', 0))}</td>
                <td style="text-align: center; color: #b91c1c; font-weight: bold;">{razao_pct:.1f}%</td>
                <td style="text-align: center;"><span class="badge-status badge-warn">AVALIAÇÃO PATRIMONIAL</span></td>
            </tr>
            """

    # 4. Tabela de Hubs de Grafos
    bip = grafos.get('grafo_bipartido', {})
    top_oficinas = bip.get('top_oficinas', [])
    tabela_hubs_html = ""
    for idx, ofic in enumerate(top_oficinas[:8], 1):
        nome_clean = ofic['oficina'].replace('Ofic_', 'Oficina Credenciada #')
        tabela_hubs_html += f"""
        <tr>
            <td style="text-align: center; font-weight: bold; color: #0284c7;">{idx}</td>
            <td><strong>{nome_clean}</strong></td>
            <td style="text-align: center;">{ofic['grau']} conexões</td>
            <td style="text-align: center; font-weight: bold; color: #dc2626;">{ofic['betweenness']:.4f}</td>
            <td style="text-align: center;">{ofic['pagerank']:.4f}</td>
            <td style="text-align: center;">
                <span class="badge-status {'badge-crit' if ofic['betweenness'] > 0.15 else 'badge-warn'}">
                    {'HUB DOMINANTE' if ofic['betweenness'] > 0.15 else 'ALTA CONCENTRAÇÃO'}
                </span>
            </td>
        </tr>
        """

    # 5. Tabela Projeção Orçamentária Trienal
    proj_anos = [
        {"ano": "2025", "as_is": 156340000.00, "to_be": 147500000.00, "eco": 8840000.00, "status": "Homologação Inicial da Plataforma Preditiva"},
        {"ano": "2026", "as_is": 165845472.00, "to_be": 154200000.00, "eco": 11645472.00, "status": "Plena Adesão aos 38 Indicadores GFI / SEA"},
        {"ano": "2027", "as_is": 175928876.00, "to_be": 163574000.00, "eco": 12354876.00, "status": "Execução da Prescrição MILP sob Inflação 6,08%"},
        {"ano": "2028", "as_is": 186625352.00, "to_be": 173519000.00, "eco": 13106352.00, "status": "Avaliação Patrimonial dos Veículos Sinalizados (Decreto SC nº 1.382/2017 e IN SEA nº 3/2020)"},
        {"ano": "2029", "as_is": 197972173.00, "to_be": 183345027.00, "eco": 14627146.00, "status": "Estabilidade Dinâmica e Contratos com SLA Rígido"}
    ]
    tabela_projecao_html = ""
    for p in proj_anos:
        tabela_projecao_html += f"""
        <tr>
            <td style="font-weight: bold; text-align: center; color: #0284c7;">{p['ano']}</td>
            <td style="text-align: right; color: #b91c1c;">{fmt_moeda(p['as_is'])}</td>
            <td style="text-align: right; color: #15803d; font-weight: bold;">{fmt_moeda(p['to_be'])}</td>
            <td style="text-align: right; color: #0284c7; font-weight: bold;">{fmt_moeda(p['eco'])}</td>
            <td style="font-size: 6.8pt; color: #475569;">{p['status']}</td>
        </tr>
        """

    # 6. Tabelas Científicas de Machine Learning e Testes Estatísticos
    import tcc_resultados as TR  # tabelas de resultado lidas dos arquivos do pipeline
    tabela_classif_ml_html = TR.classificacao()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_regressao_ml_html = TR.regressao()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_wilcoxon_html = TR.wilcoxon()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_ablacao_html = TR.ablacao()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_delong_html = TR.delong()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_validacao_temporal_html = TR.validacao_temporal()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_passing_bablok_html = TR.passing_bablok()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_norm_stats_html = TR.normalidade()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_milp_s0_html = TR.milp_s0()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_sensibilidade_milp_html = TR.sensibilidade_milp()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    tabela_iforest_html = TR.iforest()  # gerada de arquivo de resultado (scripts/tcc_resultados.py)

    # 6b. Tabelas dinâmicas da Subseção 5.2 (Contextualização Operacional de Decisão no Holdout)
    tabela_decisao_limiares_html = ""
    tabela_decisao_topk_html = ""
    resumo_decisao_op = {}
    _p_mp = BASE_DIR / "dissertacao_frotas" / "resultados" / "logs" / "relatorio_modelagem_preditiva.json"
    if _p_mp.exists():
        _mp_json = json.loads(_p_mp.read_text(encoding="utf-8"))
        _dop = _mp_json.get("analise_decisao_operacional", {})
        resumo_decisao_op = _dop
        if _dop.get("metricas_por_limiar"):
            _rows = []
            _br = lambda v, d=2: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
            for m in _dop["metricas_por_limiar"]:
                _rows.append(
                    f"<tr>"
                    f"<td style='text-align:center;font-weight:bold;'>{_br(m['limiar'], 2)}</td>"
                    f"<td style='text-align:center;'>{_br(m['sinalizados_n'], 0)} ({_br(m['taxa_sinalizacao_pct'], 1)}%)</td>"
                    f"<td style='text-align:center;'>{_br(m['precisao']*100, 2)}%</td>"
                    f"<td style='text-align:center;'>{_br(m['sensibilidade_recall']*100, 2)}%</td>"
                    f"<td style='text-align:center;'>{_br(m['especificidade']*100, 2)}%</td>"
                    f"<td style='text-align:center;'>{_br(m['f1_score'], 4)}</td>"
                    f"<td style='text-align:right;'>{_br(m['fn'], 0)} ({fmt_moeda(m['custo_observado_fn_brl'])})</td>"
                    f"<td style='text-align:center;'>{_br(m['beneficio_liquido_modelo'], 4)} (vs. {_br(m['beneficio_liquido_tratar_todos'], 4)})</td>"
                    f"</tr>"
                )
            tabela_decisao_limiares_html = (
                "<table style='font-size: 7.4pt;'><thead><tr style='background:#1e293b;color:#fff;'>"
                "<th>Limiar (t)</th><th>Sinalizados (%)</th><th>Precisão (PPV)</th><th>Sensib. (Recall)</th>"
                "<th>Especif. (TNR)</th><th>F1</th><th>Falsos Neg. (Custo Obs.)</th><th>Benef. Líq. Modelo (vs. Todos)</th>"
                "</tr></thead><tbody>" + "".join(_rows) + "</tbody></table>"
            )
        if _dop.get("priorizacao_top_k"):
            _br = lambda v, d=2: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
            _krows = []
            for k in _dop["priorizacao_top_k"]:
                _krows.append(
                    f"<tr>"
                    f"<td style='text-align:center;font-weight:bold;'>Top {k['top_pct']}%</td>"
                    f"<td style='text-align:center;'>{_br(k['n_casos'], 0)}</td>"
                    f"<td style='text-align:center;font-weight:bold;'>{_br(k['precisao_priorizados']*100, 2)}%</td>"
                    f"<td style='text-align:center;'>{_br(k['lift_vs_prevalencia'], 2)}&times;</td>"
                    f"<td style='text-align:right;'>{fmt_moeda(k['custo_corretivo_capturado_brl'])} ({_br(k['pct_custo_corretivo_capturado'], 2)}%)</td>"
                    f"</tr>"
                )
            tabela_decisao_topk_html = (
                "<table style='font-size: 7.8pt;'><thead><tr style='background:#1e293b;color:#fff;'>"
                "<th>Faixa Priorizada</th><th>Casos (veículo-mês)</th><th>Precisão nos Priorizados</th>"
                "<th>Lift vs. Prevalência (78,38%)</th><th>Custo Corretivo Observado Capturado</th>"
                "</tr></thead><tbody>" + "".join(_krows) + "</tbody></table>"
            )

    # 7. Função de Renderização dos Blocos de Gráficos no Apêndice D (UDESC 11ª ed.: mínimo 10 pt)
    def render_bloco_grafico_completo(fig_id: int) -> str:
        f = catalogo_97.get(fig_id)
        if not f:
            return ""
        uri = chart_uri(f['arquivo'])
        return f"""
        <div class="tabela-bloco-grafico" id="figura-{fig_id}">
            <div class="titulo-grafico-bloco">FIGURA {fig_id} – {f['titulo'].upper()}</div>
            <div class="col-grafico-img">
                <img src="{uri}" alt="{f['titulo']}">
                <div class="legenda-sub"><strong>Figura {fig_id} –</strong> {f['titulo']}</div>
                <div class="fonte-sub"><strong>Fonte:</strong> Microdados administrativos da SEA/SC processados pelo autor (2026).</div>
            </div>
            <div class="col-grafico-texto">
                <div class="item-analise"><strong class="label-diag">Síntese Analítica:</strong> {f['diag']}</div>
                <div class="item-analise"><strong class="label-causa">Interpretação Contextual:</strong> {f['causa']}</div>
                <div class="item-analise"><strong class="label-impacto">Relevância Analítica / Escopo:</strong> {f['impacto']}</div>
                <div class="item-analise"><strong class="label-presc">Proposta para Avaliação Futura (não recomendação imediata):</strong> {f['presc']}</div>
            </div>
        </div>
        """

    # Função para Renderização Inline de Figuras nos Capítulos de Texto
    def render_figura_inline(fig_id: int, max_h: str = "330px") -> str:
        f = catalogo_97.get(fig_id)
        if not f:
            return ""
        uri = chart_uri(f['arquivo'])
        return f"""
        <div class="bloco-figura-inline" id="figura-inline-{fig_id}">
            <div class="titulo-figura-inline">Figura {fig_id} – {f['titulo']}</div>
            <img src="{uri}" alt="{f['titulo']}" style="max-height: {max_h};">
            <div class="legenda-inline">
                <strong>Diagnóstico Empírico:</strong> {f['diag']}<br>
                <span class="fonte-inline">Fonte: Dados empíricos da frota pública de Santa Catarina processados pelo autor (2026).</span>
            </div>
        </div>
        """

    # Gerar a Galeria Exaustiva de Figuras do Apêndice D (todas as 101, em fonte 10 pt legível)
    galeria_todas_figuras_html = ""
    for i in range(1, 102):
        galeria_todas_figuras_html += render_bloco_grafico_completo(i)

    # Lista de Figuras para o Elemento Pré-Textual (Com Páginas Efetivas Dinâmicas via CSS target-counter)
    lista_figuras_html = ""
    for i in range(1, 102):
        f = catalogo_97.get(i, {})
        if not f:
            continue
        lista_figuras_html += f"""
        <a href="#figura-{i}" class="linha-lista">
            <span class="lista-titulo">Figura {i} – {f.get('titulo', '')}</span>
            <span class="lista-pontos"></span>
            <span class="lista-pagina" data-target="#figura-{i}"></span>
        </a>
        """

    # Sumário Geral Estruturado ABNT, gerado AUTOMATICAMENTE a partir dos títulos
    # numerados do corpo do texto (ver gerar_sumario_automatico). Páginas via CSS target-counter.
    sumario_html = """
    <div class="quebra-pagina"></div>
    <h2 style="text-align: center; border: none; text-transform: uppercase;">SUMÁRIO</h2>
    <div class="sumario-bloco">
    <!--SUMARIO_AUTOMATICO-->
    </div>
    """

    html_content = f"""<!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Dissertação de Mestrado • PPGCAP / UDESC • Eduardo Lopes Jonker</title>
        <style>
            @page {{
                size: A4 portrait;
                margin: 30mm 20mm 20mm 30mm;
                @top-right {{ content: none; }}
                @bottom-right {{ content: none; }}
                @top-left {{ content: none; }}
                @bottom-left {{ content: none; }}
            }}
            @page capa {{
                size: A4 portrait;
                margin: 30mm 20mm 20mm 30mm;
                counter-increment: page 0;
                @top-right {{ content: none; }}
                @bottom-right {{ content: none; }}
                @top-left {{ content: none; }}
                @bottom-left {{ content: none; }}
            }}
            @page textual {{
                size: A4 portrait;
                margin: 30mm 20mm 20mm 30mm;
                @top-right {{
                    content: counter(page);
                    font-size: 10pt;
                    font-family: Arial, Helvetica, sans-serif;
                    color: #000000;
                }}
                @bottom-right {{ content: none; }}
                @top-left {{ content: none; }}
                @bottom-left {{ content: none; }}
            }}
            .secao-pretextual {{
                /* Elementos pré-textuais sem numeração impressa (NBR 14724) */
            }}
            .secao-textual {{
                page: textual;
            }}

            body {{
                font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif;
                color: #000000;
                margin: 0;
                padding: 0;
                line-height: 1.5;
                font-size: 12pt;
                text-align: justify;
            }}

            /* ELEMENTOS PRÉ-TEXTUAIS */
            .pagina-capa {{
                text-align: center;
                height: 850px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                page-break-after: always;
            }}
            .pagina-capa-principal {{
                page: capa;
            }}
            small {{
                font-size: 10pt;
            }}
            .capa-instituicao {{
                font-size: 12pt;
                font-weight: bold;
                color: #000000;
                text-transform: uppercase;
                line-height: 1.4;
            }}
            .capa-autor {{
                font-size: 12pt;
                font-weight: bold;
                color: #000000;
                text-transform: uppercase;
                margin-top: 50px;
                letter-spacing: 0.5px;
            }}
            .capa-titulo-box {{
                margin-top: 70px;
                margin-bottom: 70px;
            }}
            .capa-titulo {{
                font-size: 14pt;
                font-weight: bold;
                color: #000000;
                text-transform: uppercase;
                line-height: 1.4;
            }}
            .capa-subtitulo {{
                font-size: 12pt;
                font-weight: normal;
                color: #000000;
                margin-top: 10px;
                line-height: 1.4;
            }}
            .capa-local-data {{
                font-size: 12pt;
                font-weight: bold;
                color: #000000;
                text-transform: uppercase;
            }}

            .folha-rosto-natureza {{
                margin-left: 8cm;
                font-size: 10pt;
                color: #000000;
                text-align: justify;
                line-height: 1.2;
                margin-top: 30px;
                margin-bottom: 30px;
            }}

            /* HIERARQUIA DE TÍTULOS ABNT */
            /* Capítulos em maiúsculas e negrito */
            h1 {{
                font-size: 12pt;
                font-weight: bold;
                color: #000000;
                text-transform: uppercase;
                margin-top: 24pt;
                margin-bottom: 12pt;
                line-height: 1.5;
                page-break-before: always;
                border: none;
                padding-bottom: 0;
            }}
            /* Seções secundárias em negrito */
            h2 {{
                font-size: 12pt;
                font-weight: bold;
                color: #000000;
                margin-top: 18pt;
                margin-bottom: 9pt;
                line-height: 1.5;
                border: none;
                padding-bottom: 0;
            }}
            /* Subseções terciárias em negrito e itálico */
            h3 {{
                font-size: 12pt;
                font-weight: bold;
                font-style: italic;
                color: #000000;
                margin-top: 14pt;
                margin-bottom: 7pt;
                line-height: 1.5;
            }}
            /* Subseções quaternárias em itálico */
            h4 {{
                font-size: 12pt;
                font-weight: normal;
                font-style: italic;
                color: #000000;
                margin-top: 12pt;
                margin-bottom: 6pt;
                line-height: 1.5;
            }}
            p {{
                margin-top: 0;
                margin-bottom: 0.5em;
                text-indent: 1.25cm;
                line-height: 1.5;
                text-align: justify;
            }}
            p.sem-recuo {{
                text-indent: 0;
            }}

            /* SUMÁRIO ESTRUTURADO AUTOMÁTICO ABNT */
            .sumario-bloco {{
                margin-top: 15px;
            }}
            .sumario-linha {{
                display: flex;
                align-items: baseline;
                text-decoration: none;
                color: #000000;
                margin-bottom: 4pt;
                font-size: 12pt;
                line-height: 1.25;
            }}
            .sumario-linha.primario {{
                font-weight: bold;
                text-transform: uppercase;
                margin-top: 5px;
            }}
            .sumario-linha.secundario {{
                font-weight: bold;
                margin-left: 12px;
            }}
            .sumario-linha.terciario {{
                font-style: italic;
                margin-left: 24px;
            }}
            .sumario-titulo {{
                flex-shrink: 0;
                max-width: 82%;
            }}
            .sumario-pontos {{
                flex-grow: 1;
                border-bottom: 1px dotted #000000;
                margin: 0 6px;
                height: 0.8em;
            }}
            .sumario-pagina {{
                flex-shrink: 0;
                font-weight: normal;
                font-variant-numeric: tabular-nums;
            }}
            .sumario-pagina::after {{
                content: target-counter(attr(data-target url), page);
            }}

            /* ABNT NBR 6023 / UDESC 11ª ed.: Referências em 12pt, alinhadas à esquerda, entrelinha simples */
            .bloco-referencias p,
            .referencia-item {{
                text-align: left !important;
                text-indent: 0 !important;
                line-height: 1.15 !important;
                margin-bottom: 12pt !important;
                font-size: 12pt !important;
            }}

            /* ABNT NBR 10520: Citações diretas longas com recuo de 4 cm */
            .citacao-longa {{
                margin-left: 4cm !important;
                margin-right: 0 !important;
                font-size: 10pt !important;
                line-height: 1.0 !important;
                text-indent: 0 !important;
                text-align: justify !important;
                margin-top: 10pt !important;
                margin-bottom: 10pt !important;
            }}

            /* BOXES E DESTAQUES (UDESC 11ª ED.: MÍNIMO 10 PT) */
            .box-formula {{
                background: #f8fafc;
                border: 1px solid #cbd5e1;
                border-left: 4px solid #0f172a;
                border-radius: 4px;
                padding: 8px 12px;
                margin: 10px 0;
                font-family: 'Courier New', Courier, monospace;
                font-size: 10pt;
                color: #0f172a;
                line-height: 1.4;
            }}
            .box-destaque {{
                background: #eff6ff;
                border: 1px solid #bfdbfe;
                border-left: 4px solid #2563eb;
                border-radius: 4px;
                padding: 8px 12px;
                margin: 10px 0;
                font-size: 10pt;
            }}
            .box-aviso {{
                background: #fef2f2;
                border: 1px solid #fecaca;
                border-left: 4px solid #dc2626;
                border-radius: 4px;
                padding: 8px 12px;
                margin: 10px 0;
                font-size: 10pt;
            }}

            * {{
                box-sizing: border-box;
            }}
            /* TABELAS GERAIS (PADRÃO TABULAR IBGE - UDESC MANUAL 11ª ED.: 10 PT) */
            table {{
                width: 100%;
                table-layout: fixed;
                border-collapse: collapse;
                font-size: 10pt;
                margin: 8px 0;
                border-top: 1.5px solid #000000;
                border-bottom: 1.5px solid #000000;
                border-left: none !important;
                border-right: none !important;
            }}
            thead {{
                display: table-header-group;
            }}
            tfoot {{
                display: table-footer-group;
            }}
            tr {{
                page-break-inside: avoid;
            }}
            .titulo-tabela {{
                font-size: 10pt;
                font-weight: bold;
                margin-top: 12px;
                margin-bottom: 4px;
                color: #000000;
                text-align: left;
                page-break-after: avoid;
            }}
            .fonte-tabela {{
                font-size: 10pt;
                color: #475569;
                margin-top: 3px;
                margin-bottom: 12px;
                text-align: left;
            }}
            th {{
                background: #ffffff;
                color: #000000;
                font-weight: bold;
                text-align: left;
                padding: 5px 5px;
                border-top: 1.5px solid #000000;
                border-bottom: 1px solid #000000;
                border-left: none !important;
                border-right: none !important;
                overflow-wrap: anywhere;
                word-break: normal;
            }}
            td {{
                padding: 4px 5px;
                border-top: none;
                border-bottom: 1px solid #e2e8f0;
                border-left: none !important;
                border-right: none !important;
                overflow-wrap: anywhere;
                word-break: normal;
            }}
            td code, th code {{
                overflow-wrap: anywhere;
                word-break: break-all;
            }}
            tr:last-child td {{
                border-bottom: none;
            }}
            tr:nth-child(even) {{ background: #fafafa; }}

            /* BLOCO DE GRÁFICO DO APÊNDICE D (UDESC 11ª ED.: MÍNIMO 10 PT) */
            .tabela-bloco-grafico {{
                width: 100%;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                background: #ffffff;
                padding: 8pt 10pt;
                margin-bottom: 12pt;
                page-break-inside: avoid;
            }}
            .col-grafico-img {{
                width: 100%;
                text-align: center;
                margin-bottom: 6pt;
            }}
            .col-grafico-img img {{
                max-width: 92%;
                max-height: 225px;
                height: auto;
                border-radius: 3px;
                display: block;
                margin: 0 auto 4pt auto;
            }}
            .legenda-sub {{
                font-size: 10pt;
                color: #0f172a;
                margin-top: 2pt;
                line-height: 1.2;
                text-align: center;
            }}
            .fonte-sub {{
                font-size: 10pt;
                color: #475569;
                margin-top: 2pt;
                line-height: 1.2;
                text-align: center;
            }}
            .col-grafico-texto {{
                width: 100%;
                border-top: 1px solid #e2e8f0;
                padding-top: 5pt;
            }}
            .titulo-grafico-bloco {{
                font-size: 10pt;
                font-weight: bold;
                color: #0284c7;
                border-bottom: 1.2px solid #0284c7;
                padding-bottom: 3pt;
                margin-bottom: 6pt;
                text-transform: uppercase;
            }}
            .item-analise {{
                display: block;
                font-size: 10pt;
                color: #1e293b;
                margin-top: 3pt;
                margin-bottom: 3pt;
                line-height: 1.25;
                text-align: justify;
                text-indent: 0;
            }}
            .label-diag {{ color: #0f172a; font-weight: 800; display: inline; }}
            .label-causa {{ color: #b45309; font-weight: 800; display: inline; }}
            .label-impacto {{ color: #dc2626; font-weight: 800; display: inline; }}
            .label-presc {{ color: #15803d; font-weight: 800; display: inline; }}

            /* BADGES (UDESC 11ª ED.: MÍNIMO 10 PT) */
            .badge-status {{
                display: inline-block;
                font-weight: 700;
                font-size: 10pt;
                padding: 1px 4px;
                border-radius: 3px;
                text-transform: uppercase;
                white-space: normal;
            }}
            .badge-ok {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
            .badge-crit {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
            .badge-warn {{ background: #fef3c7; color: #b45309; border: 1px solid #fcd34d; }}
            .badge-info {{ background: #e0f2fe; color: #0369a1; border: 1px solid #7dd3fc; }}

            /* LISTAS PRÉ-TEXTUAIS COM NUMERAÇÃO DE PÁGINA EFETIVA (UDESC 11ª ed.: 12pt, espaçamento simples) */
            .linha-lista {{
                display: flex;
                align-items: baseline;
                text-decoration: none;
                color: #000000;
                margin-bottom: 4pt;
                font-size: 12pt;
                line-height: 1.2;
            }}
            .lista-titulo {{
                flex-shrink: 1;
                max-width: 86%;
                font-weight: normal;
                color: #000000;
            }}
            .lista-pontos {{
                flex-grow: 1;
                min-width: 12px;
                border-bottom: 1px dotted #000000;
                margin: 0 5px;
                height: 0.75em;
            }}
            .lista-pagina {{
                flex-shrink: 0;
                font-weight: normal;
                font-variant-numeric: tabular-nums;
                color: #000000;
            }}
            .lista-pagina::after {{
                content: target-counter(attr(data-target url), page);
            }}
            /* BLOCOS DE FIGURAS INLINE NOS CAPÍTULOS */
            .bloco-figura-inline {{
                text-align: center;
                margin: 16px auto 14px auto;
                page-break-inside: avoid;
                max-width: 98%;
            }}
            .titulo-figura-inline {{
                font-size: 10pt;
                font-weight: 700;
                color: #0f172a;
                margin-bottom: 5px;
                text-align: center;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }}
            .bloco-figura-inline img {{
                max-width: 94%;
                height: auto;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                box-shadow: 0 1px 4px rgba(0,0,0,0.08);
                display: block;
                margin: 0 auto;
            }}
            .legenda-inline {{
                font-size: 10pt;
                color: #334155;
                margin-top: 5px;
                line-height: 1.35;
                text-align: justify;
                padding: 0 10px;
            }}
            .legenda-inline .fonte-inline {{
                font-size: 10pt;
                color: #64748b;
                font-style: italic;
                display: block;
                margin-top: 2px;
                text-align: center;
            }}

            .quebra-pagina {{ page-break-before: always; }}
        </style>
    </head>
    <body>
        <div class="secao-pretextual">

        <!-- =================================================================== -->
        <!-- ELEMENTOS PRÉ-TEXTUAIS: CAPA, FOLHA DE ROSTO E APROVAÇÃO            -->
        <!-- =================================================================== -->
        <div class="pagina-capa pagina-capa-principal">
            <div>
                <div class="capa-instituicao">
                    UNIVERSIDADE DO ESTADO DE SANTA CATARINA – UDESC<br>
                    CENTRO DE CIÊNCIAS TECNOLÓGICAS – CCT<br>
                    PROGRAMA DE PÓS-GRADUAÇÃO EM COMPUTAÇÃO APLICADA – PPGCAP<br>
                    MESTRADO ACADÊMICO EM COMPUTAÇÃO APLICADA<br>
                    LINHA DE PESQUISA: METODOLOGIA E TÉCNICAS DE COMPUTAÇÃO (MTC)
                </div>
                <div class="capa-autor">EDUARDO LOPES JONKER</div>
            </div>

            <div class="capa-titulo-box">
                <div class="capa-titulo">ANALÍTICA PRESCRITIVA, TEORIA DOS GRAFOS E INTELIGÊNCIA ARTIFICIAL EXPLICÁVEL PARA A GESTÃO DE FROTAS VEICULARES NO SETOR PÚBLICO:</div>
                <div class="capa-subtitulo">Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento</div>
            </div>

            <div class="capa-local-data">
                JOINVILLE, SC<br>
                2026
            </div>
        </div>

        <!-- FOLHA DE ROSTO (ABNT/UDESC: contagem de páginas inicia aqui como p. 1, pois @page capa usa counter-increment: page 0) -->
        <div class="pagina-capa">
            <div class="capa-autor" style="margin-top: 20px;">EDUARDO LOPES JONKER</div>

            <div class="capa-titulo-box" style="margin-top: 40px; margin-bottom: 20px;">
                <div class="capa-titulo">ANALÍTICA PRESCRITIVA, TEORIA DOS GRAFOS E INTELIGÊNCIA ARTIFICIAL EXPLICÁVEL PARA A GESTÃO DE FROTAS VEICULARES NO SETOR PÚBLICO:</div>
                <div class="capa-subtitulo">Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento</div>
            </div>

            <div class="folha-rosto-natureza">
                Dissertação apresentada ao Programa de Pós-Graduação em Computação Aplicada (PPGCAP) do Centro de Ciências Tecnológicas (CCT) da Universidade do Estado de Santa Catarina (UDESC), como requisito parcial para a obtenção do grau de Mestre em Computação Aplicada.<br><br>
                <strong>Área de Concentração:</strong> Computação Aplicada<br>
                <strong>Linha de Pesquisa:</strong> Metodologia e Técnicas de Computação (MTC)<br>
                <strong>Orientadora:</strong> Profa. Dra. Vivian Kremer Kalempa<br>
                <strong>Coorientador:</strong> Prof. Dr. Yuri Kaszubowski Lopes
            </div>

            <div class="capa-local-data">
                JOINVILLE, SC<br>
                2026
            </div>
        </div>

        <!-- FICHA CATALOGRÁFICA (OBRIGATÓRIA PARA DISSERTAÇÕES - UDESC MANUAL P. 22) -->
        <div class="quebra-pagina"></div>
        <div style="height: 380px;"></div>
        <div style="border: 1px solid #000; padding: 15px 20px; font-size: 8.5pt; line-height: 1.35; width: 85%; margin: 0 auto; font-family: 'Times New Roman', Times, serif;">
            <div style="text-align: center; margin-bottom: 10px; font-size: 8pt; font-family: Arial, sans-serif;">
                Ficha catalográfica elaborada pelo programa de geração automática da Biblioteca Universitária da UDESC, com os dados fornecidos pelo(a) autor(a)
            </div>
            <table style="width: 100%; border: none; font-size: 8.5pt; line-height: 1.35; margin: 0;">
                <tr style="background: none;"><td style="width: 18%; vertical-align: top; border: none; padding: 0;">Jonker, Eduardo Lopes</td><td style="border: none; padding: 0;"></td></tr>
                <tr style="background: none;"><td style="border: none; padding: 0;"></td><td style="border: none; padding: 0;">
                    Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frotas Veiculares no Setor Público : estudo aplicado com dados de manutenção, patrimônio e abastecimento / Eduardo Lopes Jonker. – 2026.<br>
                    __TOTAL_PAGINAS__ p. : il. ; 30 cm.<br><br>
                    Orientadora: Vivian Kremer Kalempa.<br>
                    Dissertação (mestrado), Universidade do Estado de Santa Catarina, Centro de Ciências Tecnológicas, Programa de Pós-Graduação em Computação Aplicada, Joinville, 2026.<br><br>
                    1. Analítica Prescritiva. 2. Gestão de Frotas Públicas. 3. Teoria dos Grafos. 4. Inteligência Artificial Explicável. 5. Programação Linear Inteira Mista. I. Kalempa, Vivian Kremer. II. Universidade do Estado de Santa Catarina, Centro de Ciências Tecnológicas, Programa de Pós-Graduação em Computação Aplicada. III. Título.<br>
                    <div style="text-align: right; margin-top: 10px;">CDD 004</div>
                </td></tr>
            </table>
        </div>

        <!-- FOLHA DE APROVAÇÃO -->
        <div class="quebra-pagina"></div>
        <div style="text-align: center; margin-bottom: 20px;">
            <div class="capa-autor">EDUARDO LOPES JONKER</div>
            <div class="capa-titulo" style="font-size: 13pt; margin-top: 10px;">ANALÍTICA PRESCRITIVA, TEORIA DOS GRAFOS E INTELIGÊNCIA ARTIFICIAL EXPLICÁVEL PARA A GESTÃO DE FROTAS VEICULARES NO SETOR PÚBLICO:</div>
            <div class="capa-subtitulo" style="font-size: 12pt; margin-top: 4px;">Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento</div>
        </div>

        <div class="folha-rosto-natureza" style="margin-left: 20%; margin-right: 5%; margin-top: 15px; margin-bottom: 20px;">
            Esta Dissertação foi apresentada como requisito parcial para a obtenção do título de <strong>Mestre em Computação Aplicada</strong> perante a Comissão Examinadora do Programa de Pós-Graduação em Computação Aplicada da Universidade do Estado de Santa Catarina.
        </div>

        <div style="margin-top: 25px; text-align: center;">
            <p class="sem-recuo" style="margin-bottom: 20px;">Joinville, SC, ____ de ______________ de 2026.</p>
            
            <div style="border-top: 1px solid #0f172a; width: 65%; margin: 0 auto 16px auto; padding-top: 3px;">
                <strong>Profa. Dra. Vivian Kremer Kalempa</strong><br>
                Orientadora e Presidente da Banca Examinadora, UDESC / CCT
            </div>

            <div style="border-top: 1px solid #0f172a; width: 65%; margin: 0 auto 16px auto; padding-top: 3px;">
                <strong>Prof. Dr. Yuri Kaszubowski Lopes</strong><br>
                Coorientador, UDESC / CCT
            </div>

            <div style="border-top: 1px solid #0f172a; width: 65%; margin: 0 auto 16px auto; padding-top: 3px;">
                <strong>Membro Avaliador Interno</strong><br>
                Programa de Pós-Graduação em Computação Aplicada, UDESC / CCT
            </div>

            <div style="border-top: 1px solid #0f172a; width: 65%; margin: 0 auto 16px auto; padding-top: 3px;">
                <strong>Membro Avaliador Externo</strong><br>
                Comissão Examinadora, Instituição Externa à UDESC
            </div>
        </div>

        <!-- DEDICATÓRIA E AGRADECIMENTOS (UDESC 11ª ed.: 12pt; AGRADECIMENTOS centralizado caixa alta) -->
        <div class="quebra-pagina"></div>
        <div style="margin-top: 460px; margin-left: 45%; font-size: 12pt; line-height: 1.5; text-align: justify;">
            Dedicado a todos os servidores públicos estaduais que, com diligência e dedicação diária, zelam pelo patrimônio público e pela segurança da sociedade catarinense.
        </div>

        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none; text-transform: uppercase;">AGRADECIMENTOS</h2>
        <p>
            À <strong>Universidade do Estado de Santa Catarina (UDESC)</strong> e aos professores e coordenadores do <strong>PPGCAP</strong> pelo suporte acadêmico de excelência.
        </p>
        <p>
            À minha orientadora, <strong>Profa. Dra. Vivian Kremer Kalempa</strong>, e ao meu coorientador, <strong>Prof. Dr. Yuri Kaszubowski Lopes</strong>, pela orientação precisa, rigor metodológico, paciência e estímulo intelectual ao longo de toda a pesquisa.
        </p>
        <p>
            Ao <strong>Dr. Helio Aisenberg Ferenhof</strong>, pelas orientações e dicas, apontando caminhos que economizaram semanas de pesquisas.
        </p>
        <p>
            À <strong>Secretaria de Estado da Administração de Santa Catarina (SEA/SC)</strong>, em especial à Diretoria de Gestão Patrimonial e Gerência de Frotas, pela cooperação institucional e disponibilização dos dados administrativos necessários para a validação empírica.
        </p>
        <p>
            À <strong>Diretoria de Apoio Operacional da Secretaria de Administração</strong> pelo apoio e incentivo.
        </p>
        <p>
            À minha <strong>família</strong> pela compreensão das horas a fio em frente ao computador, o apoio quando algo dava errado.
        </p>

        <!-- RESUMO EM PORTUGUÊS (NBR 6028 / UDESC 11ª ed. — 12pt, espaçamento simples) -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none; margin-bottom: 12pt;">RESUMO</h2>
        <p class="sem-recuo" style="line-height: 1.15; font-size: 12pt; text-align: justify;">
            <strong>Problema:</strong> a gestão de frotas no setor público opera predominantemente de forma reativa devido à fragmentação entre cadastros patrimoniais, ordens de serviço e abastecimentos. <strong>Método:</strong> esta dissertação propõe e avalia uma arquitetura computacional que integra aprendizado de máquina probabilístico, inteligência artificial explicável (SHAP e LIME), teoria dos grafos e programação linear inteira mista (MILP/HiGHS), voltada à previsão condicional de manutenção corretiva na próxima visita mensal ativa à oficina (distinta da previsão no próximo mês-calendário para toda a frota) e seu custo esperado. A pesquisa utiliza uma base administrativa correspondente ao universo de registros disponibilizados para o estudo, composta por 77.867 ordens de serviço (350.737 itens; R$ 138,76 milhões aprovados após R$ 60,05 milhões em glosas da fiscalização vigente sobre R$ 198,81 milhões orçados) e 34.280 registros patrimoniais do Poder Executivo estadual de Santa Catarina (2020–2026), avaliada sob validação temporal fora do tempo (Protocolo B em painel veículo-mês, complementado por estabilidade em nível de OS no Protocolo A). <strong>Principais resultados:</strong> a integração parcial de manutenção e patrimônio (M vs. M+P; abastecimentos 2019–2022 sem sobreposição com o holdout 2025–2026) trouxe ganho modesto em classificação (+0,0095 ROC-AUC) e redução não robusta de 0,62% no MAE (abaixo de 15%, H1 parcialmente sustentada). Os <em>ensembles</em> superaram Regressão Logística e SVC-RBF em classificação — sem diferir significativamente da <em>Random Forest</em> (DeLong p = 0,069) —, mas não superaram SVR-RBF nem a mediana no MAE da regressão (H2 não sustentada). Em XAI, SHAP e LIME divergiram (Jaccard Top-5 de 42,86%; H4 não sustentada). Na instância semissintética S0 (2.000 veículos, 36 meses), o MILP certificou o ótimo matemático com redução contrafactual simulada de 13,66% (R$ 6,99 milhões) frente à política reconstruída de apenas revisões obrigatórias; entretanto, esse resultado depende de premissas fortes — em especial eficácia preventiva nominal de 100% (&eta; = 1,0) —, não representa economia efetivamente realizável ou observada, e a heurística gulosa viável atingiu custo praticamente idêntico (diferença de R$ 848,32 / 0,002%). <strong>Contribuição:</strong> demonstra-se a viabilidade computacional da arquitetura integrada e a aproximação quase ótima por heurística simples, com uso recomendado estritamente como apoio à priorização e à revisão humana, condicionado à conclusão da revisão sistemática preliminar, a estudos com gestores e à validação prospectiva em campo.
        </p>
        <p class="sem-recuo" style="margin-top: 10pt; line-height: 1.15; font-size: 12pt;">
            <strong>Palavras-chave:</strong> analítica prescritiva; gestão de frotas públicas; teoria dos grafos; inteligência artificial explicável; programação linear inteira mista.
        </p>

        <!-- ABSTRACT EM INGLÊS (NBR 6028 / UDESC 11ª ed. — 12pt, espaçamento simples) -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none; margin-bottom: 12pt;">ABSTRACT</h2>
        <p class="sem-recuo" style="line-height: 1.15; font-size: 12pt; text-align: justify;">
            <strong>Problem:</strong> public fleet management operates predominantly under reactive routines due to fragmented asset, work-order, and fuel records. <strong>Method:</strong> this thesis proposes and evaluates a computational architecture combining probabilistic machine learning, explainable AI (SHAP and LIME), graph theory, and mixed-integer linear programming (MILP/HiGHS) for conditional prediction of corrective maintenance at a vehicle's next active monthly shop visit (distinct from next-calendar-month prediction across the full fleet) and its expected cost. The study uses an administrative dataset covering the universe of records made available for analysis—77,867 work orders (350,737 line items; BRL 138.76M approved after BRL 60.05M in existing audit deductions from BRL 198.81M budgeted) and 34,280 asset records from the State Government of Santa Catarina (2020–2026)—evaluated via out-of-time temporal validation (Protocol B on vehicle-months, complemented by work-order stability in Protocol A). <strong>Main results:</strong> partial integration of maintenance and asset data (M vs. M+P; 2019–2022 fuel data lacked overlap with the 2025–2026 holdout) yielded a modest classification gain (+0.0095 ROC-AUC) and a non-robust 0.62% MAE reduction (below 15%, H1 partially supported). Tree <em>ensembles</em> outperformed Logistic Regression and SVC-RBF in classification—without differing significantly from Random Forest (DeLong p = 0.069)—but did not beat SVR-RBF or the median in regression MAE (H2 not supported). SHAP and LIME diverged (42.86% top-5 Jaccard; H4 not supported). On the semisynthetic scenario S0 (2,000 vehicles, 36 months), the MILP proved mathematical optimality with a simulated counterfactual cost reduction of 13.66% (BRL 6.99M) versus a mandatory-only baseline; however, this relies on strong assumptions—notably 100% nominal preventive efficacy (&eta; = 1.0)—does not represent realizable or observed operational savings, and a feasible greedy heuristic achieved nearly identical cost (BRL 848.32 / 0.002% gap). <strong>Contribution:</strong> the study demonstrates computational feasibility of the integrated pipeline and near-optimal heuristic approximation, recommended strictly to support prioritization and human review, pending completion of the preliminary systematic review, user studies, and prospective field validation.
        </p>
        <p class="sem-recuo" style="margin-top: 10pt; line-height: 1.15; font-size: 12pt;">
            <strong>Keywords:</strong> prescriptive analytics; public fleet management; graph theory; explainable artificial intelligence; mixed-integer linear programming.
        </p>

        <!-- LISTA DE ILUSTRAÇÕES (FIGURAS 01 A 101) -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none;">LISTA DE ILUSTRAÇÕES</h2>
        {lista_figuras_html}

        <!-- LISTA DE QUADROS (OBRIGATÓRIA UDESC 11ª ED. PARA >= 5 ITENS) -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none;">LISTA DE QUADROS</h2>
        <!--LISTA_QUADROS_AUTOMATICA-->

        <!-- LISTA DE TABELAS -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none;">LISTA DE TABELAS</h2>
        <!--LISTA_TABELAS_AUTOMATICA-->

        <!-- LISTA DE ABREVIATURAS E SIGLAS -->
        <div class="quebra-pagina"></div>
        <h2 style="text-align: center; border: none;">LISTA DE ABREVIATURAS E SIGLAS</h2>
        <table style="font-size: 12pt; line-height: 1.25;">
            <tr><td style="width: 20%; font-weight: bold;">ABNT</td><td>Associação Brasileira de Normas Técnicas</td></tr>
            <tr><td style="font-weight: bold;">ANP</td><td>Agência Nacional do Petróleo, Gás Natural e Biocombustíveis</td></tr>
            <tr><td style="font-weight: bold;">CPK</td><td>Custo por Quilômetro Rodado (Cost per Kilometer)</td></tr>
            <tr><td style="font-weight: bold;">CRISP-DM</td><td>Cross-Industry Standard Process for Data Mining</td></tr>
            <tr><td style="font-weight: bold;">DTMC</td><td>Cadeia de Markov de Tempo Discreto (Discrete-Time Markov Chain)</td></tr>
            <tr><td style="font-weight: bold;">GFI</td><td>Gestão de Frota por Indicadores (Referencial Seplag-MG adaptado à SEA/SC)</td></tr>
            <tr><td style="font-weight: bold;">HistGB</td><td>HistGradientBoosting Classifier / Regressor (Scikit-Learn)</td></tr>
            <tr><td style="font-weight: bold;">LDO / LOA</td><td>Lei de Diretrizes Orçamentárias / Lei Orçamentária Anual</td></tr>
            <tr><td style="font-weight: bold;">LIME</td><td>Local Interpretable Model-agnostic Explanations</td></tr>
            <tr><td style="font-weight: bold;">LRF</td><td>Lei de Responsabilidade Fiscal (Lei Complementar Federal nº 101/2000)</td></tr>
            <tr><td style="font-weight: bold;">MILP</td><td>Programação Linear Inteira Mista (Mixed-Integer Linear Programming)</td></tr>
            <tr><td style="font-weight: bold;">PCSC</td><td>Polícia Civil do Estado de Santa Catarina</td></tr>
            <tr><td style="font-weight: bold;">PMSC</td><td>Polícia Militar do Estado de Santa Catarina</td></tr>
            <tr><td style="font-weight: bold;">PPGCAP</td><td>Programa de Pós-Graduação em Computação Aplicada (UDESC)</td></tr>
            <tr><td style="font-weight: bold;">PR-AUC</td><td>Área sob a Curva de Precisão-Recall (Precision-Recall Area Under Curve)</td></tr>
            <tr><td style="font-weight: bold;">ROC-AUC</td><td>Área sob a Curva Característica de Operação do Receptor</td></tr>
            <tr><td style="font-weight: bold;">SEA / DITI</td><td>Secretaria de Estado da Administração / Diretoria de Tecnologia e Informação</td></tr>
            <tr><td style="font-weight: bold;">SHAP</td><td>Shapley Additive exPlanations (Teoria dos Jogos Cooperativos)</td></tr>
            <tr><td style="font-weight: bold;">TCE-SC</td><td>Tribunal de Contas do Estado de Santa Catarina</td></tr>
            <tr><td style="font-weight: bold;">TCO</td><td>Custo Total de Propriedade (Total Cost of Ownership)</td></tr>
            <tr><td style="font-weight: bold;">UDESC</td><td>Universidade do Estado de Santa Catarina</td></tr>
            <tr><td style="font-weight: bold;">XAI</td><td>Inteligência Artificial Explicável (Explainable Artificial Intelligence)</td></tr>
        </table>

        {sumario_html}
        </div> <!-- FIM SEÇÃO PRÉ-TEXTUAL -->

        <!-- =================================================================== -->
        <!-- ELEMENTOS TEXTUAIS: CAPÍTULOS 1 A 13                                -->
        <!-- =================================================================== -->
        <div class="secao-textual">

        <div id="capitulo-1" class="capitulo-introducao">
        <h1>1 INTRODUÇÃO, CONTEXTUALIZAÇÃO E FORMULAÇÃO DO PROBLEMA</h1>
        <p>
            A gestão estratégica de frotas veiculares no setor público constitui um desafio multidimensional de alta complexidade operacional e orçamentária. No âmbito do Estado de Santa Catarina, a frota pública estadual mobiliza dezenas de órgãos da administração direta e autárquica, com destaque para a Polícia Militar (PMSC), a Polícia Civil (PCSC), o Corpo de Bombeiros Militar (CBMSC) e a Secretaria de Estado da Administração Prisional e Socioeducativa (SAP), demandando a conciliação inegociável entre disponibilidade física imediata das viaturas para garantia da segurança pública, integridade dos servidores, conformidade fiscal estrita perante a Lei de Responsabilidade Fiscal (Lei Complementar nº 101/2000) e eficiência de gastos balizada pela Nova Lei de Licitações (Lei Federal nº 14.133/2021).
        </p>
        <p>
            Diante desse cenário de alta materialidade financeira, esta dissertação formula e desenvolve o <strong>Framework de Decisão Pública Auditável (FDPA)</strong>, uma arquitetura científica e tecnológica orientada por dados reais que une Inteligência Artificial Preditiva Multimodal, Otimização Matemática Prescritiva (MILP), Teoria dos Grafos e Redes Complexas e Inteligência Artificial Explicável (XAI), fundamentada nos princípios constitucionais da legalidade, moralidade, eficiência e transparência ativa (Art. 37 da Constituição Federal).
        </p>
        <p>
            Diferentemente de abordagens tradicionais que concebem a Inteligência Artificial como caixas-pretas (<em>black-box algorithms</em>), o FDPA consagra o princípio do <strong>Devido Processo Algorítmico (<em>Algorithmic Due Process</em>)</strong> e da supervisão humana estrita (<em>Human-in-the-Loop</em>). Toda recomendação de manutenção preventiva, glosa contratual ou alienação patrimonial em leilão público é provida de: (i) cadeia de custódia criptográfica de dados brutos com verificação de não-repúdio via <em>hashing</em> SHA-256 e MD5; (ii) livro-razão auditável de expurgos e transformações; (iii) modelagem matemática com restrições explícitas de prontidão operacional mínima e tetos da Lei Orçamentária Anual (LOA); e (iv) dossiê pericial individualizado com explicabilidade local e global.
        </p>
        <p>
            A base empírica auditada nesta pesquisa possui magnitude inédita na literatura nacional de gestão pública de frotas, consolidando o ciclo completo de Custo Total de Propriedade (TCO Real):
            (1) <strong>350.737 itens de manutenção veicular</strong> correspondentes a 77.867 ordens de serviço únicas (R$ 138,76 milhões aprovados e R$ 60,05 milhões em glosas técnicas);
            (2) <strong>34.280 registros patrimoniais cadastrados no Relatório Mobiliário Oficial da SEA/SC</strong> (correspondentes a 32.369 números de tombamento e 25.792 placas distintas), mapeando idade, depreciação contábil e valor de mercado FIPE; e
            (3) <strong>1.000.000 de abastecimentos de combustível</strong> faturados entre 2019 e 2022 (R$ 153,49 milhões e 34,31 milhões de litros fornecidos em 832 postos credenciados de 295 municípios catarinenses).
        </p>
        <p>
            {TR.frase_impacto()}
        </p>

        <!--TCC_INTRO-->
        <h2>1.4 Hipóteses de pesquisa</h2>
        <p>As quatro hipóteses e seus critérios de avaliação são os seguintes.</p>
        <div class="box-destaque">
            <ul style="margin: 3px 0 0 16px; padding: 0;">
                <li><strong>Hipótese H1 (Integração de Fontes — Avaliada Parcialmente em M vs. M+P):</strong> A hipótese H1 foi avaliada parcialmente, mediante comparação entre os modelos baseados exclusivamente nos registros de manutenção (<em>M</em>) e aqueles que incorporam informações patrimoniais (<em>M+P</em>). A integração dos registros de abastecimento (<em>M+P+A</em>) não foi submetida à avaliação preditiva temporal, em razão da incompatibilidade entre os períodos disponíveis (abastecimentos de 2019–2022 frente ao holdout de 2025–2026). A avaliação separa significância estatística do limiar prático pré-fixado de 15,0% de redução no MAE.</li>
                <li><strong>Hipótese H2 (Desempenho dos Modelos Não Lineares — Classificação e Regressão Separadas):</strong> Avalia se <em>ensembles</em> baseados em árvores (<em>HistGradientBoosting</em> e <em>Extra Trees</em>) superam SVR-RBF/SVC-RBF e baselines paramétricos/mediana em tempo de treinamento e desempenho preditivo sob distribuição assimétrica não gaussiana, analisando-se <em>separadamente</em> as tarefas de classificação (risco na próxima visita mensal ativa) e regressão de custos (MAE vs. RMSE).</li>
                <li><strong>Hipótese H3 (Otimização MILP no Cenário Contrafactual Semissintético S0):</strong> Avalia se a programação linear inteira mista (MILP) encontra a solução ótima matemática na instância semissintética S0 com custo esperado simulado inferior à política reconstruída (que executa apenas revisões obrigatórias) e à heurística viável sob as mesmas restrições, cumprindo 100% das intervenções obrigatórias. A contribuição científica reside em demonstrar a otimalidade matemática da formulação e verificar em que medida uma heurística simples consegue aproximá-la (sem implicar validação operacional em campo).</li>
                <li><strong>Hipótese H4 (Concordância, Fidelidade e Estabilidade em XAI):</strong> Avalia se SHAP e LIME atingem convergência estrutural superior a 85% (Jaccard Top-5) e fidelidade local adequada (<em>R</em><sup>2</sup> &ge; 0,50). Ressalva-se conceitualmente que concordância entre explicadores, fidelidade local, estabilidade e auditabilidade perante gestores humanos são propriedades distintas e avaliadas separadamente.</li>
            </ul>
        </div>

        <!--TCC_ESTRUTURA-->

        <!-- CAPÍTULO 2 -->
        <div id="capitulo-2">
        <h1>2 FUNDAMENTAÇÃO TEÓRICA, MARCO REGULATÓRIO E REVISÃO DA LITERATURA</h1>
        </div>
        
        <div id="secao-2-1">
        <h2>2.1 Marco Regulatório e Governança da Gestão de Frotas Públicas em Santa Catarina</h2>
        </div>
        <p>
            A transição paradigmática da engenharia de manutenção veicular desdobra-se em quatro estágios evolutivos fundamentais:
            (1) <strong>Reativa/Corretiva</strong> (intervenção emergencial pós-falha, caracterizada por indisponibilidade prolongada do veículo e custos elevados de guincho e reparo);
            (2) <strong>Preventiva Periódica</strong> (intervenções baseadas em cronogramas rígidos de tempo transcorrido ou quilometragem acumulada, incorrendo frequentemente em intervenções desnecessárias ou substituição prematura de componentes íntegros);
            (3) <strong>Preditiva</strong> (monitoramento contínuo de sinais e diagnóstico precoce para estimar a probabilidade condicional de falha em horizontes futuros); e
            (4) <strong>Prescritiva</strong> (integração entre modelos preditivos probabilísticos e programação matemática para determinar não apenas <em>quando</em> uma falha poderá ocorrer, mas <em>qual ação ótima</em> deve ser executada sob restrições orçamentárias rígidas, capacidade instalada de oficinas e prioridades operacionais de interesse público).
        </p>
        <p>
            No contexto da administração pública do Estado de Santa Catarina, a governança patrimonial e logística é balizada por normativas específicas que impõem restrições contratuais e fiscais estritas:
        </p>
        <ul>
            <li><strong>Marco Regulatório Catarinense e Parâmetro Comparativo de Antieconomicidade:</strong> No âmbito do Estado de Santa Catarina, o registro, o controle, a regularidade e a destinação de veículos oficiais são regidos pelo <strong>Decreto Estadual nº 1.382, de 29 de novembro de 2017</strong>, em conjunto com a Política de Modernização da Gestão Patrimonial (<strong>Decreto Estadual nº 1.479, de 21 de setembro de 2021</strong>) e com a <strong>Instrução Normativa SEA nº 3, de 28 de fevereiro de 2020</strong>, que disciplina a administração de bens móveis permanentes e conceitua, em seu art. 2º, os bens inservíveis e antieconômicos (cuja manutenção seja onerosa ou rendimento precário) e os parâmetros de avaliação técnica para baixa e alienação pela comissão patrimonial da SEA/SC. É fundamental explicitar que o parâmetro quantitativo de <strong>40% do valor venal contábil (&gt; R$ 0,00)</strong> — adotado operacionalmente pela Seplag-MG no <em>Guia para Gestores de Frota – GFI</em> (2025, p. 4) em vinculação ao <strong>Decreto Estadual nº 47.539, de 23 de novembro de 2018, do Estado de Minas Gerais</strong> (arts. 5º e 47) — é empregado nesta pesquisa <em>estritamente como parâmetro comparativo de triagem e benchmarking interfederativo</em>, e <strong>não como determinação automática ou obrigação legal impositiva de baixa e leilão para os órgãos do Estado de Santa Catarina</strong>. O limiar de 40% opera como indicador de triagem de portfólio para avaliação patrimonial, cabendo eventual decisão administrativa de desincorporação exclusivamente às comissões patrimoniais competentes da SEA/SC nos termos do Decreto SC nº 1.382/2017, do Decreto SC nº 1.479/2021 e da IN SEA nº 3/2020.</li>
            <li><strong>Referencial de Gestão de Frota por Indicadores (GFI – Seplag-MG, 2025, adaptado à SEA/SC):</strong> O projeto GFI da Seplag-MG formaliza 26 indicadores originais em quatro eixos temáticos (Dados/Situação, Abastecimento, Atendimento/Uso e Manutenção), os quais foram adaptados e expandidos nesta dissertação para uma matriz de 38 indicadores contemplando ainda integridade, detecção de anomalias, grafos e otimização prescritiva aplicados à realidade censitária da SEA/SC.</li>
            <li><strong>Normas Fiscais e de Contratação (LRF e Lei nº 14.133/2021):</strong> A Lei de Responsabilidade Fiscal (Lei Complementar nº 101/2000) e a Nova Lei de Licitações e Contratos Administrativos exigem planejamento prévio, comprovação contábil de vantajosidade econômica e estrita conformidade com os tetos de empenho orçamentário mensal e anual.</li>
        </ul>

        <div id="secao-2-2">
        <h2>2.2 Revisão Estruturada da Literatura e Análise Crítica de 40 Trabalhos</h2>
        </div>
        <p>
            Para delimitar o estado da arte e situar a originalidade desta dissertação, procedeu-se a uma revisão estruturada da literatura contemplando <strong>40 obras científicas de referência</strong>, cobrindo o período de 1998 a 2026. A taxonomia adotada na matriz bibliográfica classificou os estudos em três extratos de aderência, estritamente conferidos e distribuídos:
            (a) <strong>Classe A (Fundamentais, 13 obras, 32,5%):</strong> Trabalhos que fornecem formulações teóricas diretas, modelagens matemáticas ou trade-offs de confiabilidade essenciais à arquitetura proposta;
            (b) <strong>Classe B (Complementares Relevantes, 17 obras, 42,5%):</strong> Estudos que abordam modelagens correlatas, técnicas heurísticas pontuais ou taxonomias de roteamento e despacho; e
            (c) <strong>Classe C (Contextuais, 10 obras, 25,0%):</strong> Pesquisas em domínios adjacentes (frotas agrícolas, térmicas ou elétricas puras), que provêm subsídios conceituais e cenários de transição tecnológica.
        </p>
        <div style="background: #f8fafc; border-left: 4px solid #0284c7; padding: 8px 12px; margin: 10px 0; font-size: 8.5pt; color: #334155; line-height: 1.4;">
            <strong>Ressalva Metodológica:</strong> Em estrito rigor epistemológico, a expressão formal <em>revisão sistemática</em> exige demonstrar estratégia exaustiva de busca, critérios pré-registrados de elegibilidade, seleção em múltiplas bases e avaliação crítica de risco de viés (como estabelecido pelos protocolos PRISMA). Como o corpus bibliográfico aqui analisado é deliberadamente heterogêneo, reunindo formulações de programação inteira mista, algoritmos de aprendizado de máquina, levantamentos empíricos de serviços públicos e artigos conceituais, é metodologicamente mais rigoroso e seguro denominá-la <strong>revisão estruturada da literatura</strong>, conduzida sob síntese temática, narrativa e integradora para fundamentar as restrições e objetivos do modelo prescritivo. A revisão sistemática propriamente dita, com protocolo, fluxo PRISMA e avaliação de qualidade, é apresentada na seção 2.3.
        </div>
        <p>
            A Tabela a seguir sintetiza as <strong>13 obras fundamentais (Classe A)</strong>, organizadas em quatro eixos metodológicos estruturantes:
        </p>

        <div class="titulo-tabela">Tabela 1 – Matriz Taxonômica das 13 Obras Fundamentais (Classe A) da Literatura Mapeada</div>
        <table>
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 8%; text-align: center;">ID</th>
                    <th style="width: 24%;">Trabalho, Autor e Ano</th>
                    <th style="width: 20%;">Eixo Metodológico</th>
                    <th style="width: 32%;">Contribuição Central para a Arquitetura</th>
                    <th style="width: 16%; text-align: center;">Prioridade</th>
                </tr>
            </thead>
            <tbody>
                <tr style="background: #f8fafc;"><td colspan="5" style="font-weight: bold; color: #0f172a; font-size: 8.5pt;">Eixo I: Gestão Estratégica, Governança Pública e Indicadores de Desempenho</td></tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R001</td>
                    <td><strong>Redmer (2022)</strong><br><small>Strategic fleet management and replacement</small></td>
                    <td>Gestão Estratégica de Frotas</td>
                    <td>Modelagem multicritério para decisões de aquisição, dimensionamento de frota e política ótima de renovação/substituição de veículos.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R004</td>
                    <td><strong>Chikazhe et al. (2023)</strong><br><small>Fleet management in public healthcare</small></td>
                    <td>Governança no Setor Público</td>
                    <td>Avalia por modelagem de equações estruturais (survey de corte transversal) a associação estatística entre o sistema de gestão da manutenção da frota e a qualidade percebida dos serviços públicos de saúde.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R012</td>
                    <td><strong>Vujanović et al. (2012)</strong><br><small>Fleet maintenance indicators selection</small></td>
                    <td>Avaliação por Indicadores</td>
                    <td>Metodologia multicritério de ponderação de indicadores operacionais (disponibilidade física, custo por km e taxa de quebras prematuras).</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>

                <tr style="background: #f8fafc;"><td colspan="5" style="font-weight: bold; color: #0f172a; font-size: 8.5pt;">Eixo II: Engenharia de Manutenção, Trade-Offs Econômicos e Confiabilidade</td></tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R011</td>
                    <td><strong>Crespo del Castillo e Parlikad (2024)</strong><br><small>Dynamic maintenance planning</small></td>
                    <td>Manutenção Dinâmica</td>
                    <td>Estruturação de planos dinâmicos integrando custos preventivos, custos corretivos emergencialmente inflacionados e curvas de degradação.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R024</td>
                    <td><strong>Erkoyuncu et al. (2017)</strong><br><small>Cost vs. availability trade-offs</small></td>
                    <td>Confiabilidade e Custos</td>
                    <td>Quantificação formal dos trade-offs entre o custo financeiro direto de intervenção e as perdas socioeconômicas por indisponibilidade operacional do ativo.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R040</td>
                    <td><strong>Yoon et al. (2019)</strong><br><small>Cost-sensitive predictive maintenance</small></td>
                    <td>Decisão Custo-Sensível</td>
                    <td>Modelagem analítica de custos assimétricos entre falsos positivos (manutenção desnecessária) e falsos negativos (quebra catastrófica em serviço).</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>

                <tr style="background: #f8fafc;"><td colspan="5" style="font-weight: bold; color: #0f172a; font-size: 8.5pt;">Eixo III: Mineração de Dados, Aprendizado de Máquina e Modelagem Multimodal</td></tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R013</td>
                    <td><strong>Esteban et al. (2022)</strong><br><small>Data mining in maintenance review</small></td>
                    <td>Mineração de Dados</td>
                    <td>Taxonomia sistemática de algoritmos de aprendizado supervisionado e não supervisionado e técnicas de engenharia de atributos temporais.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R020</td>
                    <td><strong>Montero Jimenez et al. (2020)</strong><br><small>Multi-model approaches in PdM</small></td>
                    <td>Abordagem Multimodelo</td>
                    <td>Fundamentação da fusão de múltiplas fontes heterogêneas de dados (histórico de falhas, cadastro e dados de uso contínuo) para elevar a robustez inferencial.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R023</td>
                    <td><strong>Dalzochio et al. (2020)</strong><br><small>ML for predictive maintenance</small></td>
                    <td>Machine Learning em PdM</td>
                    <td>Mapeamento do estado da arte, limitações empíricas, requisitos de calibração probabilística e desafios reais de adoção prática da ML.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>

                <tr style="background: #f8fafc;"><td colspan="5" style="font-weight: bold; color: #0f172a; font-size: 8.5pt;">Eixo IV: Otimização Matemática Prescritiva e Decisões Ótimas de Intervenção</td></tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R008</td>
                    <td><strong>Bielli et al. (2011)</strong><br><small>Models and algorithms for fleet operations</small></td>
                    <td>Programação Matemática</td>
                    <td>Formulações canônicas de programação linear inteira mista e algoritmos exatos de branch-and-bound aplicados à operação de frotas.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R022</td>
                    <td><strong>Liu, Chang e Chen (2023)</strong><br><small>Simultaneous predictive maintenance and inventory policy in a continuously monitoring system using simulation optimization</small></td>
                    <td>Otimização Prescritiva Estocástica</td>
                    <td>Otimização conjunta da política de manutenção preditiva e dos níveis de estoque de peças sobressalentes via simulação em sistemas com monitoramento contínuo.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R028</td>
                    <td><strong>Ladj et al. (2017)</strong><br><small>Exact and heuristic algorithms for post prognostic decision in a single multifunctional machine</small></td>
                    <td>Decisão Pós-Prognóstico</td>
                    <td>Comparação metodológica estrita entre soluções exatas (MILP) e meta-heurísticas, demonstrando a necessidade de provar o gap de otimalidade global.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
                <tr>
                    <td style="text-align: center; font-weight: bold;">R037</td>
                    <td><strong>Zheng, Wang e Zhang (2023)</strong><br><small>A hybrid repair-replacement policy in the proportional hazards model</small></td>
                    <td>Teoria de Confiabilidade e Renovação</td>
                    <td>Formulação analítica de política ótima híbrida entre reparo imperfeito e substituição preventiva sob modelo de riscos proporcionais de Cox.</td>
                    <td style="text-align: center;"><span style="background: #0284c7; color: white; padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 7.5pt;">Fundamental (A)</span></td>
                </tr>
            </tbody>
        </table>
        <div class="fonte-tabela">Fonte: Elaborado pelo autor a partir do corpus bibliográfico da pesquisa (2026).</div>

        <div id="secao-2-2-1">
        <h3>2.2.1 Análise Transversal das Obras Selecionadas</h3>
        </div>
        <p>
            A análise das 40 obras foi organizada por problema investigado, contexto de aplicação, desenho de pesquisa, método, tipo de resultado e contribuição potencial para a dissertação. O conjunto é heterogêneo: reúne estudos de caso, levantamentos, revisões de literatura, modelos matemáticos, simulações e trabalhos conceituais. Por isso, a síntese a seguir é temática e narrativa. Não compara diretamente métricas produzidas em bases, populações e tarefas diferentes, nem combina tamanhos de efeito. Além disso, parte das fichas tem acesso parcial ao texto integral; essa condição está indicada individualmente e recomenda cautela ao interpretar detalhes metodológicos e resultados.
        </p>

        <h4>Gestão da Frota, Composição e Qualidade do Serviço</h4>
        <p>
            Um primeiro grupo examina a frota como portfólio de ativos e trata decisões de aquisição, terceirização, composição, alocação e substituição como problemas interdependentes. Redmer (2022) modela conjuntamente a decisão entre frota própria e contratação externa, a composição dos veículos e sua reposição. Izdebski et al. (2022) propõem selecionar veículos para tarefas a partir de parâmetros operacionais, custo e confiabilidade. Stojić et al. (2019) analisam a justificabilidade de investir em veículos de carga sob diferentes cenários de receitas e incerteza, usando uma abordagem fuzzy. Em conjunto, esses trabalhos mostram que a decisão de renovar ou adquirir não deve ser reduzida a uma idade fixa do veículo: requer comparar alternativas, custos, capacidade e finalidade. Seus parâmetros e soluções, contudo, são próprios dos casos e modelos publicados e não constituem recomendações prontas para a administração catarinense.
        </p>
        <p>
            Bielli et al. (2011) revisam tendências em modelos e algoritmos de gestão de frotas; Ekşioğlu et al. (2009) organizam taxonomicamente o problema de roteamento de veículos; e Regan, Mahmassani e Jaillet (1998) apresentam uma estrutura de simulação para avaliar sistemas dinâmicos de gestão, incluindo aceitação, atribuição e reatribuição de cargas. Poinsignon et al. (2022), por sua vez, combinam representação de rede, modelagem de demanda, simulação e otimização em cenários de transporte público. A contribuição conjunta desse núcleo é metodológica: decisões de despacho, rota e alocação podem mudar diante da demanda e de restrições operacionais, de modo que uma comparação por cenários e uma representação explícita das redes podem ser mais adequadas que regras estáticas. Não se deve, porém, confundir roteamento logístico ou transporte coletivo com a gestão patrimonial e a auditoria de veículos oficiais.
        </p>
        <p>
            Os estudos organizacionais ajudam a explicar por que o desempenho da frota depende também de governança, responsabilidades e usuários. Pedraza Martinez et al. (2011) comparam modelos centralizados, híbridos e descentralizados de gestão de veículos em operações humanitárias e discutem os efeitos de fragmentação ou coordenação sobre o ciclo de vida. Kunz et al. (2015) estudam a centralização da locação de veículos no ACNUR, utilizando evidências organizacionais e operacionais. Chikazhe et al. (2023) investigam, por survey em hospitais públicos do Zimbábue, as relações entre sistema de gestão da frota, qualidade percebida do serviço e desempenho do setor. Wikström et al. (2014) analisam a experiência sociotécnica de veículos elétricos em frotas comerciais suecas, enquanto Sørensen e Bochtis (2010) propõem um modelo conceitual de gestão de frotas agrícolas. Wang et al. (2024) sintetizam problemas de gestão de frotas em minas a céu aberto, com atenção a rotas, despacho, energia e questões ambientais.
        </p>
        <p>
            A leitura comparativa desse grupo destaca que centralização, padronização, condições de uso, missão institucional e experiência dos usuários influenciam a gestão tanto quanto a tecnologia. No entanto, estudos de caso humanitários, industriais, comerciais ou estrangeiros não comprovam que a mesma estrutura produza os mesmos resultados em órgãos públicos de Santa Catarina. Por exemplo, relações encontradas em surveys não equivalem a efeitos causais; comparações pré e pós-implantação não isolam necessariamente o efeito da política estudada; e modelos conceituais orientam a formulação de requisitos, mas não validam empiricamente uma solução para a frota estadual.
        </p>

        <h4>Manutenção, Diagnóstico, Prognóstico e Dados</h4>
        <p>
            Um segundo núcleo concentra-se em manutenção preditiva, diagnóstico de falhas, prognóstico e integração de dados. Esteban et al. (2022) organizam uma taxonomia de mineração de dados para manutenção preditiva. Divya, Marath e Kumar (2023) revisam técnicas de detecção de falhas para manutenção preditiva. Montero Jimenez et al. (2020) discutem abordagens multimodelo para diagnóstico e prognóstico. Dalzochio et al. (2020) examinam o uso de aprendizado de máquina e raciocínio na Indústria 4.0. Es-sakali et al. (2022) concentram-se em sistemas HVAC, e van Dinter et al. (2022) analisam o emprego de gêmeos digitais em manutenção preditiva. Essas obras reúnem métodos variados, desde modelos físicos, regras e técnicas estatísticas até aprendizado de máquina, modelos híbridos, raciocínio e combinações de modalidades, e mostram que a escolha depende do ativo, do tipo de falha, dos sinais disponíveis e da finalidade do diagnóstico ou prognóstico.
        </p>
        <p>
            A contribuição mais importante para a dissertação não é a ideia de que um algoritmo específico seja universalmente superior, mas a necessidade de alinhar tarefa, dados e decisão. Diagnosticar uma condição presente, detectar uma anomalia, prever uma falha em determinado horizonte e estimar vida útil remanescente são problemas diferentes. Eles demandam rótulos, janelas temporais, qualidade de medição e critérios de avaliação distintos. Os artigos sobre gêmeos digitais e abordagens multimodelo ampliam as possibilidades de integrar telemetria, registros históricos, modelos de processo e conhecimento especializado, mas sua aplicação pressupõe que tais fontes estejam disponíveis, sincronizadas e vinculadas ao mesmo ativo ou evento.
        </p>
        <p>
            Os estudos aplicados tornam evidente a dependência do contexto. Malcolm et al. (2003) relacionam padrões espaciais de atividade veicular e distribuição da frota com dados de atividade em alta resolução temporal. Jadhav et al. (2025) comparam modelos de aprendizado em séries de sensores industriais e discutem explicabilidade e processamento em borda, embora as informações verificadas não detalhem suficientemente todos os elementos do conjunto de dados e do protocolo de validação. Hashemian (2011) avalia a viabilidade de sensores sem fio para equipamentos rotativos em reatores de pesquisa, e Wikström et al. (2014) mostram que o uso de veículos elétricos varia conforme estação e experiência dos usuários. Essas aplicações apoiam a importância de combinar sinais operacionais e contexto, mas não constituem testes de manutenção preditiva em uma frota pública catarinense.
        </p>
        <p>
            Assim, os trabalhos sustentam uma sequência de pesquisa prudente: verificar primeiro os registros administrativos e técnicos, sua cobertura por veículo e período, a confiabilidade dos eventos de manutenção e a existência de sensores; depois definir uma tarefa preditiva que possa ser observada e validada. A designação “multimodal” só é adequada se houver mais de uma modalidade efetivamente disponível e integrável. Da mesma forma, não se deve anunciar estimativa de vida útil remanescente sem histórico de condição/falha e horizonte compatíveis. Registros administrativos esparsos podem ser úteis para estimar custos, indisponibilidade ou risco, mas não equivalem automaticamente a telemetria contínua.
        </p>

        <h4>Da Previsão à Decisão: Otimização de Manutenção e Disponibilidade</h4>
        <p>
            A contribuição mais diretamente ligada à analítica prescritiva aparece nos estudos que conectam a previsão de condição ou degradação a uma ação operacional. Crespo del Castillo e Parlikad (2024) articulam manutenção preditiva e preventiva com o balanceamento da carga de trabalho operacional. Tang et al. (2025) integram manutenção baseada em condição e pedido de peças em um sistema com estados de deterioração ocultos. Liu, Chang e Chen (2023) tratam a integração simultânea entre política de manutenção e gestão de estoques de peças sobressalentes por otimização via simulação em sistemas com monitoramento contínuo. Lei e Sandborn (2018) usam previsões de vida útil e trajetórias simuladas para avaliar o agendamento de manutenção em parques eólicos sob condições contratuais. Feng et al. (2017) analisam coordenação multiagente voltada à confiabilidade de missão em uma frota aeronáutica.
        </p>
        <p>
            Outros trabalhos abordam o mesmo problema por métodos diferentes. Erkoyuncu et al. (2017) estudam o compromisso entre custo e disponibilidade considerando recursos de manutenção finitos. Sheng e Prescott (2019) representam componentes, estados e processos de manutenção de aeronaves com redes de Petri coloridas e simulação. Rokhforoz e Fink (2021) desenvolvem uma programação hierárquica multiagente para manutenção de trens. Ladj et al. (2017) comparam uma formulação exata de programação linear inteira mista com heurísticas para decisões posteriores ao prognóstico. Chien, Sheu e Zhang (2012) e Cao, Luo e Dong (2023) modelam políticas de manutenção sob dano acumulado, deterioração e choques aleatórios; Ren (2021) aborda a otimização da manutenção preditiva com aprendizado de máquina voltada à melhoria da confiabilidade; Abbasinejad et al. (2021) estudam intervalos de manutenção por utilidade esperada; Zheng, Wang e Zhang (2023) analisam políticas híbridas de reparo e substituição sob o modelo de riscos proporcionais; e Hu, Zhang e Liang (2012) consideram manutenção oportunística em sistemas complexos com dependências entre componentes. De Castro e Cavalca (2006) tratam da otimização de recursos de manutenção em sistemas de manufatura sob restrições de custo e disponibilidade.
        </p>
        <p>
            Apesar da diversidade técnica (programação matemática, otimização por simulação, teoria de decisão, filas, redes de Petri, processos estocásticos, heurísticas e métodos multiagente), há um princípio comum: prever não basta. Para que uma saída seja prescritiva, o modelo precisa relacionar uma estimativa a alternativas de ação, explicitar objetivos e restrições e considerar as consequências para custos, disponibilidade e serviço. A variedade de métodos também mostra que não há algoritmo universal: a escolha depende da estrutura do sistema, das variáveis observáveis, dos recursos disponíveis, da incerteza e do horizonte decisório.
        </p>
        <p>
            Yoon et al. (2019) acrescentam uma dimensão central para uso em auditoria: falsos alarmes e falhas não detectadas podem variar ao longo da condição do ativo e ter custos diferentes durante o ciclo de vida. Portanto, a avaliação de um modelo de frota não deve se limitar à acurácia média. É preciso considerar o custo de inspeções desnecessárias, o risco de falhas não antecipadas, a capacidade real de manutenção, o tempo de indisponibilidade e as consequências para a prestação do serviço. Pesos, limiares e custos precisam ser justificados com dados ou validados pelos responsáveis; não devem ser escolhidos apenas para favorecer uma métrica estatística.
        </p>

        <h4>Grafos, Multimodalidade e Auditoria</h4>
        <p>
            As obras sobre roteamento, despacho e transporte público dão suporte à representação de locais, rotas, fluxos, veículos e tarefas como redes. Os estudos de manutenção, por sua vez, permitem conceber relações entre veículo, unidade, oficina, peça, fornecedor, contrato, ordem de serviço e evento de falha. Vujanović et al. (2012) aplicam DEMATEL e ANP para organizar indicadores de manutenção e relações de influência percebidas por especialistas. Esse tipo de abordagem pode ajudar a explicitar dependências e critérios de priorização antes de se construir um modelo preditivo ou de otimização.
        </p>
        <p>
            A análise das 40 obras, contudo, oferece mais sustentação para redes operacionais, roteamento, otimização e relações entre ativos do que para uma aplicação integrada de redes neurais em grafos à auditoria de frotas públicas. A representação por grafo não exige, por si só, uma GNN: medidas de conectividade, caminhos, centralidade, comunidades e sequências temporais podem responder a perguntas úteis com menor complexidade. Uma GNN só deve ser considerada se a tarefa exigir aprendizado sobre dependências estruturais e se houver dados rotulados e quantidade de exemplos suficientes. Em qualquer abordagem, uma conexão incomum ou uma anomalia serve para priorizar verificação, não para concluir irregularidade.
        </p>
        <p>
            Também há suporte conceitual para fusão de modalidades e abordagens multimodelo, mas as obras selecionadas não demonstram, em conjunto, uma cadeia completa, em administração pública, que integre dados tabulares, temporais, geoespaciais, textuais e de sensores, produza recomendações otimizadas e comprove auditabilidade reprodutível. A multimodalidade e a integração com grafos são, portanto, componentes propostos para investigação, não resultados já comprovados pelo corpus. Sua viabilidade dependerá de identificadores consistentes, sincronização temporal, cobertura, autorização de uso e preservação da proveniência.
        </p>

        <h4>Síntese Crítica e Implicações para a Dissertação</h4>
        <p>
            A comparação das obras permite extrair cinco orientações para o desenvolvimento da pesquisa. Primeiro, partir da decisão administrativa e do nível de serviço que se pretende apoiar, como manutenção, alocação, locação, aquisição ou substituição, em vez de começar pela escolha de um algoritmo. Segundo, construir uma linha de base e indicadores operacionais com fontes, denominadores, períodos e critérios de comparação explícitos; os valores encontrados em outros setores não devem ser tratados como metas para Santa Catarina. Terceiro, selecionar tarefas de previsão, grafos ou otimização apenas após verificar a disponibilidade, qualidade e adequação temporal dos dados. Quarto, avaliar a utilidade de forma conjunta, contemplando custos, disponibilidade, atendimento, factibilidade, incerteza e explicabilidade. Quinto, manter recomendações sob revisão humana, com registro das evidências, das regras, da versão do modelo e da decisão final.
        </p>
        <p>
            O limite central do conjunto é a distância entre muitos dos contextos publicados e a administração estadual catarinense. As obras abrangem operações humanitárias, saúde pública em outro país, frotas comerciais, agricultura, mineração, sistemas ferroviários, aeronáuticos, industriais e energéticos. Algumas apresentam evidência empírica ou estudo de caso; outras são revisões, propostas conceituais, modelos analíticos ou simulações. A força inferencial e a possibilidade de transferência, portanto, variam. Além disso, parte das fichas foram classificadas como parcialmente verificadas, e o nível de acesso ao texto integral não é uniforme. As obras oferecem conceitos, métodos candidatos e hipóteses de pesquisa; não fornecem diagnóstico da frota de Santa Catarina, estimativa pronta de impacto ou validação direta de conformidade pública. Esses aspectos dependem da análise dos dados institucionais e das regras efetivamente aplicáveis.
        </p>

        <div id="secao-2-2-2">
        <h3>2.2.2 Análise de Lacunas e Oportunidades Metodológicas</h3>
        </div>
        <p>
            O cotejamento exaustivo das 40 obras com os objetivos da dissertação seguiu protocolo estruturado de classificação taxonômica (documentado integralmente no documento técnico <code>docs/matriz_literatura_40_obras.md</code>), avaliando cada trabalho em oito dimensões metodológicas essenciais. Essa análise revela que, embora a literatura internacional ofereça sólido respaldo para modelos de confiabilidade física e algoritmos preditivos clássicos, <strong>revela oito lacunas críticas determinantes que justificam a formulação da presente arquitetura integrada</strong>:
        </p>

        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 8px 12px; margin-bottom: 10px; font-size: 8pt; color: #334155;">
            <strong>Critérios de Classificação e Rastreabilidade da Matriz (40 Obras):</strong><br>
            A classificação estratificou o corpus entre <em>Prioridade A</em> (Fundamentais, 13 obras, 32,5%), <em>Prioridade B</em> (Complementares, 17 obras, 42,5%) e <em>Prioridade C</em> (Contextuais, 10 obras, 25,0%). Cada uma das 40 obras (identificadas de <strong>R001</strong> a <strong>R040</strong> na Tabela 2.1 e no repositório) foi rotulada binariamente ou categoricamente conforme: (i) natureza do regime institucional (público vs. comercial/privado); (ii) tipo de evidência empírica (dados administrativos reais de OS vs. bases sintéticas/laboratoriais/C-MAPSS ou N &lt; 500); (iii) inclusão formal de modelo de otimização matemática com indicação de parâmetros estáticos vs. probabilidades calibradas; (iv) presença de fusão de dados heterogêneos; (v) emprego de grafos/redes bipartidas veículo–oficina; (vi) verificação cruzada de explicabilidade (SHAP vs. LIME); (vii) conformidade com órgãos de controle externo; e (viii) disponibilidade de código aberto reproduzível com sementes e testes.
        </div>

        <div class="titulo-tabela">Tabela 2 – Matriz de Lacunas Metodológicas Identificadas no Corpus de 40 Obras</div>
        <table>
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 20%;">Dimensão de Pesquisa</th>
                    <th style="width: 13%; text-align: center;">Cobertura no Corpus</th>
                    <th style="width: 33%;">Lacuna Crítica e Mapeamento dos Estudos</th>
                    <th style="width: 34%;">Abordagem e Contribuição Desta Dissertação</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Gestão de Frotas Públicas</strong></td>
                    <td style="text-align: center;"><span style="color: #166534; font-weight: bold;">15,0% (6/40 estudos)</span></td>
                    <td>Predomínio de 85,0% (34/40: R001–R003, R005, R007, R009, R011–R020, R022–R037, R039–R040) em frotas comerciais, privadas ou industriais sem travas fiscais. Apenas 6 obras tratam de contextos públicos ou humanitários (R004, R006, R008, R010, R021, R038).</td>
                    <td>Adaptação inédita à governança pública estadual sob teto fiscal, normativos catarinenses vigentes (<strong>Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020</strong>) e benchmarking comparativo do <strong>Guia GFI Seplag-MG / Decreto MG nº 47.539/2018 (40% do valor venal)</strong>.</td>
                </tr>
                <tr>
                    <td><strong>Base Empírica de Manutenção</strong></td>
                    <td style="text-align: center;"><span style="color: #166534; font-weight: bold;">30,0% (12/40 estudos)</span></td>
                    <td>Predomínio de 70,0% (28/40: R001–R003, R005, R007, R009–R011, R014–R019, R022, R025–R027, R029–R036, R038) em dados simulados (ex.: NASA C-MAPSS), testes de bancada ou pequenas amostras (&lt; 500 veículos). Somente 12 obras (30,0%: R004, R006, R008, R012, R013, R020, R021, R023, R024, R028, R037, R040) utilizam registros operacionais reais.</td>
                    <td>Base empírica governamental real e exaustiva de <strong>77.867 OSs (60.114 faturadas) e 350.737 itens</strong>, com R$ 138,76 mi aprovados e R$ 60,05 mi em glosas técnicas da SEA/SC.</td>
                </tr>
                <tr>
                    <td><strong>Otimização Prescritiva MILP</strong></td>
                    <td style="text-align: center;"><span style="color: #0369a1; font-weight: bold;">25,0% (10/40 estudos)</span></td>
                    <td>10 trabalhos formulam otimização matemática (R001, R002, R008, R011, R014, R022, R026, R028, R032, R037). Desses 10, 90,0% (9/10: R001, R002, R008, R011, R014, R026, R028, R032, R037) assumem parâmetros determinísticos estáticos ou custos médios históricos, sem coupling com inferência preditiva calibrada.</td>
                    <td>Formulação MILP na instância contrafactual simulada S0 (2.000 veículos, 36 meses), gerando <strong>redução simulada de R$ 6.990.697,14 (13,66%)</strong> frente a BL0, com <strong>gap de integralidade de 0,00044% (R$ 193,27)</strong> e gap de otimalidade HiGHS de 0,0000%.</td>
                </tr>
                <tr>
                    <td><strong>Fusão Multimodal de Dados</strong></td>
                    <td style="text-align: center;"><span style="color: #854d0e; font-weight: bold;">17,5% (7/40 estudos)</span></td>
                    <td>7 estudos mencionam dados multimodais (R013, R018, R019, R020, R023, R029, R035), porém restritos a sensores contínuos IoT industriais (vibração/temperatura), ausentes na esmagadora maioria das frotas públicas.</td>
                    <td>Fusão de bases administrativas de manutenção e patrimônio, com relato do ganho pequeno: +0,0095 na ROC-AUC, com IC 95% que exclui zero, e +0,62% no MAE, com IC 95% que inclui zero. O abastecimento não foi testado, por não se sobrepor ao período de teste.</td>
                </tr>
                <tr>
                    <td><strong>Teoria dos Grafos em Frotas</strong></td>
                    <td style="text-align: center;"><span style="color: #991b1b; font-weight: bold;">0,0% (0/40 estudos)</span></td>
                    <td>Nenhum dos 40 trabalhos analisados na matriz (0,0%: 0/40) modela a interação entre viaturas públicas e oficinas credenciadas sob redes complexas bipartidas para detecção de anomalias comunitárias em auditoria pública.</td>
                    <td>Rede bipartida e co-ocorrência mecânica com <strong>18 comunidades detectadas via algoritmo de Louvain (modularidade Q = 0,5646; z = 39,9 frente a redes nulas)</strong> e isolamento de díades anômalas.</td>
                </tr>
                <tr>
                    <td><strong>XAI e Concordância SHAP-LIME</strong></td>
                    <td style="text-align: center;"><span style="color: #991b1b; font-weight: bold;">0,0% (0/40 estudos)</span></td>
                    <td>Nenhuma obra analisada (0,0%: 0/40) testa a estabilidade ou convergência geométrica entre explicadores locais (SHAP e LIME) em dados tabulares de manutenção, assumindo tacitamente sua intercambialidade.</td>
                    <td>Evidência computacional de <strong>baixa concordância (Jaccard = 42,86% e Spearman = 0,4481)</strong>, afastando intercambialidade direta e motivando investigar, em estudo com gestores e auditores, protocolos de triangulação explicativa para eventual uso como apoio à revisão humana.</td>
                </tr>
                <tr>
                    <td><strong>Auditoria e Controle Externo</strong></td>
                    <td style="text-align: center;"><span style="color: #991b1b; font-weight: bold;">5,0% (2/40 estudos)</span></td>
                    <td>Apenas 2 obras discutem governança contratual e conformidade (R004, R021). Os demais 95,0% (38/40) ignoram padrões probatórios e requisitos periciais de auditoria para Tribunais de Contas.</td>
                    <td>Rastreabilidade integral com <strong>trilha criptográfica HMAC-SHA256</strong>, conformidade LGPD e matriz de auditoria de glosas contratuais para o TCE-SC.</td>
                </tr>
                <tr>
                    <td><strong>Reprodutibilidade Computacional</strong></td>
                    <td style="text-align: center;"><span style="color: #991b1b; font-weight: bold;">7,5% (3/40 estudos)</span></td>
                    <td>Apenas 3 obras disponibilizam códigos ou dados parciais em repositórios (R013, R023, R028). 92,5% (37/40) apresentam opacidade computacional, sem sementes, scripts e suítes de testes automatizados.</td>
                    <td>Disponibilização integral de repositório aberto no GitHub com protocolo experimental, sementes fixadas (seed 42) e <strong>suíte de testes automatizados via Pytest</strong>.</td>
                </tr>
            </tbody>
        </table>
        <div class="fonte-tabela">Fonte: Elaborado pelo autor a partir da análise taxonômica do corpus de 40 obras (2026).</div>

        <!--PBS_SECAO-->
        <div id="secao-2-4">
        <h2>2.4 Fundamentos Teóricos Estruturantes Complementares</h2>
        </div>
        <p>
            Além dos 40 estudos aplicados mapeados na matriz, a presente pesquisa ancora-se em sete referenciais teóricos seminais da literatura científica:
        </p>
        <ol style="font-size: 8.5pt; color: #334155; line-height: 1.5;">
            <li><strong>Transição da Predição à Prescrição Ótima (BERTSIMAS; KALLUS, 2020):</strong> Estabelece a teoria matemática da analítica prescritiva orientada por dados, demonstrando formalmente como condicionar a formulação estocástica a previsões empíricas com garantia assintótica de otimalidade sob restrições poliedrais.</li>
            <li><strong>Prevenção de Vazamento de Dados e Crise de Reprodutibilidade (KAPOOR; NARAYANAN, 2023):</strong> Mapeia as causas estruturais de falha de generalização em aprendizado de máquina decorrentes de <em>data leakage</em> temporal e define as diretrizes metodológicas de partição em janelas expansivas (<em>expanding-window</em>) com purga e embargo temporal estrito.</li>
            <li><strong>Interpretabilidade Intrínseca vs. Modelos Black-Box no Setor Público (RUDIN, 2019):</strong> Fundamenta a necessidade de escrutínio rigoroso sobre métodos explicativos pós-hoc quando aplicados a decisões institucionais de alto impacto que afetam o erário e o patrimônio coletivo.</li>
            <li><strong>Teoria dos Jogos Cooperativos e Valores de Shapley (LUNDBERG; LEE, 2017):</strong> Apresenta a formulação do SHAP (<em>Shapley Additive exPlanations</em>), garantindo propriedades axiomáticas de eficiência, simetria e aditividade na atribuição de importância aos atributos dos modelos preditivos.</li>
            <li><strong>Aproximação Linear Local Agnóstica (RIBEIRO; SINGH; GUESTRIN, 2016):</strong> Define a formulação do algoritmo LIME (<em>Local Interpretable Model-agnostic Explanations</em>), permitindo confrontar aproximações locais baseadas em perturbações com os valores teóricos de Shapley.</li>
            <li><strong>Detecção de Comunidades em Redes Complexas (BLONDEL et al., 2008):</strong> Introduz o algoritmo de Louvain para otimização da modularidade em grandes redes, utilizado nesta dissertação para desvelar a estrutura comunitária entre frotas departamentais e oficinas credenciadas.</li>
            <li><strong>Validação Estatística em Séries Temporais (BERGMEIR; BENÍTEZ, 2012):</strong> Fundamenta o protocolo de validação sequencial <em>walk-forward</em> em múltiplos ciclos temporais para mitigar o viés de antecipação cronológica (<em>lookahead bias</em>).</li>
        </ol>

        <div class="box-destaque" style="background: #eff6ff; border-left: 4px solid #2563eb; padding: 10px 14px; margin-top: 10px;">
            <strong style="color: #1d4ed8; font-size: 9pt;">Disponibilização da Matriz Integral das 40 Obras no Repositório GitHub:</strong>
            <p style="font-size: 8.5pt; color: #1e3a8a; margin: 4px 0 0 0; text-align: justify;">
                A íntegra da <strong>Matriz Comparativa das 40 Obras Científicas</strong>, com o detalhamento de cada uma das 40 fichas analíticas, classificação de prioridades (A, B e C), taxonomias completas e critérios de avaliação crítica, está formalmente disponibilizada no documento suplementar <code>docs/matriz_literatura_40_obras.md</code> do repositório oficial da pesquisa:
                <br>
                <a href="https://github.com/Edujonker/public-fleet-prescriptive-analytics/blob/main/docs/matriz_literatura_40_obras.md" style="color: #2563eb; font-weight: bold; text-decoration: underline;">https://github.com/Edujonker/public-fleet-prescriptive-analytics/blob/main/docs/matriz_literatura_40_obras.md</a>.
            </p>
        </div>

        <!-- CAPÍTULO 3 -->
        <div id="capitulo-3">
        <h1>3 METODOLOGIA CRISP-DM, BASE EMPÍRICA MULTIMODAL E SANEAMENTO</h1>
        </div>
        <p>
            A metodologia adotada fundamenta-se no framework <em>CRISP-DM</em>, adaptado para atender às exigências de transparência do setor público.
        </p>
        <!--TCC_METODO-->
        <div id="secao-3-1">
        <h2>3.2 Composição da Base Empírica e Estrutura Contábil do Dispêndio</h2>
        </div>
        <p>
            A pesquisa apoia-se em uma base de dados exaustiva compreendendo:
        </p>
        <ul>
            <li><strong>350.737 Registros de Itens de Manutenção (Peças e Mão de Obra):</strong> Integralmente preservados após saneamento (0 descartes na carga), consolidados em <strong>77.867 Ordens de Serviço (OSs) únicas</strong> (7.580 veículos atendidos, out/2020–ago/2026), com R$ 198.806.964,49 orçados, R$ 60.047.310,67 em glosas da fiscalização vigente da SEA/SC (30,20%) e R$ 138.759.653,82 aprovados (69,80%: R$ 94.647.192,74 em peças [68,21%] + R$ 44.112.461,08 em mão de obra [31,79%]), dos quais <strong>60.114 OSs (267.358 itens; R$ 131.506.578,94)</strong> encontram-se formalmente liquidadas como <em>COBRADAS</em>.</li>
            <li><strong>34.280 Registros Patrimoniais (Relatório Mobiliário SEA/SC):</strong> Correspondentes a 32.369 números de tombamento e 25.792 placas distintas, conciliados integralmente em quatro situações mutuamente exclusivas: <strong>12.707 ativos (37,07%)</strong>, <strong>21.306 baixados (62,15%)</strong>, <strong>260 doados (0,76%)</strong> e <strong>7 estornados (0,02%)</strong> (soma exata = 34.280 registros patrimoniais).</li>
            <li><strong>1.000.000 Transações de Abastecimento (jan/2019–fev/2022):</strong> Totalizando <strong>34.311.319 litros</strong> e <strong>R$ 153.488.476,96</strong> em 12.291 veículos e 1.722 postos credenciados (utilizada para análise exploratória e detecção de anomalias volumétricas; não incorporada ao teste preditivo de 2025–2026 por ausência de sobreposição temporal).</li>
        </ul>

        <div class="titulo-tabela">Tabela – Reconciliação Canônica de Universos, Unidades, Filtros e Fontes (Resíduo Zero)</div>
        <table style="font-size: 10pt; margin-top: 6px;">
                <thead>
                    <tr style="background: #1e293b; color: #ffffff;">
                        <th style="width: 19%;">Domínio / Análise</th>
                        <th style="width: 14%;">Unidade</th>
                        <th style="width: 12%; text-align: center;">Período</th>
                        <th style="width: 24%;">População, Filtros e Decomposição Fechada</th>
                        <th style="width: 14%; text-align: center;">Tamanho (N)</th>
                        <th style="width: 17%;">Artefato de Origem</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>Inventário Patrimonial</strong></td>
                        <td>Registro patrimonial (32.369 tombamentos / 25.792 placas)</td>
                        <td style="text-align: center;">Corte SEA/SC</td>
                        <td>12.707 Ativos (37,07%) + 21.306 Baixados (62,15%) + 260 Doados (0,76%) + 7 Estornados (0,02%) = 34.280</td>
                        <td style="text-align: center;"><strong>34.280 registros patrimoniais</strong></td>
                        <td><code>RelatorioVeiculosMobiliario-_2_.csv</code></td>
                    </tr>
                    <tr>
                        <td><strong>Manutenção (Itens Brutos = Saneados)</strong></td>
                        <td>Item de OS (peça/MO)</td>
                        <td style="text-align: center;">2020–2026</td>
                        <td>0 descartes na carga. Por tipo (Fig. 2): 270.510 Corretiva (77,13%) + 37.897 Preventiva (10,81%) + 32.474 Não informado (9,26%) + 4.062 Lavagem/Lavação (1,16%) + 3.257 Peças (0,93%) + 2.286 Preditiva (0,65%) + 251 Outros/Plotagem (0,07%) = 350.737</td>
                        <td style="text-align: center;"><strong>350.737 itens</strong></td>
                        <td><code>os_itens_processados.parquet</code></td>
                    </tr>
                    <tr>
                        <td><strong>Manutenção (OSs Consolidadas)</strong></td>
                        <td>Ordem de Serviço (OS)</td>
                        <td style="text-align: center;">2020–2026</td>
                        <td>7.580 veículos únicos; R$ 198,81M orçados = R$ 60,05M glosas SEA/SC (30,20%) + R$ 138,76M aprovados (R$ 94,65M peças [68,21%] + R$ 44,11M MO [31,79%])</td>
                        <td style="text-align: center;"><strong>77.867 OSs</strong></td>
                        <td><code>os_consolidadas_processadas.parquet</code></td>
                    </tr>
                    <tr>
                        <td><strong>OSs Liquidadas (COBRADAS)</strong></td>
                        <td>OS / Item</td>
                        <td style="text-align: center;">2020–2026</td>
                        <td>Filtro <code>ds_os_status == 'COBRADAS'</code>; 7.291 veículos e 1.039 oficinas (base do grafo bipartido e do painel ML); R$ 131,51M aprovados</td>
                        <td style="text-align: center;"><strong>60.114 OSs</strong><br>(267.358 itens)</td>
                        <td><code>os_consolidadas_processadas.parquet</code></td>
                    </tr>
                    <tr>
                        <td><strong>Anomalias (Isolation Forest)</strong></td>
                        <td>Ordem de Serviço (OS)</td>
                        <td style="text-align: center;">2020–2026</td>
                        <td>ν = 0,0085 (50 sementes, Jaccard = 0,8055) sobre 77.867 OSs; R$ 16,58M aprovados; 558 OSs (84,3%) sem glosa prévia</td>
                        <td style="text-align: center;"><strong>662 OSs</strong><br>(0,85%)</td>
                        <td><code>os_anomalias_detectadas.parquet</code></td>
                    </tr>
                    <tr>
                        <td><strong>Painel Longitudinal ML (H1/H2/H4)</strong></td>
                        <td>Veículo-mês ativo (i, t)</td>
                        <td style="text-align: center;">2020–2026</td>
                        <td>Derivado das 60.114 OSs COBRADAS (exclui último mês de cada veículo sem alvo t+1). Treino (&le; dez/2024): 37.524; Teste holdout (&ge; jan/2025): 4.754 (prevalência y=1: 78,38%)</td>
                        <td style="text-align: center;"><strong>42.278 obs.</strong><br>(4.754 teste)</td>
                        <td><code>painel_veiculo_mes_longitudinal.parquet</code></td>
                    </tr>
                    <tr>
                        <td><strong>Abastecimentos</strong></td>
                        <td>Transação em posto</td>
                        <td style="text-align: center;">2019–2022</td>
                        <td>34.311.319 litros; R$ 153.488.476,96; 12.291 veículos; 13.936 anomalias Isolation Forest (1,39%). Sem sobreposição temporal com teste 2025–2026</td>
                        <td style="text-align: center;"><strong>1.000.000 reg.</strong></td>
                        <td><code>abastecimentos_kpis.json</code></td>
                    </tr>
                    <tr>
                        <td><strong>Otimização MILP (Instância S0)</strong></td>
                        <td>Par veículo-mês (i, t)</td>
                        <td style="text-align: center;">36 meses (simulado)</td>
                        <td>2.000 veículos sorteados sem reposição (seed 42) dentre 7.580 com histórico de OSs (26,4%); 72.000 variáveis binárias; economia contrafactual simulada 13,66% (R$ 6,99M)</td>
                        <td style="text-align: center;"><strong>2.000 veíc.</strong><br>(72.000 vars)</td>
                        <td><code>relatorio_otimizacao_milp.json</code></td>
                    </tr>
                </tbody>
            </table>
        <div class="fonte-tabela">Fonte: Elaborado pelo autor a partir dos artefatos auditados v6.0 da SEA/SC (2026).</div>

        <div class="box-destaque" style="margin: 12px 0;">
            <strong>Estrutura Contábil do Dispêndio Auditado e Ponte Exata entre Orçado, Aprovado e Liquidado (Resíduo R$ 0,00):</strong><br>
            Para assegurar total transparência contábil e evitar qualquer conflito terminológico entre <em>valor aprovado</em> (universo completo das 77.867 OSs) e <em>valor efetivamente liquidado/faturado</em> (subconjunto <code>COBRADAS</code>), decompõe-se o fluxo financeiro completo sobre <code>os_consolidadas_processadas.parquet</code>:
            <ul style="margin: 4px 0 0 16px; padding: 0;">
                <li><strong>1. Valor Orçado Bruto Inicial (77.867 OSs / 350.737 itens): R$ 198.806.964,49 (100,00%).</strong> Montante demandado pelas oficinas credenciadas antes da intervenção fiscalizadora da SEA/SC.</li>
                <li><strong>2. Glosas Técnicas e Retenções da Fiscalização Vigente: R$ 60.047.310,67 (30,20%).</strong> Valor orçado retido ou glosado pelos fiscais da SEA/SC por sobrepreço, desconformidade com tabelas de tempo-padrão (Audatex/Sintec) ou orçamentação indevida.</li>
                <li><strong>3. Total Aprovado Consolidado (77.867 OSs / 350.737 itens): R$ 138.759.653,82 (69,80%).</strong> Composição: R$ 94.647.192,74 em peças (68,21%) + R$ 44.112.461,08 em mão de obra (31,79%). Esse total aprovado subdivide-se integralmente em duas parcelas mutuamente exclusivas:
                    <br>&nbsp;&nbsp;&bull; <strong>3a. Dispêndio Efetivamente Liquidado / Faturado (<code>COBRADAS</code> — 60.114 OSs / 267.358 itens): R$ 131.506.578,94 (94,77% do aprovado).</strong> Reserva-se o termo <em>liquidado/faturado</em> estritamente a este universo, que serve de base para o painel longitudinal de aprendizado de máquina e o grafo bipartido.
                    <br>&nbsp;&nbsp;&bull; <strong>3b. Saldo Aprovado em OSs Não Cobradas (17.753 OSs / 83.379 itens): R$ 7.253.074,88 (5,23% do aprovado).</strong> Corresponde a ordens que receberam registro de aprovação prévia ou parcial no sistema, mas não culminaram em faturamento como <code>COBRADAS</code>: <em>SUBSTITUÍDAS</em> (817 OSs; R$ 2.516.480,68), <em>CANCELADAS</em> (2.151 OSs; R$ 2.043.749,33), <em>REPROVADAS</em> (11.507 OSs; R$ 1.591.517,45), <em>BLOQUEADAS</em> (2.104 OSs; R$ 828.830,89), <em>APROVADAS E NÃO INICIADAS</em> (205 OSs; R$ 155.175,18), <em>NÃO ENVIADAS AO CLIENTE</em> (865 OSs; R$ 76.512,44), <em>CONCLUÍDAS E NÃO COBRADAS</em> (20 OSs; R$ 23.922,26) e demais estados em trânsito (<em>APROVADAS PARCIALMENTE</em>, <em>INICIADAS</em> e <em>EM REVISÃO</em>: 84 OSs; R$ 16.887,00).
                </li>
            </ul>
            <em>Fechamento Contábil Exato:</em> <strong>R$ 198.806.964,49 (orçado) = R$ 60.047.310,67 (glosas) + R$ 138.759.653,82 (aprovado)</strong>, e <strong>R$ 138.759.653,82 (aprovado) = R$ 131.506.578,94 (COBRADAS / liquidado) + R$ 7.253.074,88 (não cobradas)</strong> (resíduo = R$ 0,00).
        </div>

        {render_figura_inline(1)}

        <div id="secao-3-2">
        <h2>3.3 Distribuição Temporal, Integridade dos Registros e Controle de Vazamento</h2>
        </div>
        <p>
            A distribuição temporal das despesas revela estabilidade ao longo do período observado, com picos orçamentários sazonais nos fechamentos de exercício financeiro:
        </p>

        {render_figura_inline(3)}

        <p>
            A integridade dos registros de telemetria e hodômetro passou por auditoria forense detalhada para identificar inconsistências cadastrais e regressões de quilometragem:
        </p>

        {render_figura_inline(4)}

        <p>
            Para reduzir o risco de vazamento temporal (<em>data leakage</em>), foi empregado o protocolo de <strong>Validação Temporal com Janela Expansiva (<em>Expanding-Window</em> / <em>Rolling-Origin</em>) em 5 dobras sequenciais com embargo de 30 dias</strong>, sem embaralhamento aleatório.
        </p>

        <div id="secao-3-3">
        <h3>3.4 Protocolo de Validação Temporal em 5 Dobras Sequenciais (Expanding-Window com Embargo de 30 Dias)</h3>
        </div>
        <p>
            Para avaliar a estabilidade preditiva no protocolo temporal fora da amostra ao longo de diferentes ciclos orçamentários, executou-se a matriz de validação temporal com embargo de 30 dias entre o término da janela de treino e o início da janela de teste. A Tabela a seguir consolida os parâmetros de partição e o desempenho empírico por dobra temporal:
        </p>

        {tabela_validacao_temporal_html}

        {render_figura_inline(18)}

        <div class="box-destaque" style="background: #f8fafc; border-left: 4px solid #0284c7; padding: 10px 14px; margin-bottom: 14px;">
            <strong style="color: #0369a1; font-size: 9pt;">Definição Formal do Alvo, Validação Temporal e Mitigação de Vazamento:</strong>
            <p style="font-size: 8.5pt; color: #334155; margin: 4px 0 6px 0; text-align: justify;">
                <em>Definição Inequívoca da Unidade, do Horizonte (t+1) e do Rótulo Positivo (y = 1):</em> A modelagem supervisionada opera sobre o painel longitudinal de <strong>42.278 observações veículo-mês ativas (i, t)</strong> derivado das 60.114 OSs liquidadas (<em>COBRADAS</em>). Para cada veículo <em>i</em> no mês ativo <em>t</em>, o horizonte <em>t+1</em> corresponde ao <strong>próximo mês ativo subsequente de manutenção daquele veículo</strong> (excluindo o último mês observado de cada veículo por ausência de desfecho futuro). Esclarece-se explicitamente que, por indexar meses <em>ativos</em> com registro em oficina, o salto de <em>t</em> para <em>t+1</em> pode exceder um mês-calendário consecutivo sempre que o veículo atravessar intervalos sem abertura de OS; logo, o modelo estima a probabilidade de que a <em>próxima visita mensal do veículo à oficina</em> envolva demanda corretiva (e seu custo aprovado associado), e não necessariamente falha no mês-calendário imediatamente seguinte. A variável-alvo de classificação é definida formalmente por <strong>y<sub>i,t+1</sub> = 1</strong> quando o veículo <em>i</em> registra ao menos uma ordem de serviço <strong>corretiva</strong> em <em>t+1</em> (evento previsto: ocorrência de manutenção corretiva), e <strong>y<sub>i,t+1</sub> = 0</strong> caso contrário (apenas preventiva/outros serviços sem corretiva). A prevalência da classe positiva (<em>y = 1</em>) é de <strong>83,78%</strong> no painel completo (35.421 de 42.278) e de <strong>78,38%</strong> na partição de teste fora do tempo (3.726 de 4.754), valor que constitui exatamente a linha de base teórica do classificador aleatório na métrica PR-AUC (0,7838; enquanto o ROC-AUC mantém linha de base 0,5000). A variável-alvo de regressão corresponde ao custo total aprovado (R$) do veículo <em>i</em> em <em>t+1</em>. Na arquitetura conceitual, a probabilidade estimada <em>P(y<sub>i,t+1</sub> = 1)</em> alimenta o módulo de priorização de risco; contudo, na instância experimental S0 do Capítulo 9 (<code>08_otimizacao_milp.py</code>), o solver foi avaliado sob instância paramétrica semissintética para isolar o desempenho da otimização (conforme registrado em <code>desvios_do_protocolo.md</code>).
            </p>
            <p style="font-size: 8.5pt; color: #334155; margin: 4px 0 6px 0; text-align: justify;">
                <em>Separação dos Protocolos Experimentais de Validação Temporal (Protocolo A vs Protocolo B):</em>
                <br>&bull; <strong>Protocolo A — Validação Temporal em Janela Expansiva (Expanding-Window, 5 Dobras Sequenciais em Nível de OS):</strong> Opera em nível de registros temporais individuais de OS (sem agregação mensal veículo-mês) ao longo de 2020–2026 com embargo de 30 dias entre treino e teste (na Dobra 5: treino 2020-10 a 2024-12 com 45.145 OSs, embargo em jan/2025 e teste em fev/2025–fev/2026 com <strong>5.681 OSs</strong>), reportando média temporal de <strong>PR-AUC = 0,8941 &plusmn; 0,0089</strong>, <strong>ROC-AUC = 0,7544 &plusmn; 0,0281</strong>, <strong>Brier = 0,1378 &plusmn; 0,0025</strong> e MAE = R$ 2.273,16 &plusmn; R$ 35,15 (<code>relatorios/validacao_cruzada_temporal_5dobras.json</code>).
                <br>&bull; <strong>Protocolo B — Holdout Temporal Out-of-Time Intocado em Painel Veículo-Mês (Script 04):</strong> Opera sobre o painel agregado veículo-mês ativo (42.278 observações), com treino estrito até dez/2024 (<strong>37.524 observações veículo-mês</strong>) e avaliação em conjunto de teste fora do tempo de jan/2025 em diante (<strong>4.754 observações veículo-mês de 2.272 veículos únicos</strong> — tamanho distinto das 5.681 OSs da Dobra 5 do Protocolo A justamente pela agregação mensal e pelo corte sem janela de embargo em jan/2025). Todos os hiperparâmetros dos classificadores e regressores foram <strong>fixados a priori</strong> no código (sem busca de hiperparâmetros nem calibração isotônica ajustada sobre o conjunto de teste, preservando o holdout intocado). Reporta <strong>PR-AUC = 0,9510</strong>, <strong>ROC-AUC = 0,8737</strong> [IC 95% observação: 0,8613–0,8871 | <strong>IC 95% conglomerado por veículo: 0,8585–0,8891</strong>], F1 = 0,9111 (precisão 88,19%, sensibilidade 94,23%, especificidade 54,28% no limiar 0,50), Brier = 0,1046, ECE = 0,0189 e MAE = R$ 2.223,84 [IC 95% observação: 2.135,07–2.307,34 | <strong>IC 95% conglomerado por veículo: 2.120,90–2.324,71</strong>] (<code>relatorio_modelagem_preditiva.json</code>). A proximidade entre os intervalos por observação e por conglomerado (<em>veiculo_id</em>, 1.000 reamostragens) fornece evidência de robustez nesse procedimento específico — e não prova universal de ausência de efeito da dependência longitudinal intraveículo —, razão pela qual todas as inferências desta dissertação explicitam a unidade amostral adotada (observação veículo-mês ou conglomerado de veículo).
            </p>
            <p style="font-size: 8.5pt; color: #334155; margin: 0; text-align: justify;">
                <em>Regras de Disponibilidade Temporal e Bloqueio de Vazamento:</em> (1) <strong>Corte Temporal (T<sub>corte</sub>):</strong> todas as variáveis de defasagem (<em>lags</em> de custo, contagem de corretivas anteriores, hodômetro acumulado e atributos patrimoniais) utilizam exclusivamente registros anteriores a T<sub>corte</sub>; (2) <strong>Embargo de 30 dias (Protocolo A):</strong> suprime OSs em aberto na fronteira temporal; (3) <strong>Alvo Out-of-Time (t+1):</strong> todos os rótulos referem-se estritamente ao período subsequente.
            </p>
        </div>

        <div id="secao-3-4">
        <h3>3.5 Protocolo de Pseudonimização Criptográfica e Conformidade com a LGPD</h3>
        </div>
        <div class="box-destaque">
            <strong>Pseudonimização Criptográfica sob Custódia Institucional (Lei nº 13.709/2018, art. 13, &sect; 4º):</strong>
            <p style="margin: 4px 0 0 0;">
                Em conformidade com a Lei Geral de Proteção de Dados (LGPD), distingue-se tecnicamente <strong>pseudonimização</strong> de <em>anonimização irreversível</em>: como os identificadores unívocos de veículos (placas e tombamentos), condutores e estabelecimentos credenciados foram transformados por função determinística com chave secreta (<strong>HMAC-SHA256</strong>, exibindo-se mascaramentos como <code>AAA****</code> / <code>VEIC_***</code>) e a associação original permanece passível de restabelecimento mediante informação adicional mantida sob controle exclusivo da SEA/SC, o tratamento aplicado configura tecnicamente <strong>pseudonimização criptográfica</strong> (art. 13, &sect; 4º da LGPD), e não anonimização irreversível.
            </p>
            <p style="margin: 4px 0 0 0;">
                <em>Diferenciação Metodológica e Governança:</em> Esta política de pseudonimização aplica-se com exclusividade ao documento acadêmico de dissertação e publicações científicas abertas. No âmbito restrito da gestão administrativa da SEA/SC, os registros operacionais originais permanecem sob custódia institucional para conferência documental e instrução de processos administrativos, sem exposição em repositório público.
            </p>
        </div>

        <div id="secao-3-5">
        <h3>3.6 Plano de Auditoria Metodológica e Resolução dos Critérios de Rigor Científico</h3>
        </div>
        <p>
            Para consolidar o rigor metodológico, a rastreabilidade computacional dos artefatos processados (Modo 1) e a transparência analítica, com os critérios de avaliação operacionalizados antes dos testes e documentados em protocolo interno versionado (sem registro público externo), implementou-se o protocolo sistemático de auditoria estruturado em oito pilares prioritários:
        </p>

        <div class="titulo-tabela">Tabela – Plano de Auditoria Metodológica e Resolução dos Oito Critérios de Rigor Científico</div>
        <table>
                    <th style="width: 14%; text-align: center;">Prioridade</th>
                    <th style="width: 30%;">Diagnóstico e Evidência Auditada</th>
                    <th style="width: 34%;">Ação Metodológica e Resolução no Código</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Item 1, Reconciliação dos Dados</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-critico">CRÍTICA</span></td>
                    <td>Divergências anteriores entre contagens de registros de itens, ordens de serviço (OSs) e veículos.</td>
                    <td>Reconciliação inequívoca: 350.737 registros de itens brutos (peças e mão de obra); 77.867 OSs únicas consolidadas; 60.114 OSs faturadas (COBRADAS); 5.914 veículos no painel longitudinal (42.278 instâncias veículo-mês).</td>
                </tr>
                <tr>
                    <td><strong>Item 2, Métricas de ML</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-critico">CRÍTICA</span></td>
                    <td>Descompasso entre tabelas de texto e gráficos preliminares quanto a PR-AUC, ROC-AUC e Brier.</td>
                    <td>Uniformização estrita baseada exclusivamente na saída experimental out-of-sample: HistGB com PR-AUC = 0,9510, ROC-AUC = 0,8737 [0,8613; 0,8871], F1 = 0,9111, Brier = 0,1046, ECE = 0,0189 e MAE = R$ 2.223,84 [2.135,07; 2.307,34].</td>
                </tr>
                <tr>
                    <td><strong>Item 3, Validação Temporal</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-critico">CRÍTICA</span></td>
                    <td>Necessidade de comprovar execução sequencial sem vazamento de dados futuros (<em>leakage</em>).</td>
                    <td>Execução formal de 5 dobras sequenciais (<em>Expanding-Window</em> com purga/embargo de 30 dias) no Protocolo A e holdout temporal intocado (4.754 observações veículo-mês, prevalência positiva corretiva de 78,38% no teste) no Protocolo B, com bootstrap por observação e por conglomerado de veículo.</td>
                </tr>
                <tr>
                    <td><strong>Item 4, Formulação MILP e Restrições</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-critico">CRÍTICA</span></td>
                    <td>Incompatibilidade matemática entre limites primais/duais e justificativa da política BL4.</td>
                    <td>Harmonização do solver HiGHS com Primal e Dual Bound = R$ 44.190.036,47 (MIP Gap 0,0000%, instância S0). Demonstração de que a heurística gananciosa sem restrição mandatória viola 34,53% das revisões obrigatórias (omissão de 2.072 das 6.000 revisões no horizonte T=36, operando fora da região viável).</td>
                </tr>
                <tr>
                    <td><strong>Item 5, Projeções Econômicas e Glosas</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-alerta">ALTA</span></td>
                    <td>Uso inadequado de termos como economia "comprovada" ou "realizada" em modelos de previsão e glosas.</td>
                    <td>Separação metodológica estrita: o montante de R$ 60,05M corresponde ao valor histórico de glosas técnicas registrado/retido pela fiscalização vigente da SEA/SC nos dados empíricos (2020–2026), representando despesas preventivamente não liquidadas por desconformidade técnica/tabelar, sem equivaler a economia de caixa livre realizada; já a redução simulada da instância S0 (13,66% / R$ 6,99M em 2.000 veículos em 36 meses) é tratada estritamente como resultado contrafactual em instância semissintética, separada de quaisquer exercícios exploratórios.</td>
                </tr>
                <tr>
                    <td><strong>Item 6, Grafos e XAI</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-alerta">ALTA</span></td>
                    <td>Interpretação de agrupamentos densos de rede como acusação preliminar de conluio ou fraude.</td>
                    <td>Inclusão de ressalva epistemológica: nós densos refletem proximidade física ou especialização mecânica legítima; montante de R$ 4,18M catalogado como amostragem prioritária para auditoria, e não irregularidade contábil.</td>
                </tr>
                <tr>
                    <td><strong>Item 7, Discussão e Conclusão</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-alerta">ALTA</span></td>
                    <td>Risco de confirmação artificial de hipóteses científicas preliminares (vício de <em>HARKing</em>).</td>
                    <td>Decisões pelo critério duplo pré-registrado: {TR.frase_resumo_hipoteses()}</td>
                </tr>
                <tr>
                    <td><strong>Item 8, Reprodutibilidade</strong></td>
                    <td style="text-align: center;"><span class="badge-status badge-critico">CRÍTICA</span></td>
                    <td>Dificuldade de auditabilidade externa e rastreabilidade entre texto, tabelas, código e CSVs.</td>
                    <td>Criação da Matriz de Rastreabilidade Científica Integral, fixação de sementes determinísticas (seed=42), script master unificado (<code>executar_todos_os_scripts.py</code>) e hashes SHA-256 das bases de dados brutos.</td>
                </tr>
            </tbody>
        </table>

        <div id="secao-3-6">
        <h3>3.7 Escopo da Reprodutibilidade Computacional e Disponibilização de Artefatos</h3>
        </div>
        <p>
            Para manter rigor e transparência quanto ao que um leitor externo consegue efetivamente reproduzir de forma autônoma, distinguem-se três níveis de acesso e verificabilidade dos artefatos disponibilizados no repositório público <a href="https://github.com/Edujonker/public-fleet-prescriptive-analytics" target="_blank" style="color: #0284c7; font-weight: bold; text-decoration: underline;">github.com/Edujonker/public-fleet-prescriptive-analytics</a>:
        </p>
        <div class="titulo-tabela">Tabela – Escopo da Reprodutibilidade Computacional e Níveis de Acesso aos Artefatos</div>
        <table style="font-size: 10pt;">
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 24%;">Camada de Artefatos</th>
                    <th style="width: 20%; text-align: center;">Acesso Externo</th>
                    <th style="width: 56%;">O que um Leitor Externo Consegue Reproduzir / Verificar</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Código-fonte, testes e benchmark sintético (Base B)</strong></td>
                    <td style="text-align: center; color: #166534; font-weight: bold;">Público e Executável</td>
                    <td>Execução autônoma dos scripts Python, da suíte automatizada <code>pytest</code> (20/20 testes de invariantes) e do teste de portabilidade computacional em benchmark sintético (Base B, semente 42).</td>
                </tr>
                <tr>
                    <td><strong>Microdados administrativos da SEA/SC (2020–2026)</strong></td>
                    <td style="text-align: center; color: #92400e; font-weight: bold;">Restrito (LGPD / SEA)</td>
                    <td>Os CSVs brutos de manutenção, patrimônio e abastecimento não são publicados por restrição institucional e LGPD (Lei nº 13.709/2018); a reexecução integral do pipeline sobre os dados reais requer autorização de acesso, mas os esquemas, hashes SHA-256, métricas agregadas e logs de saída estão publicados.</td>
                </tr>
                <tr>
                    <td><strong>Revisão Sistemática (PBS) e cenários exploratórios</strong></td>
                    <td style="text-align: center; color: #475569; font-weight: bold;">Documentado com Pendências</td>
                    <td>O script <code>scripts/rsl_prisma.py</code> e as planilhas de extração estão versionados, com duas pendências expressamente declaradas na Seção 2.3: consultas originais da Scopus/IEEE não arquivadas no ato da exportação e dupla conferência humana ainda pendente (0/245 em <code>09_validacao_avaliador.csv</code>). Ilustrações exploratórias sem artefato reproduzível (como a Figura 70 e demais gráficos exploratórios complementares do Apêndice D) são sinalizadas como ilustrativas; já as Figuras 14 e 93 foram regeneradas a partir dos artefatos auditados do pipeline (<code>relatorio_otimizacao_milp.json</code> e <code>os_consolidadas_processadas.parquet</code>).</td>
                </tr>
            </tbody>
        </table>
        <p style="font-size: 10pt; color: #475569;">
            <em>Distinção entre rastreabilidade e reprodução independente:</em> A tabela acima, os scripts e a Tabela Única (Seção 3.8) asseguram <strong>cálculo rastreável no pipeline</strong> sobre os artefatos processados (Modo 1), o que <strong>não equivale a reprodução independente completa por terceiros</strong> a partir dos dados administrativos brutos da SEA/SC (os quais exigem autorização institucional sob a LGPD). A matriz detalhada de caminhos de scripts, hashes SHA-256 e logs multiplataforma encontra-se no <strong>Apêndice C</strong>.
        </p>

        <!-- SEÇÃO 3.7: TABELA ÚNICA DE RESULTADOS OFICIAIS -->
        <div id="secao-3-7">
        <h3>3.8 Tabela Única de Resultados Oficiais e Evidências Experimentais Auditadas</h3>
        </div>
        <p>
            Em cumprimento às diretrizes de integridade, auditabilidade e reprodutibilidade científica, a Tabela a seguir consolida <strong>todas as 56 métricas e indicadores quantitativos oficiais integralmente calculados a partir dos artefatos do pipeline</strong> (excluídas as antigas linhas ilustrativas sem cálculo reproduzível). Para cada indicador, discriminam-se a categoria temática, a métrica formal, o valor auditado com seus respectivos intervalos de confiança ou escopo de incerteza, o algoritmo matemático responsável pelo processamento e o arquivo de saída auditável de origem (os critérios das hipóteses P1 e H1–H4 foram fixados em protocolo interno versionado em Git em <code>dissertacao_frotas/scripts/hipoteses_oficiais.py</code> e <code>certificado_reprodutibilidade_cientifica.json</code>, sem registro público externo tipo OSF):
        </p>

        {TR.tabela_unica()}

        <!-- SEÇÃO 3.9: ESCOPO EFETIVO DOS ESTUDOS ABLATIVOS EXECUTADOS -->
        <div id="secao-3-8">
        <h3>3.9 Escopo Efetivo dos Estudos Ablativos Executados (Fontes de Dados e Comparação MILP × Heurística)</h3>
        </div>
        <p>
            Para isolar a contribuição marginal das fontes de dados e da otimização matemática exata sob critério auditável, os estudos ablativos efetivamente executados no pipeline v6.0 compreendem duas comparações controladas: (i) a <strong>ablação de fontes de dados</strong> na Seção 6.3, confrontando modelos treinados apenas com histórico de manutenção (<em>M</em>) frente à integração com cadastro patrimonial (<em>M+P</em>); e (ii) o <strong>confronto entre otimização exata (MILP) e heurística gulosa viável</strong> sob as mesmas restrições na Seção 9.1, que quantifica quanto da redução contrafactual simulada na instância S0 decorre especificamente do solver exato (diferença de R$ 848,32 / 0,002%). Um desenho ablativo multinível mais amplo (<em>E0–E5</em>) aventado em rascunhos preliminares não possui implementação nem artefato reproduzível no pipeline atual e, por rigor metodológico, não integra os experimentos nem as conclusões desta dissertação.
        </p>

        <h2>3.10 ESTRATIFICAÇÃO DOS CUSTOS DE ABASTECIMENTO POR CATEGORIA VEICULAR E SECRETARIA</h2>
        <p>
            Em complemento aos dispêndios de manutenção mecânica, a pesquisa realizou a ingestão integral da base de <strong>1.000.000 de abastecimentos de combustível (2019 a 2022)</strong> fornecida pelo Estado de Santa Catarina, totalizando <strong>R$ 153.488.476,96</strong> e <strong>34.311.319 litros</strong> distribuídos em 12.291 veículos públicos ativos.
        </p>

        {render_figura_inline(101)}

        <p>
            Conforme demonstrado na Figura 101, os <strong>automóveis e viaturas leves de patrulhamento</strong> absorveram R$ 101,77 milhões (66,3% do total e 22,43 milhões de litros em 697.419 transações), seguidos pelas <strong>camionetes e pickups</strong> com R$ 22,32 milhões (14,5% e 5,12 milhões de litros). Sob a perspectiva institucional, a <strong>Polícia Militar de Santa Catarina (PMSC)</strong> lidera o consumo com R$ 78,67 milhões (51,25% de todo o combustível da frota estadual, em 571.268 transações), seguida pela <strong>Secretaria de Estado da Administração Prisional e Socioeducativa (SAP)</strong> com R$ 14,25 milhões (9,28%) e pela <strong>Polícia Civil (PCSC)</strong> com R$ 4,54 milhões. A integração analítica dessas duas dimensões (Combustível + Manutenção) permite quantificar o Custo Total de Propriedade (TCO) real da frota pública, subsidiando políticas de renovação e desincorporação patrimonial.
        </p>

        <!-- CAPÍTULO 4 -->
        <div id="capitulo-4">
        <h1>4 DETECÇÃO NÃO SUPERVISIONADA DE ANOMALIAS E AUDITORIA FISCAL</h1>
        </div>
        <p>
            O algoritmo <em>Isolation Forest</em> (LIU; TING; ZHOU, 2008) isolou atipicidades multidimensionais no espaço contínuo composto por custo aprovado, valor orçado, duração de reparo, quilometragem, idade veicular e quantidade de itens. Com parâmetro de contaminação calibrado em &nu; = 0,0085 (0,85%) sobre o universo de <strong>77.867 Ordens de Serviço consolidadas</strong>, foram isoladas <strong>662 ordens de serviço anômalas</strong> (com índice de similaridade de Jaccard multissemente certificado em 0,8055), que concentraram R$ 17,10 milhões em orçamentos cotados pelas oficinas e R$ 16,58 milhões em dispêndio aprovado. Frente à massa total de <strong>350.737 itens de manutenção</strong>, essas 662 ordens atípicas englobam exatamente <strong>12.508 itens vinculados</strong> (3,57% do total de itens). Sob o prisma do rigor epistemológico e da governança pública, ressalta-se enfaticamente que o <em>Isolation Forest</em> detecta atipicidades estatísticas multivariadas no espaço contínuo de custo, downtime, hodômetro e idade veicular, funcionando como instrumento analítico de triagem prioritária para auditoria humana e perícia técnica, não constituindo, por si só, comprovação documental ou jurídica autônoma de superfaturamento, conluio ou dolo.
        </p>

        {render_figura_inline(5)}
        {render_figura_inline(6)}

        <div class="titulo-tabela">Tabela – Concentração de Dispêndios, Glosas e Tempo de Imobilização por Órgão Estadual</div>
        <table>
            <thead>
                <tr>
                    <th>Órgão Governamental</th>
                    <th style="text-align: center;">OSs Auditadas</th>
                    <th style="text-align: right;">Gasto Aprovado</th>
                    <th style="text-align: right;">Valor Orçado Inicial</th>
                    <th style="text-align: right;">Glosa Técnica (Economia)</th>
                    <th style="text-align: center;">Downtime Médio</th>
                </tr>
            </thead>
            <tbody>
                {tabela_orgaos_html}
            </tbody>
        </table>

        <h3>4.1 Calibração da Taxa de Contaminação e Estabilidade do Isolation Forest</h3>
        <p>
            A detecção de anomalias multidimensionais operou sobre um espaço vetorial composto pelo custo total aprovado, duração do serviço (dias imobilizados), quilometragem do hodômetro e idade do veículo. Para assegurar a robustez do particionamento estocástico, avaliou-se a estabilidade das árvores de isolamento sob múltiplos níveis de contaminação pré-fixada &nu; &isin; &#123;0,50%; 0,85%; 1,00%; 2,00%; 5,00%&#125; sobre o <strong>universo empírico consolidado (<em>N</em> = 77.867 OSs únicas)</strong> através do Índice de Similaridade de Jaccard médio em 50 reamostragens independentes (onde 0,50% = 390 OSs, 0,85% = 662 OSs [correspondendo a 12.508 itens vinculados], 1,00% = 779 OSs, 2,00% = 1.558 OSs e 5,00% = 3.894 OSs):
        </p>

        {tabela_iforest_html}

        {render_figura_inline(91)}

        <p>
            No confronto fiscal auditado em <code>relatorio_deteccao_anomalias.json</code>, observa-se uma divergência instrutiva entre o teste paramétrico e o não paramétrico: embora o teste <em>t</em> tenha acusado diferença estatística nas médias (<em>t</em> = 26,08; <em>p</em> = 1,94 &times; 10<sup>&minus;148</sup>), o teste não paramétrico unilateral de Mann-Whitney (que avalia se ordens reprovadas concentram escores mais baixos/mais atípicos) retornou <em>p</em> = 1,0000, levando o pipeline a registrar a validação de aderência às glosas como <strong>rejeitada</strong>. Essa divergência explica-se pela forte assimetria dos escores e pela direção empírica oposta à esperada: na Figura 06, a mediana dos escores das OSs reprovadas (&minus;0,3592) é ligeiramente <em>maior</em> (menos atípica) que a das OSs cobradas (&minus;0,3865), de modo que o teste <em>t</em> bilateral capta uma separação em sentido contrário sob não normalidade enquanto o teste unilateral de postos rejeita a hipótese de concentração na cauda anômala. Esse achado evidencia a <strong>ortogonalidade</strong> entre a conferência tabular de preços unitários da fiscalização vigente e a detecção multivariada não supervisionada: 84,3% das OSs atípicas não sofreram glosa prévia e constituem uma fila complementar de triagem para auditoria humana (hipótese exploratória E2, a ser testada de forma confirmatória em dados prospectivos).
        </p>

        <h2>4.2 DETECÇÃO MULTIDIMENSIONAL DE SINAIS ATÍPICOS EM ABASTECIMENTOS COM ISOLATION FOREST</h2>
        <p>
            Empregando o mesmo protocolo não supervisionado de detecção exploratória, treinou-se uma instância do algoritmo <em>Isolation Forest</em> (150 estimadores, taxa de contaminação pré-fixada &nu; = 0,015) sobre a base de 1.000.000 de abastecimentos (2019–2022). A matriz de atributos incluiu as variáveis contínuas de <strong>volume faturado (litros)</strong>, <strong>preço unitário (R$/L)</strong>, <strong>valor total do cupom (R$)</strong>, <strong>eficiência calculada (km/L)</strong> e <strong>quilometragem rodada entre abastecimentos</strong>.
        </p>

        {render_figura_inline(100)}

        <p>
            O modelo sinalizou <strong>13.936 transações estatisticamente atípicas (1,39%)</strong> para conferência documental humana. Conforme ilustrado na Figura 100, esses sinais concentram-se em dois padrões distributivos extremos — que representam <strong>hipóteses a investigar mediante verificação de cupons fiscais e cadastros</strong>, e não irregularidades comprovadas pelo algoritmo:
        </p>
        <p>
            1. <em>Valores Unitários Extremos (preço médio de R$ 52,33/L no subgrupo atípico vs. R$ 5,41/L na operação regular):</em> Padrão atípico que requer conferência dos registros originais para distinguir possíveis erros de digitação ou escala nos terminais, lançamentos agrupados ou divergências contratuais a apurar.<br>
            2. <em>Volumes Acima do Padrão Usual (média de 153,19 L no subgrupo atípico vs. 32,63 L no regime normal, incluindo registros acima de 90–150 L em veículos cadastrados como leves):</em> Sinal estatístico a investigar quanto a possíveis inconsistências de cadastro da categoria veicular, abastecimentos consolidados/tanques auxiliares ou desvios operacionais. Em alinhamento estrito com a declaração ética desta pesquisa, tais alertas servem exclusivamente para priorizar a conferência humana pela SEA/SC, não autorizando bloqueio ou trava automática de abastecimento sem validação prévia dos registros.
        </p>

        <!-- CAPÍTULO 5 -->
        <div id="capitulo-5">
        <h1>5 CLASSIFICAÇÃO NÃO LINEAR DE RISCO OPERACIONAL, ACURÁCIA E CALIBRAÇÃO (HIPÓTESE H2, COMPONENTE DE RISCO)</h1>
        </div>
        <p>
            A modelagem de risco operacional adota uma definição operacional única em toda a dissertação: estimar condicionalmente a probabilidade de <strong>ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina (<em>t+1</em>)</strong> para cada observação veículo-mês (classe positiva <em>y<sub>i,t+1</sub> = 1</em>), tarefa distinta da previsão de falha no próximo mês-calendário para toda a frota. Na partição de teste fora do tempo (<em>n</em> = 4.754 observações veículo-mês em 2025–2026), a prevalência da classe positiva corretiva é de <strong>78,38%</strong> (3.726 casos positivos contra 1.028 casos negativos sem corretiva, ou 21,62%), definindo a linha de base teórica do PR-AUC em 0,7838. As métricas avaliadas compreendem PR-AUC, ROC-AUC, F1-Score, Brier Score e Erro Esperado de Calibração (ECE - <em>Expected Calibration Error</em>).
        </p>
        <p>
            Para mitigar o risco de vazamento temporal (<em>data leakage</em>), a validação temporal complementar adotou o protocolo de <strong>Validação Temporal em Janela Expansiva (Expanding-Window Cross-Validation)</strong> em K = 5 dobras sequenciais cronológicas com embargo de 30 dias (Protocolo A), paralelamente ao holdout temporal fora do tempo em painel veículo-mês (Protocolo B). A dispersão amostral entre as dobras foi quantificada através do <strong>Erro Padrão da Média (Standard Error of the Mean - SEM)</strong>:
        </p>

        <div class="box-formula">
            <strong>Cálculo do Erro Padrão da Média (SEM) e Intervalo de Confiança de 95%:</strong><br>
            SEM = s / &radic;K = &radic;[ (1 / (K(K - 1))) &sum;_(k=1)^K (x_k - x&#772;)&sup2; ] &nbsp;|&nbsp; IC_95% = x&#772; &plusmn; t_(K-1; 0,025) &times; SEM
        </div>

        <p>
            A Tabela a seguir consolida o desempenho comparativo dos cinco classificadores investigados no holdout temporal (Protocolo B, <em>n</em> = 4.754, implementados em <em>scikit-learn</em> v. 1.9.1; PEDREGOSA et al., 2011), com intervalos de confiança de 95% estimados por <em>bootstrap</em>:
        </p>

        {tabela_classif_ml_html}

        <p>
            {TR.frase_classificacao()}
        </p>

        <h3>5.1 Comparação Pareada de Curvas ROC via Teste de DeLong</h3>
        <p>
            Para testar estatisticamente as diferenças pareadas de área sob a curva ROC entre o <em>HistGradientBoosting</em> e cada classificador concorrente, aplicou-se o teste não paramétrico de <strong>DeLong et al. (1988)</strong> sobre as matrizes de covariância das curvas ROC (o qual confirmou vantagem significativa sobre a Regressão Logística, mas ausência de evidência estatística de superioridade frente à <em>Random Forest</em>, com &Delta; = 0,0044, <em>p</em> = 0,069 e IC 95% contendo o zero):
        </p>
        {tabela_delong_html}
        <p>
            {TR.frase_bootstrap()}
        </p>

        {render_figura_inline(7)}
        {render_figura_inline(8)}
        {render_figura_inline(9)}

        <h3>5.2 Contextualização Operacional para Apoio à Decisão (Prevalência, Limiares, Custo de Erros e Benefício Líquido)</h3>
        <p>
            Como a prevalência da classe positiva corretiva no conjunto de teste fora do tempo (<em>n</em> = 4.754 observações veículo-mês; custo corretivo observado total de R$ 11,16 milhões) é elevada (<strong>78,38%</strong>), o valor absoluto de PR-AUC = 0,9510 deve ser interpretado em conjunto com a linha de base aleatória (0,7838, configurando ganho absoluto de <strong>+0,1672</strong> e ganho relativo de <strong>+21,34%</strong>) e com métricas diretamente ligadas à decisão operacional (<code>metricas_decisao_operacional_limiares.csv</code>). A Tabela abaixo detalha, para o <em>HistGradientBoosting</em>, a variação de precisão (PPV), sensibilidade (<em>recall</em>), especificidade (TNR), falsos negativos (FN) com seu custo corretivo observado e o benefício líquido (<em>Decision-Curve Analysis</em>: NB = TP/N &minus; (FP/N)&middot;[t/(1&minus;t)]) frente à estratégia de intervir em todos os veículos:
        </p>
        <div class="titulo-tabela">Tabela – Métricas de Decisão Operacional e Benefício Líquido por Limiar de Probabilidade (Holdout)</div>
        {tabela_decisao_limiares_html}
        <p style="font-size: 10pt; color: #334155;">
            Para cenários de orçamento ou capacidade restrita em que a gestão precisa ordenar uma fila finita de inspeções, a tabela seguinte sintetiza a precisão e a parcela do custo corretivo observado capturadas nos decis de maior risco previsto:
        </p>
        <div class="titulo-tabela">Tabela – Precisão e Captura de Custo Corretivo nas Faixas de Priorização Top-K (Holdout)</div>
        {tabela_decisao_topk_html}
        <div class="box-aviso" style="font-size: 8.3pt;">
            <strong>Separação entre Capacidade Preditiva no Holdout e Prontidão para Uso Operacional:</strong> O desempenho discriminatório fora do tempo (precisão de 88,19% no limiar 0,50 e de 96,11% no decil Top-20%, superando a prevalência de 78,38% em todos os limiares avaliados quanto ao benefício líquido) demonstra <em>capacidade de apoio à priorização</em>, mas <strong>não constitui recomendação de adoção automática nem prova de prontidão operacional imediata</strong>. Eventual implantação em rotina administrativa permanece condicionada à definição institucional dos limiares de corte, à ponderação explícita dos custos assimétricos de falsos positivos e falsos negativos (R$ 547,87 mil em FN no limiar 0,50 até R$ 2,73 milhões no limiar 0,90) e à validação prospectiva com gestores de frota.
        </div>

        <!-- CAPÍTULO 6 -->
        <div id="capitulo-6">
        <h1>6 REGRESSÃO NÃO LINEAR DE CUSTOS E CONFRONTO COM SVR-RBF (HIPÓTESE H2)</h1>
        </div>
        <p>
            A previsão do valor financeiro das ordens de serviço envolve variáveis heterogêneas com distribuição assimétrica e cauda pesada. Conforme exigência epistemológica do método científico, realizou-se a bateria diagnóstica de testes de normalidade e assimetria sobre o universo empírico:
        </p>
        {tabela_norm_stats_html}
        <p>
            O teste de <strong>Mann-Whitney U</strong> confirmou a disparidade estrutural entre manutenções corretivas (mediana R$ 135,00) e preventivas (mediana R$ 100,00) com Z = 39,95 (p &lt; 10^-15; tamanho de efeito r = 0,0675). O teste de <strong>Kruskal-Wallis</strong> ratificou diferenças altamente significantes entre famílias veiculares (H = 1.732,12; gl = 4; p &lt; 10^-15). Na modelagem de confiabilidade por Máxima Verossimilhança (MLE), a distribuição <strong>Weibull Biparamétrica</strong> obteve o melhor ajuste (AIC = 252.856,1) com parâmetro de forma <strong>k = 1,458</strong> (k &gt; 1 comprova aumento progressivo da taxa de falhas por desgaste mecânico e idade, refutando modelos exponenciais de taxa constante).
        </p>

        <h3>6.1 Benchmark Comparativo de Regressores e Erro Padrão do MAE</h3>
        <p>
            Avaliaram-se múltiplos regressores ensemble não lineares frente à mediana histórica de custos:
        </p>
        <p style="font-size: 8.5pt; color: #334155;">
            {TR.frase_regressao()}
        </p>

        {tabela_regressao_ml_html}

        {render_figura_inline(10)}

        <h3>6.2 Teste de Wilcoxon pareado dos erros absolutos</h3>
        <p>
            Para verificar se as diferenças de erro absoluto entre os modelos são sistemáticas, aplicou-se o teste de postos sinalizados de Wilcoxon pareado, com &alpha; = 0,05. A conclusão de cada linha é escrita a partir do p-valor:
        </p>

        {tabela_wilcoxon_html}

        <p>
            {TR.frase_h2_svr()}
        </p>

        <div id="secao-6-3">
        <h3>6.3 Estudo Ablativo Parcial (M vs. M+P) e Avaliação Epistemológica da Hipótese H1</h3>
        </div>
        <p>
            O estudo ablativo confrontou modelos treinados exclusivamente com a base transacional de ordens de serviço (<strong>M</strong>, 13 atributos) contra modelos integrados contendo variáveis do cadastro patrimonial (<strong>M+P</strong>, 15 atributos), avaliados sob o Protocolo B (holdout temporal out-of-time 2025–2026, <em>n</em> = 4.754 observações veículo-mês; <code>relatorio_ablacao_h1.json</code>). A base de abastecimentos (jan/2019–fev/2022) <strong>não foi incorporada ao experimento ablativo por ausência de sobreposição temporal com o ciclo de teste 2025–2026</strong>, de modo que os resultados abaixo isolam exclusivamente o efeito incremental do cadastro patrimonial sobre a base de manutenção:
        </p>

        {tabela_ablacao_html}

        {render_figura_inline(12)}

        <div class="box-aviso">
            <strong>Deliberação Epistemológica sobre a Hipótese H1 (Critério Duplo Pré-Registrado):</strong><br>
            A adição das variáveis patrimoniais (<em>M+P</em> vs. <em>M</em>, semente 42, <em>n</em> = 4.754 observações veículo-mês de 2.272 veículos únicos no holdout 2025–2026) reduziu o MAE de R$ 2.237,81 para R$ 2.223,84 (redução absoluta média de R$ 13,97, ganho médio relativo de <strong>+0,62% [IC 95% bootstrap pareado por observação: -0,26%; +1,52% | IC 95% por conglomerado de veículo: -0,61%; +1,75%]</strong>, Wilcoxon pareado bilateral por observação <em>p</em> = 1,87 &times; 10<sup>-8</sup> e <strong>Wilcoxon pareado bilateral agregado por veículo [<em>n</em> = 2.272]: <em>p</em> = 4,47 &times; 10<sup>-7</sup></strong>). Esclarece-se estatisticamente a coexistência entre o intervalo de confiança cruzando zero e o <em>p</em>-valor baixo, pois ambos estimam quantidades distintas sob distribuição de cauda pesada: o <strong>teste de postos sinalizados de Wilcoxon pareado</strong> (confirmado mesmo após agregar os erros médios por veículo para eliminar a dependência longitudinal intraveículo) avalia o deslocamento na distribuição/mediana das diferenças pareadas entre os erros absolutos (|e<sub>M</sub>| &minus; |e<sub>M+P</sub>|), detectando uma redução pequena, porém sistemática, na maioria das observações típicas; em contraste, o <strong>IC 95% por bootstrap pareado</strong> (tanto por observação quanto por conglomerado de veículo) avalia a incerteza do <em>ganho médio relativo do MAE</em>, estatística linear fortemente influenciada pela alta variância da cauda pesada dos reparos extremos — razão pela qual o intervalo cruza o zero e não permite afirmar ganho médio robusto, além de permanecer muito aquém do limiar de relevância prática pré-registrado de 15,0%. Na tarefa de classificação de risco corretivo, porém, o ROC-AUC subiu de 0,8642 para <strong>0,8737 (+0,0095 [IC 95% observação: +0,0045; +0,0146 | IC 95% conglomerado por veículo: +0,0045; +0,0145])</strong> e o PR-AUC passou de 0,9480 para <strong>0,9510 (+0,0030)</strong>. Aplicando o critério duplo definido antes da execução e documentado em protocolo interno versionado, <strong>a Hipótese H1 é formalmente classificada como PARCIALMENTE SUSTENTADA</strong> (atende o critério do anteprojeto em classificação — restrita à comparação M vs. M+P, pois o abastecimento não pôde ser testado por ausência de sobreposição temporal —, mas não atinge o limiar numérico de 15% nem estabilidade no ganho médio relativo do MAE na regressão de custos).
        </div>

        <div id="secao-6-4">
        <h3>6.4 Regressão Não Paramétrica de Passing-Bablok (1983) e Diagnóstico de Linearidade</h3>
        </div>
        <p>
            Para avaliar a concordância analítica entre valores preditos e reais sem incorrer nos vieses do método paramétrico de mínimos quadrados ordinários (OLS) frente a distribuições de cauda pesada e heterocedásticas, empregou-se a <strong>Regressão Não Paramétrica de Passing &amp; Bablok (1983)</strong> com estimação de intervalos de confiança de 95% via variância do escore de Kendall e teste CUSUM de linearidade:
        </p>

        {tabela_passing_bablok_html}

        {render_figura_inline(11)}

        <p style="font-size: 8.5pt; color: #334155; margin-bottom: 12px;">
            <em>Interpretação e Implicações Metodológicas:</em> Conforme reportado na tabela acima (<code>relatorio_modelagem_preditiva.json</code>), a regressão não paramétrica de Passing-Bablok entre o custo previsto pelo <em>HistGradientBoosting</em> e o custo real observado no holdout apresentou inclinação <strong>&beta; = 0,2629</strong> (&lt; 1,0) e intercepto <strong>&alpha; = R$ 1.991,42</strong> (&gt; 0). Esse padrão caracteriza compressão sistemática em direção à média condicional: o regressor tende a superestimar manutenções de baixo valor e a subestimar reparos extremos de cauda pesada — o que reforça a inadequação de pressupostos gaussianos (OLS) e justifica o uso complementar da mediana (L1) para ordens individuais e de modelos intervalares/quantílicos para gestão de risco orçamentário.
        </p>

        <!-- CAPÍTULO 7 -->
        <div id="capitulo-7">
        <h1>7 MODELAGEM TEMPORAL, DECOMPOSIÇÃO E PREVISÃO DE DEMANDA</h1>
        </div>
        <p>
            Como análise descritiva complementar da série mensal agregada de dispêndios (57 meses, jan/2021 a set/2025, registrada em <code>relatorios/prophet_forecast_results.json</code>), aplicou-se o modelo aditivo <em>Prophet</em> (TAYLOR; LETHAM, 2018), obtendo em validação cruzada temporal <strong>MAE = R$ 694.764,29</strong>, <strong>RMSE = R$ 814.889,05</strong> e <strong>sMAPE = 26,97%</strong>. Os gráficos de decomposição estrutural e de comparação ETS/SARIMA (Figuras 19 e 20) têm caráter estritamente <strong>exploratório-descritivo</strong> da sazonalidade mensal, sem sustentar inferências normativas nem metas orçamentárias diretas.
        </p>

        {render_figura_inline(19)}
        {render_figura_inline(20)}

        <h2>7.1 ANÁLISE EXPLORATÓRIA TEMPORAL DE ABASTECIMENTOS COM FACEBOOK PROPHET</h2>
        <p>
            Em caráter exploratório complementar, a decomposição <em>Prophet</em> foi aplicada visualmente à série diária histórica de abastecimentos (2019 a 2022) para inspecionar padrões de tendência e sazonalidade semanal/anual (Figuras 98 e 99). Por tratar-se de exercício descritivo sobre recorte temporal encerrado em 2022 (sem sobreposição com o holdout preditivo 2025–2026), os gráficos abaixo não são empregados para sustentar hipóteses ou projeções orçamentárias futuras.
        </p>

        {render_figura_inline(98)}

        {render_figura_inline(99)}

        <!-- CAPÍTULO 8 -->
        <div id="capitulo-8">
        <h1>8 INTELIGÊNCIA ARTIFICIAL EXPLICÁVEL (XAI), TRIANGULAÇÃO E CONFIABILIDADE (HIPÓTESE H4)</h1>
        </div>
        <p>
            A explicabilidade dos modelos preditivos foi avaliada exclusivamente sob <strong>métricas computacionais</strong>, confrontando valores de Shapley (<em>SHAP TreeExplainer</em>; LUNDBERG; LEE, 2017; LUNDBERG et al., 2020) e aproximações locais lineares interpretáveis (<em>LIME</em>; RIBEIRO; SINGH; GUESTRIN, 2016). Nos testes realizados, observou-se <strong>índice de similaridade de Jaccard Top-5 de 42,86%</strong> e <strong>coeficiente de correlação de postos de Spearman &rho; = 0,4481</strong> entre os rankings atribuídos por SHAP e LIME, enquanto o LIME registrou baixa fidelidade local (<em>R</em><sup>2</sup> = 0,243, abaixo do limiar de 0,50). Em decorrência dessa divergência e da baixa fidelidade local do LIME, a <strong>Hipótese H4 NÃO FOI SUSTENTADA sob o critério fixado (&gt; 85% de concordância)</strong>.
        </p>
        <p>
            <em>Delimitação Epistemológica dos Testes de XAI:</em> Ressalva-se que Jaccard, Spearman, fidelidade local e estabilidade avaliam propriedades computacionais distintas entre explicadores pós-hoc; <strong>a concordância entre algoritmos não equivale à correção substantiva da explicação nem demonstra, por si só, auditabilidade efetiva ou utilidade decisória para gestores e auditores humanos</strong>. Os achados deste capítulo restringem-se, portanto, ao desempenho computacional de SHAP e LIME nas instâncias avaliadas, evidenciando que explicadores pós-hoc não são intercambiáveis; a aferição de utilidade prática para auditoria pública demanda estudo controlado com gestores e auditores, registrado como trabalho futuro.
        </p>

        {render_figura_inline(13)}
        {render_figura_inline(17)}

        <!-- CAPÍTULO 9 -->
        <div id="capitulo-9">
        <h1>9 OTIMIZAÇÃO PRESCRITIVA (MILP), PROTOCOLO CENÁRIO S0 E DECISÃO SOB RESTRIÇÕES (HIPÓTESE H3)</h1>
        </div>
        <p>
            A formulação canônica de Programação Linear Inteira Mista (MILP) converte probabilidades de falha calibradas e custos previstos por aprendizado de máquina em decisões ótimas de intervenção binária:
        </p>

        <div class="box-formula">
            <strong>Formulação Canônica Corrigida do Modelo Prescritivo MILP:</strong><br>
            min &sum;_(t=1)^T &sum;_(i=1)^N [ &alpha; &middot; c_it x_it + &beta; &middot; r_it (1 - x_it) ]<br>
            Sujeito a: &sum;_(i=1)^N c_it x_it &le; B_t &nbsp;|&nbsp; &sum;_(i=1)^N h_it x_it &le; H_t &nbsp;|&nbsp; x_it &ge; m_it &nbsp;|&nbsp; x_it &isin; &#123;0, 1&#125;
        </div>
        <p style="font-size: 8pt; color: #475569; margin-top: -6px;">
            <em>Nota Técnica de Correção Metodológica:</em> A literatura preliminar continha formulação defeituosa em que a penalidade de risco multiplicava a variável de decisão de manutenção (&beta; &middot; r_it x_it), o que gerava penalização pela execução do reparo e colapsava a solução para a inação trivial (x_it = 0). O modelo canônico acima associa corretamente a penalidade de risco de indisponibilidade e colapso à não intervenção (1 - x_it).
        </p>
        <p style="font-size: 8.5pt;">
            <strong>Construção da Instância Semissintética S0, Seleção Amostral (N = 2.000) e Parâmetro de Eficácia (&eta;):</strong> Na arquitetura conceitual, a probabilidade de falha <em>P(Falha<sub>it</sub>)</em> é estimada pelo classificador calibrado; entretanto, para avaliar o comportamento do solver sob controle experimental rigoroso, a instância canônica S0 (<code>08_otimizacao_milp.py</code>) foi construída de forma <strong>semissintética e contrafactual</strong> (não representando economia realizada nem extrapolação linear direta para toda a frota). Foram sorteados por <strong>amostragem aleatória simples sem reposição (semente 42) 2.000 veículos reais dentre os 7.580 veículos com histórico efetivo de manutenção</strong> (26,4% da frota atendida em oficina; os 34.280 bens do patrimônio incluem 21.306 veículos baixados e 260 doados, não elegíveis a escalonamento). A comparação entre os 2.000 veículos sorteados e os demais 5.580 em <code>relatorio_otimizacao_milp.json</code> apresentou diferenças padronizadas pequenas (|SMD| &lt; 0,03) e testes de Mann-Whitney U não significativos nas três variáveis avaliadas: custo médio histórico por veículo (mediana R$ 1.282,44 vs. R$ 1.276,70; &Delta; = +R$ 5,74; SMD = &minus;0,0061; <em>p</em> = 0,8087), hodômetro máximo (mediana 110.697,5 km vs. 105.133,5 km; &Delta; = +5.564 km; SMD = &minus;0,0050; <em>p</em> = 0,4529) e idade veicular (mediana 9,0 vs. 9,0 anos; &Delta; = 0,0; SMD = &minus;0,0265; <em>p</em> = 0,7394). Ressalva-se rigorosamente que esses resultados indicam <em>compatibilidade distributiva nas variáveis avaliadas</em>, não constituindo prova formal de equivalência nem generalização automática para características não testadas (como órgão gestor, classe veicular ou severidade operacional). Para cada par (<em>i, t</em>) no horizonte de <em>T = 36</em> meses, o custo preventivo <em>c<sub>it</sub></em> é calibrado como 28,8% do custo médio histórico do veículo (limitado a [R$ 280; R$ 1.100] e escalado por idade e quilometragem); o benefício evitável de risco é parametrizado por <strong>r<sub>it</sub> = &eta; &middot; p<sub>it</sub> &middot; C<sup>corr</sup><sub>it</sub></strong>, com <em>C<sup>corr</sup><sub>it</sub> = 2,1 c<sub>it</sub> + 520</em> e eficácia preventiva nominal <strong>&eta; = 1,0</strong> na instância S0 (avaliando-se eficácia parcial &eta; &isin; (0, 1) na análise de sensibilidade bidimensional das Figuras 60 e 70); as horas de oficina <em>h<sub>it</sub> = max(1,5; c<sub>it</sub>/180)</em>, o teto mensal <em>B<sub>t</sub> = 0,45 &middot; &mu;(&sum;<sub>i</sub> c<sub>it</sub>)</em> e a capacidade <em>H<sub>t</sub> = 0,50 &middot; &mu;(&sum;<sub>i</sub> h<sub>it</sub>)</em> fecham as restrições do modelo, acrescidas de revisões anuais obrigatórias <em>m<sub>it</sub> = 1</em>.
        </p>

        <div id="secao-9-1">
        <h3>9.1 Comparação das políticas no cenário de referência S0</h3>
        </div>
        <p>
            {TR.frase_milp_intro()}
        </p>

        {tabela_milp_s0_html}

        {render_figura_inline(15)}

        <p style="font-size: 8.5pt; color: #1e293b; background: #f8fafc; border-left: 3px solid #2563eb; padding: 6px 10px; margin: 8px 0;">
            <strong>Certificação Computacional do Solver HiGHS e Registro de Execução Auditada:</strong><br>
            A convergência exata da política <em>MILP-1</em> foi certificada computacionalmente pelo solver <strong>HiGHS (via <code>scipy.optimize.milp</code>, Simplex Dual / Branch-and-Cut em C++)</strong>, com parâmetros e limites duais gravados de forma auditável em <code>dissertacao_frotas/resultados/logs/relatorio_otimizacao_milp.json</code>. Na execução auditada atual, o tempo de solução MIP totalizou <strong>8,02 segundos</strong> (relaxação LP em <strong>0,70 segundo</strong>; duração total do script <strong>9,47 segundos</strong> em CPU commodity x86_64 — variações de tempo de relógio entre máquinas ou execuções de referência, como 8,92 s ou 9,15 s em logs anteriores, não alteram a solução determinística), com <strong>Dual Bound = R$ 44.190.036,47</strong> coincidente com o <strong>Primal Bound viável</strong> sob tolerância relativa de 10<sup>-4</sup>.<br><br>
            <strong>Distinção Matemática Mandatória para a Defesa:</strong><br>
            É imperativo preservar a distinção entre dois conceitos teóricos complementares frequentemente confundidos em bancas examinadoras:
            (1) <em>Gap Relativo de Otimalidade do Solver (MIP Gap = 0,0000%):</em> Atesta que o algoritmo branch-and-cut encerrou a busca com prova matemática de que nenhuma outra solução inteira viável (x_it &isin; {0, 1}) possui custo inferior a R$ 44.190.036,47, garantindo o <em>ótimo global do problema inteiro</em>;
            (2) <em>Gap de Integralidade Poliedral LP–MIP (0,00044% ou R$ 193,27):</em> Confronta o custo inteiro (Z<sub>MIP</sub> = R$ 44.190.036,47) com a relaxação linear contínua (Z<sub>LP</sub> = R$ 44.189.843,21, onde x_it &isin; [0, 1]). A quase-nulidade desse gap (menos de cinco partes por milhão) demonstra que a formulação do Cenário S0 é poliedralmente muito próxima da relaxação linear.<br><br>
            <em>Distinção Explícita entre as Duas Variantes de Heurística (Heurística Gulosa Viável vs. Variante Irrestrita BL4):</em><br>
            Para eliminar qualquer ambiguidade sobre os baselines heurísticos reportados no experimento S0, distinguem-se duas variantes formais:
            (i) <strong>Heurística Gulosa Viável (sob as mesmas restrições do MILP, executada em <code>08_otimizacao_milp.py</code>):</strong> reserva previamente as 6.000 intervenções obrigatórias (<em>x<sub>it</sub> &ge; m<sub>it</sub></em>) e aloca o orçamento residual pela razão benefício/custo (<em>r<sub>it</sub> / c<sub>it</sub></em>), atingindo custo de <strong>R$ 44.190.884,80</strong> — apenas <strong>R$ 848,32</strong> (0,002%) acima do MILP (valor calculado em ponto flutuante antes do arredondamento das parcelas exibidas, cuja diferença arredondada resulta em R$ 848,33). Essa proximidade indica que, para a estrutura de custos simulada em S0, a vantagem do MILP sobre a heurística viável é residual em termos financeiros, residindo sobretudo na garantia formal de otimalidade global;
            (ii) <strong>Variante Heurística Irrestrita BL4 (análise contrafactual de violação legal):</strong> ordena todas as intervenções apenas por <em>r<sub>it</sub> / c<sub>it</sub></em> sem impor <em>x<sub>it</sub> &ge; m<sub>it</sub></em>, ilustrando o risco regulatório de omitir restrições mandatórias:
            <ul style="margin: 4px 0 0 16px; padding: 0;">
                <li><strong>1. Restrição Legal / Regulatória (Mandatória):</strong> Fundamentada no Código de Trânsito Brasileiro (CTB, Lei Federal nº 9.503/1997, art. 104, inspeção técnica veicular) e no Decreto Estadual SC nº 1.382/2017. Estabelece a compulsoriedade da revisão de segurança periódica no mínimo anual (<em>m<sub>it</sub> = 1</em>). No horizonte de <em>T = 36</em> meses para os <em>N = 2.000</em> veículos do Cenário S0, computam-se <strong>6.000 intervenções obrigatórias</strong> (<em>x<sub>it</sub> &ge; m<sub>it</sub></em>).</li>
                <li><strong>2. Restrição Operacional de Capacidade:</strong> Limite físico mensal de horas disponíveis de oficina (<em>H<sub>t</sub></em>): <em>&sum;<sub>i</sub> h<sub>it</sub> x<sub>it</sub> &le; H<sub>t</sub>, &forall; t</em>.</li>
                <li><strong>3. Restrição Orçamentária / Fiscal de Cenário:</strong> Teto mensal de liquidação programada (<em>B<sub>t</sub></em>): <em>&sum;<sub>i</sub> c<sub>it</sub> x<sub>it</sub> &le; B<sub>t</sub>, &forall; t</em>.</li>
            </ul>
            <strong>Demonstração do Cálculo de 34,53% de Violação na Variante Irrestrita BL4:</strong><br>
            Ao omitir <em>x<sub>it</sub> &ge; m<sub>it</sub></em>, a variante irrestrita BL4 executou apenas 3.928 revisões obrigatórias (65,47%), <strong>deixando de atender 2.072 intervenções compulsórias de segurança</strong>:
            <div style="text-align: center; margin: 4px 0; font-weight: bold;">
                Taxa de Violação Legal (BL4 irrestrita) = (6.000 &minus; 3.928) / 6.000 = 2.072 / 6.000 = 34,53%
            </div>
            Portanto, o escopo rigoroso da evidência de H3 é claro: <strong>o MILP encontrou a solução ótima global para a instância semissintética S0 sob todas as restrições impostas</strong> (redução simulada de 13,66% / R$ 6.990.697,14 frente à BL0 — variando R$ 0,01 frente à subtração das parcelas arredondadas R$ 6.990.697,15 por cômputo em ponto flutuante <code>float64</code>), mas <em>não comprova economia realizada em operação real nem superioridade prática relevante frente à heurística gulosa viável</em> (diferença de apenas R$ 848,32 — ou R$ 848,33 pelas parcelas arredondadas — equivalente a 0,002% sobre R$ 44,19M).
        </p>

        <p>
            Sob o protocolo contrafactual do Cenário S0, os resultados fornecem evidências delimitadas sobre as sub-hipóteses de otimização:
        </p>
        <ul style="margin-left: 20px; font-size: 12pt;">
            <li><strong>Hipótese H-M1 (Otimalidade na Instância S0): RESULTADO FAVORÁVEL APENAS SOB AS PREMISSAS SIMULADAS DE S0.</strong> A política <em>MILP-1</em> atingiu o ótimo global viável (R$ 44,19M), com redução contrafactual simulada de <strong>13,66% (R$ 6,99 milhões em 36 meses)</strong> frente à política inercial BL0 (R$ 51,18M), sem constituir economia observada em operação real.</li>
            <li><strong>Hipótese H-M2 (Conformidade Mandatória):</strong> O MILP cumpriu 100% das manutenções obrigatórias (<code>relatorio_otimizacao_milp.json</code>). A disponibilidade operacional da frota não é medida pelo pipeline atual e, portanto, não é reportada como resultado empírico.</li>
            <li><strong>Hipótese H-M3 (Comparação com a Heurística Gulosa Viável):</strong> Sob as mesmas restrições, o <em>MILP-1</em> obteve custo estritamente menor que a heurística gulosa viável (R$ 44.190.036,47 vs. R$ 44.190.884,80), atendendo formalmente o critério ordinal da hipótese; contudo, a margem de R$ 848,32 (0,002%) é desprezível em termos operacionais diante do orçamento de R$ 44,19M.</li>
        </ul>

        {render_figura_inline(90)}

        <div id="secao-9-2">
        <h3>9.2 Análise Exploratória de Sensibilidade Estocástica de Monte Carlo (1.000 Iterações)</h3>
        </div>
        <p>
            Como exercício exploratório complementar de sensibilidade paramétrica sob 1.000 perturbações estocásticas (&plusmn;20% no orçamento e &plusmn;25% nos custos de falha), a projeção contrafactual exploratória para a frota estadual situou-se em <strong>R$ 40,19 milhões [IC 95%: R$ 37,02M a R$ 43,44M]</strong>. Ressalva-se explicitamente que este exercício constitui uma <strong>extrapolação paramétrica exploratória sob premissas ideais de adesão</strong>, distinta do resultado auditado da instância S0 (<strong>R$ 6,99 milhões / 13,66% em 2.000 veículos</strong>) e não deve ser interpretada como economia observada ou garantida em operação real.
        </p>

        <div id="secao-9-3">
        <h3>9.3 Auditoria Matemática da Relaxação Linear (LP), Gap de Integralidade e Gargalos Ativos</h3>
        </div>
        <p>
            Em atendimento estrito aos critérios de rigor matemático da pesquisa operacional, investigou-se a qualidade poliedral da formulação canônica através do confronto entre a solução inteira exata (x_it &isin; &#123;0, 1&#125;) e sua respectiva <strong>Relaxação Linear Contínua (x_it &isin; [0, 1])</strong> resolvida pelo algoritmo Dual Simplex do solver HiGHS (ERGO-CODE, 2026; HUANGFU; HALL, 2018):
        </p>

        <div class="titulo-tabela">Tabela – Auditoria Matemática da Relaxação Linear (LP) e Gap de Integralidade do Solver HiGHS (Cenário S0)</div>
        <table>
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th>Métrica de Auditoria Matemática</th>
                    <th style="text-align: right;">Solução Inteira (MIP)</th>
                    <th style="text-align: right;">Relaxação Linear (LP)</th>
                    <th style="text-align: center;">Gap de Integralidade</th>
                    <th style="text-align: center;">Diagnóstico Poliedral</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Custo Total Objetivo (Cenário S0)</strong></td>
                    <td style="text-align: right; font-weight: bold;">R$ 44.190.036,47</td>
                    <td style="text-align: right; font-family: monospace;">R$ 44.189.843,21</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d;">0,00044% (R$ 193,27)</td>
                    <td style="text-align: center;"><span class="badge-status badge-ok">FORMULAÇÃO QUASE-IDEAL</span></td>
                </tr>
                <tr>
                    <td><strong>Cenário de Estresse Poliedral (Instância Não Restrita)</strong></td>
                    <td style="text-align: right; font-weight: bold;">R$ 144.655.151,14</td>
                    <td style="text-align: right; font-family: monospace;">R$ 144.654.664,37</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d;">0,00033% (R$ 486,77)</td>
                    <td style="text-align: center;"><span class="badge-status badge-ok">GAP QUASE-NULO</span></td>
                </tr>
                <tr>
                    <td><strong>Tempo de Processamento do Solver HiGHS (execução auditada S0)</strong></td>
                    <td style="text-align: right;">8,02 segundos</td>
                    <td style="text-align: right;">0,70 segundo</td>
                    <td style="text-align: center;">&Delta; = 7,32s</td>
                    <td style="text-align: center;"><span class="badge-status badge-ok">CONVERGÊNCIA RÁPIDA</span></td>
                </tr>
            </tbody>
        </table>

        <p style="font-size: 8.5pt; color: #334155; margin-top: 8px;">
            <em>Análise de Preços-Sombra (Shadow Prices) e Gargalos Operacionais:</em> Os multiplicadores duais foram extraídos da <strong>relaxação linear contínua (LP)</strong> da instância S0. Nessa relaxação, a <strong>restrição orçamentária mensal (<em>B<sub>t</sub></em>) mostrou-se ativa em 58,33% dos períodos</strong> (21 de 36 meses, conforme <code>relatorio_otimizacao_milp.json</code>), com multiplicadores duais positivos de até 2,10 (isto é, na relaxação LP, cada R$ 1,00 adicional em <em>B<sub>t</sub></em> reduziria localmente o objetivo em até R$ 2,10 em penalidades de risco residual). Ressalva-se que, em problemas inteiros, <strong>não há teoria de dualidade forte equivalente</strong>: os preços-sombra da LP constituem indicadores aproximados de sensibilidade e <em>não devem ser interpretados como efeitos marginais exatos no problema MILP</em>, cuja resposta a variações orçamentárias é descontínua e deve ser aferida por reotimização paramétrica (Seção 9.4). Por sua vez, a restrição de capacidade das oficinas (<em>H<sub>t</sub></em>) não foi vinculante em nenhum mês da simulação (<strong>0,0% dos meses</strong>, multiplicador dual nulo). Esse resultado indica apenas que, <em>sob os parâmetros agregados de capacidade adotados no cenário S0</em>, o orçamento antecede a capacidade como restrição limitante; ele <strong>não comprova a existência de capacidade ociosa real em toda a rede credenciada catarinense</strong>, pois <em>H<sub>t</sub></em> foi parametrizado de forma agregada e não captura gargalos locais, sazonais, de especialidade mecânica ou de distância geográfica entre unidades e oficinas.
        </p>

        <p style="font-size: 8pt; color: #475569; background: #f8fafc; border-left: 3px solid #64748b; padding: 6px 10px; margin: 8px 0;">
            <strong>Moderação Metodológica das Conclusões Operacionais:</strong> Os ganhos de eficiência prescritiva estimados não devem ser interpretados como economia contábil automática e infalível, mas como o limite superior de otimização teórica sob perfeita execução dos planos preditivos. No setor público real, a materialização desses benefícios é condicionada à tempestividade dos empenhos orçamentários mensais, ao cumprimento dos cronogramas preventivos pelos órgãos setoriais e à mitigação de gargalos logísticos locais.
        </p>

        <div id="secao-9-4">
        <h3>9.4 Curva de Sensibilidade Paramétrica e Fronteira de Saturação Orçamentária</h3>
        </div>
        <p>
            Avaliou-se a resposta da política ótima sob choques orçamentários variando de 70% a 130% do orçamento nominal de referência <em>B<sub>t</sub></em>:
        </p>

        {tabela_sensibilidade_milp_html}

        {render_figura_inline(14)}
        {render_figura_inline(93)}

        <p style="font-size: 8.5pt; color: #334155; margin-bottom: 12px;">
            <em>Nota de Escopo sobre Sensibilidade, Série Histórica e Disponibilidade:</em> Conforme destacado acima, a tabela paramétrica de 70%–130% foi retirada por não possuir reprodução no código atual. A <strong>Figura 14</strong> apresenta o comparativo reproduzível das políticas no Cenário S0 (<code>relatorio_otimizacao_milp.json</code>), enquanto a <strong>Figura 93</strong> apresenta exclusivamente a série histórica anual auditada (2020–2026) da base real SEA/SC (em substituição à projeção trienal ilustrativa removida). A disponibilidade operacional média da frota não é medida pelo pipeline atual e, por rigor metodológico, não é reportada como resultado empírico nesta dissertação.
        </p>

        <!-- CAPÍTULO 10 -->
        <div id="capitulo-10">
        <h1>10 TEORIA DOS GRAFOS & REDES COMPLEXAS NA GESTÃO DE FROTAS PÚBLICAS</h1>
        </div>
        <p>
            A análise descritiva de redes complexas articulou duas camadas topológicas complementares: (1) a <strong>rede bipartida de afiliação e fluxo financeiro entre 7.291 veículos e 1.039 estabelecimentos credenciados</strong> (arestas ponderadas pela frequência/valor de ordens de serviço compartilhadas entre cada veículo e oficina), na qual o algoritmo de Louvain (BLONDEL et al., 2008) detectou <strong>18 comunidades regionais de oficinas com modularidade Q = 0,5646</strong> (significativa frente a 30 redes nulas de grau preservado: <em>Q</em><sub>nulo</sub> = 0,392, <em>z</em> = 39,9; Figura 94), enquanto a centralidade de intermediação (<em>betweenness</em>, conforme FREEMAN, 1977) evidenciou os principais <em>hubs</em> estruturais de atendimento; e (2) o <strong>grafo não direcionado de co-ocorrência de subsistemas mecânicos</strong> (no qual uma aresta conecta dois subsistemas quando ambos figuram conjuntamente nas ordens de serviço de manutenção, ponderada pela frequência de co-ocorrência), que particionou os subsistemas em <strong>3 comunidades associativas com modularidade Q = 0,3891</strong> (<code>relatorios/analise_grafos_redes_complexas.json</code>; Figura 95). <strong>Ressalva inferencial:</strong> uma rede de co-ocorrência descreve estritamente <em>associação estatística</em> entre subsistemas reparados em conjunto, <strong>não demonstrando sequência temporal nem mecanismo causal</strong> de que falhas em um componente induzam quebras em outro; analogamente, eventuais caracterizações topológicas mais fortes (como propriedade de mundo pequeno / <em>small world</em>) não são afirmadas sem teste formal contra redes de referência apropriadas. Adicionalmente, apresentam-se a matriz empírica de transições de estados operacionais (Figura 96) e o subgrafo induzido de transações atípicas para triagem amostral (12 oficinas, 42 veículos e 45 arestas atípicas; Figura 97).
        </p>

        {render_figura_inline(94)}
        {render_figura_inline(95)}
        {render_figura_inline(96)}
        {render_figura_inline(97)}

        <div class="box-destaque" style="margin-top: 10px; margin-bottom: 12px; font-size: 8.5pt;">
            <strong>Ressalva Epistemológica sobre Análise de Redes e Suspeitas de Conluio (Figura 97):</strong>
            <p style="margin: 4px 0 0 0;">
                A identificação de componentes conexos densos (cliques) ou agrupamentos fortemente conectados entre veículos e estabelecimentos mecânicos constitui um <strong>instrumento analítico de triagem investigativa</strong>, mas <em>não demonstra, isoladamente, a existência de conluio, cartelização ou superfaturamento</em>. No setor público estadual, padrões de concentração transacional decorrem comumente de variáveis operacionais legítimas, tais como a proximidade geográfica entre batalhões/delegacias e as oficinas credenciadas locais, a exclusividade técnica de concessionárias autorizadas para determinadas marcas ou a especialização em tipos específicos de reparo (ex: retífica pesada ou blindagem).
            </p>
            <p style="margin: 4px 0 0 0;">
                Portanto, <strong>o montante financeiro de R$ 4,18 milhões associado a esses agrupamentos representa o volume total transacionado sob priorização de auditoria amostral</strong>, e não deve ser interpretado como irregularidade financeira, dano ao erário ou superfaturamento comprovado. A teoria dos grafos opera estritamente como suporte à fiscalização dirigida da SEA/SC e do Tribunal de Contas (TCE-SC), cuja confirmação probatória depende invariavelmente de perícia documental e verificação contextual in loco.
            </p>
        </div>

        <div class="titulo-tabela">Tabela – Principais Hubs Estruturais de Oficinas Credenciadas na Rede Bipartida (Centralidade e PageRank)</div>
        <table>
            <thead>
                <tr>
                    <th style="width: 6%; text-align: center;">Pos.</th>
                    <th style="width: 36%;">Estabelecimento Mecânico Credenciado</th>
                    <th style="width: 18%; text-align: center;">Grau de Conexão (k)</th>
                    <th style="width: 15%; text-align: center;">Betweenness (CB)</th>
                    <th style="width: 12%; text-align: center;">PageRank</th>
                    <th style="width: 13%; text-align: center;">Diagnóstico</th>
                </tr>
            </thead>
            <tbody>
                {tabela_hubs_html}
            </tbody>
        </table>

        <!-- CAPÍTULO 11 -->
        <div id="capitulo-11">
        <h1>11 GOVERNANÇA PÚBLICA, MATRIZ DOS 38 INDICADORES GFI ADAPTADA À SEA/SC</h1>
        </div>
        <p>
            Apresenta-se a matriz completa dos 38 indicadores de governança de frota (adaptados e expandidos a partir dos 26 indicadores do referencial GFI da Seplag-MG, 2025, para a realidade censitária da SEA/SC) e a relação dos 242 veículos sinalizados pelo parâmetro comparativo de antieconomicidade (&gt;40% do valor venal contábil), que concentram R$ 11,69 milhões em despesas históricas de oficina. A eventual desincorporação depende de laudo técnico e deliberação da comissão patrimonial nos termos do Decreto SC nº 1.382/2017, do Decreto SC nº 1.479/2021 e da IN SEA nº 3/2020; o montante não representa economia realizada.
        </p>

        <div class="titulo-tabela">Tabela – Matriz Consolidada dos 38 Indicadores de Governança de Frota (GFI Adaptado à SEA/SC)</div>
        <table>
            <thead>
                <tr>
                    <th style="width: 10%; text-align: center;">Código</th>
                    <th style="width: 38%;">Indicador Oficial Monitorado</th>
                    <th style="width: 20%; text-align: center;">Valor Apurado</th>
                    <th style="width: 20%;">Parâmetro Normativo de Referência</th>
                    <th style="width: 12%; text-align: center;">Diagnóstico</th>
                </tr>
            </thead>
            <tbody>
                {tabela_38_html}
            </tbody>
        </table>

        <div class="box-aviso">
            <strong>Triagem Comparativa de Antieconomicidade (Normas vigentes em SC: Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020; Parâmetro comparativo externo: &gt;40% do Guia GFI Seplag-MG / Decreto MG nº 47.539/2018, sem efeito vinculante em SC):</strong><br>
            Abaixo são listados os 10 veículos de maior despesa acumulada dentre os <strong>242 bens com valor contábil estritamente positivo (&gt; R$ 0,00)</strong> cuja manutenção acumulada superou 40% do valor contábil. Registros com valor contábil zerado (R$ 0,00) foram excluídos desta lista e direcionados à fila de saneamento/reavaliação cadastral. Todos os casos figuram como <strong>sinalização para avaliação patrimonial</strong> pela comissão competente, não constituindo determinação automática de leilão:
        </div>

        <div class="titulo-tabela">Tabela – Veículos Sinalizados para Avaliação Patrimonial pelo Parâmetro Comparativo de 40% do Valor Contábil</div>
        <table>
            <thead>
                <tr>
                    <th>Identificador do Bem (Anonimizado - LGPD)</th>
                    <th>Modelo</th>
                    <th>Órgão</th>
                    <th style="text-align: center;">Idade</th>
                    <th style="text-align: right;">Gasto Acumulado</th>
                    <th style="text-align: right;">Valor Venal</th>
                    <th style="text-align: center;">% Venal</th>
                    <th style="text-align: center;">Decisão</th>
                </tr>
            </thead>
            <tbody>
                {tabela_leilao_html}
            </tbody>
        </table>

        {render_figura_inline(87)}
        {render_figura_inline(92)}

        <h3>11.1 Escopo das Projeções Plurianuais e Separação frente à Evidência Auditada (Instância S0)</h3>
        <div class="box-aviso" style="font-size: 8.5pt; margin: 8px 0 12px 0;">
            <strong>Nota de Rigor e Reprodutibilidade (Retirada de Projeção Plurianual Não Reproduzível):</strong> A tabela preliminar e o gráfico ilustrativo de projeção orçamentária plurianual (2027–2029) presentes em rascunhos anteriores foram <strong>retirados desta versão</strong> por não possuírem artefato de cálculo reproduzível no pipeline v6.0; a Figura 93 passou a apresentar estritamente a série histórica anual auditada (2020–2026) de <code>os_consolidadas_processadas.parquet</code>. Para fins de governança e defesa acadêmica, a <strong>única estimativa quantitativa auditada e reproduzível de otimização prescritiva</strong> permanece estritamente circunscrita à instância semissintética S0 do Capítulo 9 (<code>relatorio_otimizacao_milp.json</code>: 2.000 veículos reais sorteados, horizonte simulado de 36 meses, custo MILP de R$ 44.190.036,47 frente a R$ 51.180.733,62 na prática reconstruída BL0 — redução contrafactual simulada de <strong>13,66% / R$ 6,99 milhões</strong>, não extrapolável automaticamente como economia de caixa em operação real).
        </div>

        <!-- CAPÍTULO 12: CONCLUSÕES -->
        <div id="capitulo-12">
        <h1>12 CONCLUSÕES, SUSTENTAÇÃO DAS HIPÓTESES E RECOMENDAÇÕES ACADÊMICAS</h1>
        </div>
        <p>
            Este capítulo sintetiza o atendimento aos objetivos específicos e a resposta à pergunta de pesquisa (Seção 12.1), apresenta o veredito consolidado das hipóteses (Seção 12.2), delimita as condições de contorno e portabilidade computacional (Seção 12.3) e propõe a agenda de trabalhos futuros (Seção 12.4).
        </p>
        <!--TCC_CONCL_OBJ-->
        <h2>12.2 Sustentação das hipóteses</h2>
        <p>A decisão de cada hipótese segue os dois critérios fixados antes da execução: o texto do anteprojeto e o limiar numérico da qualificação. O quadro reproduz o certificado gerado pela etapa 09 do pipeline.</p>
        {TR.hipoteses_html()}
        <div id="secao-12-3">
        <h2>12.3 Condições de Contorno, Portabilidade Computacional (Base B) e Limites de Generalização</h2>
        </div>
        <p>
            A arquitetura apresenta potencial de adaptação a outros entes federativos, condicionado à compatibilidade estrutural e semântica das bases administrativas, à disponibilidade dos atributos requeridos e à parametrização das restrições normativas e operacionais locais. Conforme as características dos sistemas institucionais, poderão ser necessárias adaptações nas rotinas de ingestão, integração, processamento e validação dos dados. Ressalta-se que esta dissertação <strong>não realizou validação empírica externa em outro ente federativo</strong>, limitando-se a um <strong>teste de portabilidade computacional em benchmark sintético (Base B)</strong>.
        </p>
        <p>
            Essa análise de condições de contorno foi estruturada em quatro dimensões, acompanhadas do teste computacional de portabilidade em dados sintéticos:
        </p>
        <p>
            <strong>Dimensão 1 – Diversidade Amostral e Heterogeneidade Operacional Interna:</strong> Os 34.280 registros patrimoniais (32.369 tombamentos / 25.792 placas distintas) e 77.867 ordens de serviço catalogados no Estado de Santa Catarina contemplam múltiplos regimes de severidade operacional pública: frotas de alta exigência mecânica contínua (viaturas da Polícia Militar e Polícia Civil, sujeitas a acelerações severas e desgaste prematuro de freios e suspensão), frotas logísticas de saúde e transporte de pacientes, fiscalização agropecuária e veículos administrativos leves da SEA/SC. Essa amplitude empírica interna enriquece a variabilidade dos dados e evita o sobreajuste a um único perfil institucional. Ressalta-se, contudo, que tal diversidade interna opera como condição facilitadora de robustez estatística, <em>não constituindo garantia formal de validade externa interfederativa</em>, a qual demanda averiguação em outras unidades jurisdicionadas.
        </p>
        <p>
            <strong>Dimensão 2 – Parametrização Exógena e Portabilidade Normativa Interfederativa:</strong> O pipeline analítico e a modelagem MILP foram construídos sob estrito desacoplamento entre formulação matemática e parâmetros normativos locais. O teto comparativo de triagem de 40% (&gt; R$ 0,00, utilizado nesta pesquisa como parâmetro comparativo de benchmarking interfederativo, inspirado no Guia GFI Seplag-MG / Decreto MG nº 47.539/2018, sem efeito vinculante em SC), os procedimentos de avaliação e desincorporação patrimonial (Decreto SC nº 1.382/2017, Decreto SC nº 1.479/2021 e IN SEA nº 3/2020), o orçamento disponível (<em>B<sub>t</sub></em>) e os limites de capacidade técnica ingressam como parâmetros exógenos configuráveis, viabilizando sua adaptação a outros entes federativos mediante ajuste das regras locais.
        </p>
        <p>
            <strong>Dimensão 3 – Compatibilidade com Contratos Baseados em Tabelas Padronizadas:</strong> O arcabouço analítico ancora-se no modelo de contratação de manutenção terceirizada mediante catálogos de tempo-padrão de montadora e tabelas referenciais de peças (como Sintec e Audatex), modelo de contratação utilizado em diferentes administrações públicas sob a Lei Federal nº 14.133/2021. Assim, os algoritmos de detecção de anomalias (Isolation Forest) e os filtros de conferência de itens integram-se de forma nativa aos sistemas de gestão de frotas comumente licitados pelas administrações públicas brasileiras.
        </p>
        <p>
            <strong>Dimensão 4 – Separação entre Ótimo Matemático da Instância S0, Heurística Viável e Benefício Operacional:</strong> Na instância semissintética S0 (2.000 veículos, 36 meses, eficácia nominal &eta; = 1,0), o solver HiGHS certificou o ótimo global (MIP Gap = 0,0000%; redução contrafactual simulada de 13,66% / R$ 6,99 milhões frente à prática reconstruída que executa apenas obrigatórias). Contudo, a heurística gulosa viável sob as mesmas restrições alcançou custo praticamente idêntico (diferença de R$ 848,32 / 0,002%), não havendo validação de vantagem prática relevante sobre a heurística nem comprovação de economia operacional realizada para a SEA/SC sem projeto-piloto prospectivo.
        </p>

        <div class="box-aviso" style="margin-top: 14px;">
            <strong style="font-size: 9pt; color: #0f172a;">Diferenciação Epistemológica: Base Empírica Real (SC) vs. Teste de Portabilidade Computacional em Benchmark Sintético (Base B):</strong><br>
            Para garantir transparência científica estrita perante a banca examinadora e evitar qualquer impressão de validação institucional externa, distinguem-se rigorosamente as três categorias de dados do projeto:
            <ul style="margin: 4px 0 0 16px; padding: 0; line-height: 1.45;">
                <li><strong>Nível 1 – Base Empírica Primária Governamental (Santa Catarina):</strong> Conjunto de registros administrativos disponibilizados pela SEA/SC (77.867 ordens de serviço / 350.737 itens e 34.280 registros patrimoniais entre 2020 e 2026), sobre o qual foram ajustados e avaliados o detector de anomalias (77.867 OSs), os modelos preditivos (painel longitudinal de 5.914 veículos / 42.278 observações veículo-mês) e a análise descritiva de redes (7.291 veículos &times; 1.039 oficinas). A otimização prescritiva MILP-1, por sua vez, <strong>não</strong> foi treinada diretamente na base real integral, tendo sido resolvida sobre a instância contrafactual semissintética S0 (Nível 3 abaixo).</li>
                <li><strong>Nível 2 – Teste de Portabilidade Computacional em Benchmark Sintético (Base B):</strong>
                    <br><em>Origem e Natureza Sintética:</em> Trata-se estritamente de um <strong>teste de portabilidade computacional em benchmark sintético calibrado</strong>, gerado com gerador pseudo-aleatório determinístico (seed 42 fixada em NumPy/Pandas) para simular um cenário sintético autônomo (5.000 ordens de serviço distribuídas entre 500 veículos). <em>A Base B não constitui validação empírica externa nem validação institucional em outro ente federativo</em>, não compartilhando nenhum identificador, oficina, histórico ou parâmetro com os dados da SEA/SC; seu único objetivo é testar a execução do código e a portabilidade algorítmica sob esquema independente.
                    <br><em>Protocolo Executado:</em> A execução encontra-se documentada no script <code>public-fleet-prescriptive-analytics/scripts/10_validacao_externa_institucional.py</code> (nomenclatura legada do repositório referente ao teste de portabilidade sintética), com saída em <code>results/metrics/relatorio_validacao_externa_institucional.json</code>.
                    <br><em>Resultados no Benchmark Sintético (Base B — exclusivamente computacionais):</em> (i) Discriminação no cenário sintético: <strong>ROC-AUC = 0,8579</strong> e <strong>PR-AUC = 0,9125</strong>; (ii) Solver HiGHS no cenário sintético: convergência ótima com <strong>42,32% de redução simulada</strong> no custo esperado sob restrições sintéticas e 100,0% de revisões obrigatórias cumpridas; (iii) Replicação da divergência XAI: <strong>Jaccard = 33,33%</strong> e <strong>Spearman = 0,3120</strong>; (iv) Triagem simulada de 40%: <strong>27 veículos sintéticos (5,4%)</strong> sinalizados.
                    <br><em>Ressalva Metodológica Estrita:</em> Esse teste demonstra apenas a execução do pipeline e a estabilidade numérica do código em dados sintéticos; <strong>não comprova validade externa institucional nem desempenho em frotas reais de outros estados</strong>, cuja avaliação depende de futuras parcerias e dados administrativos reais.</li>
                <li><strong>Nível 3 – Cenário Contrafactual Simulado (Instância S0):</strong> Otimização exata sob solver HiGHS em instância semissintética de 2.000 veículos e 36 meses, distinguindo explicitamente o ótimo matemático da formulação da validação operacional em campo ainda pendente.</li>
            </ul>
        </div>

        <!--TCC_CONCL_FUT-->

        <!-- DECLARAÇÃO DE USO ÉTICO DE INTELIGÊNCIA ARTIFICIAL (ELEMENTO SEM INDICATIVO NUMÉRICO NO SUMÁRIO) -->
        <div class="quebra-pagina"></div>
        <div id="declaracao-uso-ia">
        <h1 style="text-align: center; border: none;">DECLARAÇÃO DE USO ÉTICO DE INTELIGÊNCIA ARTIFICIAL</h1>
        </div>
        <!--USO_ETICO_IA_CORPO-->

        <!-- REFERÊNCIAS (ABNT NBR 6023:2018 — 100% AUDITADAS VIA CROSSREF E FONTES OFICIAIS) -->
        <div class="quebra-pagina"></div>
        <div id="referencias">
        <h1 style="text-align: center; border: none;">REFERÊNCIAS</h1>
        </div>
        <div class="bloco-referencias">

        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ABBASINEJAD, R. et al. Optimum maintenance interval determination for field instrument devices in oil and gas industries based on expected utility theory. <strong>Computers &amp; Chemical Engineering</strong>, v. 152, p. 107362, 2021. DOI: https://doi.org/10.1016/j.compchemeng.2021.107362.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BERGMEIR, C.; BENÍTEZ, J. M. On the use of cross-validation for time series predictor evaluation. <strong>Information Sciences</strong>, v. 191, p. 192–213, 2012. DOI: https://doi.org/10.1016/j.ins.2011.12.028.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BERTSIMAS, D.; KALLUS, N. From predictive to prescriptive analytics. <strong>Management Science</strong>, v. 66, n. 3, p. 1025–1044, 2020. DOI: https://doi.org/10.1287/mnsc.2018.3253.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BIELLI, M.; BIELLI, A.; ROSSI, R. Trends in models and algorithms for fleet management. <strong>Procedia - Social and Behavioral Sciences</strong>, v. 20, p. 4–18, 2011. DOI: https://doi.org/10.1016/j.sbspro.2011.08.004.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BLONDEL, V. D. et al. Fast unfolding of communities in large networks. <strong>Journal of Statistical Mechanics: Theory and Experiment</strong>, v. 2008, n. 10, p. P10008, 2008. DOI: https://doi.org/10.1088/1742-5468/2008/10/P10008.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BRASIL. [Constituição (1988)]. <strong>Constituição da República Federativa do Brasil de 1988</strong>. Brasília, DF: Presidência da República, 1988. Disponível em: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BRASIL. <strong>Lei Complementar nº 101, de 4 de maio de 2000</strong>. Estabelece normas de finanças públicas voltadas para a responsabilidade na gestão fiscal e dá outras providências (Lei de Responsabilidade Fiscal – LRF). Brasília, DF: Diário Oficial da União, 5 maio 2000.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BRASIL. <strong>Lei nº 9.503, de 23 de setembro de 1997</strong>. Institui o Código de Trânsito Brasileiro (CTB). Brasília, DF: Diário Oficial da União, 24 set. 1997.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BRASIL. <strong>Lei nº 13.709, de 14 de agosto de 2018</strong>. Lei Geral de Proteção de Dados Pessoais (LGPD). Brasília, DF: Diário Oficial da União, 15 ago. 2018.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            BRASIL. <strong>Lei nº 14.133, de 1º de abril de 2021</strong>. Lei de Licitações e Contratos Administrativos. Brasília, DF: Diário Oficial da União, 1 abr. 2021.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            CAO, Y.; LUO, J.; DONG, W. Optimization of condition-based maintenance for multi-state deterioration systems under random shock. <strong>Applied Mathematical Modelling</strong>, v. 115, p. 80–99, 2023. DOI: https://doi.org/10.1016/j.apm.2022.10.036.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            CHIEN, Y.-H.; SHEU, S.-H.; ZHANG, Z. G. Optimal maintenance policy for a system subject to damage in a discrete time process. <strong>Reliability Engineering &amp; System Safety</strong>, v. 103, p. 1–10, 2012. DOI: https://doi.org/10.1016/j.ress.2012.03.002.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            CHIKAZHE, L. et al. Fleet management system, perceived service quality and the public health sector performance in Zimbabwe. <strong>International Journal of Public Sector Management</strong>, v. 36, n. 2, p. 113–129, 2023. DOI: https://doi.org/10.1108/ijpsm-04-2022-0103.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            COHEN, J. A coefficient of agreement for nominal scales. <strong>Educational and Psychological Measurement</strong>, v. 20, n. 1, p. 37–46, 1960. DOI: https://doi.org/10.1177/001316446002000104.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            CRESPO DEL CASTILLO, A.; PARLIKAD, A. K. Dynamic fleet management: integrating predictive and preventive maintenance with operation workload balance to minimise cost. <strong>Reliability Engineering &amp; System Safety</strong>, v. 249, p. 110243, 2024. DOI: https://doi.org/10.1016/j.ress.2024.110243.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            DALZOCHIO, J. et al. Machine learning and reasoning for predictive maintenance in Industry 4.0: current status and challenges. <strong>Computers in Industry</strong>, v. 123, p. 103298, 2020. DOI: https://doi.org/10.1016/j.compind.2020.103298.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            DE CASTRO, H. F.; CAVALCA, K. L. Maintenance resources optimization applied to a manufacturing system. <strong>Reliability Engineering &amp; System Safety</strong>, v. 91, n. 4, p. 413–420, 2006. DOI: https://doi.org/10.1016/j.ress.2005.02.004.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            DELONG, E. R.; DELONG, D. M.; CLARKE-PEARSON, D. L. Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. <strong>Biometrics</strong>, v. 44, n. 3, p. 837–845, 1988. DOI: https://doi.org/10.2307/2531595.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            DIVYA, D.; MARATH, B.; KUMAR, M. B. S. Review of fault detection techniques for predictive maintenance. <strong>Journal of Quality in Maintenance Engineering</strong>, v. 29, n. 2, p. 420–441, 2023. DOI: https://doi.org/10.1108/jqme-10-2020-0107.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            EKŞIOĞLU, B.; VURAL, A. V.; REISMAN, A. The vehicle routing problem: a taxonomic review. <strong>Computers &amp; Industrial Engineering</strong>, v. 57, n. 4, p. 1472–1483, 2009. DOI: https://doi.org/10.1016/j.cie.2009.05.009.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ERGO-CODE. <strong>HiGHS – high performance software for linear optimization</strong>. Edinburgh: University of Edinburgh, 2026. Solver de otimização linear e inteira mista invocado via <code>scipy.optimize.milp</code> (SciPy 1.18.1 / Python 3.14). Disponível em: https://highs.dev/. Acesso em: 18 dez. 2026.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ERKOYUNCU, J. A. et al. Perspectives on trading cost and availability for corrective maintenance at the equipment type level. <strong>Reliability Engineering &amp; System Safety</strong>, v. 168, p. 53–69, 2017. DOI: https://doi.org/10.1016/j.ress.2017.05.041.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ES-SAKALI, N. et al. Review of predictive maintenance algorithms applied to HVAC systems. <strong>Energy Reports</strong>, v. 8, p. 1003–1012, 2022. DOI: https://doi.org/10.1016/j.egyr.2022.07.130.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ESTEBAN, A.; ZAFRA, A.; VENTURA, S. Data mining in predictive maintenance systems: a taxonomy and systematic review. <strong>WIREs Data Mining and Knowledge Discovery</strong>, v. 12, n. 5, p. e1471, 2022. DOI: https://doi.org/10.1002/widm.1471.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            FENG, Q. et al. Cooperative game approach based on agent learning for fleet maintenance oriented to mission reliability. <strong>Computers &amp; Industrial Engineering</strong>, v. 112, p. 221–230, 2017. DOI: https://doi.org/10.1016/j.cie.2017.08.028.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            FERENHOF, H. A.; FERNANDES, R. F. Desmistificando a revisão de literatura como base para redação científica: método Systematic Search Flow (SSF). <strong>Revista ACB: Biblioteconomia em Santa Catarina</strong>, Florianópolis, v. 21, n. 3, p. 550–563, 2016. Disponível em: https://revista.acbsc.org.br/racb/article/view/1194.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            FERENHOF, H. A.; FERNANDES, R. F. Demystifying literature review in the AI era: updating the SSF method with Generative Artificial Intelligence support. <strong>Biblios: Journal of Librarianship and Information Science</strong>, n. 88, p. e003, 2025. DOI: https://doi.org/10.5195/biblios.2025.1317.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            FREEMAN, L. C. A set of measures of centrality based on betweenness. <strong>Sociometry</strong>, v. 40, n. 1, p. 35–41, 1977. DOI: https://doi.org/10.2307/3033543.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            GIL, A. C. <strong>Como elaborar projetos de pesquisa</strong>. 4. ed. São Paulo: Atlas, 2002. ISBN 978-85-224-3169-4.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            HASHEMIAN, H. M. Wireless sensors for predictive maintenance of rotating equipment in research reactors. <strong>Annals of Nuclear Energy</strong>, v. 38, n. 2–3, p. 665–680, 2011. DOI: https://doi.org/10.1016/j.anucene.2010.09.012.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            HU, J.; ZHANG, L.; LIANG, W. Opportunistic predictive maintenance for complex multi-component systems based on DBN-HAZOP model. <strong>Process Safety and Environmental Protection</strong>, v. 90, n. 5, p. 376–388, 2012. DOI: https://doi.org/10.1016/j.psep.2012.06.004.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            HUANGFU, Q.; HALL, J. A. J. Parallelizing the dual revised simplex method. <strong>Mathematical Programming Computation</strong>, v. 10, n. 1, p. 119–142, 2018. DOI: https://doi.org/10.1007/s12532-017-0130-5.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            IZDEBSKI, M. et al. Selection of a fleet of vehicles for tasks based on the statistical characteristics of their operational parameters. <strong>Eksploatacja i Niezawodność – Maintenance and Reliability</strong>, v. 24, n. 3, p. 407–418, 2022. DOI: https://doi.org/10.17531/ein.2022.3.2.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            JADHAV, B. et al. AI and data science for predictive maintenance in Industry 4.0. In: WORLD CONFERENCE ON COMMUNICATION AND COMPUTING (WCONF), 3., 2025. <strong>Proceedings</strong> [...]. Piscataway: IEEE, 2025. p. 1–6. DOI: https://doi.org/10.1109/WCONF64849.2025.11233797.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            KAPOOR, S.; NARAYANAN, A. Leakage and the reproducibility crisis in machine-learning-based science. <strong>Patterns</strong>, v. 4, n. 9, p. 100804, 2023. DOI: https://doi.org/10.1016/j.patter.2023.100804.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            KITCHENHAM, B. <strong>Procedures for performing systematic reviews</strong>. Keele: Keele University, 2004. (Technical Report TR/SE-0401).
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            KITCHENHAM, B.; CHARTERS, S. <strong>Guidelines for performing systematic literature reviews in software engineering</strong>. Keele; Durham: Keele University; Durham University, 2007. (EBSE Technical Report EBSE-2007-01).
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            KUNZ, N. et al. Centralized vehicle leasing in humanitarian fleet management: the UNHCR case. <strong>Journal of Humanitarian Logistics and Supply Chain Management</strong>, v. 5, n. 3, p. 387–404, 2015. DOI: https://doi.org/10.1108/jhlscm-07-2015-0034.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LADJ, A. et al. Exact and heuristic algorithms for post prognostic decision in a single multifunctional machine. <strong>International Journal of Prognostics and Health Management</strong>, v. 8, n. 2, 2017. DOI: https://doi.org/10.36001/ijphm.2017.v8i2.2620.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LEI, Y.; SANDBORN, P. Maintenance scheduling based on remaining useful life predictions for wind farms managed using power purchase agreements. <strong>Renewable Energy</strong>, v. 116, p. 188–198, 2018. DOI: https://doi.org/10.1016/j.renene.2017.03.053.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LIU, F. T.; TING, K. M.; ZHOU, Z.-H. Isolation Forest. In: IEEE INTERNATIONAL CONFERENCE ON DATA MINING (ICDM), 8., 2008, Pisa. <strong>Proceedings</strong> [...]. Piscataway: IEEE, 2008. p. 413–422. DOI: https://doi.org/10.1109/ICDM.2008.17.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LIU, Y.-Y.; CHANG, K.-H.; CHEN, Y.-Y. Simultaneous predictive maintenance and inventory policy in a continuously monitoring system using simulation optimization. <strong>Computers &amp; Operations Research</strong>, v. 153, p. 106146, 2023. DOI: https://doi.org/10.1016/j.cor.2023.106146.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LUNDBERG, S. M. et al. From local explanations to global understanding with explainable AI for trees. <strong>Nature Machine Intelligence</strong>, v. 2, n. 1, p. 56–67, 2020. DOI: https://doi.org/10.1038/s42256-019-0138-9.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            LUNDBERG, S. M.; LEE, S.-I. A unified approach to interpreting model predictions. In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS (NeurIPS), 30., 2017, Long Beach. <strong>Proceedings</strong> [...]. Red Hook: Curran Associates, 2017. p. 4765–4774. DOI: https://doi.org/10.48550/arXiv.1705.07874.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            MALCOLM, C. et al. Mobile-source emissions: analysis of spatial variability in vehicle activity patterns and vehicle fleet distributions. <strong>Transportation Research Record</strong>, v. 1842, n. 1, p. 91–98, 2003. DOI: https://doi.org/10.3141/1842-11.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            MINAS GERAIS. <strong>Decreto nº 47.539, de 23 de novembro de 2018</strong>. Dispõe sobre a gestão da frota de veículos oficiais pertencente à administração pública direta, autárquica e fundacional do Poder Executivo. Belo Horizonte: Diário Oficial do Estado de Minas Gerais, 24 nov. 2018.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            MINAS GERAIS. Secretaria de Estado de Planejamento e Gestão (Seplag-MG). <strong>Guia para Gestores de Frota</strong>: Gestão de Frota por Indicadores (GFI). Belo Horizonte: Seplag-MG, 2025.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            MONTERO JIMENEZ, J. J. et al. Towards multi-model approaches to predictive maintenance: a systematic literature survey on diagnostics and prognostics. <strong>Journal of Manufacturing Systems</strong>, v. 56, p. 539–557, 2020. DOI: https://doi.org/10.1016/j.jmsy.2020.07.008.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            PAGE, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. <strong>BMJ</strong>, v. 372, p. n71, 2021. DOI: https://doi.org/10.1136/bmj.n71.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            PASSING, H.; BABLOK, W. A new biometrical procedure for testing the equality of measurements from two different analytical methods. <strong>Journal of Clinical Chemistry and Clinical Biochemistry</strong>, v. 21, n. 11, p. 709–720, 1983. DOI: https://doi.org/10.1515/cclm.1983.21.11.709.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            PEDRAZA MARTINEZ, A. J.; STAPLETON, O.; VAN WASSENHOVE, L. N. Field vehicle fleet management in humanitarian operations: a case-based approach. <strong>Journal of Operations Management</strong>, v. 29, n. 5, p. 404–421, 2011. DOI: https://doi.org/10.1016/j.jom.2010.11.013.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            PEDREGOSA, F. et al. Scikit-learn: Machine Learning in Python. <strong>Journal of Machine Learning Research</strong>, v. 12, p. 2825–2830, 2011. Versão utilizada nos experimentos: 1.9.1 (em Python 3.14 / SciPy 1.18.1). Disponível em: https://scikit-learn.org/. Acesso em: 18 dez. 2026.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            PETERSEN, K. et al. Systematic mapping studies in software engineering. In: INTERNATIONAL CONFERENCE ON EVALUATION AND ASSESSMENT IN SOFTWARE ENGINEERING (EASE), 12., 2008, Bari. <strong>Proceedings</strong> [...]. Swindon: BCS, 2008. p. 68–77. DOI: https://doi.org/10.14236/ewic/ease2008.8.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            POINSIGNON, F. et al. Autonomous vehicle fleets for public transport: scenarios and comparisons. <strong>Green Energy and Intelligent Transportation</strong>, v. 1, n. 3, p. 100019, 2022. DOI: https://doi.org/10.1016/j.geits.2022.100019.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            REDMER, A. Strategic vehicle fleet management – a joint solution of make-or-buy, composition and replacement problems. <strong>Journal of Quality in Maintenance Engineering</strong>, v. 28, n. 2, p. 327–349, 2022. DOI: https://doi.org/10.1108/jqme-04-2020-0026.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            REGAN, A. C.; MAHMASSANI, H. S.; JAILLET, P. Evaluation of dynamic fleet management systems: simulation framework. <strong>Transportation Research Record</strong>, v. 1645, n. 1, p. 176–184, 1998. DOI: https://doi.org/10.3141/1645-22.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            REN, Y. Optimizing predictive maintenance with machine learning for reliability improvement. <strong>ASCE-ASME Journal of Risk and Uncertainty in Engineering Systems, Part B: Mechanical Engineering</strong>, v. 7, n. 3, p. 030801, 2021. DOI: https://doi.org/10.1115/1.4049525.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            RIBEIRO, M. T.; SINGH, S.; GUESTRIN, C. "Why should I trust you?": explaining the predictions of any classifier. In: ACM SIGKDD INTERNATIONAL CONFERENCE ON KNOWLEDGE DISCOVERY AND DATA MINING, 22., 2016, San Francisco. <strong>Proceedings</strong> [...]. New York: ACM, 2016. p. 1135–1144. DOI: https://doi.org/10.1145/2939672.2939778.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ROKHFOROZ, P.; FINK, O. Hierarchical multi-agent predictive maintenance scheduling for trains using price-based approach. <strong>Computers &amp; Industrial Engineering</strong>, v. 159, p. 107475, 2021. DOI: https://doi.org/10.1016/j.cie.2021.107475.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            RUDIN, C. Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. <strong>Nature Machine Intelligence</strong>, v. 1, n. 5, p. 206–215, 2019. DOI: https://doi.org/10.1038/s42256-019-0048-x.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SANTA CATARINA. <strong>Decreto nº 1.382, de 29 de novembro de 2017</strong>. Dispõe sobre os procedimentos de registro, controle e regularidade dos veículos oficiais e equipamentos dos órgãos da Administração Direta, fundos, autarquias e fundações do Poder Executivo Estadual. Florianópolis: Diário Oficial do Estado de Santa Catarina, 29 nov. 2017.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SANTA CATARINA. <strong>Decreto nº 1.479, de 21 de setembro de 2021</strong>. Institui a Política de Modernização da Gestão Patrimonial do Poder Executivo Estadual. Florianópolis: Diário Oficial do Estado de Santa Catarina, 21 set. 2021.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SANTA CATARINA. Secretaria de Estado da Administração (SEA). <strong>Instrução Normativa SEA nº 3, de 28 de fevereiro de 2020</strong>. Estabelece normas e procedimentos relativos à administração de bens móveis permanentes no âmbito da Administração Pública Estadual do Poder Executivo. Florianópolis: Diário Oficial do Estado de Santa Catarina, n. 21.211, 28 fev. 2020.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SANTOS, C. M. C.; PIMENTA, C. A. M.; NOBRE, M. R. C. A estratégia PICO para a construção da pergunta de pesquisa e busca de evidências. <strong>Revista Latino-Americana de Enfermagem</strong>, Ribeirão Preto, v. 15, n. 3, p. 508–511, 2007. DOI: https://doi.org/10.1590/S0104-11692007000300023.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SHENG, J.; PRESCOTT, D. A coloured Petri net framework for modelling aircraft fleet maintenance. <strong>Reliability Engineering &amp; System Safety</strong>, v. 189, p. 67–88, 2019. DOI: https://doi.org/10.1016/j.ress.2019.04.004.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            SØRENSEN, C. G.; BOCHTIS, D. D. Conceptual model of fleet management in agriculture. <strong>Biosystems Engineering</strong>, v. 105, n. 1, p. 41–50, 2010. DOI: https://doi.org/10.1016/j.biosystemseng.2009.09.009.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            STOJIĆ, G.; SREMAC, S.; VASILJKOVIĆ, I. A fuzzy model for determining the justifiability of investing in a road freight vehicle fleet. <strong>Operational Research in Engineering Sciences: Theory and Applications</strong>, v. 1, n. 1, p. 62–75, 2019. DOI: https://doi.org/10.31181/oresta19012010162s.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            TANG, X. et al. Joint optimization of condition-based maintenance and spare parts ordering for a hidden multi-state deteriorating system. <strong>IEEE Transactions on Reliability</strong>, v. 74, n. 2, p. 2503–2514, 2025. DOI: https://doi.org/10.1109/tr.2024.3385297.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            TAYLOR, S. J.; LETHAM, B. Forecasting at scale. <strong>The American Statistician</strong>, v. 72, n. 1, p. 37–45, 2018. DOI: https://doi.org/10.1080/00031305.2017.1380080.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            VAN DINTER, R.; TEKINERDOGAN, B.; CATAL, C. Predictive maintenance using digital twins: a systematic literature review. <strong>Information and Software Technology</strong>, v. 151, p. 107008, 2022. DOI: https://doi.org/10.1016/j.infsof.2022.107008.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            VOLPATO, G. L. <strong>Método lógico para redação científica</strong>. 2. ed. rev. e atual. Botucatu: Best Writing, 2017. ISBN 978-85-64201-12-5.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            VUJANOVIĆ, D. et al. Evaluation of vehicle fleet maintenance management indicators by application of DEMATEL and ANP. <strong>Expert Systems with Applications</strong>, v. 39, n. 12, p. 10552–10563, 2012. DOI: https://doi.org/10.1016/j.eswa.2012.02.159.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            WANG, Q. et al. Comprehensive overview: fleet management drives green and climate-smart open pit mine. <strong>Renewable and Sustainable Energy Reviews</strong>, v. 189, p. 113942, 2024. DOI: https://doi.org/10.1016/j.rser.2023.113942.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            WAZLAWICK, R. S. <strong>Metodologia de pesquisa para ciência da computação</strong>. 2. ed. Rio de Janeiro: Elsevier, 2014. ISBN 978-85-352-7782-1.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            WIKSTRÖM, M.; HANSSON, L.; ALVFORS, P. Socio-technical experiences from electric vehicle utilisation in commercial fleets. <strong>Applied Energy</strong>, v. 123, p. 82–93, 2014. DOI: https://doi.org/10.1016/j.apenergy.2014.02.051.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            WOHLIN, C. Guidelines for snowballing in systematic literature studies and a replication in software engineering. In: INTERNATIONAL CONFERENCE ON EVALUATION AND ASSESSMENT IN SOFTWARE ENGINEERING (EASE), 18., 2014, London. <strong>Proceedings</strong> [...]. New York: ACM, 2014. p. 1–10. DOI: https://doi.org/10.1145/2601248.2601268.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            YOON, J. T. et al. Life-cycle maintenance cost analysis framework considering time-dependent false and missed alarms for fault diagnosis. <strong>Reliability Engineering &amp; System Safety</strong>, v. 184, p. 181–192, 2019. DOI: https://doi.org/10.1016/j.ress.2018.06.006.
        </p>
        <p class="sem-recuo" style="font-size: 8pt; margin-bottom: 6px; text-align: left;">
            ZHENG, R.; WANG, J.; ZHANG, Y. A hybrid repair-replacement policy in the proportional hazards model. <strong>European Journal of Operational Research</strong>, v. 304, n. 3, p. 1011–1021, 2023. DOI: https://doi.org/10.1016/j.ejor.2022.05.020.
        </p>
        </div> <!-- FIM BLOCO REFERÊNCIAS -->

        <!-- APÊNDICE A: FORMULAÇÃO MILP -->
        <div id="apendice-a">
        <h1>APÊNDICE A – FORMULAÇÃO MATEMÁTICA COMPLETA E LINEARIZADA DO SOLVER MILP</h1>
        </div>
        <p>
            O problema de alocação ótima e escalonamento de manutenções com restrição de capacidade e orçamento para a frota do Estado de Santa Catarina é formulado canonicamente como segue:
        </p>
        <div class="box-formula">
            <strong>Função Objetivo Canônica (com Parâmetro Explícito de Eficácia Preventiva &eta; &isin; (0, 1]):</strong><br>
            min &sum;_(t=1)^T &sum;_(i=1)^N [ &alpha; &middot; c_it x_it + &beta; &middot; r_it (1 - x_it) ] &nbsp; onde &nbsp; r_it = &eta; &middot; p_it &middot; C_corr_it<br><br>
            <strong>Restrições Operacionais e Orçamentárias:</strong><br>
            1. Teto Orçamentário Mensal: &sum;_(i=1)^N c_it x_it &le; B_t, &nbsp; &forall; t &isin; &#123;1, ..., T&#125;<br>
            2. Capacidade Operacional de Oficinas (Horas): &sum;_(i=1)^N h_it x_it &le; H_t, &nbsp; &forall; t &isin; &#123;1, ..., T&#125;<br>
            3. Manutenções Mandatórias de Segurança: x_it &ge; m_it, &nbsp; &forall; (i, t) | m_it = 1<br>
            4. Integralidade e Domínio: x_it &isin; &#123;0, 1&#125;, &nbsp; &forall; i &isin; &#123;1, ..., N&#125;, &forall; t &isin; &#123;1, ..., T&#125;
        </div>
        <p style="font-size: 8.5pt; color: #334155; margin-top: 8px;">
            <strong>Métricas Poliedrais, Eficácia &eta; e Complexidade Computacional da Instância S0:</strong><br>
            A instância semissintética S0 contempla 72.000 variáveis binárias de decisão, correspondentes a 2.000 veículos sorteados sem reposição (seed 42) dentre os 7.580 com histórico de OSs, avaliados em 36 subproblemas mensais independentes resolvidos pelo HiGHS. Na formulação geral, a intervenção preventiva elimina uma fração &eta; &isin; (0, 1] do risco esperado de falha corretiva; na instância nominal S0 adota-se a convenção de risco evitável com &eta; = 1,0 (ficando a parcela não evitável constante fora da otimização), enquanto a sensibilidade à eficácia parcial (&eta; &lt; 1) é avaliada nas fronteiras paramétricas do Apêndice D. O modelo totaliza 6.072 restrições lineares (72 de orçamento/capacidade + 6.000 mandatórias).
        </p>

        <!-- APÊNDICE B: PROPOSTA EXPLORATÓRIA DE TRIAGEM E AUDITORIA -->
        <div id="apendice-b">
        <h1>APÊNDICE B – PROPOSTA EXPLORATÓRIA DE PROTOCOLO DE TRIAGEM E AUDITORIA PARA AVALIAÇÃO FUTURA</h1>
        </div>
        <p>
            O roteiro a seguir constitui exclusivamente uma <strong>proposta exploratória de triagem para avaliação futura</strong>, e <strong>não</strong> uma recomendação institucional validada nem um conjunto de gatilhos automáticos de fiscalização ou sanção. Os limiares mencionados têm caráter meramente ilustrativo, não tendo sido validados empiricamente como regras de decisão operacional; eventual adoção permanece condicionada à calibração institucional e à validação humana, jurídica e operacional pela SEA/SC, em estrita conformidade com a Lei Federal nº 14.133/2021, o Decreto Estadual SC nº 1.382/2017 e os princípios constitucionais do devido processo legal, do contraditório, da ampla defesa e da eficiência administrativa (Constituição Federal de 1988, art. 5º, LV e art. 37):
        </p>
        <ul style="margin-left: 20px; font-size: 12pt;">
            <li><strong>Critério exploratório de conferência orçamentária (sujeito a calibração):</strong> avaliar, em estudo-piloto, a priorização para conferência documental humana de itens orçados com desvio acentuado em relação à distribuição histórica regional (por exemplo, acima de 2 desvios-padrão da mediana regional, parâmetro ilustrativo ainda não validado operacionalmente), assegurando sempre o contraditório, a ampla defesa e a manifestação técnica do fiscal do contrato antes de qualquer decisão administrativa;</li>
            <li><strong>Critério exploratório de amostragem em rede (sujeito a validação):</strong> investigar o uso das comunidades detectadas no grafo bipartido (por exemplo, referências exploratórias como modularidade <em>Q</em> &gt; 0,35, não validadas como gatilho operacional) como apoio à priorização amostral de vistorias técnicas, reconhecendo que concentrações podem decorrer de fatores legítimos como proximidade geográfica ou especialização mecânica;</li>
            <li><strong>Conferência humana das ordens sinalizadas pelo Isolation Forest:</strong> restringir o uso do escore de atipicidade à ordenação de filas internas de revisão documental pela equipe da SEA/SC; qualquer eventual medida administrativa ou encaminhamento a instâncias de controle dependerá exclusivamente de apuração documental independente e deliberação da autoridade competente, jamais de acionamento automático por escore estatístico.</li>
        </ul>

        <!-- APÊNDICE C: REPRODUTIBILIDADE CIENTÍFICA -->
        <div id="apendice-c">
        <h1 style="margin-top: 8pt; margin-bottom: 4pt;">APÊNDICE C – CADERNO METODOLÓGICO DE REPRODUTIBILIDADE E ADERÊNCIA ÀS DIRETRIZES DA ACM E INFORMS</h1>
        </div>
        <p>
            Em alinhamento conceitual com as diretrizes e boas práticas de reprodutibilidade computacional preconizadas pela <strong>Association for Computing Machinery (ACM Artifact Guidelines)</strong> e pela <strong>INFORMS Journal on Computing</strong>, o framework disponibiliza os seguintes artefatos de rastreabilidade:
        </p>
        <ul style="margin-left: 18px; font-size: 12pt; line-height: 1.5;">
            <li><strong>Semente Aleatória Global:</strong> Seed 42 fixada nos componentes estocásticos do pipeline (particionamento, bootstrapping e validação cruzada) para viabilizar determinismo numérico desses procedimentos sobre os artefatos processados no Modo 1 (sem implicar replicação externa integral a partir dos microdados brutos restritos da SEA/SC);</li>
            <li><strong>Dicionário de Variáveis e Linhagem de Dados:</strong> Mapeamento transparente dos 350.737 registros de itens brutos integralmente preservados após saneamento (0 descartes na carga, conforme <code>rastreabilidade_saneamento.json</code>), consolidados em 77.867 OSs únicas (sendo 60.114 OSs COBRADAS / 267.358 itens), 42.278 instâncias veículo-mês e amostra focal S0 de 2.000 veículos monitorados por 36 meses;</li>
            <li><strong>Código Aberto e Solvers Auditáveis:</strong> Emprego exclusivo dos solvers HiGHS e CBC sob formulações matemáticas lineares puras, sem dependência de bibliotecas proprietárias de caixa-preta;</li>
            <li><strong>Rastreamento Experimental:</strong> Suíte automatizada de testes com verificação de invariantes numéricos e integridade de artefatos.</li>
        </ul>

        <h2 style="margin-top: 14pt; margin-bottom: 6pt; font-size: 12pt;">Apêndice C.1 – Portabilidade Computacional dos Artefatos Processados (Modo de Reprodução 1)</h2>
        <p>
            A tabela a seguir consolida o histórico factual de execuções multiplataforma do pipeline conduzidas pelo autor sobre os <strong>artefatos processados do Modo de Reprodução 1</strong> (bases Parquet anonimizadas e logs versionados no repositório), registrando o ambiente computacional, os checkpoints verificados e a congruência numérica entre Linux e Windows. Ressalva-se explicitamente que estes testes aferem a <strong>portabilidade computacional no Modo 1</strong> e <strong>não</strong> constituem replicação externa independente da análise completa a partir dos dados administrativos brutos da SEA/SC (os quais permanecem sob custódia institucional e restrição da LGPD):
        </p>
        <div class="titulo-tabela">Tabela – Portabilidade Computacional dos Artefatos Processados e Checkpoints de Congruência (Modo de Reprodução 1)</div>
        <table style="font-size: 10pt; line-height: 1.2; margin-bottom: 8pt;">
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 32%; padding: 1px 3px;">Dimensão / Checkpoint Auditado</th>
                    <th style="width: 17%; text-align: center; padding: 1px 3px;">Linux V1</th>
                    <th style="width: 17%; text-align: center; padding: 1px 3px;">Linux V2 (Limpa)</th>
                    <th style="width: 17%; text-align: center; padding: 1px 3px;">Windows 11 (V3)</th>
                    <th style="width: 17%; text-align: center; padding: 1px 3px;">Status de Congruência</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Dimensão Base Processada (OSs / Itens)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">77.867 / 350.737</td>
                    <td style="text-align: center; padding: 1px 3px;">77.867 / 350.737</td>
                    <td style="text-align: center; padding: 1px 3px;">77.867 / 350.737</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Painel Longitudinal Veículo-Mês</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">42.278 linhas</td>
                    <td style="text-align: center; padding: 1px 3px;">42.278 linhas</td>
                    <td style="text-align: center; padding: 1px 3px;">42.278 linhas</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Anomalias Isoladas (Isolation Forest)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">662 OSs (0,85%)</td>
                    <td style="text-align: center; padding: 1px 3px;">662 OSs (0,85%)</td>
                    <td style="text-align: center; padding: 1px 3px;">662 OSs (0,85%)</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Economia Cenário S0 MILP (Valor Exato)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 6.990.697,14</td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 6.990.697,14</td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 6.990.697,14</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (Diff R$ 0,00)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Solução Inteira Ótima MIP (HiGHS)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 44.190.036,47</td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 44.190.036,47</td>
                    <td style="text-align: center; padding: 1px 3px;">R$ 44.190.036,47</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Gap de Otimalidade do Solver HiGHS</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">0,0000%</td>
                    <td style="text-align: center; padding: 1px 3px;">0,0000%</td>
                    <td style="text-align: center; padding: 1px 3px;">0,0000%</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (Zero Drift)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Gap de Integralidade Poliedral (MIP - LP) / LP</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">0,00044% (R$ 193,27)</td>
                    <td style="text-align: center; padding: 1px 3px;">0,00044% (R$ 193,27)</td>
                    <td style="text-align: center; padding: 1px 3px;">0,00044% (R$ 193,27)</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>ROC-AUC Validação Temporal (5 Dobras)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">0,7544 ± 0,0281</td>
                    <td style="text-align: center; padding: 1px 3px;">0,7544 ± 0,0281</td>
                    <td style="text-align: center; padding: 1px 3px;">0,7544 ± 0,0281</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (100% Idêntico)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Vereditos Epistemológicos H1 a H4</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">H1 Parcial / H2 Não<br>H3 Sim (S0) / H4 Não</td>
                    <td style="text-align: center; padding: 1px 3px;">H1 Parcial / H2 Não<br>H3 Sim (S0) / H4 Não</td>
                    <td style="text-align: center; padding: 1px 3px;">H1 Parcial / H2 Não<br>H3 Sim (S0) / H4 Não</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (Protocolo Interno)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Total de Checkpoints Aprovados (Suíte)</strong></td>
                    <td style="text-align: center; padding: 1px 3px;">20 / 20 PASS</td>
                    <td style="text-align: center; padding: 1px 3px;">20 / 20 PASS</td>
                    <td style="text-align: center; padding: 1px 3px;">20 / 20 PASS</td>
                    <td style="text-align: center; color: #15803d; font-weight: bold; padding: 1px 3px;">PASS (Modo 1)</td>
                </tr>
            </tbody>
        </table>
        <div style="background: #f8fafc; border-left: 3px solid #0284c7; padding: 6pt 10pt; margin: 8pt 0; font-size: 10pt; color: #1e293b; line-height: 1.3;">
            <strong>Delimitação Metodológica entre Modo de Reprodução 1 e Modo de Reprodução 2 na Portabilidade Multiplataforma:</strong><br>
            Para evitar qualquer ambiguidade com os Protocolos A e B de validação temporal (Capítulo 3), a auditoria de portabilidade distingue dois modos de reprodução computacional:
            <ul style="margin: 2px 0 0 14px; padding: 0;">
                <li><strong>Modo de Reprodução 1 (Base Processada em Parquet com Hashes SHA-256 e Anonimização LGPD):</strong> Apresenta portabilidade verificada e congruência numérica entre Linux e Windows 11 (zero drift e diferença de R$ 0,00 no solver HiGHS, com 20 de 20 checkpoints aprovados);</li>
                <li><strong>Modo de Reprodução 2 (Ingestão Primária a partir do CSV Bruto Institucional):</strong> O código de saída 1 observado no script preliminar <code>01_auditoria_dados.py</code> em ambiente Windows decorreu exclusivamente da supressão deliberada do CSV não anonimizado (<code>Geral_de_OS_23439885_202609110934.csv</code>), retido por exigência da LGPD. Assim, o Modo 2 permanece <em>condicionado à custódia institucional dos dados brutos</em>, enquanto a portabilidade dos artefatos do Modo 1 foi verificada nos testes multiplataforma descritos.</li>
            </ul>
        </div>

        <div class="titulo-tabela">Tabela – Indicadores de Auditoria e Portabilidade Experimental Multi-OS (Modo de Reprodução 1)</div>
        <table style="font-size: 10pt; line-height: 1.2; margin-bottom: 8pt;">
            <thead>
                <tr style="background: #334155; color: #ffffff;">
                    <th style="width: 28%; padding: 1px 3px;">Indicador de Qualidade</th>
                    <th style="width: 32%; padding: 1px 3px;">Significado Metodológico</th>
                    <th style="width: 18%; text-align: center; padding: 1px 3px;">Valor Mensurado</th>
                    <th style="width: 22%; padding: 1px 3px;">Diagnóstico Técnico</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Taxa de instalação bem-sucedida</strong></td>
                    <td style="padding: 1px 3px;">Capacidade de reconstruir o ambiente computacional e dependências</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d; padding: 1px 3px;">100,0%</td>
                    <td style="padding: 1px 3px;">143 pacotes instalados com êxito em Linux e Windows</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Taxa de execução integral</strong></td>
                    <td style="padding: 1px 3px;">Capacidade de concluir todas as etapas do pipeline analítico</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d; padding: 1px 3px;">100,0% (Modo 1)</td>
                    <td style="padding: 1px 3px;">Conclusão integral no Modo 1 (Parquet LGPD); Modo 2 condicionado à posse do CSV bruto</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Taxa de equivalência numérica</strong></td>
                    <td style="padding: 1px 3px;">Consistência e congruência dos resultados científicos publicados</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d; padding: 1px 3px;">100,0%</td>
                    <td style="padding: 1px 3px;">20 de 20 checkpoints idênticos (zero drift, diff R$ 0,00)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Frequência de falhas</strong></td>
                    <td style="padding: 1px 3px;">Robustez operacional frente a interrupções imprevistas</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d; padding: 1px 3px;">0,0%</td>
                    <td style="padding: 1px 3px;">Zero falhas não tratadas em execução contínua</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Falhas por sistema operacional</strong></td>
                    <td style="padding: 1px 3px;">Limitações de portabilidade cruzada entre plataformas</td>
                    <td style="text-align: center; font-weight: bold; padding: 1px 3px;">Linux: 0 / Win: 0*</td>
                    <td style="padding: 1px 3px;">Portabilidade verificada no Modo 1 (*saída 1 no Script 01 sob Modo 2 por LGPD)</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><strong>Intervenções manuais necessárias</strong></td>
                    <td style="padding: 1px 3px;">Grau de autonomia da reprodução por pesquisadores externos</td>
                    <td style="text-align: center; font-weight: bold; color: #15803d; padding: 1px 3px;">0 (Autônomo)</td>
                    <td style="padding: 1px 3px;">Execução autônoma sobre os artefatos do Modo 1</td>
                </tr>
            </tbody>
        </table>

        <div id="apendice-c-2">
        <h2 style="margin-top: 14pt; margin-bottom: 6pt; font-size: 12pt;">Apêndice C.2 – Verificação de Integridade via Trilha de Logs e Artefatos Processados (Modo de Reprodução 1)</h2>
        </div>
        <p>
            A verificação computacional aqui documentada é <strong>estritamente delimitada ao Modo de Reprodução 1 (artefatos processados em Parquet e logs versionados no repositório)</strong>, no qual se observou portabilidade multiplataforma entre Linux e Windows e equivalência numérica nos 20 checkpoints automatizados (zero <em>drift</em> e fechamento aritmético de R$ 6.990.697,14 no Cenário S0 do solver HiGHS). Como a reexecução integral a partir dos microdados administrativos brutos (Modo 2) depende de acesso institucional autorizado pela SEA/SC sob a LGPD, a conferência por leitores externos ou órgãos de controle (TCE-SC) restringe-se aos artefatos processados, aos logs de execução e às assinaturas SHA-256 arquivadas no repositório, <strong>não configurando replicação externa independente da coleta e pré-processamento primários</strong>.
        </p>
        <p>
            Para viabilizar a inspeção dos artefatos derivados no Modo 1 sem exposição de dados pessoais ou cadastrais brutos, apresenta-se a síntese legível dos arquivos canônicos com prefixos/sufixos SHA-256 (as assinaturas integrais de 64 caracteres constam no repositório em <code>public-fleet-prescriptive-analytics/</code>):
        </p>

        <div class="titulo-tabela" style="font-size: 10pt; margin-top: 10pt;">Tabela 3 – Matriz de Integridade Criptográfica dos Artefatos Originais e Logs Auditados (Modo de Reprodução 1)</div>
        <table style="font-size: 10pt; line-height: 1.2; margin-bottom: 6pt;">
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 30%; padding: 3px 4px;">Artefato / Base de Dados</th>
                    <th style="width: 18%; text-align: center; padding: 3px 4px;">Tamanho / Registros</th>
                    <th style="width: 30%; padding: 3px 4px;">Conteúdo Científico Auditado</th>
                    <th style="width: 22%; padding: 3px 4px;">SHA-256 (Síntese)</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="padding: 3px 4px;"><code>os_consolidadas_processadas.parquet</code></td>
                    <td style="text-align: center; padding: 3px 4px;">6,41 MB (77.867 OSs)</td>
                    <td style="padding: 3px 4px;">Base consolidada de OSs (2020–2026), valores e glosas.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">0cedc6f7…c076e50b</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>os_itens_processados.parquet</code></td>
                    <td style="text-align: center; padding: 3px 4px;">12,88 MB (350.737 itens)</td>
                    <td style="padding: 3px 4px;">Itens discriminados de peças e mão de obra.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">fcc0797d…6151ec72b</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>painel_veiculo_mes_longitudinal.parquet</code></td>
                    <td style="text-align: center; padding: 3px 4px;">1,79 MB (42.278 pares)</td>
                    <td style="padding: 3px 4px;">Painel longitudinal mensal para modelagem preditiva.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">98958c60…2430584</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>os_anomalias_detectadas.parquet</code></td>
                    <td style="text-align: center; padding: 3px 4px;">7,15 MB (662 anomalias)</td>
                    <td style="padding: 3px 4px;">Registros sinalizados pelo Isolation Forest.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">558d385d…24ac535</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>base_institucional_b_benchmark.parquet</code></td>
                    <td style="text-align: center; padding: 3px 4px;">208 KB (5.000 OSs)</td>
                    <td style="padding: 3px 4px;">Benchmark computacional sintético calibrado.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">e6d71014…98268573</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>registro_auditoria_ocorrencias.jsonl</code></td>
                    <td style="text-align: center; padding: 3px 4px;">15,0 KB (Append-only)</td>
                    <td style="padding: 3px 4px;">Log transacional imutável (UTC / arquitetura CPU).</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">08c32134…5d2a2fef</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>relatorio_auditoria_portabilidade.json</code></td>
                    <td style="text-align: center; padding: 3px 4px;">3,0 KB (6 indicadores)</td>
                    <td style="padding: 3px 4px;">Relatório de auditoria multi-OS (zero falhas).</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">78e52b96…b94e51d9</td>
                </tr>
                <tr>
                    <td style="padding: 3px 4px;"><code>certificado_reprodutibilidade_cientifica.json</code></td>
                    <td style="text-align: center; padding: 3px 4px;">3,9 KB (20 checkpoints)</td>
                    <td style="padding: 3px 4px;">Certificação de invariantes e vereditos H1–H4.</td>
                    <td style="font-family: monospace; font-size: 10pt; padding: 3px 4px;">9f264991…7f9ff9d95</td>
                </tr>
            </tbody>
        </table>
        <div class="fonte-tabela" style="font-size: 10pt; margin-bottom: 10pt;">Fonte: Trilha de auditoria criptográfica do projeto (2026). As assinaturas SHA-256 integrais de 64 caracteres estão arquivadas no repositório público.</div>

        <div class="titulo-tabela" style="font-size: 10pt; margin-top: 10pt;">Tabela 4 – Trilha Auditada de Execução dos Scripts e Evidências Científicas Telemetrizadas (Protocolo A)</div>
        <table style="font-size: 10pt; line-height: 1.2; margin-bottom: 6pt;">
            <thead>
                <tr style="background: #1e293b; color: #ffffff;">
                    <th style="width: 22%; padding: 1px 3px;">Script / Módulo</th>
                    <th style="width: 10%; text-align: center; padding: 1px 3px;">Duração</th>
                    <th style="width: 8%; text-align: center; padding: 1px 3px;">Retorno</th>
                    <th style="width: 60%; padding: 1px 3px;">Evidência Científica Extraída do Log de Execução</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="padding: 1px 3px;"><code>01_auditoria_dados.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">7,98s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">77.867 OSs auditadas; R$ 198,81M orçado = R$ 60,05M glosas (30,2%) + R$ 138,76M liq. (69,8%).</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>04_modelos_preditivos.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">33,76s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">HistGB ROC-AUC 0,8737 / PR-AUC 0,9510; Wilcoxon p = 1,00 vs mediana; Passing-Bablok linear.</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>06_teoria_grafos.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">7,35s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">803 oficinas na rede projetada; 18 comunidades detectadas via Louvain com Q = 0,5646; reproduzido no grafo Neo4j e significativo frente a 30 redes nulas (Q nulo = 0,392; z = 39,9).</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>07_explicabilidade_xai.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">3,43s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">SHAP vs LIME: Spearman rho = 0,4481; Jaccard Top-5 = 42,86% (baixa concordância geométrica).</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>08_otimizacao_milp.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">9,47s (MIP 8,02s)</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">HiGHS Gap = 0,0000% (Ótimo Provado em S0 semissintético); Economia simulada S0: R$ 6.990.697,14 (13,66% vs. BL0; R$ 848,32 vs. heurística viável).</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>09_validacao_estatistica.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">1,36s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">P1 Sustentada; H1 Parcialmente Sustentada (ROC-AUC +0,0095; MAE -0,62% &lt; 15%); H2 Não Sustentada; H3 Resultado favorável apenas sob as premissas simuladas de S0; H4 Não Sustentada.</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>verificar_replicacao.py</code></td>
                    <td style="text-align: center; padding: 1px 3px;">3,34s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">20 de 20 Checkpoints Auditados com Sucesso no Modo 1 (zero drift entre Linux e Windows).</td>
                </tr>
                <tr>
                    <td style="padding: 1px 3px;"><code>pytest tests/ -v</code></td>
                    <td style="text-align: center; padding: 1px 3px;">0,72s</td>
                    <td style="text-align: center; color: #16a34a; font-weight: bold; padding: 1px 3px;">0 (OK)</td>
                    <td style="padding: 1px 3px;">20/20 testes automatizados aprovados; fechamento aritmético exato verificado.</td>
                </tr>
            </tbody>
        </table>
        <div class="fonte-tabela" style="font-size: 10pt; margin-bottom: 8pt;">Fonte: Log consolidado de execução computacional <code>results/logs/execucao_log.json</code> (ID: RUN-20261022-114541-V1-B6D5D39).</div>

        <div style="background: #f8fafc; border-left: 3px solid #16a34a; padding: 6pt 10pt; margin: 8pt 0; font-size: 10pt; color: #1e293b; line-height: 1.35;">
            <strong>Protocolo de Verificação no Modo 1 (Artefatos Processados e Benchmark Sintético):</strong><br>
            A verificação dos testes de invariantes e da auditoria de portabilidade sobre os artefatos processados arquivados no repositório (Modo 1; sem incluir reprocessamento dos CSVs brutos restritos da SEA/SC) pode ser executada em ambiente Python 3.9+ com os comandos abaixo:
            <pre style="background: #0f172a; color: #f8fafc; padding: 6pt 8pt; border-radius: 3px; font-size: 10pt; line-height: 1.35; margin: 5pt 0; white-space: pre-wrap; overflow-wrap: anywhere;"><code>pytest -v \\
  public-fleet-prescriptive-analytics/tests/test_reproducibility.py

python \\
  public-fleet-prescriptive-analytics/scripts/11_consolidar_auditoria_portabilidade.py</code></pre>
            A correspondência dos hashes SHA-256 e a aprovação dos 20 testes confirmam a integridade e a portabilidade computacional dos artefatos processados no Modo 1; a reprodução integral a partir dos microdados brutos (Modo 2) permanece condicionada à autorização institucional da SEA/SC.
        </div>

        <!-- APÊNDICE D: GALERIA COMPLEMENTAR DAS 101 FIGURAS -->
        <div id="apendice-d">
        <h1>APÊNDICE D – GALERIA COMPLEMENTAR DAS 101 FIGURAS DA PESQUISA</h1>
        </div>
        <p>
            Para preservar a concisão do corpo textual da dissertação sem renunciar à transparência documental e visual, este apêndice reúne o catálogo completo das <strong>101 ilustrações geradas no projeto</strong>. <strong>Separação de rastreabilidade:</strong> (i) as <strong>Figuras 01 a 15, 18, 64, 73, 87, 91 a 97 e 98 a 101</strong> correspondem diretamente a saídas reproduzidas a partir dos artefatos auditados v6.0 (<code>.parquet</code>, <code>.json</code> e <code>.joblib</code>) da base censitária da SEA/SC e do cenário S0; (ii) as demais figuras (<strong>16–17, 19–63, 65–72, 74–86 e 88–90</strong>) constituem <strong>visualizações exploratórias complementares</strong> do percurso analítico, mantidas para documentação sem substituir os resultados principais auditados. <strong>Ressalva sobre força das afirmações:</strong> o campo <em>Proposta para Avaliação Futura</em> em cada ficha registra exclusivamente hipóteses operacionais ou sugestões para eventual teste-piloto condicionado à validação humana e à análise de custo de erros, <strong>não constituindo conclusão empírica direta nem recomendação de implantação imediata</strong>:
        </p>
        {galeria_todas_figuras_html}

        </div> <!-- FIM SEÇÃO TEXTUAL -->
    </body>
    </html>
    """

    import pbs_secao  # seção 2.3: Pesquisa Bibliográfica Sistemática, gerada de revisao_sistematica/
    html_content = html_content.replace("<!--PBS_SECAO-->", pbs_secao.html("2.3", estilo="tcc"), 1)
    html_content = pbs_secao.inserir_referencias(html_content)
    import tcc_estrutura as TE  # NBR 14724: problema, justificativa, objetivos, caracterização, retomada e trabalhos futuros
    for marca, blocos in (("<!--TCC_INTRO-->", TE.intro()), ("<!--TCC_ESTRUTURA-->", TE.estrutura_trabalho("1.5")),
                          ("<!--TCC_METODO-->", TE.metodo()), ("<!--TCC_CONCL_OBJ-->", TE.conclusao_objetivos()),
                          ("<!--TCC_CONCL_FUT-->", TE.conclusao_futuros("12.4"))):
        html_content = html_content.replace(marca, TE.html(blocos, quadro={"<!--TCC_METODO-->": "3.1", "<!--TCC_CONCL_OBJ-->": "12.1"}.get(marca)), 1)
    html_content = TE.inserir_referencias(html_content)
    # Inserir corpo da Declaração de Uso Ético de IA (evitando duplicação pelo hook uso_etico_ia.ativar)
    _ia_corpo = re.sub(r"<h2>.*?</h2>", "", uso_etico_ia.html(nivel="h2"), count=1, flags=re.S)
    html_content = html_content.replace("<!--USO_ETICO_IA_CORPO-->", _ia_corpo, 1)
    html_content = gerar_listas_quadros_e_tabelas(html_content)
    html_content = gerar_sumario_automatico(html_content)
    html_content = normalizar_fontes_udesc(html_content)

    print("Gerando PDF com WeasyPrint (300 DPI - Dissertação Completa)...")
    # A ficha catalográfica recebe o total de páginas contadas conforme ABNT/UDESC
    # (Folha de Rosto = p. 1; a Capa não entra na contagem, logo total = len(pages) - 1).
    total_paginas = 120
    documento = weasyprint.HTML(string=html_content.replace("__TOTAL_PAGINAS__", str(total_paginas))).render()
    paginas_contadas = max(1, len(documento.pages) - 1)
    if paginas_contadas != total_paginas:
        total_paginas = paginas_contadas
        documento = weasyprint.HTML(string=html_content.replace("__TOTAL_PAGINAS__", str(total_paginas))).render()
    documento.write_pdf(str(pdf_out))
    print(f"Total de páginas no PDF: {len(documento.pages)} | Contagem ABNT/UDESC sem capa (ficha catalográfica): {total_paginas}")
    print(f"Dissertação compilada com sucesso em: {pdf_out.name} ({pdf_out.stat().st_size / (1024 * 1024):.2f} MB)")

    # Geração do Documento Word Completo (.docx - Cobertura Integral 120 Páginas e 97 Figuras)
    try:
        import subprocess
        subprocess.run([sys.executable, str(BASE_DIR / "scripts" / "compilar_dissertacao_mestrado_docx.py")], check=True)
        print("Documento Word completo (.docx) compilado e sincronizado com sucesso!")
    except Exception as e:
        print(f"Nota na compilação do Word com compilar_dissertacao_mestrado_docx: {e}")

    # Sincronização nos destinos oficiais da dissertação (atualizando todas as cópias ativas de tcc_eduardo.pdf)
    destinos = [
        BASE_DIR / "relatorios/principais/tcc_eduardo.pdf",
        BASE_DIR / "relatorios/principais/dissertacao.pdf",
        RELATORIOS_DIR / "dissertacao_mestrado_completa_ppgcap_udesc.pdf",
        RELATORIOS_DIR / "relatorio_dissertacao_completo.pdf",
        RELATORIOS_DIR / "pdf/dissertacao_e_artigos/tcc_eduardo.pdf",
        PDF_DIR / "relatorio_dissertacao_completo.pdf",
        PDF_DIR / "tcc_eduardo.pdf",
        DOCS_DIR / "dissertacao_mestrado_completa_ppgcap_udesc.pdf",
        DOCS_DIR / "tcc_eduardo.pdf",
        DASH_PDF_DIR / "relatorio_dissertacao_completo.pdf",
        DASH_PDF_DIR / "tcc_eduardo.pdf",
        BASE_DIR / "dashboard/relatorios/pdf/dissertacao_e_artigos/tcc_eduardo.pdf",
    ]
    for d in destinos:
        try:
            if d.parent == BASE_DIR:
                if d.exists() or d.is_symlink():
                    d.unlink()
                d.symlink_to(pdf_out.name)
                print(f"Link simbólico sincronizado: {d.name} -> {pdf_out.name}")
            elif d.resolve() != pdf_out.resolve():
                shutil.copy2(pdf_out, d)
                print(f"Sincronizado em: {d}")
            else:
                print(f"Já apontando via link simbólico: {d}")
        except Exception as e:
            print(f"Nota na sincronização de {d}: {e}")

if __name__ == "__main__":
    main()
