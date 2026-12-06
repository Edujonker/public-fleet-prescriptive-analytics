# Modelo de avaliação da qualidade da PBS

Gerado por `scripts/pbs_modelo_qualidade.py` em 06/12/2026, a partir de `revisao_sistematica/dados/`.

## 1. Funil PRISMA

| Etapa | Registros | Retenção |
|---|---:|---:|
| Identificados (bases e outros métodos) | 5.320 | – |
| Únicos após duplicatas | 3.010 | 56,6% |
| Aprovados nos critérios objetivos | 2.150 | 71,4% |
| Mantidos na triagem por título e resumo | 855 | 39,8% |
| Textos completos recuperados | 230 | 26,9% |
| Incluídos (bases e outros métodos) | 190 | 82,6% |

Rendimento das bases e outros métodos: 3,6% dos registros identificados foram incluídos. O snowballing, que entra direto no texto completo, teve 297 textos buscados, 86 recuperados e 55 incluídos, para 245 estudos no total.

Viés de disponibilidade (textos recuperados x não recuperados):

- **Grupo de fonte:** χ² = 20,40, gl = 2, p = 0,0000, V de Cramér = 0,133. Taxa de recuperação: bases: 18,7%; outros: 32,5%; snowballing: 29,0%.
- **Ano de publicação:** χ² = 5,18, gl = 3, p = 0,1591, V de Cramér = 0,067. Taxa de recuperação: até 2022: 35,3%; 2023–2024: 29,8%; 2025: 27,1%; 2026: 25,1%.

## 2. Índice de qualidade

Os 245 estudos incluídos têm Q médio de 6,80 em 8 (desvio-padrão 1,26).

| Faixa | Pesos iguais | Peso 2 em Q3 |
|---|---:|---:|
| alta | 209 | 187 |
| média | 32 | 51 |
| baixa | 4 | 7 |

Mudar o peso de Q3 reclassifica 25 estudos.
Alfa de Cronbach dos quatro itens: 0,408. Correlação de Spearman entre Q e o tamanho do texto: ρ = 0,485 (p = 0,0000).

Análise de sensibilidade (todos os incluídos x só qualidade alta, pesos iguais):

| Indicador | Todos | Qualidade alta | Diferença (p.p.) |
|---|---:|---:|---:|
| sem validação da explicação (XAI) | 61,6% (151/245) | 58,9% (123/209) | -2,8 |
| validação com usuários | 20,4% (50/245) | 21,1% (44/209) | 0,6 |
| métricas de fidelidade ou estabilidade | 24,5% (60/245) | 27,3% (57/209) | 2,8 |
| contexto público | 17,1% (42/245) | 17,2% (36/209) | 0,1 |
| proposta conceitual (sem avaliação) | 14,7% (36/245) | 8,1% (17/209) | -6,6 |
| estudo de caso com dados reais | 11,8% (29/245) | 13,4% (28/209) | 1,6 |

## 3. Confiabilidade da triagem automática

Situação: **aguardando avaliação humana**.

Tamanho de amostra para estimar o kappa (p_o = 0,85 e p_e = 0,50 esperados; z = 1,96): d=0.1: 196 registros; d=0.15: 88 registros; d=0.2: 49 registros.
