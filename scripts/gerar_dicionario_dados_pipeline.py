#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador do Dicionário de Dados Canônico do Pipeline Científico (v6.1)
=====================================================================
Dissertação de Mestrado — PPGCAP / CCT / UDESC
Autor: Eduardo Lopes Jonker
Orientadora: Profa. Dra. Vivian Kremer Kalempa
Coorientador: Prof. Dr. Yuri Kaszubowski Lopes

O que este script faz:
  1. Lê dinamicamente os 5 arquivos `.parquet` oficiais usados nos experimentos
     da dissertação (4 bases reais pseudonimizadas de Santa Catarina + 1 benchmark
     sintético de portabilidade computacional).
  2. Extrai, diretamente dos arquivos reais (sem números digitados à mão), o
     total de registros, o tipo físico de cada coluna (`dtype`), o percentual de
     preenchimento (`% não nulo`) e a cardinalidade de valores distintos.
  3. Associa cada coluna à sua definição semântica, unidade de análise, regras
     de saneamento (ex.: hodômetros com `km_diff = max(Δkm, 0)`) e tratamento
     de conformidade à LGPD (pseudonimização determinística via SHA-256 truncado
     a 12 caracteres hexadecimais — art. 13, § 4º da Lei nº 13.709/2018).
  4. Gera o Dicionário de Dados em Markdown (`docs/dicionario_dados_pipeline.md`
     e `dissertacao_frotas/dados/processados/dicionario_dados_pipeline.md`) e em
     PDF acadêmico (`relatorios/principais/dicionario_dados_pipeline.pdf`).
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import html
import pandas as pd
import weasyprint

BASE_DIR = Path(__file__).resolve().parent.parent

# Catálogo dos 5 datasets oficiais do pipeline reproduzível
DATASETS = [
    {
        "id": "os_itens_processados",
        "titulo": "1. Itens de Ordens de Serviço Processados (`os_itens_processados.parquet`)",
        "caminho": BASE_DIR / "dissertacao_frotas/dados/processados/os_itens_processados.parquet",
        "origem": "Extração bruta `Geral_de_OS_23439885_202609110934.csv` (SEA/SC) saneada pelo Script 02 (`02_preprocessamento.py`).",
        "unidade": "1 linha = 1 item individual (peça ou serviço de mão de obra) vinculado a uma Ordem de Serviço.",
        "uso_dissertacao": "Auditoria financeira item a item, conciliação de orçamento × valor aprovado (R$ 138.759.653,82) × glosas fiscais e agregação para OS.",
        "lgpd": "Placa original removida e substituída por `veiculo_id` (pseudonimização SHA-256 de 12 caracteres hexadecimais).",
    },
    {
        "id": "os_consolidadas_processadas",
        "titulo": "2. Ordens de Serviço Consolidadas (`os_consolidadas_processadas.parquet`)",
        "caminho": BASE_DIR / "dissertacao_frotas/dados/processados/os_consolidadas_processadas.parquet",
        "origem": "Agregação por `cd_manutencao_oficina` produzida pelo Script 02 (`02_preprocessamento.py`).",
        "unidade": "1 linha = 1 Ordem de Serviço (OS) consolidada (77.867 OSs totais; 60.114 OSs no estado COBRADA).",
        "uso_dissertacao": "Análise descritiva (Script 03), detecção de anomalias (Script 05), grafo bipartido veículo–oficina (Script 06) e validação temporal complementar (Protocolo A).",
        "lgpd": "Sem placas em texto claro ou dados pessoais de condutores; veículos identificados exclusivamente por `veiculo_id`.",
    },
    {
        "id": "os_anomalias_detectadas",
        "titulo": "3. Ordens de Serviço com Escores de Anomalia (`os_anomalias_detectadas.parquet`)",
        "caminho": BASE_DIR / "dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet",
        "origem": "Enriquecimento de `os_consolidadas_processadas.parquet` pelo Script 05 (`05_deteccao_anomalias.py`, Isolation Forest).",
        "unidade": "1 linha = 1 Ordem de Serviço enriquecida com `flag_anomalia` e `score_anomalia`.",
        "uso_dissertacao": "Triagem não supervisionada de OSs atípicas (662 OSs sinalizadas; 0,85% do total) para priorização de conferência humana — não caracteriza irregularidade comprovada.",
        "lgpd": "Mesma camada pseudonimizada da base de OSs consolidadas.",
    },
    {
        "id": "painel_veiculo_mes_longitudinal",
        "titulo": "4. Painel Longitudinal Veículo-Mês (`painel_veiculo_mes_longitudinal.parquet`)",
        "caminho": BASE_DIR / "dissertacao_frotas/dados/processados/painel_veiculo_mes_longitudinal.parquet",
        "origem": "Integração longitudinal de manutenção (M) + cadastro patrimonial (P) gerada pelo Script 02 (`02_preprocessamento.py`).",
        "unidade": "1 linha = 1 visita mensal ativa de um veículo à oficina (`veiculo_id`, `ano_mes`).",
        "uso_dissertacao": "Treino (até dez/2024) e teste holdout (jan/2025–jul/2026) dos modelos preditivos (Script 04), ablação H1 (Script 04b), benchmark SVR/SVC H2 (Script 04c), XAI SHAP/LIME (Scripts 07/07b) e entrada empírica do MILP S0 (Script 08).",
        "lgpd": "Chave primária pseudonimizada (`veiculo_id`); valores patrimoniais agregados sem dados pessoais.",
    },
    {
        "id": "base_institucional_b_benchmark",
        "titulo": "5. Benchmark Sintético de Portabilidade Computacional (`base_institucional_b_benchmark.parquet`)",
        "caminho": BASE_DIR / "public-fleet-prescriptive-analytics/data/processed/base_institucional_b_benchmark.parquet",
        "origem": "Dataset sintético gerado programaticamente (`10_validacao_externa_institucional.py`) para testar portabilidade do código fora do esquema da SEA/SC.",
        "unidade": "1 linha = 1 OS simulada em schema institucional alternativo (5.000 registros).",
        "uso_dissertacao": "Teste de portabilidade computacional do pipeline (Modo 1); não representa validação empírica externa em outro ente federativo.",
        "lgpd": "100% sintético (nenhum dado real de pessoas, veículos ou órgãos públicos).",
    },
]

# Dicionário semântico centralizado de cada coluna
DESCRICOES_COLUNAS = {
    "cd_manutencao_oficina": "Código identificador único da Ordem de Serviço (OS) no sistema corporativo de gestão de frotas.",
    "cd_manutencao_oficina_item": "Código identificador único do item (peça ou mão de obra) dentro da Ordem de Serviço.",
    "veiculo_id": "Identificador pseudonimizado do veículo (SHA-256 truncado em 12 hex sobre a placa normalizada; conformidade LGPD art. 13, § 4º).",
    "ds_veiculomodelo": "Descrição padronizada do modelo comercial do veículo (ex.: GOL 1.6, S10, RANGER).",
    "ds_familia": "Família/categoria funcional do veículo na frota estadual (ex.: AUTOMÓVEL, CAMINHONETE, MOTOCICLETA).",
    "nr_anoveiculo": "Ano de fabricação/modelo do veículo conforme cadastro da OS.",
    "idade_veiculo": "Idade calculada do veículo na data de referência do registro (em anos).",
    "nr_quilometragem": "Leitura do hodômetro (km) informada na abertura da OS após saneamento de valores inválidos.",
    "cd_estabelecimento": "Código cadastral da oficina mecânica ou concessionária credenciada executora do serviço.",
    "ds_tipoestabelecimento": "Categoria técnica do estabelecimento credenciado (ex.: MECÂNICA GERAL, CONCESSIONÁRIA, AUTO ELÉTRICA).",
    "ds_os_status": "Situação administrativa da OS no ciclo financeiro (ex.: COBRADA, CANCELADA, REPROVADA, EM APROVAÇÃO).",
    "tipo_manutencao_oficina": "Classificação textual da manutenção executada (CORRETIVA ou PREVENTIVA).",
    "tipo_manutencao_codigo": "Código operacional complementar do tipo de manutenção no sistema de origem (pode ser nulo em registros legados).",
    "ds_grupo_peca": "Grupo/subsistema automotivo ao qual pertence o componente (ex.: MOTOR, FREIOS, SUSPENSÃO).",
    "ds_peca": "Descrição do componente/peça substituído ou reparado no item da OS.",
    "ds_fabricante_peca": "Marca/fabricante da peça aplicada (preenchimento opcional na origem).",
    "ds_mao_de_obra": "Descrição do serviço de mão de obra mecânica associado ao item.",
    "nr_quantidade_pecas": "Quantidade física de unidades da peça aplicadas no item.",
    "nr_quantidade_hora_mao_de_obra": "Quantidade de horas técnicas de mão de obra autorizadas no item.",
    "valor_peca_orcado": "Valor monetário inicialmente orçado pela oficina para a peça (R$).",
    "Valor_Aprovado_Peca": "Valor monetário aprovado pela fiscalização técnica para a peça (R$).",
    "valor_mo_orcado": "Valor monetário inicialmente orçado pela oficina para a mão de obra (R$).",
    "Valor_Aprovado_MaoDeObra": "Valor monetário aprovado pela fiscalização técnica para a mão de obra (R$).",
    "vl_orcado": "Valor total orçado do item (peça + mão de obra, em R$).",
    "Valor_Aprovado": "Valor total aprovado do item após análise/glosa da fiscalização (R$).",
    "dt_transacao": "Data/hora de registro da transação financeira da OS (presente majoritariamente em OSs efetivamente faturadas).",
    "dt_entrada_veiculo_oficina": "Data/hora de entrada do veículo na oficina credenciada.",
    "dt_aprovacao_os": "Data/hora de aprovação formal do orçamento da OS pela gestão.",
    "dt_conclusao_servico": "Data/hora de conclusão técnica dos serviços na oficina.",
    "data_referencia": "Data canônica de referência usada para ordenação temporal e corte treino/teste sem vazamento futuro.",
    "ano_mes": "Competência mensal da manutenção no formato `YYYY-MM`.",
    "cd_cliente": "Código numérico do órgão/unidade gestora contratante no sistema estadual.",
    "orgao_gestor": "Sigla/identificação da Secretaria de Estado ou órgão responsável pelo veículo (ex.: PMSC, PCSC, SES, CBMSC).",
    "qtd_itens_os": "Número total de itens (peças + serviços) pertencentes à Ordem de Serviço.",
    "qtd_pecas_os": "Somatório das quantidades de peças aplicadas na OS.",
    "qtd_horas_mo_os": "Somatório das horas de mão de obra autorizadas na OS.",
    "vl_orcado_total": "Valor total inicialmente orçado pela oficina para toda a OS (R$).",
    "vl_aprovado_total": "Valor total aprovado pela gestão estadual para toda a OS (R$).",
    "vl_aprovado_pecas": "Parcela do valor aprovado da OS correspondente a peças (R$).",
    "vl_aprovado_mo": "Parcela do valor aprovado da OS correspondente a mão de obra (R$).",
    "duracao_reparo_horas": "Tempo decorrido entre entrada na oficina e conclusão do serviço (em horas; registros negativos truncados a zero).",
    "vl_glosa_fiscal": "Diferença entre valor orçado e valor aprovado na OS (`max(vl_orcado_total - vl_aprovado_total, 0)`, em R$).",
    "teve_glosa": "Indicador binário (`1` = houve redução/glosa financeira sobre o orçamento; `0` = caso contrário).",
    "flag_anomalia": "Indicador binário do Isolation Forest (`1` = OS sinalizada como atípica para triagem humana; `0` = comportamento regular).",
    "score_anomalia": "Escore contínuo de anomalia produzido pelo Isolation Forest (valores mais extremos indicam maior atipicidade multivariada).",
    "custo_mes": "Custo total aprovado de manutenção do veículo naquela competência mensal ativa (R$).",
    "vl_pecas_mes": "Somatório mensal aprovado de peças para o veículo (R$).",
    "vl_mo_mes": "Somatório mensal aprovado de mão de obra para o veículo (R$).",
    "qtd_os_mes": "Quantidade de OSs registradas para o veículo naquela competência mensal.",
    "qtd_corretivas_mes": "Quantidade de OSs de manutenção corretiva do veículo naquele mês.",
    "qtd_preventivas_mes": "Quantidade de OSs de manutenção preventiva do veículo naquele mês.",
    "km_max": "Maior leitura válida de hodômetro (km) registrada para o veículo no mês.",
    "ano_veiculo": "Ano de fabricação do veículo no painel longitudinal.",
    "familia": "Família/categoria funcional do veículo no painel longitudinal.",
    "modelo": "Modelo comercial do veículo no painel longitudinal.",
    "teve_corretiva": "Indicador binário (`1` = veículo teve ao menos uma OS corretiva no mês atual `t`; `0` = apenas preventiva).",
    "patrimonio_valor_entrada": "Valor histórico de aquisição/incorporação do bem no cadastro patrimonial estadual (R$).",
    "patrimonio_valor_liquido": "Valor contábil líquido depreciado do bem no cadastro patrimonial estadual (R$).",
    "patrimonio_estado_conservacao": "Classificação do estado de conservação no inventário patrimonial (ex.: BOM, REGULAR, OCIOSO, INSERVÍVEL).",
    "custo_lag1": "Custo aprovado de manutenção do veículo na visita mensal ativa imediatamente anterior (`t-1`, em R$).",
    "custo_lag2": "Custo aprovado de manutenção do veículo duas visitas mensais ativas antes (`t-2`, em R$).",
    "os_lag1": "Quantidade de OSs do veículo na visita mensal ativa anterior (`t-1`).",
    "corretivas_lag1": "Quantidade de OSs corretivas do veículo na visita mensal ativa anterior (`t-1`).",
    "km_diff": "Incremento de quilometragem entre visitas consecutivas saneado por `max(Δkm, 0)` (elimina regressões negativas de hodômetro).",
    "target_class_corretiva_t1": "Alvo binário da classificação: ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina (`t+1`).",
    "target_reg_custo_t1": "Alvo contínuo da regressão: custo total aprovado na próxima visita mensal ativa à oficina (`t+1`, em R$).",
    # Benchmark sintético Base B
    "id_os": "Identificador sintético da OS no benchmark de portabilidade computacional (Base B).",
    "id_veiculo": "Identificador sintético do veículo no benchmark de portabilidade computacional (Base B).",
    "tipo_veiculo": "Categoria veicular simulada na Base B (ex.: UTILITÁRIO, CAMINHÃO, SEDAN).",
    "valor_venal": "Valor venal simulado do bem na Base B (R$).",
    "km_acumulado": "Quilometragem acumulada simulada do veículo na Base B (km).",
    "data_os": "Data simulada da OS na Base B para teste de corte temporal.",
    "mes_periodo": "Índice inteiro do mês no horizonte simulado da Base B.",
    "custo_total": "Custo simulado da OS na Base B (R$).",
    "aprovado_fiscal": "Indicador booleano simulado de aprovação fiscal na Base B.",
    "rotulo_risco_critico": "Alvo binário simulado de alto risco para teste de portabilidade do classificador na Base B.",
}


def gerar_markdown_e_html():
    data_str = datetime.now().strftime("%d/%m/%Y")
    md_lines = [
        "# Dicionário de Dados Canônico — Pipeline Científico (v6.1)",
        "",
        "**Dissertação de Mestrado:** *Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frotas Veiculares no Setor Público: Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento*",
        "**Autor:** Eduardo Lopes Jonker · **Programa:** PPGCAP / CCT / UDESC  ",
        "**Orientadora:** Profa. Dra. Vivian Kremer Kalempa · **Coorientador:** Prof. Dr. Yuri Kaszubowski Lopes  ",
        f"**Atualização automática a partir dos schemas reais (`.parquet`):** {data_str}",
        "",
        "---",
        "",
        "## Governança, Saneamento e Conformidade LGPD",
        "",
        "- **Imutabilidade dos dados brutos:** os arquivos originais da SEA/SC nunca são sobrescritos; toda transformação é executada pelo Script 02 (`dissertacao_frotas/src/02_preprocessamento.py`) com trilha de auditoria em JSON.",
        "- **Pseudonimização determinística (LGPD, Lei nº 13.709/2018, art. 13, § 4º):** nenhuma placa em texto claro, CPF ou nome de condutor integra os arquivos `.parquet` processados. A chave `veiculo_id` corresponde ao hash criptográfico `SHA-256` truncado em 12 caracteres hexadecimais, preservando o vínculo longitudinal sem expor a placa.",
        "- **Saneamento de hodômetros:** regressões negativas entre leituras consecutivas (8.816 transições negativas em 273.743 transições de abastecimento/manutenção) são tratadas no painel longitudinal via `km_diff = max(Δkm, 0)`, evitando distorções de deriva em modelos supervisionados.",
        "- **Definição operacional do alvo preditivo:** `target_class_corretiva_t1` e `target_reg_custo_t1` representam, respectivamente, a ocorrência de manutenção corretiva e o custo aprovado na **próxima visita mensal ativa à oficina** (`t+1`), não no mês-calendário para toda a frota.",
        "",
        "## Resumo Quantitativo dos Conjuntos de Dados",
        "",
        "| Conjunto de Dados | Arquivo | Linhas | Colunas | Unidade de Análise |",
        "|---|---|---:|---:|---|",
    ]

    html_sections = []
    summary_rows_html = []

    for ds in DATASETS:
        p = ds["caminho"]
        df = pd.read_parquet(p)
        n_rows, n_cols = df.shape
        md_lines.append(f"| {ds['titulo'].split(' (`')[0]} | `{p.name}` | {n_rows:,} | {n_cols} | {ds['unidade']} |".replace(",", "."))
        summary_rows_html.append(
            f"<tr><td><strong>{html.escape(ds['titulo'].split(' (`')[0])}</strong><br><code>{html.escape(p.name)}</code></td>"
            f"<td style='text-align:right'>{n_rows:,}</td><td style='text-align:right'>{n_cols}</td>"
            f"<td>{html.escape(ds['unidade'])}</td></tr>".replace(",", ".")
        )

    md_lines.append("")

    for ds in DATASETS:
        p = ds["caminho"]
        df = pd.read_parquet(p)
        n_rows, n_cols = df.shape

        md_lines.extend([
            "---",
            "",
            f"## {ds['titulo']}",
            "",
            f"- **Caminho no repositório:** `{p.relative_to(BASE_DIR)}`",
            f"- **Dimensões reais verificadas:** {n_rows:,} linhas × {n_cols} colunas".replace(",", "."),
            f"- **Origem:** {ds['origem']}",
            f"- **Unidade de análise:** {ds['unidade']}",
            f"- **Uso na dissertação:** {ds['uso_dissertacao']}",
            f"- **Proteção LGPD:** {ds['lgpd']}",
            "",
            "| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |",
            "|---|---|---:|---:|---|",
        ])

        rows_html = []
        for col in df.columns:
            dtype = str(df[col].dtype)
            nn = df[col].notna().mean() * 100
            nunique = int(df[col].nunique(dropna=True))
            desc = DESCRICOES_COLUNAS.get(col, "Atributo derivado do pipeline de processamento.")
            md_lines.append(
                f"| `{col}` | `{dtype}` | {nn:.1f}% | {nunique:,} | {desc} |".replace(",", ".")
            )
            rows_html.append(
                f"<tr><td><code>{html.escape(col)}</code></td>"
                f"<td><code>{html.escape(dtype)}</code></td>"
                f"<td style='text-align:right'>{nn:.1f}%</td>"
                f"<td style='text-align:right'>{nunique:,}</td>"
                f"<td>{html.escape(desc)}</td></tr>".replace(",", ".")
            )

        md_lines.append("")
        html_sections.append(f"""
        <div class="dataset-block">
            <h2>{html.escape(ds['titulo'].replace('`', ''))}</h2>
            <div class="meta-box">
                <p><strong>Arquivo:</strong> <code>{html.escape(str(p.relative_to(BASE_DIR)))}</code> &nbsp;|&nbsp;
                   <strong>Dimensões reais:</strong> {n_rows:,} linhas &times; {n_cols} colunas</p>
                <p><strong>Origem:</strong> {html.escape(ds['origem'].replace('`', ''))}</p>
                <p><strong>Unidade de análise:</strong> {html.escape(ds['unidade'].replace('`', ''))}</p>
                <p><strong>Uso na dissertação:</strong> {html.escape(ds['uso_dissertacao'].replace('`', ''))}</p>
                <p><strong>Conformidade LGPD:</strong> {html.escape(ds['lgpd'].replace('`', ''))}</p>
            </div>
            <table>
                <thead>
                    <tr>
                        <th style="width:22%">Coluna</th>
                        <th style="width:12%">Tipo</th>
                        <th style="width:11%; text-align:right">Preench.</th>
                        <th style="width:10%; text-align:right">Distintos</th>
                        <th style="width:45%">Descrição Semântica</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows_html)}
                </tbody>
            </table>
        </div>
        """.replace(f"{n_rows:,}", f"{n_rows:,}".replace(",", ".")))

    md_text = "\n".join(md_lines)

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Dicionário de Dados Canônico — Pipeline Científico (v6.1)</title>
<style>
@page {{
    size: A4;
    margin: 2cm 1.6cm 2cm 1.6cm;
    @bottom-right {{
        content: "Página " counter(page) " de " counter(pages);
        font-family: Arial, sans-serif;
        font-size: 9pt;
        color: #555;
    }}
    @bottom-left {{
        content: "PPGCAP / UDESC · Eduardo Lopes Jonker · Dicionário de Dados (v6.1)";
        font-family: Arial, sans-serif;
        font-size: 9pt;
        color: #555;
    }}
}}
body {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 10pt;
    line-height: 1.4;
    color: #1f2937;
}}
h1 {{
    font-size: 16pt;
    color: #0f2942;
    border-bottom: 2px solid #0f2942;
    padding-bottom: 6px;
    margin-bottom: 10px;
}}
h2 {{
    font-size: 12pt;
    color: #0f2942;
    margin-top: 18px;
    margin-bottom: 6px;
    page-break-after: avoid;
}}
.header-meta {{
    background: #f3f6fa;
    border-left: 4px solid #0f2942;
    padding: 10px 12px;
    margin-bottom: 14px;
    font-size: 9.5pt;
}}
.header-meta p {{ margin: 3px 0; }}
.meta-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 8px 10px;
    margin-bottom: 8px;
    font-size: 9.2pt;
}}
.meta-box p {{ margin: 2px 0; }}
.gov-box {{
    background: #fefce8;
    border-left: 4px solid #b45309;
    padding: 8px 12px;
    margin: 10px 0 14px 0;
    font-size: 9.5pt;
}}
.gov-box ul {{ margin: 4px 0 0 16px; padding: 0; }}
.gov-box li {{ margin-bottom: 4px; }}
table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    margin-bottom: 14px;
    font-size: 8.8pt;
}}
th, td {{
    border: 1px solid #cbd5e1;
    padding: 4px 6px;
    vertical-align: top;
    overflow-wrap: anywhere;
    word-break: break-word;
}}
th {{
    background: #0f2942;
    color: #ffffff;
    font-weight: bold;
    text-align: left;
}}
tr:nth-child(even) td {{ background: #f8fafc; }}
code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.2pt;
    background: #eef2f6;
    padding: 1px 3px;
    border-radius: 2px;
}}
.dataset-block {{ page-break-before: always; }}
</style>
</head>
<body>
    <h1>Dicionário de Dados Canônico — Pipeline Científico (v6.1)</h1>
    <div class="header-meta">
        <p><strong>Dissertação:</strong> Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frotas Veiculares no Setor Público: Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento</p>
        <p><strong>Autor:</strong> Eduardo Lopes Jonker &nbsp;|&nbsp; <strong>Programa:</strong> PPGCAP / CCT / UDESC</p>
        <p><strong>Orientadora:</strong> Profa. Dra. Vivian Kremer Kalempa &nbsp;|&nbsp; <strong>Coorientador:</strong> Prof. Dr. Yuri Kaszubowski Lopes</p>
        <p><strong>Gerado automaticamente a partir dos arquivos <code>.parquet</code> oficiais em:</strong> {data_str}</p>
    </div>

    <div class="gov-box">
        <strong>Governança, Saneamento e Conformidade LGPD</strong>
        <ul>
            <li><strong>Imutabilidade:</strong> os dados brutos da SEA/SC nunca são alterados; todas as bases processadas derivam do Script 02 com logs criptográficos.</li>
            <li><strong>Pseudonimização (LGPD, art. 13, § 4º):</strong> placas originais removidas e substituídas por <code>veiculo_id</code> (SHA-256 truncado a 12 caracteres hexadecimais).</li>
            <li><strong>Hodômetros:</strong> regressões negativas tratadas via <code>km_diff = max(&Delta;km, 0)</code> no painel longitudinal.</li>
            <li><strong>Alvo preditivo:</strong> <code>target_class_corretiva_t1</code> e <code>target_reg_custo_t1</code> referem-se estritamente à <em>próxima visita mensal ativa à oficina</em> (<code>t+1</code>).</li>
        </ul>
    </div>

    <h2>Visão Geral dos Conjuntos de Dados Processados</h2>
    <table>
        <thead>
            <tr>
                <th style="width:32%">Conjunto de Dados</th>
                <th style="width:12%; text-align:right">Linhas</th>
                <th style="width:10%; text-align:right">Colunas</th>
                <th style="width:46%">Unidade de Análise</th>
            </tr>
        </thead>
        <tbody>
            {''.join(summary_rows_html)}
        </tbody>
    </table>

    {''.join(html_sections)}
</body>
</html>
"""

    out_md_1 = BASE_DIR / "docs/dicionario_dados_pipeline.md"
    out_md_2 = BASE_DIR / "dissertacao_frotas/dados/processados/dicionario_dados_pipeline.md"
    out_pdf = BASE_DIR / "relatorios/principais/dicionario_dados_pipeline.pdf"

    out_md_1.parent.mkdir(parents=True, exist_ok=True)
    out_md_2.parent.mkdir(parents=True, exist_ok=True)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    out_md_1.write_text(md_text, encoding="utf-8")
    out_md_2.write_text(md_text, encoding="utf-8")
    weasyprint.HTML(string=html_doc).write_pdf(str(out_pdf))

    print(f"OK! Dicionário de dados gerado:")
    print(f"  - {out_md_1}")
    print(f"  - {out_md_2}")
    print(f"  - {out_pdf} ({out_pdf.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    gerar_markdown_e_html()
