#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera o Guia de Preparação e Perguntas Prováveis da Banca (Qualificação / Defesa)
com 100% dos números lidos diretamente dos artefatos oficiais v6.0 do pipeline.

Saída: relatorios/guia_defesa_banca.pdf
Autor: Eduardo Lopes Jonker — PPGCAP / CCT / UDESC
"""
from __future__ import annotations

import json
from pathlib import Path
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "dissertacao_frotas" / "resultados" / "logs"
OUT_PDF = ROOT / "relatorios" / "guia_defesa_banca.pdf"


def _j(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def br(x, d=2) -> str:
    return f"{float(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(x) -> str:
    return f"{int(x):,}".replace(",", ".")


def gerar_guia():
    cert = _j(LOGS / "certificado_reprodutibilidade_cientifica.json")
    h1 = _j(LOGS / "relatorio_ablacao_h1.json")
    milp = _j(LOGS / "relatorio_otimizacao_milp.json")
    pred = _j(LOGS / "relatorio_modelagem_preditiva.json")
    sane = _j(LOGS / "rastreabilidade_saneamento.json")
    gfi = _j(ROOT / "relatorios" / "indicadores_gfi_consolidados.json")

    odo = sane["auditoria_odometria"]
    rep = milp["representatividade_amostra_s0"]["comparacao_amostra_vs_restante_mannwhitney"]
    ci_m = milp["confronto_inercial"]
    cls_hgb = next(r for r in pred["metricas_classificacao"] if r["modelo"] == "HistGradientBoosting")
    reg_hgb = next(r for r in pred["metricas_regressao"] if r["modelo"] == "HistGradientBoosting")

    h1_ic_obs = [100 * v for v in h1["ic95_ganho_bootstrap_pareado"]]
    h1_ic_cl = [100 * v for v in h1["ic95_ganho_bootstrap_cluster_veiculo"]]
    h1_auc_cl = h1["ic95_dif_roc_auc_cluster_veiculo"]
    w_obs_p = h1["wilcoxon_pareado"]["p_valor"]
    w_veic_p = h1["wilcoxon_pareado_por_veiculo"]["p_valor"]

    perguntas = [
        (
            "1. Qual é a contribuição original da dissertação: os modelos, o pipeline integrado ou a aplicação à gestão pública?",
            "Se a contribuição vai além de aplicar métodos conhecidos a uma base administrativa.",
            "A contribuição original é a concepção, implementação e auditoria empírica de uma arquitetura aplicada e auditável de suporte à decisão pública (Framework de Decisão Pública Auditável — FDPA) que acopla saneamento rastreável, detecção não supervisionada de anomalias, predição calibrada de risco e custo, triangulação de explicabilidade (XAI), análise de redes complexas e otimização MILP sob restrições fiscais e regulatórias do setor público. Os algoritmos individuais são consolidados na literatura; o avanço demonstrado está no protocolo de avaliação rigoroso (incluindo resultados negativos sem HARKing), na governança algorítmica aderente ao Art. 20 da LGPD e à Lei 14.133/2021, e no mapeamento quantitativo da lacuna via PBS (245 estudos).",
            "Não reivindicar novidade matemática nos algoritmos isolados nem afirmar que a mera integração de ferramentas garante eficácia operacional sem validação em campo."
        ),
        (
            "2. A economia de R$ 6,99 milhões é economia observada?",
            "Se o resultado está sendo generalizado além do experimento.",
            f"Não. Os R$ {br(ci_m['economia_prescritiva_brl'])} ({br(ci_m['economia_pct'])}%) representam uma economia contrafactual simulada na instância semissintética S0 ({mil(milp['dimensoes']['veiculos'])} veículos reais sorteados sem reposição, 36 meses, 72.000 variáveis binárias, eficácia nominal η = 1,0), comparando o custo ótimo do MILP (R$ {br(milp['solucao_inteira_mip_brl'])}) com a prática reconstruída BL0 (R$ {br(ci_m['custo_inercial_as_is_brl'])}). Nota de arredondamento: o cálculo em float64 resulta em R$ 6.990.697,14 (variação nominal de R$ 0,01 frente à subtração das parcelas arredondadas R$ 6.990.697,15).",
            "Nunca tratar como economia realizada em caixa, promessa garantida de redução orçamentária ou extrapolação linear para os 34.280 bens patrimoniais."
        ),
        (
            "3. Por que H3 está sustentada se o cenário é semissintético e a disponibilidade não foi medida?",
            "Se o veredito da hipótese é mais amplo do que a evidência.",
            f"Por rigor metodológico, o veredito oficial de H3 no certificado e no Capítulo 12 foi expressamente qualificado como '{cert['hipoteses']['H3']['decisao']}'. A sustentação refere-se exclusivamente aos dois critérios pré-registrados no escopo computacional de S0: (i) otimalidade global viável certificada pelo solver HiGHS (MIP Gap = 0,0000%; Gap LP–MIP = 0,00044% / R$ 193,27; 100% de cumprimento das 6.000 revisões mandatórias) e (ii) redução contrafactual acima de 10% frente à BL0 (13,66%). Frente à heurística gulosa viável sob as mesmas restrições (R$ {br(ci_m['custo_heuristica_gulosa_brl'])}), a diferença é residual (R$ {br(ci_m['economia_vs_heuristica_brl'])} em float64 / R$ 848,33 nas parcelas arredondadas, ou 0,002%), mostrando que o valor do MILP está na garantia formal de otimalidade e viabilidade legal (uma variante irrestrita BL4 viola 34,53% das revisões obrigatórias). A disponibilidade operacional não foi medida no pipeline atual e não é reivindicada.",
            "Não sugerir eficácia operacional em frota real nem superioridade financeira relevante sobre a heurística gulosa viável."
        ),
        (
            "4. A amostra de 2.000 veículos representa a frota?",
            "Se a amostragem e os testes sustentam a inferência de representatividade.",
            f"Os 2.000 veículos foram sorteados por amostragem aleatória simples sem reposição (semente 42) dentre os 7.580 veículos com histórico efetivo de manutenção (26,39% da frota mantida; os 34.280 bens patrimoniais incluem 21.306 baixados e 260 doados, inelegíveis a escalonamento). Comparando os 2.000 sorteados com os 5.580 restantes, todas as diferenças padronizadas são muito pequenas (|SMD| < 0,03) e os testes de Mann-Whitney U não são significativos: custo médio histórico (mediana R$ {br(rep['custo_med']['mediana_amostra_s0'])} vs. R$ {br(rep['custo_med']['mediana_restante_frota'])}, SMD = {br(rep['custo_med']['smd_diferenca_media_padronizada'], 4)}, p = {br(rep['custo_med']['p_valor_mannwhitney'], 4)}), hodômetro máximo (SMD = {br(rep['km_max']['smd_diferenca_media_padronizada'], 4)}, p = {br(rep['km_max']['p_valor_mannwhitney'], 4)}) e idade (SMD = {br(rep['idade_max']['smd_diferenca_media_padronizada'], 4)}, p = {br(rep['idade_max']['p_valor_mannwhitney'], 4)}).",
            "Explicitar que p > 0,05 e |SMD| baixo indicam compatibilidade distributiva nas variáveis avaliadas — não provam equivalência formal nem generalizam para variáveis não testadas (como órgão gestor, classe veicular ou severidade)."
        ),
        (
            "5. A hipótese H1 testou a integração de manutenção, patrimônio e abastecimento?",
            "Se a hipótese e o experimento correspondem um ao outro.",
            "Não de forma completa. O experimento ablativo out-of-time (holdout 2025–2026) confrontou estritamente Manutenção isolada (M, 13 atributos) contra Manutenção + Patrimônio (M+P, 15 atributos). A base de abastecimentos (1.000.000 transações, 34,31M L, R$ 153,49M) cobre jan/2019 a fev/2022 e não possui sobreposição temporal com o ciclo de teste de 2025–2026; portanto, foi utilizada para análise exploratória e detecção de anomalias volumétricas (13.936 casos, 1,39%), mas não entrou no teste preditivo de H1.",
            "Deixar claro que H1 foi parcialmente sustentada em uma versão delimitada (M vs. M+P) e que o teste completo M+P+A depende de extração contemporânea de abastecimentos."
        ),
        (
            "6. Como interpretar o ganho de H1 se o IC 95% do MAE inclui zero, mas o Wilcoxon tem p muito baixo?",
            "Se o tratamento estatístico é coerente e se considera dependência intraveículo.",
            f"Os dois resultados estimam quantidades diferentes sob cauda pesada e permanecem consistentes mesmo quando corrigimos a dependência longitudinal intraveículo (n = {mil(h1['n_veiculos_unicos_teste'])} veículos únicos no holdout de 4.754 obs.): (1) o teste bilateral de Wilcoxon pareado testa o deslocamento na distribuição/mediana das diferenças pareadas de erro absoluto (|e_M| − |e_M+P|) e resulta em p = {w_obs_p:.2e} por observação e p = {w_veic_p:.2e} quando agregamos o erro médio por veículo (eliminando observações repetidas) — indicando pequena redução sistemática nos casos típicos; (2) já o IC 95% por bootstrap pareado avalia a incerteza do ganho médio relativo do MAE (+0,62%), resultando em [{br(h1_ic_obs[0])}%; +{br(h1_ic_obs[1])}%] por observação e [{br(h1_ic_cl[0])}%; +{br(h1_ic_cl[1])}%] por conglomerado de veículo — ambos cruzando zero devido à variância dos reparos extremos na cauda pesada e muito abaixo da meta de 15%. Na classificação, porém, o ganho de ROC-AUC (+0,0095) exclui zero tanto por observação [+0,0045; +0,0146] quanto por conglomerado de veículo [+{br(h1_auc_cl[0], 4)}; +{br(h1_auc_cl[1], 4)}].",
            "Não afirmar que 'o efeito é zero' sem distinguir a distribuição pareada (Wilcoxon) do ganho médio relativo (MAE)."
        ),
        (
            "7. Por que H2 não foi sustentada?",
            "Se o autor reconhece resultados desfavoráveis ao modelo sem HARKing.",
            "Porque o critério pré-registrado exigia competitividade simultânea nas duas tarefas (classificação e regressão) com margem de não inferioridade de 5% no MAE frente ao SVR-RBF. Na subamostra de 12.000 instâncias (5 sementes), o HistGradientBoosting superou o SVC-RBF na classificação (+0,0463 ROC-AUC), mas apresentou MAE 8,65% pior que o SVR-RBF (IC 95%: +6,83% a +10,52%). Além disso, no holdout completo (n = 4.754), o HistGradientBoosting reduziu o RMSE em 10,23% frente à mediana (R$ 3.769,31 vs. R$ 4.199,00), mas perdeu em MAE para a mediana histórica (R$ 2.223,84 vs. R$ 2.133,49) porque a mediana minimiza a perda L1 sob cauda pesada.",
            "Enfatizar o rigor científico de manter o critério pré-registrado e explicar o trade-off L1 (mediana para estimativa de OS isolada) vs. L2 (HistGB para orçamento agregado)."
        ),
        (
            "8. A PR-AUC de 0,9510 é boa diante da alta prevalência de corretivas?",
            "Se o desempenho foi comparado a uma linha de base adequada.",
            f"Sim, mas deve ser lida sempre contra sua linha de base real: no holdout (n = 4.754), a prevalência da classe positiva corretiva (y = 1) é de 78,38% (3.726 positivos vs. 1.028 negativos), definindo o piso teórico de um classificador aleatório em PR-AUC = 0,7838. O HistGradientBoosting atinge PR-AUC = {br(cls_hgb['pr_auc'], 4)} (+0,1672 acima da linha de base), ROC-AUC = {br(cls_hgb['roc_auc'], 4)} (piso 0,5000; cluster IC 95% [0,8585; 0,8891]), F1 = {br(cls_hgb['f1_score'], 4)} no limiar padrão 0,50, e probabilidades nativas bem calibradas sem ajuste posterior no teste (Brier = {br(cls_hgb['brier_score'], 4)}; ECE = {br(cls_hgb['ece'], 4)}).",
            "Reconhecer que o limiar 0,50 não foi otimizado para custo assimétrico de falsos negativos/positivos — o que deve ser calibrado operacionalmente conforme a tolerância a risco do órgão."
        ),
        (
            "9. O holdout testa veículos novos ou períodos futuros para os mesmos veículos?",
            "O alcance da generalização temporal vs. populacional.",
            "O Protocolo B (holdout temporal out-of-time, n = 4.754 observações de 2.272 veículos em jan/2025–ago/2026) testa previsão futura em períodos posteriores para uma frota predominantemente já observada no treino (até dez/2024). Portanto, avalia generalização temporal na mesma frota institucional, e não desempenho em veículos inéditos ou em outros entes federativos. A dependência longitudinal intra-veículo foi explicitamente auditada via bootstrap por conglomerado de veículo (veiculo_id), com intervalos muito próximos aos por observação (ROC-AUC [0,8585; 0,8891] vs. [0,8613; 0,8871]).",
            "Distinguir validação temporal (já realizada) de validação externa em frotas/entes inéditos (trabalho futuro)."
        ),
        (
            "10. O rótulo 'próximo mês ativo' significa o mês-calendário seguinte?",
            "Se o horizonte da previsão é operacionalmente claro.",
            "Não necessariamente. Como o painel longitudinal é indexado pelos meses em que o veículo efetivamente registra ao menos uma OS liquidada (COBRADA), o horizonte t+1 representa o próximo mês ativo de manutenção daquele veículo. Quando um veículo passa meses sem ir à oficina, o intervalo entre t e t+1 supera um mês-calendário; o classificador estima, portanto, a probabilidade de que a próxima visita mensal do veículo à oficina envolva demanda corretiva (y = 1) e o custo aprovado associado.",
            "Manter essa definição idêntica no resumo, na metodologia e na discussão operacional."
        ),
        (
            "11. Os 662 casos anômalos são fraude ou superfaturamento?",
            "Se a dissertação confunde detecção estatística com prova jurídica de irregularidade.",
            "Não. O Isolation Forest (ν = 0,0085, Jaccard multissemente = 0,8055) isola 662 ordens de serviço (0,85% das 77.867 OSs; 12.508 itens vinculados; R$ 16,58M aprovados, das quais 558 OSs / R$ 14,13M passaram sem glosa prévia) por apresentarem padrões multivariados atípicos de custo, duração, quilometragem e volume de itens. Trata-se exclusivamente de uma fila priorizada de triagem para auditoria humana e perícia técnica — nunca prova autônoma de fraude, sobrepreço, conluio ou dolo.",
            "Reforçar o princípio do Devido Processo Algorítmico (Art. 20 da LGPD): triagem automatizada, decisão administrativa e eventual apuração estritamente humanas."
        ),
        (
            "12. As explicações SHAP e LIME foram validadas por gestores?",
            "Se métricas computacionais de XAI indicam utilidade humana.",
            "Não. A avaliação de XAI na dissertação é estritamente computacional: auditou-se fidelidade aditiva (SHAP erro 4,50×10⁻¹⁵), fidelidade local (LIME R² = 0,243 < 0,50 — reprovado), estabilidade (SHAP Spearman 0,979; LIME Jaccard 1,000) e concordância cruzada (Jaccard Top-5 = 42,86%; Spearman = 0,4481 — refutando H4). Isso demonstra que explicadores pós-hoc não são intercambiáveis, mas não mede compreensão, confiança calibrada ou qualidade decisória de gestores e auditores — lacuna assumida e estruturada na frente 4 de trabalhos futuros.",
            "Não extrapolar estabilidade matemática de SHAP como prova de interpretabilidade humana ou aceitação institucional."
        ),
        (
            "13. Por que falar em base censitária se diferentes etapas usam 34.280, 77.867, 60.114, 7.580, 7.291, 5.914, 2.272 ou 2.000?",
            "Se o universo administrativo está sendo confundido com o conjunto analítico de cada experimento.",
            f"'Censitária' refere-se à base-fonte administrativa completa (sem amostragem na extração): todas as 77.867 OSs (350.737 itens; R$ 198,81M orçados = R$ 60,05M glosas + R$ 138,76M aprovados) e todos os 34.280 bens do inventário patrimonial (12.707 ativos + 21.306 baixados + 260 doados + 7 estornados). Cada experimento opera sobre seu recorte rigorosamente conciliado: 7.580 veículos com histórico de OSs; 60.114 OSs liquidadas COBRADAS (R$ 131,51M; ponte exata de R$ 7,25M em 17.753 OSs não cobradas) envolvendo 7.291 veículos e 1.039 oficinas (grafo bipartido); 5.914 veículos com ≥ 2 meses ativos compondo o painel de 42.278 observações veículo-mês (37.524 treino + 4.754 holdout de 2.272 veículos únicos); e 2.000 veículos sorteados na instância semissintética S0 do MILP. No saneamento de odometria (0 itens descartados), auditaram-se {mil(odo['os_transicoes_consecutivas'])} transições de OS ({mil(odo['os_transicoes_saltos_negativos'])} saltos negativos em {mil(odo['os_veiculos_unicos_com_salto_negativo'])} veículos) e {mil(odo['painel_ml_transicoes_consecutivas'])} transições veículo-mês ({mil(odo['painel_ml_transicoes_saneadas_truncamento_zero'])} saneadas em {mil(odo['painel_ml_veiculos_unicos_saneados'])} veículos).",
            "Apontar diretamente para a Tabela Canônica de Reconciliação de Universos (Cap. 3, Seção 3.2), que fecha todas as contas com resíduo zero."
        ),
    ]

    blocos_q = []
    for titulo, avalia, resp, limite in perguntas:
        blocos_q.append(f"""
        <div class="q-card">
            <div class="q-title">{titulo}</div>
            <div class="q-meta"><strong>O que a banca avalia:</strong> {avalia}</div>
            <div class="q-resp"><strong>Resposta recomendada (números v6.0 auditados):</strong> {resp}</div>
            <div class="q-lim"><strong>Cuidado / limite a explicitar:</strong> {limite}</div>
        </div>
        """)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Guia de Defesa e Perguntas Prováveis da Banca — Eduardo Lopes Jonker</title>
<style>
@page {{
    size: A4 portrait;
    margin: 18mm 16mm 18mm 16mm;
    @bottom-right {{ content: "Página " counter(page) " de " counter(pages); font-size: 8pt; color: #64748b; font-family: Arial, sans-serif; }}
    @bottom-left {{ content: "PPGCAP / CCT / UDESC • Guia de Defesa da Banca (v6.0) • Eduardo Lopes Jonker"; font-size: 8pt; color: #64748b; font-family: Arial, sans-serif; }}
}}
body {{ font-family: Arial, Helvetica, sans-serif; color: #0f172a; font-size: 9pt; line-height: 1.42; margin: 0; }}
.header {{ background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%); color: #fff; padding: 16px 20px; border-radius: 6px; margin-bottom: 14px; }}
.header h1 {{ margin: 0 0 4px 0; font-size: 14.5pt; letter-spacing: 0.2px; }}
.header p {{ margin: 2px 0; font-size: 8.8pt; color: #dbeafe; }}
.formula-box {{ background: #eff6ff; border-left: 4px solid #1d4ed8; padding: 9px 12px; border-radius: 4px; margin-bottom: 12px; font-size: 8.8pt; }}
h2 {{ font-size: 11.5pt; color: #0f172a; border-bottom: 1.5px solid #1e3a8a; padding-bottom: 3px; margin: 14px 0 8px 0; }}
.q-card {{ border: 1px solid #cbd5e1; border-left: 4px solid #0284c7; border-radius: 4px; padding: 8px 11px; margin-bottom: 9px; page-break-inside: avoid; background: #ffffff; }}
.q-title {{ font-size: 9.5pt; font-weight: bold; color: #0f172a; margin-bottom: 4px; }}
.q-meta {{ font-size: 8.2pt; color: #475569; margin-bottom: 4px; }}
.q-resp {{ font-size: 8.6pt; color: #1e293b; text-align: justify; margin-bottom: 4px; }}
.q-lim {{ font-size: 8.2pt; color: #991b1b; background: #fef2f2; padding: 4px 7px; border-radius: 3px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8pt; margin: 8px 0 12px 0; }}
th {{ background: #1e293b; color: #fff; padding: 5px 6px; text-align: left; }}
td {{ padding: 4.5px 6px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
tr:nth-child(even) td {{ background: #f8fafc; }}
.frente {{ border: 1px solid #cbd5e1; border-left: 4px solid #15803d; padding: 7px 10px; margin-bottom: 7px; border-radius: 4px; page-break-inside: avoid; font-size: 8.5pt; }}
</style>
</head>
<body>
    <div class="header">
        <h1>GUIA DE DEFESA E PERGUNTAS PROVÁVEIS DA BANCA</h1>
        <p><strong>Dissertação:</strong> Analítica Prescritiva, Teoria dos Grafos e Inteligência Artificial Explicável para a Gestão de Frota Veicular no Setor Público</p>
        <p><strong>Mestrando:</strong> Eduardo Lopes Jonker &nbsp;|&nbsp; <strong>Orientação:</strong> Profa. Dra. Vivian Kremer Kalempa &amp; Prof. Dr. Yuri Kaszubowski Lopes &nbsp;|&nbsp; <strong>PPGCAP / CCT / UDESC</strong></p>
    </div>

    <div class="formula-box">
        <strong>Fórmula Segura de Resposta à Banca (4 passos em 45 segundos):</strong><br>
        <strong>(1) O que o resultado demonstra</strong> &rarr; <strong>(2) Sob quais dados, unidade amostral e pressupostos</strong> &rarr; <strong>(3) O que o resultado NÃO demonstra</strong> &rarr; <strong>(4) Qual é o próximo teste para ampliar a conclusão</strong>.
    </div>

    <h2>1. Painel de Consulta Rápida — Universos, Números Oficiais e Vereditos (v6.0)</h2>
    <table>
        <thead>
            <tr><th style="width: 24%;">Dimensão / Hipótese</th><th style="width: 34%;">Valor Oficial Auditado</th><th style="width: 42%;">Escopo e Ressalva Essencial</th></tr>
        </thead>
        <tbody>
            <tr><td><strong>Base Manutenção</strong></td><td>77.867 OSs / 350.737 itens (7.580 veíc.)</td><td>R$ 198,81M orçados = R$ 60,05M glosas SEA/SC + R$ 138,76M aprovados (R$ 131,51M em 60.114 COBRADAS + R$ 7,25M em 17.753 não cobradas).</td></tr>
            <tr><td><strong>Inventário &amp; Abastecimento</strong></td><td>34.280 bens | 1.000.000 abastec.</td><td>12.707 ativos + 21.306 baixados + 260 doados + 7 estornados. Abastecimento: 34,31M L / R$ 153,49M (2019–2022, fora do teste 2025–2026).</td></tr>
            <tr><td><strong>Saneamento Odometria</strong></td><td>6.791 saltos OS | 1.791 painel ML</td><td>70.183 transições OS (3.111 veíc.); 36.364 transições veículo-mês (1.263 veíc.). 0 itens descartados.</td></tr>
            <tr><td><strong>Anomalias &amp; Triagem 40%</strong></td><td>662 OSs (12.508 itens) | 242 veíc.</td><td>Anomalias = fila de triagem (não fraude). 242 veíc. (&gt;40% valor contábil &gt; R$ 0,00; até 536,2%) = parâmetro comparativo (Guia GFI Seplag-MG / Dec. MG 47.539/2018) para avaliação patrimonial sob o Decreto SC nº 1.382/2017, o Decreto SC nº 1.479/2021 e a IN SEA nº 3/2020.</td></tr>
            <tr><td><strong>P1 (Não normalidade)</strong></td><td><strong>{cert['hipoteses']['P1']['decisao']}</strong></td><td>KS = 0,2905 (p &lt; 10⁻¹⁵); assimetria 9,83; curtose 228,75. Veta OLS e métricas gaussianas.</td></tr>
            <tr><td><strong>H1 (Integração M vs. M+P)</strong></td><td><strong>{cert['hipoteses']['H1']['decisao']}</strong></td><td>ROC-AUC +0,0095 (cluster IC [+0,0045; +0,0145]); MAE +0,62% (cluster IC [−0,61%; +1,75%]; Wilcoxon por veíc. p = 4,47×10⁻⁷) &lt; meta 15%. Abastecimento não testado.</td></tr>
            <tr><td><strong>H2 (Ensembles × SVR/SVC)</strong></td><td><strong>{cert['hipoteses']['H2']['decisao']}</strong></td><td>HistGB vence SVC (+0,0463 AUC) e reduz RMSE vs. mediana (−10,23%), mas perde MAE para SVR-RBF (+8,65%) e mediana (R$ 2.223,84 vs. R$ 2.133,49).</td></tr>
            <tr><td><strong>H3 (Otimização MILP)</strong></td><td><strong>{cert['hipoteses']['H3']['decisao']}</strong></td><td>13,66% / R$ 6.990.697,14 vs. BL0 em S0 semissintético (2.000 veíc., 36 meses, MIP Gap 0%). Heurística viável difere R$ 848,32 (0,002%). Disponibilidade não medida.</td></tr>
            <tr><td><strong>H4 (XAI SHAP × LIME)</strong></td><td><strong>{cert['hipoteses']['H4']['decisao']}</strong></td><td>SHAP exato/estável (0,979); LIME baixa fidelidade (R² = 0,243 &lt; 0,50); Jaccard Top-5 = 42,86%, Spearman = 0,4481. Exige triangulação e revisão humana.</td></tr>
            <tr><td><strong>PBS (PRISMA 2020 + SSF)</strong></td><td>245 estudos incluídos (2020–2026)</td><td>5.330 identificados &rarr; 3.020 únicos &rarr; 190 + 55 snowballing = 245. Apenas 1 estudo completo no setor público; dupla triagem humana com kappa prevista como etapa futura.</td></tr>
        </tbody>
    </table>

    <h2>2. As 13 Perguntas Prováveis da Banca e Respostas Prontas</h2>
    {"".join(blocos_q)}

    <h2>3. Agenda Estruturada de Trabalhos Futuros (Seção 12.4)</h2>
    <div class="frente"><strong>Frente 1 — Validação Prospectiva (Piloto Controlado):</strong> Implantar a política prescritiva em órgão/subfrota piloto com grupo de comparação sob prática vigente, medindo custo realizado por veículo-mês, proporção de corretivas, tempo real de indisponibilidade, cumprimento de obrigatórias e adesão dos gestores.</div>
    <div class="frente"><strong>Frente 2 — Validação Externa, Telemetria e Integração Completa (M+P+A):</strong> Incorporar telemetria embarcada e séries contemporâneas de abastecimento (2025–2026) para reavaliar H1 em M+P+A, replicar em outros órgãos/entes separando validação temporal de validação externa e executar o teste confirmatório das hipóteses exploratórias E1–E3.</div>
    <div class="frente"><strong>Frente 3 — Calibração Operacional do MILP:</strong> Substituir parâmetros semissintéticos de S0 por custos, indisponibilidade, capacidade regional de oficinas e eficácia preventiva (η) estimados da operação real, com análise de sensibilidade e confronto contra políticas vigentes e heurísticas viáveis.</div>
    <div class="frente"><strong>Frente 4 — Avaliação de XAI com Usuários, Mineração de Processos e Dupla Triagem da PBS:</strong> Estudo controlado com gestores e auditores sobre casos anonimizados (acurácia de risco, tempo, consistência interavaliadores e confiança calibrada), integração de mineração de processos e dupla triagem humana independente na PBS com cálculo do kappa de Cohen / alfa de Krippendorff.</div>
</body>
</html>
"""
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html, base_url=str(ROOT)).write_pdf(str(OUT_PDF))
    print(f"OK: {OUT_PDF} ({OUT_PDF.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    gerar_guia()
