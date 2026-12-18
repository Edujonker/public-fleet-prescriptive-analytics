# Dicionário de Dados Canônico — Pipeline Científico (v6.1)

**Dissertação de Mestrado:** *Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frotas Veiculares no Setor Público: Estudo Aplicado com Dados de Manutenção, Patrimônio e Abastecimento*
**Autor:** Eduardo Lopes Jonker · **Programa:** PPGCAP / CCT / UDESC  
**Orientadora:** Profa. Dra. Vivian Kremer Kalempa · **Coorientador:** Prof. Dr. Yuri Kaszubowski Lopes  
**Atualização automática a partir dos schemas reais (`.parquet`):** 18/12/2026

---

## Governança, Saneamento e Conformidade LGPD

- **Imutabilidade dos dados brutos:** os arquivos originais da SEA/SC nunca são sobrescritos; toda transformação é executada pelo Script 02 (`dissertacao_frotas/src/02_preprocessamento.py`) com trilha de auditoria em JSON.
- **Pseudonimização determinística (LGPD, Lei nº 13.709/2018, art. 13, § 4º):** nenhuma placa em texto claro, CPF ou nome de condutor integra os arquivos `.parquet` processados. A chave `veiculo_id` corresponde ao hash criptográfico `SHA-256` truncado em 12 caracteres hexadecimais, preservando o vínculo longitudinal sem expor a placa.
- **Saneamento de hodômetros:** regressões negativas entre leituras consecutivas (8.816 transições negativas em 273.743 transições de abastecimento/manutenção) são tratadas no painel longitudinal via `km_diff = max(Δkm, 0)`, evitando distorções de deriva em modelos supervisionados.
- **Definição operacional do alvo preditivo:** `target_class_corretiva_t1` e `target_reg_custo_t1` representam, respectivamente, a ocorrência de manutenção corretiva e o custo aprovado na **próxima visita mensal ativa à oficina** (`t+1`), não no mês-calendário para toda a frota.

## Resumo Quantitativo dos Conjuntos de Dados

| Conjunto de Dados | Arquivo | Linhas | Colunas | Unidade de Análise |
|---|---|---:|---:|---|
| 1. Itens de Ordens de Serviço Processados | `os_itens_processados.parquet` | 350.737 | 32 | 1 linha = 1 item individual (peça ou serviço de mão de obra) vinculado a uma Ordem de Serviço. |
| 2. Ordens de Serviço Consolidadas | `os_consolidadas_processadas.parquet` | 77.867 | 30 | 1 linha = 1 Ordem de Serviço (OS) consolidada (77.867 OSs totais; 60.114 OSs no estado COBRADA). |
| 3. Ordens de Serviço com Escores de Anomalia | `os_anomalias_detectadas.parquet` | 77.867 | 32 | 1 linha = 1 Ordem de Serviço enriquecida com `flag_anomalia` e `score_anomalia`. |
| 4. Painel Longitudinal Veículo-Mês | `painel_veiculo_mes_longitudinal.parquet` | 42.278 | 25 | 1 linha = 1 visita mensal ativa de um veículo à oficina (`veiculo_id`. `ano_mes`). |
| 5. Benchmark Sintético de Portabilidade Computacional | `base_institucional_b_benchmark.parquet` | 5.000 | 11 | 1 linha = 1 OS simulada em schema institucional alternativo (5.000 registros). |

---

## 1. Itens de Ordens de Serviço Processados (`os_itens_processados.parquet`)

- **Caminho no repositório:** `dissertacao_frotas/dados/processados/os_itens_processados.parquet`
- **Dimensões reais verificadas:** 350.737 linhas × 32 colunas
- **Origem:** Extração bruta `Geral_de_OS_23439885_202609110934.csv` (SEA/SC) saneada pelo Script 02 (`02_preprocessamento.py`).
- **Unidade de análise:** 1 linha = 1 item individual (peça ou serviço de mão de obra) vinculado a uma Ordem de Serviço.
- **Uso na dissertação:** Auditoria financeira item a item, conciliação de orçamento × valor aprovado (R$ 138.759.653,82) × glosas fiscais e agregação para OS.
- **Proteção LGPD:** Placa original removida e substituída por `veiculo_id` (pseudonimização SHA-256 de 12 caracteres hexadecimais).

| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |
|---|---|---:|---:|---|
| `cd_manutencao_oficina` | `int64` | 100.0% | 77.867 | Código identificador único da Ordem de Serviço (OS) no sistema corporativo de gestão de frotas. |
| `cd_manutencao_oficina_item` | `int64` | 100.0% | 349.443 | Código identificador único do item (peça ou mão de obra) dentro da Ordem de Serviço. |
| `veiculo_id` | `str` | 100.0% | 7.580 | Identificador pseudonimizado do veículo (SHA-256 truncado em 12 hex sobre a placa normalizada; conformidade LGPD art. 13. § 4º). |
| `ds_veiculomodelo` | `str` | 100.0% | 588 | Descrição padronizada do modelo comercial do veículo (ex.: GOL 1.6. S10. RANGER). |
| `ds_familia` | `str` | 100.0% | 16 | Família/categoria funcional do veículo na frota estadual (ex.: AUTOMÓVEL. CAMINHONETE. MOTOCICLETA). |
| `nr_anoveiculo` | `int64` | 100.0% | 52 | Ano de fabricação/modelo do veículo conforme cadastro da OS. |
| `idade_veiculo` | `int64` | 100.0% | 50 | Idade calculada do veículo na data de referência do registro (em anos). |
| `nr_quilometragem` | `int64` | 100.0% | 47.175 | Leitura do hodômetro (km) informada na abertura da OS após saneamento de valores inválidos. |
| `cd_estabelecimento` | `int64` | 100.0% | 1.120 | Código cadastral da oficina mecânica ou concessionária credenciada executora do serviço. |
| `ds_tipoestabelecimento` | `str` | 100.0% | 22 | Categoria técnica do estabelecimento credenciado (ex.: MECÂNICA GERAL. CONCESSIONÁRIA. AUTO ELÉTRICA). |
| `ds_os_status` | `str` | 100.0% | 11 | Situação administrativa da OS no ciclo financeiro (ex.: COBRADA. CANCELADA. REPROVADA. EM APROVAÇÃO). |
| `tipo_manutencao_oficina` | `str` | 100.0% | 2 | Classificação textual da manutenção executada (CORRETIVA ou PREVENTIVA). |
| `tipo_manutencao_codigo` | `str` | 90.7% | 9 | Código operacional complementar do tipo de manutenção no sistema de origem (pode ser nulo em registros legados). |
| `ds_grupo_peca` | `str` | 100.0% | 16 | Grupo/subsistema automotivo ao qual pertence o componente (ex.: MOTOR. FREIOS. SUSPENSÃO). |
| `ds_peca` | `str` | 100.0% | 4.097 | Descrição do componente/peça substituído ou reparado no item da OS. |
| `ds_fabricante_peca` | `str` | 45.4% | 2.017 | Marca/fabricante da peça aplicada (preenchimento opcional na origem). |
| `ds_mao_de_obra` | `str` | 100.0% | 116 | Descrição do serviço de mão de obra mecânica associado ao item. |
| `nr_quantidade_pecas` | `float64` | 100.0% | 197 | Quantidade física de unidades da peça aplicadas no item. |
| `nr_quantidade_hora_mao_de_obra` | `float64` | 100.0% | 2.023 | Quantidade de horas técnicas de mão de obra autorizadas no item. |
| `valor_peca_orcado` | `float64` | 100.0% | 36.363 | Valor monetário inicialmente orçado pela oficina para a peça (R$). |
| `Valor_Aprovado_Peca` | `float64` | 100.0% | 29.789 | Valor monetário aprovado pela fiscalização técnica para a peça (R$). |
| `valor_mo_orcado` | `float64` | 100.0% | 8.758 | Valor monetário inicialmente orçado pela oficina para a mão de obra (R$). |
| `Valor_Aprovado_MaoDeObra` | `float64` | 100.0% | 7.394 | Valor monetário aprovado pela fiscalização técnica para a mão de obra (R$). |
| `vl_orcado` | `float64` | 100.0% | 48.388 | Valor total orçado do item (peça + mão de obra. em R$). |
| `Valor_Aprovado` | `float64` | 100.0% | 40.169 | Valor total aprovado do item após análise/glosa da fiscalização (R$). |
| `dt_transacao` | `datetime64[us]` | 76.2% | 59.997 | Data/hora de registro da transação financeira da OS (presente majoritariamente em OSs efetivamente faturadas). |
| `dt_entrada_veiculo_oficina` | `datetime64[us]` | 100.0% | 73.478 | Data/hora de entrada do veículo na oficina credenciada. |
| `dt_aprovacao_os` | `datetime64[us]` | 78.8% | 61.886 | Data/hora de aprovação formal do orçamento da OS pela gestão. |
| `dt_conclusao_servico` | `datetime64[us]` | 76.5% | 50.456 | Data/hora de conclusão técnica dos serviços na oficina. |
| `ano_mes` | `str` | 100.0% | 71 | Competência mensal da manutenção no formato `YYYY-MM`. |
| `cd_cliente` | `int64` | 100.0% | 35 | Código numérico do órgão/unidade gestora contratante no sistema estadual. |
| `orgao_gestor` | `str` | 95.6% | 1.811 | Sigla/identificação da Secretaria de Estado ou órgão responsável pelo veículo (ex.: PMSC. PCSC. SES. CBMSC). |

---

## 2. Ordens de Serviço Consolidadas (`os_consolidadas_processadas.parquet`)

- **Caminho no repositório:** `dissertacao_frotas/dados/processados/os_consolidadas_processadas.parquet`
- **Dimensões reais verificadas:** 77.867 linhas × 30 colunas
- **Origem:** Agregação por `cd_manutencao_oficina` produzida pelo Script 02 (`02_preprocessamento.py`).
- **Unidade de análise:** 1 linha = 1 Ordem de Serviço (OS) consolidada (77.867 OSs totais; 60.114 OSs no estado COBRADA).
- **Uso na dissertação:** Análise descritiva (Script 03), detecção de anomalias (Script 05), grafo bipartido veículo–oficina (Script 06) e validação temporal complementar (Protocolo A).
- **Proteção LGPD:** Sem placas em texto claro ou dados pessoais de condutores; veículos identificados exclusivamente por `veiculo_id`.

| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |
|---|---|---:|---:|---|
| `cd_manutencao_oficina` | `int64` | 100.0% | 77.867 | Código identificador único da Ordem de Serviço (OS) no sistema corporativo de gestão de frotas. |
| `veiculo_id` | `str` | 100.0% | 7.580 | Identificador pseudonimizado do veículo (SHA-256 truncado em 12 hex sobre a placa normalizada; conformidade LGPD art. 13. § 4º). |
| `ds_veiculomodelo` | `str` | 100.0% | 588 | Descrição padronizada do modelo comercial do veículo (ex.: GOL 1.6. S10. RANGER). |
| `ds_familia` | `str` | 100.0% | 16 | Família/categoria funcional do veículo na frota estadual (ex.: AUTOMÓVEL. CAMINHONETE. MOTOCICLETA). |
| `nr_anoveiculo` | `int64` | 100.0% | 52 | Ano de fabricação/modelo do veículo conforme cadastro da OS. |
| `idade_veiculo` | `int64` | 100.0% | 50 | Idade calculada do veículo na data de referência do registro (em anos). |
| `nr_quilometragem` | `int64` | 100.0% | 47.175 | Leitura do hodômetro (km) informada na abertura da OS após saneamento de valores inválidos. |
| `cd_estabelecimento` | `int64` | 100.0% | 1.120 | Código cadastral da oficina mecânica ou concessionária credenciada executora do serviço. |
| `ds_tipoestabelecimento` | `str` | 100.0% | 22 | Categoria técnica do estabelecimento credenciado (ex.: MECÂNICA GERAL. CONCESSIONÁRIA. AUTO ELÉTRICA). |
| `ds_os_status` | `str` | 100.0% | 11 | Situação administrativa da OS no ciclo financeiro (ex.: COBRADA. CANCELADA. REPROVADA. EM APROVAÇÃO). |
| `tipo_manutencao_oficina` | `str` | 100.0% | 2 | Classificação textual da manutenção executada (CORRETIVA ou PREVENTIVA). |
| `tipo_manutencao_codigo` | `str` | 91.2% | 9 | Código operacional complementar do tipo de manutenção no sistema de origem (pode ser nulo em registros legados). |
| `cd_cliente` | `int64` | 100.0% | 35 | Código numérico do órgão/unidade gestora contratante no sistema estadual. |
| `orgao_gestor` | `str` | 94.8% | 1.811 | Sigla/identificação da Secretaria de Estado ou órgão responsável pelo veículo (ex.: PMSC. PCSC. SES. CBMSC). |
| `dt_transacao` | `datetime64[us]` | 77.2% | 59.997 | Data/hora de registro da transação financeira da OS (presente majoritariamente em OSs efetivamente faturadas). |
| `dt_entrada_veiculo_oficina` | `datetime64[us]` | 100.0% | 73.478 | Data/hora de entrada do veículo na oficina credenciada. |
| `dt_aprovacao_os` | `datetime64[us]` | 79.5% | 61.886 | Data/hora de aprovação formal do orçamento da OS pela gestão. |
| `dt_conclusao_servico` | `datetime64[us]` | 77.5% | 50.456 | Data/hora de conclusão técnica dos serviços na oficina. |
| `data_referencia` | `datetime64[us]` | 100.0% | 77.485 | Data canônica de referência usada para ordenação temporal e corte treino/teste sem vazamento futuro. |
| `ano_mes` | `str` | 100.0% | 71 | Competência mensal da manutenção no formato `YYYY-MM`. |
| `qtd_itens_os` | `int64` | 100.0% | 67 | Número total de itens (peças + serviços) pertencentes à Ordem de Serviço. |
| `qtd_pecas_os` | `float64` | 100.0% | 547 | Somatório das quantidades de peças aplicadas na OS. |
| `qtd_horas_mo_os` | `float64` | 100.0% | 3.559 | Somatório das horas de mão de obra autorizadas na OS. |
| `vl_orcado_total` | `float64` | 100.0% | 35.241 | Valor total inicialmente orçado pela oficina para toda a OS (R$). |
| `vl_aprovado_total` | `float64` | 100.0% | 29.398 | Valor total aprovado pela gestão estadual para toda a OS (R$). |
| `vl_aprovado_pecas` | `float64` | 100.0% | 23.502 | Parcela do valor aprovado da OS correspondente a peças (R$). |
| `vl_aprovado_mo` | `float64` | 100.0% | 9.432 | Parcela do valor aprovado da OS correspondente a mão de obra (R$). |
| `duracao_reparo_horas` | `float64` | 100.0% | 28.246 | Tempo decorrido entre entrada na oficina e conclusão do serviço (em horas; registros negativos truncados a zero). |
| `vl_glosa_fiscal` | `float64` | 100.0% | 11.953 | Diferença entre valor orçado e valor aprovado na OS (`max(vl_orcado_total - vl_aprovado_total. 0)`. em R$). |
| `teve_glosa` | `int64` | 100.0% | 2 | Indicador binário (`1` = houve redução/glosa financeira sobre o orçamento; `0` = caso contrário). |

---

## 3. Ordens de Serviço com Escores de Anomalia (`os_anomalias_detectadas.parquet`)

- **Caminho no repositório:** `dissertacao_frotas/dados/processados/os_anomalias_detectadas.parquet`
- **Dimensões reais verificadas:** 77.867 linhas × 32 colunas
- **Origem:** Enriquecimento de `os_consolidadas_processadas.parquet` pelo Script 05 (`05_deteccao_anomalias.py`, Isolation Forest).
- **Unidade de análise:** 1 linha = 1 Ordem de Serviço enriquecida com `flag_anomalia` e `score_anomalia`.
- **Uso na dissertação:** Triagem não supervisionada de OSs atípicas (662 OSs sinalizadas; 0,85% do total) para priorização de conferência humana — não caracteriza irregularidade comprovada.
- **Proteção LGPD:** Mesma camada pseudonimizada da base de OSs consolidadas.

| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |
|---|---|---:|---:|---|
| `cd_manutencao_oficina` | `int64` | 100.0% | 77.867 | Código identificador único da Ordem de Serviço (OS) no sistema corporativo de gestão de frotas. |
| `veiculo_id` | `str` | 100.0% | 7.580 | Identificador pseudonimizado do veículo (SHA-256 truncado em 12 hex sobre a placa normalizada; conformidade LGPD art. 13. § 4º). |
| `ds_veiculomodelo` | `str` | 100.0% | 588 | Descrição padronizada do modelo comercial do veículo (ex.: GOL 1.6. S10. RANGER). |
| `ds_familia` | `str` | 100.0% | 16 | Família/categoria funcional do veículo na frota estadual (ex.: AUTOMÓVEL. CAMINHONETE. MOTOCICLETA). |
| `nr_anoveiculo` | `int64` | 100.0% | 52 | Ano de fabricação/modelo do veículo conforme cadastro da OS. |
| `idade_veiculo` | `int64` | 100.0% | 50 | Idade calculada do veículo na data de referência do registro (em anos). |
| `nr_quilometragem` | `int64` | 100.0% | 47.175 | Leitura do hodômetro (km) informada na abertura da OS após saneamento de valores inválidos. |
| `cd_estabelecimento` | `int64` | 100.0% | 1.120 | Código cadastral da oficina mecânica ou concessionária credenciada executora do serviço. |
| `ds_tipoestabelecimento` | `str` | 100.0% | 22 | Categoria técnica do estabelecimento credenciado (ex.: MECÂNICA GERAL. CONCESSIONÁRIA. AUTO ELÉTRICA). |
| `ds_os_status` | `str` | 100.0% | 11 | Situação administrativa da OS no ciclo financeiro (ex.: COBRADA. CANCELADA. REPROVADA. EM APROVAÇÃO). |
| `tipo_manutencao_oficina` | `str` | 100.0% | 2 | Classificação textual da manutenção executada (CORRETIVA ou PREVENTIVA). |
| `tipo_manutencao_codigo` | `str` | 91.2% | 9 | Código operacional complementar do tipo de manutenção no sistema de origem (pode ser nulo em registros legados). |
| `cd_cliente` | `int64` | 100.0% | 35 | Código numérico do órgão/unidade gestora contratante no sistema estadual. |
| `orgao_gestor` | `str` | 94.8% | 1.811 | Sigla/identificação da Secretaria de Estado ou órgão responsável pelo veículo (ex.: PMSC. PCSC. SES. CBMSC). |
| `dt_transacao` | `datetime64[us]` | 77.2% | 59.997 | Data/hora de registro da transação financeira da OS (presente majoritariamente em OSs efetivamente faturadas). |
| `dt_entrada_veiculo_oficina` | `datetime64[us]` | 100.0% | 73.478 | Data/hora de entrada do veículo na oficina credenciada. |
| `dt_aprovacao_os` | `datetime64[us]` | 79.5% | 61.886 | Data/hora de aprovação formal do orçamento da OS pela gestão. |
| `dt_conclusao_servico` | `datetime64[us]` | 77.5% | 50.456 | Data/hora de conclusão técnica dos serviços na oficina. |
| `data_referencia` | `datetime64[us]` | 100.0% | 77.485 | Data canônica de referência usada para ordenação temporal e corte treino/teste sem vazamento futuro. |
| `ano_mes` | `str` | 100.0% | 71 | Competência mensal da manutenção no formato `YYYY-MM`. |
| `qtd_itens_os` | `int64` | 100.0% | 67 | Número total de itens (peças + serviços) pertencentes à Ordem de Serviço. |
| `qtd_pecas_os` | `float64` | 100.0% | 547 | Somatório das quantidades de peças aplicadas na OS. |
| `qtd_horas_mo_os` | `float64` | 100.0% | 3.559 | Somatório das horas de mão de obra autorizadas na OS. |
| `vl_orcado_total` | `float64` | 100.0% | 35.241 | Valor total inicialmente orçado pela oficina para toda a OS (R$). |
| `vl_aprovado_total` | `float64` | 100.0% | 29.398 | Valor total aprovado pela gestão estadual para toda a OS (R$). |
| `vl_aprovado_pecas` | `float64` | 100.0% | 23.502 | Parcela do valor aprovado da OS correspondente a peças (R$). |
| `vl_aprovado_mo` | `float64` | 100.0% | 9.432 | Parcela do valor aprovado da OS correspondente a mão de obra (R$). |
| `duracao_reparo_horas` | `float64` | 100.0% | 28.246 | Tempo decorrido entre entrada na oficina e conclusão do serviço (em horas; registros negativos truncados a zero). |
| `vl_glosa_fiscal` | `float64` | 100.0% | 11.953 | Diferença entre valor orçado e valor aprovado na OS (`max(vl_orcado_total - vl_aprovado_total. 0)`. em R$). |
| `teve_glosa` | `int64` | 100.0% | 2 | Indicador binário (`1` = houve redução/glosa financeira sobre o orçamento; `0` = caso contrário). |
| `flag_anomalia` | `int64` | 100.0% | 2 | Indicador binário do Isolation Forest (`1` = OS sinalizada como atípica para triagem humana; `0` = comportamento regular). |
| `score_anomalia` | `float64` | 100.0% | 72.732 | Escore contínuo de anomalia produzido pelo Isolation Forest (valores mais extremos indicam maior atipicidade multivariada). |

---

## 4. Painel Longitudinal Veículo-Mês (`painel_veiculo_mes_longitudinal.parquet`)

- **Caminho no repositório:** `dissertacao_frotas/dados/processados/painel_veiculo_mes_longitudinal.parquet`
- **Dimensões reais verificadas:** 42.278 linhas × 25 colunas
- **Origem:** Integração longitudinal de manutenção (M) + cadastro patrimonial (P) gerada pelo Script 02 (`02_preprocessamento.py`).
- **Unidade de análise:** 1 linha = 1 visita mensal ativa de um veículo à oficina (`veiculo_id`, `ano_mes`).
- **Uso na dissertação:** Treino (até dez/2024) e teste holdout (jan/2025–jul/2026) dos modelos preditivos (Script 04), ablação H1 (Script 04b), benchmark SVR/SVC H2 (Script 04c), XAI SHAP/LIME (Scripts 07/07b) e entrada empírica do MILP S0 (Script 08).
- **Proteção LGPD:** Chave primária pseudonimizada (`veiculo_id`); valores patrimoniais agregados sem dados pessoais.

| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |
|---|---|---:|---:|---|
| `veiculo_id` | `str` | 100.0% | 5.914 | Identificador pseudonimizado do veículo (SHA-256 truncado em 12 hex sobre a placa normalizada; conformidade LGPD art. 13. § 4º). |
| `ano_mes` | `str` | 100.0% | 62 | Competência mensal da manutenção no formato `YYYY-MM`. |
| `custo_mes` | `float64` | 100.0% | 24.098 | Custo total aprovado de manutenção do veículo naquela competência mensal ativa (R$). |
| `vl_pecas_mes` | `float64` | 100.0% | 19.855 | Somatório mensal aprovado de peças para o veículo (R$). |
| `vl_mo_mes` | `float64` | 100.0% | 8.730 | Somatório mensal aprovado de mão de obra para o veículo (R$). |
| `qtd_os_mes` | `int64` | 100.0% | 8 | Quantidade de OSs registradas para o veículo naquela competência mensal. |
| `qtd_corretivas_mes` | `int64` | 100.0% | 9 | Quantidade de OSs de manutenção corretiva do veículo naquele mês. |
| `qtd_preventivas_mes` | `int64` | 100.0% | 6 | Quantidade de OSs de manutenção preventiva do veículo naquele mês. |
| `km_max` | `int64` | 100.0% | 32.387 | Maior leitura válida de hodômetro (km) registrada para o veículo no mês. |
| `ano_veiculo` | `int64` | 100.0% | 50 | Ano de fabricação do veículo no painel longitudinal. |
| `idade_veiculo` | `int64` | 100.0% | 48 | Idade calculada do veículo na data de referência do registro (em anos). |
| `familia` | `str` | 100.0% | 16 | Família/categoria funcional do veículo no painel longitudinal. |
| `modelo` | `str` | 100.0% | 499 | Modelo comercial do veículo no painel longitudinal. |
| `orgao_gestor` | `str` | 95.2% | 1.447 | Sigla/identificação da Secretaria de Estado ou órgão responsável pelo veículo (ex.: PMSC. PCSC. SES. CBMSC). |
| `teve_corretiva` | `int64` | 100.0% | 2 | Indicador binário (`1` = veículo teve ao menos uma OS corretiva no mês atual `t`; `0` = apenas preventiva). |
| `patrimonio_valor_entrada` | `float64` | 100.0% | 1.064 | Valor histórico de aquisição/incorporação do bem no cadastro patrimonial estadual (R$). |
| `patrimonio_valor_liquido` | `float64` | 100.0% | 534 | Valor contábil líquido depreciado do bem no cadastro patrimonial estadual (R$). |
| `patrimonio_estado_conservacao` | `str` | 100.0% | 5 | Classificação do estado de conservação no inventário patrimonial (ex.: BOM. REGULAR. OCIOSO. INSERVÍVEL). |
| `custo_lag1` | `float64` | 100.0% | 21.265 | Custo aprovado de manutenção do veículo na visita mensal ativa imediatamente anterior (`t-1`. em R$). |
| `custo_lag2` | `float64` | 100.0% | 18.801 | Custo aprovado de manutenção do veículo duas visitas mensais ativas antes (`t-2`. em R$). |
| `os_lag1` | `float64` | 100.0% | 9 | Quantidade de OSs do veículo na visita mensal ativa anterior (`t-1`). |
| `corretivas_lag1` | `float64` | 100.0% | 9 | Quantidade de OSs corretivas do veículo na visita mensal ativa anterior (`t-1`). |
| `km_diff` | `float64` | 100.0% | 12.944 | Incremento de quilometragem entre visitas consecutivas saneado por `max(Δkm. 0)` (elimina regressões negativas de hodômetro). |
| `target_class_corretiva_t1` | `int64` | 100.0% | 2 | Alvo binário da classificação: ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina (`t+1`). |
| `target_reg_custo_t1` | `float64` | 100.0% | 24.153 | Alvo contínuo da regressão: custo total aprovado na próxima visita mensal ativa à oficina (`t+1`. em R$). |

---

## 5. Benchmark Sintético de Portabilidade Computacional (`base_institucional_b_benchmark.parquet`)

- **Caminho no repositório:** `public-fleet-prescriptive-analytics/data/processed/base_institucional_b_benchmark.parquet`
- **Dimensões reais verificadas:** 5.000 linhas × 11 colunas
- **Origem:** Dataset sintético gerado programaticamente (`10_validacao_externa_institucional.py`) para testar portabilidade do código fora do esquema da SEA/SC.
- **Unidade de análise:** 1 linha = 1 OS simulada em schema institucional alternativo (5.000 registros).
- **Uso na dissertação:** Teste de portabilidade computacional do pipeline (Modo 1); não representa validação empírica externa em outro ente federativo.
- **Proteção LGPD:** 100% sintético (nenhum dado real de pessoas, veículos ou órgãos públicos).

| Coluna | Tipo (`dtype`) | Preenchimento | Distintos | Descrição Semântica |
|---|---|---:|---:|---|
| `id_os` | `str` | 100.0% | 5.000 | Identificador sintético da OS no benchmark de portabilidade computacional (Base B). |
| `id_veiculo` | `str` | 100.0% | 500 | Identificador sintético do veículo no benchmark de portabilidade computacional (Base B). |
| `tipo_veiculo` | `str` | 100.0% | 5 | Categoria veicular simulada na Base B (ex.: UTILITÁRIO. CAMINHÃO. SEDAN). |
| `idade_veiculo` | `int64` | 100.0% | 11 | Idade calculada do veículo na data de referência do registro (em anos). |
| `valor_venal` | `float64` | 100.0% | 500 | Valor venal simulado do bem na Base B (R$). |
| `km_acumulado` | `float64` | 100.0% | 5.000 | Quilometragem acumulada simulada do veículo na Base B (km). |
| `data_os` | `datetime64[us]` | 100.0% | 5.000 | Data simulada da OS na Base B para teste de corte temporal. |
| `mes_periodo` | `int64` | 100.0% | 36 | Índice inteiro do mês no horizonte simulado da Base B. |
| `custo_total` | `float64` | 100.0% | 5.000 | Custo simulado da OS na Base B (R$). |
| `aprovado_fiscal` | `bool` | 100.0% | 2 | Indicador booleano simulado de aprovação fiscal na Base B. |
| `rotulo_risco_critico` | `int64` | 100.0% | 2 | Alvo binário simulado de alto risco para teste de portabilidade do classificador na Base B. |
