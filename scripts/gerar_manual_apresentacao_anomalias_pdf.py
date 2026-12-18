#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera manual_apresentacao_anomalias.pdf:
Manual completo do apresentador para `apresentacao_anomalias_didatica.pptx`
(22 slides didáticos baseados em anomalias reais encontradas e explicadas
na frota estadual de Santa Catarina — SEA/SC, 2020–2026).

Autor: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)

Conteúdo incluído:
  - Capa institucional com indicadores-chave
  - Guia rápido de condução para plateias leigas + como usar o Modo Apresentador
  - Cronograma de tempo (versão completa ~19 min × versão expressa ~10 min)
  - Dicionário Tradutor (Termo Técnico -> Linguagem do Dia a Dia)
  - Ficha individual de TODOS os 22 slides com miniatura real renderizada,
    roteiro de fala natural, respaldo técnico, Q&A, transição e espaço de anotações
  - Banco de Perguntas Difíceis (FAQ Blindado) e Checklist 5 minutos antes
  - Declaração de Uso Ético de IA (UDESC 2025) via uso_etico_ia.ativar()

Saídas:
  - manual_apresentacao_anomalias.pdf (raiz)
  - manual da apresentação de anomalias.pdf (alias amigável na raiz)
  - relatorios_pdf/manual_apresentacao_anomalias.pdf
  - Documentos/manual_apresentacao_anomalias.pdf
  - relatorios/manual_apresentacao_anomalias.html
"""
from __future__ import annotations

import html
import shutil
import sys
from datetime import datetime
from pathlib import Path

import weasyprint

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import uso_etico_ia
uso_etico_ia.ativar()

ROOT = SCRIPT_DIR.parent
THUMBS_DIR = Path("/tmp/didatica_manual_thumbs")
SAIDA_PDF = ROOT / "manual_apresentacao_anomalias.pdf"
SAIDA_HTML = ROOT / "relatorios" / "manual_apresentacao_anomalias.html"

e = html.escape

# =============================================================================
# ROTEIRO DETALHADO DOS 22 SLIDES DE apresentacao_anomalias_didatica.pptx
# =============================================================================
SLIDES_GUIA = [
    # ------------------------ ATO 1 ------------------------
    {
        "n": 1, "ato": "Ato 1 · O Desafio", "tempo": "0,8 min", "prio": "Essencial",
        "titulo": "Capa — Encontrando e Explicando Anomalias na Frota Pública de SC",
        "objetivo": "Quebrar o gelo, prometer zero 'economês/tecnês' e despertar curiosidade com os 4 grandes números na lateral azul.",
        "fala": "Olá a todos! Meu nome é Eduardo Lopes Jonker, sou mestrando em Computação Aplicada na UDESC. Hoje não vamos falar de fórmulas complicadas nem de Inteligência Artificial como caixa-preta. Vamos abrir casos reais de manutenção da frota pública de Santa Catarina, ver o que a IA encontrou de fora da curva e entender — em português claro — por que cada alerta acendeu e o que o gestor faz com isso.",
        "tecnico": "Base censitária real da SEA/SC (2020–2026): 77.867 Ordens de Serviço únicas, 350.737 itens de peças/mão de obra, 5.914 veículos no painel longitudinal preditivo e 7.291 veículos / 1.039 oficinas no grafo Neo4j.",
        "qa": "P: 'Vocês expõem placas ou oficinas reais?' — R: 'De jeito nenhum! Todos os valores e histórias são 100% reais, mas placas e oficinas foram substituídas por códigos anonimizados (LGPD).'",
        "transicao": "Para sentir o tamanho do desafio na pele, vamos começar comparando o seu carro particular com a frota do Estado.",
        "fontes": "os_anomalias_detectadas.parquet; certificado_reprodutibilidade_cientifica.json",
    },
    {
        "n": 2, "ato": "Ato 1 · O Desafio", "tempo": "0,8 min", "prio": "Essencial",
        "titulo": "Imagine Cuidar da Oficina de 7.291 Veículos ao Mesmo Tempo",
        "objetivo": "Conectar a escala governamental à experiência cotidiana do público (cuidar de 1 carro vs. 7.291 veículos).",
        "fala": "Na nossa casa, cuidar de um carro é simples: a gente sabe quando trocou o óleo e percebe na hora se a conta veio estranha. Agora multiplique isso por 7.291 veículos do Estado — ambulâncias, viaturas, caminhões, vans e máquinas — atendidos por 1.039 oficinas. Entre 2020 e 2026, foram 77.867 Ordens de Serviço e 350.737 peças e serviços cobrados — cerca de 35 notas por dia útil, todos os dias, durante seis anos.",
        "tecnico": "Grafo Neo4j (T1_integridade): 7.291 nós Veículo e 1.039 nós Oficina. Base processada: 77.867 OSs agregadas de 350.737 linhas de itens.",
        "qa": "P: 'Esse volume inclui todos os órgãos do Estado?' — R: 'Sim, abrange os órgãos atendidos pelo contrato centralizado gerido pela SEA/SC (saúde, segurança, agricultura, infraestrutura, etc.).'",
        "transicao": "E quanto dinheiro público passa por essas 77 mil Ordens de Serviço? Vamos ver o fechamento contábil exato.",
        "fontes": "relatorio_analise_grafos_neo4j.json; os_anomalias_detectadas.parquet",
    },
    {
        "n": 3, "ato": "Ato 1 · O Desafio", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "Para Onde Vai o Dinheiro Hoje? (Fechamento Contábil Real)",
        "objetivo": "Apresentar o fechamento contábil com total honestidade científica, valorizando as glosas fiscais já feitas pela SEA/SC.",
        "fala": "Antes de falar de IA, precisamos fazer justiça ao trabalho que os servidores já fazem. As oficinas orçaram R$ 198,81 milhões no período. Desse total, a fiscalização da própria SEA/SC já cortou R$ 60,05 milhões em glosas fiscais — quase um terço! E R$ 138,76 milhões foram efetivamente pagos. Deixo bem claro: esses R$ 60 milhões NÃO foram economizados pela IA — são mérito do controle humano atual. A IA entra para ajudar nos R$ 138,76 milhões que passaram por esse filtro.",
        "tecnico": "Fechamento exato ao centavo: R$ 198.806.964,49 orçados = R$ 60.047.310,67 em glosas (30,20%) + R$ 138.759.653,82 liquidados (69,80%).",
        "qa": "P: 'O que é glosa fiscal em uma frase?' — R: 'É o desconto que o fiscal ou sistema aplica quando a oficina cobra uma peça acima da tabela ou inclui algo fora do contrato.'",
        "transicao": "Mas se o filtro de glosas já corta 30%, o que ainda escapa dele? Veja o ponto cego que a IA descobriu.",
        "fontes": "certificado_reprodutibilidade_cientifica.json; relatorio_auditoria_dados_brutos.json",
    },
    {
        "n": 4, "ato": "Ato 1 · O Desafio", "tempo": "1,0 min", "prio": "Impacto",
        "titulo": "O Ponto Cego: 84,3% das Anomalias Passaram Sem Nenhuma Glosa",
        "objetivo": "Mostrar o grande achado que justifica o projeto: filtro de preço unitário e detector multivariado de IA se complementam.",
        "fala": "Este é o número mais revelador da primeira parte: das 662 ordens mais fora da curva que a IA encontrou — somando R$ 16,58 milhões aprovados —, nada menos que 558 ordens, ou 84,3%, passaram SEM UM ÚNICO REAL DE GLOSA, totalizando R$ 14,13 milhões! Por quê? Porque se cada peça isolada está dentro do preço de tabela, o filtro tradicional aprova. Mas a IA olha a história inteira: valor total, dias parado, quantidade de peças, idade e quilometragem ao mesmo tempo.",
        "tecnico": "Em os_anomalias_detectadas.parquet: teve_glosa=1 em 18.816/77.205 normais (24,4%) vs. 104/662 anômalas (15,7%). As 558 anômalas sem glosa somam R$ 14.132.661,81 aprovados; as 104 com glosa somam R$ 2.449.261,26 aprovados e R$ 527.883,91 glosados.",
        "qa": "P: 'Por que a taxa de glosa é menor nas anomalias (15,7%) do que nas normais (24,4%)?' — R: 'Porque os dois filtros são complementares (ortogonais): a glosa pega preço unitário fora da tabela em OSs comuns; a IA pega padrões combinados raros (tempo extremo, carro novo caríssimo, hodômetro travado).'",
        "transicao": "E como a Inteligência Artificial consegue achar essas 662 ordens no meio de quase 78 mil notas? Vou explicar sem nenhuma equação.",
        "fontes": "os_anomalias_detectadas.parquet (flag_anomalia × teve_glosa)",
    },

    # ------------------------ ATO 2 ------------------------
    {
        "n": 5, "ato": "Ato 2 · Como a IA Funciona", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "Como a IA Encontra a Agulha no Palheiro? (Em 4 Passos Simples)",
        "objetivo": "Desmistificar o algoritmo Isolation Forest com a analogia da 'mesa com 1.000 notas de oficina'.",
        "fala": "O método chama-se Floresta de Isolamento, mas a lógica é de criança. Imagine 1.000 notas de oficina espalhadas numa mesa. Se você fizer perguntas aleatórias — 'custou mais de R$ 50 mil?', 'ficou mais de 60 dias parado?' — as notas comuns ficam misturadas no meio da multidão. Já as notas muito estranhas ficam SOZINHAS logo nas primeiras perguntas! Repetimos esse teste 50 vezes para ter certeza de que não foi sorte, alcançando 80,6% de estabilidade, e entregamos ao auditor uma fila curta de 0,85%.",
        "tecnico": "Isolation Forest (Liu et al., 2008), taxa de contaminação calibrada em ν = 0,0085 (662 OSs), estabilidade média Jaccard = 0,8055 em 50 sementes aleatórias (critério ≥ 0,80 certificado).",
        "qa": "P: 'A IA precisou aprender com casos antigos de fraude?' — R: 'Não! É aprendizado não supervisionado: ela aprende sozinha o que é o comportamento normal da frota e destaca o que destoa.'",
        "transicao": "E será que essas 662 ordens são mesmo tão diferentes das outras 77.205? Veja o raio-X comparativo.",
        "fontes": "relatorio_deteccao_anomalias.json",
    },
    {
        "n": 6, "ato": "Ato 2 · Como a IA Funciona", "tempo": "0,9 min", "prio": "Essencial",
        "titulo": "Raio-X Visual: A Diferença Entre Uma Ordem Normal e Uma Anômala",
        "objetivo": "Provar visualmente que as anomalias separadas pela IA têm distância brutal em custo, tempo, itens e mão de obra.",
        "fala": "Olhem os quatro selos vermelhos deste gráfico. Uma Ordem de Serviço normal típica em Santa Catarina custa R$ 728, leva menos de 5 dias, tem 4 itens e 3 horas de mecânico. Agora olhem uma ordem anômala típica: custa R$ 21.518 — quase 30 vezes mais! Fica praticamente um mês inteiro parada (29 dias — 6 vezes mais), acumula 19 itens e 42 horas de mão de obra (14 vezes mais). A diferença salta aos olhos.",
        "tecnico": "Valores exatos (Normal N=77.205 vs. Anômala N=662): Mediana aprovada R$ 728,00 vs. R$ 21.518,32 (29,56×); Mediana duração 4,84 vs. 29,05 dias (6,0×); Média itens 4,38 vs. 18,89 (4,31×); Mediana MO 3,00 h vs. 42,08 h (14,03×).",
        "qa": "P: 'Por que usar mediana no valor e não média?' — R: 'Porque a mediana mostra o caso típico do meio, sem ser distorcida por um único reparo milionário (ainda assim, na média a diferença também é de 16×: R$ 1.583 vs. R$ 25.048).'",
        "transicao": "Quando abrimos a caixa dessas 662 ordens fora da curva, que problemas concretos aparecem lá dentro?",
        "fontes": "fig_didatica_normal_vs_anomala.png; os_anomalias_detectadas.parquet",
    },
    {
        "n": 7, "ato": "Ato 2 · Como a IA Funciona", "tempo": "0,8 min", "prio": "Evidência",
        "titulo": "Quais Problemas Concretos Aparecem Dentro das 662 Anomalias?",
        "objetivo": "Traduzir as anomalias matemáticas em 6 situações concretas que qualquer gestor ou cidadão reconhece imediatamente.",
        "fala": "Dentro das 662 anomalias surgem seis sinais muito claros. Quase metade — 324 ordens — ficou mais de 30 dias parada na oficina, chegando a 90 dias. Um quarto (168) envolve veículos com mais de 15 anos. Em 131 casos, a mão de obra passou de 100 horas numa única OS. Em 122, foram mais de 30 peças juntas. Trinta e seis contas passaram de R$ 50 mil. E encontramos 30 veículos antigos marcando 10 km ou menos no hodômetro — erro claro de cadastro.",
        "tecnico": "Frequências em N=662 (não mutuamente exclusivas): >30 dias = 324 (48,9%); idade >15 anos = 168 (25,4%); >100h MO = 131 (19,8%, máx 1.233 h); >30 itens = 122 (18,4%, máx 86); aprovado >R$50k = 36 (5,4%, máx R$165k); km ≤ 10 & idade ≥ 5 = 30 (4,5%).",
        "qa": "P: 'Por que a soma dá mais de 662?' — R: 'Porque uma mesma ordem pode acender vários sinais ao mesmo tempo — por exemplo, um caminhão velho que ficou 90 dias parado e custou R$ 165 mil.'",
        "transicao": "E quais tipos de veículos mais acendem esses alertas? São só caminhões pesados?",
        "fontes": "fig_didatica_tipos_anomalias.png; os_anomalias_detectadas.parquet",
    },
    {
        "n": 8, "ato": "Ato 2 · Como a IA Funciona", "tempo": "0,7 min", "prio": "Evidência",
        "titulo": "Onde Estão as 662 Anomalias? Distribuição por Tipo de Veículo",
        "objetivo": "Mostrar que carros leves e picapes lideram em alertas e valor, e que 0,85% das OSs concentra quase 12% de todo o gasto.",
        "fala": "Muita gente imagina que só caminhões e tratores geram contas anômalas — mas os carros leves lideram com 172 alertas e R$ 3,84 milhões aprovados, seguidos por picapes leves (120 alertas) e caminhões (106). E guardem o destaque da barra azul embaixo: essas 662 ordens são menos de 1% do volume (0,85%), mas concentram R$ 16,58 milhões — quase 12% de todo o dinheiro pago em manutenção no Estado!",
        "tecnico": "R$ 16.581.923,07 / R$ 138.759.653,82 = 11,95% do valor total liquidado concentrado em 0,85% das ordens. Máquinas/Equipamentos têm só 54 alertas, mas R$ 1,85M (ticket médio de R$ 34,3 mil por alerta).",
        "qa": "P: 'Isso ajuda a priorizar auditorias?' — R: 'Enormemente! Auditar menos de 1% das ordens já cobre quase 12% de todo o orçamento liquidado em manutenção.'",
        "transicao": "Antes de abrirmos os 6 casos reais um por um, precisamos combinar uma regra de ouro ética.",
        "fontes": "fig_didatica_anomalias_por_familia.png; os_anomalias_detectadas.parquet",
    },
    {
        "n": 9, "ato": "Ato 2 · Como a IA Funciona", "tempo": "0,9 min", "prio": "Essencial",
        "titulo": "Regra de Ouro: Anomalia NÃO Significa Fraude Automática!",
        "objetivo": "Blindar a apresentação contra interpretações acusatórias, explicando os 3 significados possíveis de um alerta.",
        "fala": "Quero fazer uma pausa muito importante aqui: anomalia NÃO significa fraude automática! Quando a IA acende um alerta, existem três caminhos possíveis. Primeiro, pode ser um caso legítimo — como um sinistro grave com laudo autorizado. Segundo, pode ser erro de cadastro — como um hodômetro travado em 10 km. Terceiro, pode ser um gasto antieconômico ou abuso que precisa ser barrado. A IA é uma lanterna que mostra onde olhar primeiro; a palavra final é sempre do servidor público!",
        "tecnico": "Princípio human-in-the-loop alinhado ao art. 20 da LGPD (Lei 13.709/2018) e ao Guia de Uso Ético de IA da UDESC (2025). Anomalia estatística = ponto de baixa densidade/rápido isolamento, não classificação jurídica de fraude.",
        "qa": "P: 'E se o alerta for falso positivo (caso legítimo)?' — R: 'O auditor checa o laudo em poucos minutos e encerra o alerta. O custo de conferir um caso legítimo é mínimo perto do ganho de evitar desperdícios milionários.'",
        "transicao": "Com essa regra de ouro combinada, vamos abrir agora os 6 casos reais que a IA encontrou na frota de Santa Catarina!",
        "fontes": "Guia de Uso de IA UDESC (2025); LGPD Art. 20",
    },

    # ------------------------ ATO 3 ------------------------
    {
        "n": 10, "ato": "Ato 3 · 6 Casos Reais", "tempo": "0,6 min", "prio": "Roteiro",
        "titulo": "Agora Vamos Ver na Prática: 6 Casos Reais da Frota de SC",
        "objetivo": "Apresentar o 'cardápio' visual dos 6 casos reais anonimizados que ilustram cada padrão de anomalia.",
        "fala": "Separei seis casos reais do topo da fila da IA, todos com códigos anonimizados no lugar das placas: um megarreparo de 90 dias, um carro novo com conta de caminhão, uma trava fiscal exemplar de R$ 78 mil, um hodômetro travado num reparo de R$ 130 mil, o ônibus dos 86 itens e dois carros presos 3 meses na oficina. Vamos olhar cada um em 45 segundos.",
        "tecnico": "Os 6 casos foram extraídos de os_anomalias_detectadas.parquet (flag_anomalia == 1), com scores de anomalia entre -0,6777 e -0,8280 e pseudonimização SHA-256 de 12 hexadecimais.",
        "qa": "P: 'Por que mostrar só 6 casos se existem 662?' — R: 'Escolhemos 6 arquétipos diferentes — custo extremo, carro novo, bloqueio preventivo, erro de cadastro, excesso de itens e tempo parado — para que qualquer pessoa reconheça os padrões.'",
        "transicao": "Começando pelo Caso 1: o reparo mais caro de toda a base analisada.",
        "fontes": "os_anomalias_detectadas.parquet (top casos anonimizados)",
    },
    {
        "n": 11, "ato": "Ato 3 · 6 Casos Reais", "tempo": "1,0 min", "prio": "Caso Real",
        "titulo": 'Caso 1: "O Megarreparo de 90 Dias" (Veículo #b21ebf)',
        "objetivo": "Ilustrar o dilema clássico 'consertar vs. substituir' num caminhão de 13 anos com conta de R$ 165 mil.",
        "fala": "Caso 1: um caminhão de 13 anos entrou na oficina para manutenção corretiva. Ficou 90 dias parado, acumulou 63 peças e serviços, 350 horas de mecânico — equivalente a 44 dias úteis de um profissional trabalhando só nele — e saiu com R$ 165 mil aprovados, 226 vezes a mediana normal! Houve até uma pequena glosa de R$ 7 mil, mas a pergunta verdadeira que a IA levanta é: compensa gastar R$ 165 mil num caminhão de 13 anos ou era melhor leiloar e renovar?",
        "tecnico": "veiculo_id=b21ebf390c22, CAMINHAO (Cargo), 13 anos, 71.053 km, 63 itens, 350,6 h MO, 90,0 dias, orçado R$ 172.370,00, aprovado R$ 165.000,00, glosa R$ 7.370,00 (4,3%), score -0,8280.",
        "qa": "P: 'E se for um caminhão especial caro (guindaste/bombeiro)?' — R: 'Excelente observação! Se o valor de reposição for R$ 1 milhão, o reparo se justifica — e o gestor documenta essa conta no processo antes de autorizar.'",
        "transicao": "No Caso 1 era um caminhão antigo. Agora olhem o oposto no Caso 2: um carro praticamente zero km!",
        "fontes": "os_anomalias_detectadas.parquet (veiculo_id b21ebf390c22)",
    },
    {
        "n": 12, "ato": "Ato 3 · 6 Casos Reais", "tempo": "1,0 min", "prio": "Caso Real",
        "titulo": 'Caso 2: "O Carro Novo com Conta de Caminhão" (Veículo #7c5af2)',
        "objetivo": "Mostrar como a IA cruza idade + km + custo e flagra contas gigantes sem glosa em carros seminovos.",
        "fala": "Imaginem o seu carro de passeio com apenas 1 ano de uso e 4.090 km rodados chegando com uma conta de R$ 54.328 na oficina — e passando sem um centavo de glosa! Além disso, ficou 75 dias parado com 114 horas de mão de obra. O filtro de preços deixou passar porque cada peça estava na tabela. Mas a IA gritou na hora: carro zero km com conta de R$ 54 mil! Ação imediata do gestor: checar garantia de fábrica, seguro ou ressarcimento se houve batida causada por terceiros.",
        "tecnico": "veiculo_id=7c5af2ecee4d, LEVE, 1 ano, 4.090 km, 34 itens, 114,0 h MO, 75,8 dias, orçado e aprovado R$ 54.328,50, glosa R$ 0,00, score -0,8241.",
        "qa": "P: 'Como a IA sabia que era um carro novo?' — R: 'Porque ela cruza todas as características juntas: idade = 1 ano e km = 4.090 tornam um reparo de R$ 54 mil completamente isolado do padrão de revisões de R$ 600–800.'",
        "transicao": "Agora vamos ver no Caso 3 um exemplo positivo onde o controle fiscal e a IA concordaram 100%!",
        "fontes": "os_anomalias_detectadas.parquet (veiculo_id 7c5af2ecee4d)",
    },
    {
        "n": 13, "ato": "Ato 3 · 6 Casos Reais", "tempo": "0,9 min", "prio": "Caso Real",
        "titulo": 'Caso 3: "A Trava Fiscal que Salvou R$ 78 Mil" (Veículo #8e44e2)',
        "objetivo": "Valorizar o acerto real dos fiscais da SEA/SC e provar que o detector da IA pensa alinhado ao bom senso humano.",
        "fala": "Eu adoro mostrar o Caso 3 porque ele tem final feliz e valoriza o servidor público. Uma picape com 919.004 km — quase 23 voltas ao redor da Terra! — recebeu um orçamento de R$ 78.208 com 33 itens. O que aconteceu? A ordem foi 100% BLOQUEADA em um dia, pagando R$ 0! E o mais bonito: a nossa IA, sem saber que a ordem tinha sido bloqueada, acendeu exatamente o mesmo alarme. Isso prova que a IA pode ajudar a replicar esse acerto em escala.",
        "tecnico": "veiculo_id=8e44e2422ab8, PICKUP LEVE, 7 anos, 919.004 km, 33 itens, 97,1 h MO, 1,0 dia, orçado R$ 78.207,73, aprovado R$ 0,00, glosa R$ 78.207,73 (100%), status BLOQUEADAS, score -0,6777.",
        "qa": "P: '919 mil km em 7 anos não pode ser erro de digitação?' — R: 'Pode sim! E tanto faz se o carro realmente rodou 919 mil km ou se digitaram errado: nos dois cenários, bloquear R$ 78 mil antes de conferir fisicamente foi a decisão certa.'",
        "transicao": "Falando em erro de hodômetro, olhem o que a IA encontrou no Caso 4 — numa conta de R$ 130 mil!",
        "fontes": "os_anomalias_detectadas.parquet (veiculo_id 8e44e2422ab8)",
    },
    {
        "n": 14, "ato": "Ato 3 · 6 Casos Reais", "tempo": "1,0 min", "prio": "Caso Real",
        "titulo": 'Caso 4: "O Hodômetro Travado no Reparo de R$ 130 Mil" (#0c3e24)',
        "objetivo": "Demonstrar como anomalias também expõem falhas graves de processo e cadastro que cegam a auditoria.",
        "fala": "Vejam que curioso o Caso 4: um equipamento pesado de 16 anos de uso, com conta aprovada de R$ 129.999 sem glosa, mas registrando apenas 10 km no hodômetro! E mais: foram cobradas 201 horas de mecânico — cerca de 25 dias de trabalho — numa ordem aberta e fechada em menos de uma hora de relógio! Mesmo que o serviço tenha sido feito de verdade e lançado retroativamente, esse tipo de furo cega a gestão. A solução é simples: trava no sistema exigindo foto do horímetro e datas reais.",
        "tecnico": "veiculo_id=0c3e24a9d80c, EQUIPAMENTO, 16 anos, 10 km, 16 itens, 201,0 h MO, duração 0,0 dias, orçado e aprovado R$ 129.999,04, glosa R$ 0,00, score -0,7891. No total, 30 anomalias têm km ≤ 10 em veículos ≥ 5 anos.",
        "qa": "P: 'Máquinas pesadas não usam horímetro em vez de hodômetro?' — R: 'Exatamente! Como o sistema força um campo de quilometragem, colocam 10 km de forma genérica. A IA revelou uma melhoria concreta de software: criar campo obrigatório de horímetro.'",
        "transicao": "Agora vamos ao Caso 5: imagine você ter que conferir manualmente uma única nota com 86 itens diferentes.",
        "fontes": "os_anomalias_detectadas.parquet (veiculo_id 0c3e24a9d80c)",
    },
    {
        "n": 15, "ato": "Ato 3 · 6 Casos Reais", "tempo": "0,9 min", "prio": "Caso Real",
        "titulo": 'Caso 5: "O Ônibus dos 86 Itens na Mesma Nota" (Veículo #605e3e)',
        "objetivo": "Evidenciar o risco de notas 'pacotão' (dificuldade de auditoria humana + ausência de manutenção preventiva).",
        "fala": "Uma ordem normal tem em média 4 itens. No Caso 5, um ônibus de 16 anos e meio milhão de quilômetros entrou para manutenção corretiva e recebeu uma única nota fiscal com 86 itens diferentes — vinte vezes a média normal! — custando R$ 46.536 sem glosa. Conferir 86 linhas de peças a olho nu convida o erro a passar batido. E mais grave: um ônibus precisar de 86 intervenções de uma vez sinaliza que faltou manutenção preventiva programada.",
        "tecnico": "veiculo_id=605e3e866ed3, ONIBUS, 16 anos, 532.067 km, 86 itens (máximo da base anômala), 38,9 h MO, 12,1 dias, orçado e aprovado R$ 46.535,57, glosa R$ 0,00, score -0,8161.",
        "qa": "P: 'Por que 86 itens em 38,9 horas dá menos de meia hora por item?' — R: 'Muitos itens são peças pequenas trocadas em conjunto (parafusos, juntas, mangueiras), mas a densidade extrema exige conferência para descartar duplicidade de cobrança.'",
        "transicao": "E para fechar nossos 6 casos, o problema que o cidadão na ponta mais sente: veículos presos meses na oficina.",
        "fontes": "os_anomalias_detectadas.parquet (veiculo_id 605e3e866ed3)",
    },
    {
        "n": 16, "ato": "Ato 3 · 6 Casos Reais", "tempo": "0,9 min", "prio": "Caso Real",
        "titulo": 'Caso 6: "Os Carros Presos 3 Meses na Oficina" (#8d1f44 e #58b691)',
        "objetivo": "Mostrar que indisponibilidade prolongada prejudica diretamente o serviço público (saúde, fiscalização, assistência).",
        "fala": "No Caso 6 temos dois carros leves relativamente novos — de 3 e 4 anos — que ficaram 90 dias parados na oficina cada um, com contas de R$ 29 mil e R$ 21 mil sem glosa. Um deles acumulou 229,5 horas de mão de obra! Aqui o prejuízo não é só o boleto: é uma equipe pública sem carro por um trimestre inteiro. Como 324 casos passaram de 30 dias parados, a recomendação prática é criar um alerta automático no Dia 15 cobrando prazo contratual da oficina.",
        "tecnico": "#8d1f4469fe47 (LEVE, 3 anos, 100.000 km, 25 itens, 25,5 h MO, 90,0 dias, R$ 29.078,88) e #58b691bf959e (LEVE, 4 anos, 200.303 km, 31 itens, 229,5 h MO, 90,0 dias, R$ 21.166,80). Durações >90 dias foram limitadas em 90 dias no saneamento.",
        "qa": "P: 'Por que vários casos aparecem exatamente com 90 dias?' — R: 'No saneamento estatístico, durações acima de 90 dias foram limitadas em 90 dias (2.160h) para não distorcer a escala — ou seja, na prática alguns ficaram até mais de 3 meses parados!'",
        "transicao": "Vimos anomalias que já aconteceram. Mas a IA também consegue prever quem vai quebrar no mês que vem — e explicar o porquê!",
        "fontes": "os_anomalias_detectadas.parquet (#8d1f4469fe47 e #58b691bf959e)",
    },

    # ------------------------ ATO 4 ------------------------
    {
        "n": 17, "ato": "Ato 4 · Sem Caixa-Preta (XAI)", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Por Que a IA Previu Risco Alto? (Explicação em Português Claro)",
        "objetivo": "Traduzir a explicabilidade SHAP como um 'recibo detalhado' e mostrar que os pesos fazem total sentido mecânico.",
        "fala": "Muita gente tem medo de Inteligência Artificial porque acha que ela é uma caixa-preta que dá uma nota sem explicar. Aqui usamos o método SHAP, que funciona como um recibo detalhado: ele mostra quanto cada fator puxou o risco para cima. E vejam que genial: 46,1% da decisão vem de um sinal que qualquer motorista entende — se o veículo quebrou recentemente, tem altíssima chance de quebrar de novo! Somam-se o valor do bem, a idade e a quilometragem, com 87,4% de poder de discriminação.",
        "tecnico": "HistGradientBoostingClassifier (ROC-AUC 0,8737, IC95% [0,8613; 0,8871], PR-AUC 0,9510, F1 0,9111, ECE 0,0189). SHAP sobre 1.500 veículos: corretivas mês atual (30,07%) + mês anterior (15,99%) = 46,06%.",
        "qa": "P: 'Por que o valor de compra do carro (8,2%) entra no risco?' — R: 'Porque veículos de maior valor patrimonial (caminhões, vans equipadas, máquinas) têm mecânica mais complexa e maior severidade de falha.'",
        "transicao": "Mas nós não confiamos cegamente nem nos métodos de explicação — colocamos os dois mais famosos do mundo à prova!",
        "fontes": "fig_didatica_shap_explicacao.png; relatorio_explicabilidade_xai.json",
    },
    {
        "n": 18, "ato": "Ato 4 · Sem Caixa-Preta (XAI)", "tempo": "1,0 min", "prio": "Impacto",
        "titulo": "Nem Toda 'Explicação de IA' É Confiável: O Teste Rigoroso",
        "objetivo": "Destacar o rigor e a honestidade científica ao aprovar o SHAP e descartar o LIME por baixa fidelidade.",
        "fala": "Testamos dois métodos famosos: SHAP e LIME. O SHAP passou com louvor: a soma matemática das explicações bate com a nota da IA com erro praticamente zero e 97,9% de estabilidade. Já o LIME reprovou no teste de verdade: conseguiu explicar apenas 24,3% da decisão real da IA, bem abaixo do mínimo de 50%. Em vez de esconder isso, registramos o resultado e adotamos o SHAP como explicador oficial. Com dinheiro público, a explicação precisa ser verdadeira!",
        "tecnico": "Protocolo H4 pré-registrado (15/11/2026): F1 SHAP erro aditivo máx = 4,50×10⁻¹⁵ (< 0,001, Aprovado); E2 SHAP Spearman = 0,9789 (≥ 0,80, Aprovado); F2 LIME R² médio = 0,2435 (< 0,50, Reprovado).",
        "qa": "P: 'O LIME ter reprovado significa que a pesquisa falhou?' — R: 'Pelo contrário! Provar matematicamente que o LIME não é fiel em dados tabulares de frota pública protege o Estado contra justificativas artificiais.'",
        "transicao": "Agora que sabemos detectar anomalias e explicar riscos, vamos ao último ato: como transformar tudo isso em economia e ação prática?",
        "fontes": "relatorio_h4_fidelidade_estabilidade.json",
    },

    # ------------------------ ATO 5 ------------------------
    {
        "n": 19, "ato": "Ato 5 · Da Detecção à Ação", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Mapa das Oficinas: Apenas 10% Concentram 69,7% de Todo o Gasto",
        "objetivo": "Explicar análise de redes (grafos) como uma 'rede social de manutenção' que ajuda a mirar a fiscalização.",
        "fala": "Conectamos os 7.291 veículos às 1.039 oficinas como se fosse uma rede social de atendimento. O gráfico da direita mostra uma curva muito clara: apenas 10% das oficinas — cerca de 100 estabelecimentos — recebem quase 70% de todo o dinheiro público da frota! E elas se organizam em 18 polos regionais. Isso não significa irregularidade automática — oficinas maiores nas capitais atendem mais carros —, mas mostra exatamente onde o auditor deve focar vistorias presenciais primeiro.",
        "tecnico": "Grafo Neo4j (T1–T3 aprovados): 7.291 veículos, 1.039 oficinas, 25.122 arestas; projeção oficina-oficina com 803 nós e 6.937 arestas; 18 comunidades Louvain (Q = 0,5646 vs. modelo nulo, p < 0,001); top 10% = 69,7% do gasto.",
        "qa": "P: 'Essa concentração prova cartel ou favorecimento?' — R: 'Não! Deixo explícito no slide: concentração reflete porte e localização. O mapa serve para priorizar controle de qualidade e SLA onde o volume financeiro é maior.'",
        "transicao": "Além de fiscalizar melhor, podemos usar essas previsões para planejar revisões antes de o carro quebrar — e economizar.",
        "fontes": "grafos_modelo_nulo_e_concentracao.png; relatorio_analise_grafos_neo4j.json",
    },
    {
        "n": 20, "ato": "Ato 5 · Da Detecção à Ação", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "Do Alerta à Economia: Prevenir Antes de Quebrar e Renovar Certo",
        "objetivo": "Explicar de forma simples e honesta a otimização MILP (economia simulada S0) e o radar dos 242 veículos antieconômicos.",
        "fala": "Aqui fechamos o ciclo da gestão inteligente com duas ferramentas práticas. Primeiro, um otimizador matemático monta a agenda mensal de revisões preventivas respeitando o orçamento: em simulação com 2.000 veículos reais ao longo de 36 meses, isso gerou uma economia simulada de 13,66% — R$ 6,99 milhões. Deixo claro que é uma simulação contrafactual, não dinheiro já no caixa. Segundo, nosso radar identificou 242 veículos que já gastaram mais de 40% do próprio valor em consertos — fila objetiva para avaliar leilão.",
        "tecnico": "MILP (relatorio_otimizacao_milp.json): 2.000 veículos reais, 36 meses, 72.000 variáveis binárias, solver HiGHS, gap de integralidade 4,37×10⁻⁶ (R$ 193 em R$ 44,19M), economia contrafactual S0 = 13,66% (R$ 6,99M). Triagem patrimonial: 242 veículos > 40%.",
        "qa": "P: 'Por que 40% do valor patrimonial para avaliar leilão?' — R: 'É um limiar conservador de gestão patrimonial: acima disso, o custo acumulado de manutenção somado à indisponibilidade tende a superar o benefício de manter o bem ativo.'",
        "transicao": "Antes de encerrar, quero mostrar as quatro travas éticas e de privacidade que garantem uso seguro no setor público.",
        "fontes": "relatorio_otimizacao_milp.json; certificado_reprodutibilidade_cientifica.json",
    },
    {
        "n": 21, "ato": "Ato 5 · Da Detecção à Ação", "tempo": "0,7 min", "prio": "Essencial",
        "titulo": "Ética, Privacidade (LGPD) e Transparência em Primeiro Lugar",
        "objetivo": "Transmitir segurança jurídica e institucional (LGPD, controle humano, reprodutibilidade e Guia UDESC 2025).",
        "fala": "Nenhuma Inteligência Artificial deve entrar no setor público sem regras claras. Nossa pesquisa se apoia em quatro travas inegociáveis: privacidade total pela LGPD com placas anonimizadas; decisão final sempre humana — a IA jamais pune ninguém sozinha; auditoria 100% reprodutível com trilha criptográfica SHA-256 no Protocolo SIGMA; e conformidade integral com o Guia de Uso Ético de IA da UDESC de 2025.",
        "tecnico": "Lei 13.709/2018 (LGPD), Guia de Uso de IA da UDESC (2025), Protocolo SIGMA (SHA-256 na revisão bibliográfica BiblioNow) e certificado_reprodutibilidade_cientifica.json.",
        "qa": "P: 'O Tribunal de Contas (TCE/SC) conseguiria auditar cada recomendação do sistema?' — R: 'Sim! Todo o código é reproduzível, com logs datados e explicação SHAP gravada veículo a veículo.'",
        "transicao": "Para fechar, deixo quatro frases simples que resumem tudo o que vimos hoje.",
        "fontes": "declaraçãode uso de ia.pdf; certificado_reprodutibilidade_cientifica.json",
    },
    {
        "n": 22, "ato": "Ato 5 · Da Detecção à Ação", "tempo": "0,8 min", "prio": "Essencial",
        "titulo": "Resumo para Levar para Casa: O Que Aprendemos em 4 Frases",
        "objetivo": "Fixar a mensagem completa na memória do público e abrir espaço acolhedor para perguntas.",
        "fala": "Em quatro frases para levar para casa: 1) Cuidar de 7.291 veículos e 77.867 Ordens de Serviço no olho nu é impossível. 2) A IA encontrou 662 ordens fora da curva — 30 vezes mais caras na mediana — e 84,3% delas passaram sem glosa. 3) Cada alerta vem explicado em português claro, sem caixa-preta, e o servidor público sempre decide. 4) Juntando auditoria focada, plano preventivo e renovação dos 242 veículos antieconômicos, entregamos mais economia e mais carros rodando para o cidadão catarinense. Muito obrigado — fico à disposição para perguntas!",
        "tecnico": "Síntese integral dos indicadores auditados em 13/12/2026 no mestrado PPGCAP/UDESC de Eduardo Lopes Jonker.",
        "qa": "P: 'Qual o próximo passo para levar isso ao dia a dia do Estado?' — R: 'Integrar o protótipo já construído (API FastAPI + painel web) ao fluxo de pré-aprovação de OSs da SEA/SC e validar em campo com os fiscais de frota.'",
        "transicao": "Agradecer, manter este slide na tela durante o debate e anotar feedbacks da plateia.",
        "fontes": "apresentacao_anomalias_didatica.pptx (síntese completa)",
    },
]

# Dicionário tradutor de termos técnicos -> linguagem do dia a dia
GLOSSARIO_LEIGO = [
    ("Isolation Forest\n(Floresta de Isolamento)", "Filtro automático que separa rápido as notas muito diferentes da maioria — como achar em segundos uma nota de R$ 165 mil no meio de mil notas de R$ 700."),
    ("Contaminação ν = 0,0085\n(662 OSs)", "Significa que pedimos à IA para separar apenas os 0,85% casos mais fora da curva — uma fila curta que um auditor humano consegue revisar de verdade."),
    ("Estabilidade Jaccard\n(80,6% em 50 sementes)", "Testamos a IA 50 vezes seguidas mudando o sorteio inicial e ela apontou praticamente as mesmas ordens em mais de 80% das vezes — não é chute aleatório."),
    ("Glosa Fiscal\n(R$ 60,05 milhões)", "Desconto que o fiscal/sistema da SEA/SC aplica quando a oficina cobra acima da tabela ou inclui item fora do contrato. É mérito da gestão atual, não da IA."),
    ("Mediana vs. Média", "A média pode subir muito por causa de um único reparo gigante; a mediana mostra o valor 'do meio' — o que realmente representa uma ida típica à oficina (R$ 728 normal vs. R$ 21.518 anômala)."),
    ("SHAP\n(IA Explicável / XAI)", "Um 'recibo detalhado' que explica quanto cada característica (quebras recentes, idade, km, valor do carro) pesou para a IA acender o alerta — com erro matemático quase zero."),
    ("LIME Reprovado\n(R² = 0,243)", "Outro método famoso de explicação que testamos e descartamos como explicador único, porque só conseguiu explicar 24,3% da decisão real da IA (mínimo exigido: 50%)."),
    ("Grafo / Comunidades Louvain", "Um 'mapa de conexões' ligando veículos e oficinas, como uma rede social. Revelou 18 polos regionais e mostrou que 10% das oficinas recebem 69,7% de todo o gasto."),
    ("Otimização MILP\n(Cenário S0: 13,66%)", "Um planejador matemático que organiza a melhor agenda de revisões preventivas sem estourar o orçamento mensal. Os 13,66% (R$ 6,99 mi) são economia simulada em computador."),
    ("Pseudonimização LGPD\n(ex.: #b21ebf)", "Troca da placa real por um código criptográfico irreversível nos relatórios públicos, protegendo servidores, motoristas e fornecedores conforme a Lei Geral de Proteção de Dados."),
]

# Banco de Perguntas Difíceis (FAQ Blindado)
FAQ_BLINDADO = [
    (
        "Vocês estão acusando oficinas ou servidores de fraude nesses 6 casos?",
        "NÃO! Deixamos essa regra de ouro explícita no Slide 09 e em toda a apresentação. Anomalia significa apenas 'caso fora do padrão estatístico que merece olhar humano prioritário'. Pode ser um sinistro grave legítimo, um erro de digitação/cadastro (como o hodômetro travado em 10 km) ou um gasto antieconômico. A IA nunca acusa nem pune — ela apenas organiza a fila do auditor."
    ),
    (
        "Se a SEA/SC já glosa R$ 60 milhões, por que precisa de Inteligência Artificial?",
        "Porque a glosa fiscal e a IA olham coisas diferentes e se complementam! A glosa confere o preço unitário peça por peça contra a tabela. A IA provou que 84,3% das 662 ordens mais anômalas (558 OSs, somando R$ 14,13 milhões) passaram sem um centavo de glosa — justamente porque o problema não era o preço de uma peça isolada, e sim o conjunto (um carro de 1 ano gastando R$ 54 mil ou um caminhão parado 90 dias custando R$ 165 mil)."
    ),
    (
        "Os R$ 6,99 milhões de economia do MILP já foram economizados pelo Estado?",
        "Não — fazemos questão absoluta de transparência científica. Os 13,66% (R$ 6,99 milhões) vêm de uma simulação contrafactual (Cenário S0) usando 2.000 veículos reais ao longo de 36 meses para estimar quanto o Estado economizaria ao migrar de manutenção corretiva reativa para agenda preventiva otimizada."
    ),
    (
        "Um servidor público que não entende de programação consegue usar essa ferramenta?",
        "Sim! Esse é justamente o foco da explicabilidade (SHAP) e desta apresentação: o gestor não vê código nem matriz matemática — ele vê uma fila priorizada de alertas com os motivos escritos em português claro (ex.: 'quebrou 2 vezes nos últimos 60 dias', '90 dias na oficina', 'hodômetro inconsistente') e decide a ação administrativa."
    ),
    (
        "Os dados usados são confidenciais? Como a pesquisa respeita a LGPD?",
        "Todos os dados foram tratados sob pseudonimização rigorosa (substituição de placas e identificadores por hashes como #b21ebf), sem exibição de nomes de motoristas, fiscais ou fornecedores em nenhum gráfico ou slide, seguindo a Lei 13.709/2018 (LGPD) e o Guia de Uso Ético de IA da UDESC (2025)."
    ),
]


CSS = """
@page {
    size: A4 portrait;
    margin: 16mm 14mm 16mm 14mm;
    @top-left {
        content: "Manual da Apresentação Didática de Anomalias · SEA/SC · PPGCAP/UDESC";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @top-right {
        content: "Autor: Eduardo Lopes Jonker";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @bottom-left {
        content: "Guia Privado do Apresentador · Base Real 100% Anonimizada (LGPD)";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @bottom-right {
        content: "Página " counter(page) " de " counter(pages);
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        font-weight: bold;
        color: #0f385a;
    }
}
@page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
body {
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.5pt;
    line-height: 1.42;
    color: #1e293b;
    margin: 0;
}
.capa {
    page-break-after: always;
    background: linear-gradient(155deg, #004d2c 0%, #00693e 52%, #0f385a 100%);
    color: #ffffff;
    min-height: 297mm;
    padding: 24mm 18mm 18mm 18mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.capa-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1pt solid rgba(255,255,255,0.45);
    padding: 3.5pt 11pt;
    border-radius: 12pt;
    font-size: 8.4pt;
    font-weight: bold;
    letter-spacing: 0.6pt;
    text-transform: uppercase;
    color: #ffe082;
    margin-bottom: 6mm;
}
.capa h1 {
    font-size: 24pt;
    line-height: 1.22;
    margin: 0 0 5mm 0;
    color: #ffffff;
    border: none;
    padding: 0;
}
.capa h2 {
    font-size: 11.2pt;
    font-weight: normal;
    line-height: 1.48;
    color: #e6f4ee;
    margin: 0 0 8mm 0;
}
.capa-stats {
    display: flex;
    gap: 8pt;
    margin: 6mm 0;
}
.capa-stat {
    flex: 1;
    background: rgba(255,255,255,0.12);
    border: 0.8pt solid rgba(255,255,255,0.3);
    border-radius: 4pt;
    padding: 7pt 9pt;
}
.capa-stat b {
    display: block;
    font-size: 14.5pt;
    color: #ffe082;
}
.capa-stat span {
    font-size: 7.7pt;
    color: #f0fdf4;
}
.capa-box {
    background: rgba(0,0,0,0.24);
    border-left: 3.5pt solid #ffe082;
    padding: 10pt 13pt;
    border-radius: 0 4pt 4pt 0;
    font-size: 9pt;
    line-height: 1.58;
}
h1 {
    font-size: 13pt;
    color: #004d2c;
    border-bottom: 1.6pt solid #00693e;
    padding-bottom: 3pt;
    margin: 10pt 0 6pt 0;
    page-break-after: avoid;
}
h2 {
    font-size: 10pt;
    color: #0f385a;
    margin: 8pt 0 4pt 0;
    page-break-after: avoid;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 5pt 0 8pt 0;
    font-size: 7.9pt;
}
th {
    background: #0f385a;
    color: #ffffff;
    text-align: left;
    padding: 4.5pt 6pt;
    border: 0.5pt solid #0c2d48;
}
td {
    border: 0.5pt solid #cbd5e1;
    padding: 4pt 6pt;
    vertical-align: top;
}
tr:nth-child(even) td { background: #f8fafc; }
.tip-box {
    background: #eff6ff;
    border-left: 3.2pt solid #1d4ed8;
    padding: 7pt 9.5pt;
    margin: 6pt 0;
    font-size: 8.2pt;
    border-radius: 0 3pt 3pt 0;
}
.warn-box {
    background: #fef3c7;
    border-left: 3.2pt solid #b45309;
    padding: 7pt 9.5pt;
    margin: 6pt 0;
    font-size: 8.2pt;
    border-radius: 0 3pt 3pt 0;
}
.slide-card {
    border: 0.9pt solid #cbd5e1;
    border-radius: 5pt;
    margin-bottom: 9.5pt;
    background: #ffffff;
    page-break-inside: avoid;
    overflow: hidden;
}
.slide-hdr {
    background: #0f385a;
    color: #ffffff;
    padding: 5pt 8.5pt;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.slide-hdr.hdr-caso { background: #991b1b; }
.slide-hdr.hdr-xai  { background: #004d2c; }
.slide-hdr-left {
    font-weight: bold;
    font-size: 9pt;
}
.slide-hdr-right {
    font-size: 7.3pt;
    color: #ffe082;
    white-space: nowrap;
}
.slide-body {
    padding: 6.5pt 8.5pt;
}
.slide-top {
    display: flex;
    gap: 8.5pt;
    margin-bottom: 5pt;
    align-items: flex-start;
}
.slide-thumb {
    flex: 0 0 64mm;
    text-align: center;
}
.slide-thumb img {
    width: 63mm;
    border: 0.8pt solid #94a3b8;
    border-radius: 2.5pt;
    display: block;
}
.slide-meta-right { flex: 1; }
.lbl {
    font-size: 7.2pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.3pt;
    color: #00693e;
    margin: 3pt 0 1.2pt 0;
}
.lbl-blue  { color: #1d4ed8; }
.lbl-amber { color: #b45309; }
.txt {
    margin: 0 0 3.5pt 0;
    text-align: justify;
    font-size: 8.1pt;
}
.fala-box {
    background: #f0fdf4;
    border-left: 2.8pt solid #00693e;
    padding: 4.5pt 7pt;
    margin: 2pt 0 4.5pt 0;
    font-size: 8.1pt;
    text-align: justify;
    border-radius: 0 2pt 2pt 0;
}
.qa-box {
    background: #fffbeb;
    border-left: 2.8pt solid #d97706;
    padding: 4pt 7pt;
    margin: 2pt 0 4pt 0;
    font-size: 7.9pt;
    text-align: justify;
    border-radius: 0 2pt 2pt 0;
}
.notes-blank {
    margin-top: 4pt;
    border: 0.7pt dashed #94a3b8;
    background: #f8fafc;
    border-radius: 3pt;
    padding: 3.5pt 6pt;
    font-size: 7.2pt;
    color: #64748b;
    min-height: 13pt;
}
.foot-meta {
    display: flex;
    justify-content: space-between;
    gap: 8pt;
    border-top: 0.6pt dashed #cbd5e1;
    padding-top: 3.5pt;
    margin-top: 3.5pt;
    font-size: 7.3pt;
    color: #475569;
}
.badge {
    display: inline-block;
    padding: 1pt 4.5pt;
    border-radius: 3pt;
    font-size: 6.8pt;
    font-weight: bold;
    text-transform: uppercase;
    margin-left: 4pt;
}
.b-ess { background: #dcfce7; color: #166534; }
.b-cas { background: #fee2e2; color: #991b1b; }
.b-imp { background: #fef3c7; color: #92400e; }
.b-evi { background: #dbeafe; color: #1e40af; }
.b-rot { background: #e2e8f0; color: #334155; }
.faq-item {
    border: 0.8pt solid #cbd5e1;
    border-left: 3pt solid #0f385a;
    border-radius: 3pt;
    padding: 5.5pt 8pt;
    margin-bottom: 6pt;
    background: #ffffff;
    page-break-inside: avoid;
}
.faq-q {
    font-weight: bold;
    color: #0f385a;
    font-size: 8.5pt;
    margin-bottom: 2.5pt;
}
.faq-a {
    font-size: 8.1pt;
    text-align: justify;
    margin: 0;
}
code {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 7.2pt;
    background: #eef3f0;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
    color: #0f3d29;
}
.pb { page-break-before: always; }
"""


def _badge_cls(prio: str) -> str:
    return {
        "Essencial": "b-ess",
        "Caso Real": "b-cas",
        "Impacto": "b-imp",
        "Evidência": "b-evi",
    }.get(prio, "b-rot")


def _hdr_cls(ato: str) -> str:
    if "Ato 3" in ato:
        return "slide-hdr hdr-caso"
    if "Ato 4" in ato:
        return "slide-hdr hdr-xai"
    return "slide-hdr"


def montar_html() -> str:
    hoje = datetime.now().strftime("%d/%m/%Y")

    atos_rows = "".join(
        f"<tr><td><b>{e(a)}</b></td><td>{e(sl)}</td><td>{e(t_full)}</td><td>{e(t_exp)}</td><td>{e(foco)}</td></tr>"
        for a, sl, t_full, t_exp, foco in [
            ("Ato 1 — O Desafio em Linguagem Simples", "Slides 01–04", "3,6 min", "2,0 min", "Escala SEA/SC + R$ 198,8M + 84,3% sem glosa"),
            ("Ato 2 — Como a IA Funciona (Sem Jargão)", "Slides 05–09", "4,3 min", "2,5 min", "Analogia da mesa + Raio-X ~30× + Anomalia ≠ Fraude"),
            ("Ato 3 — 6 Casos Reais Explicados (LGPD)", "Slides 10–16", "6,4 min", "3,0 min", "Escolha 3 casos (S11, S12, S14) na versão expressa"),
            ("Ato 4 — Sem Caixa-Preta (SHAP vs. LIME)", "Slides 17–18", "2,2 min", "1,2 min", "46,1% histórico de quebras + rigor ao reprovar LIME"),
            ("Ato 5 — Da Detecção à Ação e Ética", "Slides 19–22", "3,5 min", "1,5 min", "Top 10% oficinas + 13,66% MILP + LGPD + 4 frases"),
        ]
    )

    gloss_rows = "".join(
        f"<tr><td style='width:28%'><b>{e(termo).replace(chr(10), '<br>')}</b></td><td>{e(trad)}</td></tr>"
        for termo, trad in GLOSSARIO_LEIGO
    )

    cards_html = []
    for sl in SLIDES_GUIA:
        n = sl["n"]
        thumb = THUMBS_DIR / f"slide-{n:02d}.png"
        if not thumb.exists():
            alt = THUMBS_DIR / f"slide-{n}.png"
            thumb = alt if alt.exists() else thumb
        thumb_html = (
            f"<div class='slide-thumb'><img src='{thumb.resolve().as_uri()}' alt='Slide {n:02d}'></div>"
            if thumb.exists()
            else ""
        )
        cards_html.append(f"""
        <div class="slide-card">
          <div class="{_hdr_cls(sl['ato'])}">
            <div class="slide-hdr-left">SLIDE {n:02d} — {e(sl['titulo'])} <span class="badge {_badge_cls(sl['prio'])}">{e(sl['prio'])}</span></div>
            <div class="slide-hdr-right">{e(sl['ato'])} · ⏱ {e(sl['tempo'])}</div>
          </div>
          <div class="slide-body">
            <div class="slide-top">
              {thumb_html}
              <div class="slide-meta-right">
                <div class="lbl">Objetivo para Plateia Leiga</div>
                <p class="txt">{e(sl['objetivo'])}</p>
                <div class="lbl">O Que Falar em Voz Alta (Linguagem Simples)</div>
                <div class="fala-box">“{e(sl['fala'])}”</div>
              </div>
            </div>
            <div class="lbl lbl-blue">Respaldo Técnico (Se um Professor, Auditor ou Gestor Perguntar)</div>
            <p class="txt">{e(sl['tecnico'])}</p>
            <div class="lbl lbl-amber">Pergunta Provável da Plateia e Resposta Rápida</div>
            <div class="qa-box">{e(sl['qa'])}</div>
            <div class="foot-meta">
              <div><b>Transição:</b> <i>{e(sl['transicao'])}</i></div>
              <div style="white-space:nowrap"><b>Fonte:</b> <code>{e(sl['fontes'])}</code></div>
            </div>
            <div class="notes-blank"><b>Minhas anotações pessoais (espaço livre para impressão):</b></div>
          </div>
        </div>
        """)

    faq_html = "".join(
        f"<div class='faq-item'><div class='faq-q'>P{i}: {e(q)}</div><p class='faq-a'><b>R:</b> {e(a)}</p></div>"
        for i, (q, a) in enumerate(FAQ_BLINDADO, 1)
    )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Manual da Apresentação Didática de Anomalias — Eduardo Lopes Jonker</title>
<style>{CSS}</style>
</head>
<body>

<!-- ==================== CAPA ==================== -->
<section class="capa">
  <div>
    <div class="capa-tag">Manual do Apresentador · Guia Sem Jargão · 100% Dados Reais</div>
    <h1>Manual da Apresentação Didática de Anomalias na Frota Pública de SC</h1>
    <h2>Roteiro completo slide a slide para conduzir <code>apresentacao_anomalias_didatica.pptx</code> diante de gestores públicos, secretários, cidadãos ou banca multidisciplinar — com miniaturas reais, fala natural, tradutor de termos técnicos e respostas prontas.</h2>

    <div class="capa-stats">
      <div class="capa-stat"><b>22 slides</b><span>Com miniatura real e roteiro sincronizado</span></div>
      <div class="capa-stat"><b>~20 min</b><span>Tempo ideal (ou 10 min na versão expressa)</span></div>
      <div class="capa-stat"><b>6 casos</b><span>Anomalias reais explicadas (100% LGPD)</span></div>
      <div class="capa-stat"><b>22/22 notas</b><span>Espelhadas no Modo Apresentador privado</span></div>
    </div>
  </div>

  <div class="capa-box">
    <b>Apresentação Vinculada:</b> <code>apresentacao_anomalias_didatica.pptx</code> (22 slides · 16:9 · 5 Atos)<br>
    <b>Autor / Mestrando:</b> Eduardo Lopes Jonker · <b>Programa:</b> PPGCAP / CCT / UDESC<br>
    <b>Orientadores:</b> Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes<br>
    <b>Base Empírica:</b> Secretaria de Estado da Administração de Santa Catarina (SEA/SC · 2020–2026)<br>
    <b>Data de Emissão:</b> {hoje}
  </div>
</section>

<!-- ==================== SEÇÃO 1: GUIA DE CONDUÇÃO ==================== -->
<h1>1. Guia Rápido de Condução, Tempo e Modo Apresentador Privado</h1>

<p>Este manual foi desenhado para que <b>qualquer pessoa leiga entenda a pesquisa com clareza total</b>, enquanto você mantém na manga todo o respaldo matemático caso algum auditor, gestor técnico ou professor faça perguntas aprofundadas. O texto deste PDF está <b>100% sincronizado</b> com o campo privado de anotações embutido em cada um dos 22 slides de <code>apresentacao_anomalias_didatica.pptx</code>.</p>

<div class="tip-box">
  <b>Como ver suas Observações Privadas sem o público enxergar (Modo Apresentador):</b>
  <ul style="margin:3pt 0 0 14pt;padding:0">
    <li><b>No Microsoft PowerPoint:</b> conecte o projetor em modo <i>Estender Vídeo</i>, vá em <i>Apresentação de Slides → Usar Modo de Exibição do Apresentador</i> e aperte <code>F5</code>. O público vê apenas os slides limpos; sua tela exibe o slide atual, o cronômetro e suas anotações privadas (incluindo o campo <code>4. MINHAS ANOTAÇÕES PESSOAIS</code>).</li>
    <li><b>No LibreOffice Impress (Linux):</b> ative <i>Apresentação de Slides → Configurações da apresentação → Tela do Apresentador</i> e inicie com <code>F5</code>.</li>
  </ul>
</div>

<h2>1.1 Mapa de Tempo Sugerido (Versão Completa ~20 min × Versão Expressa ~10 min)</h2>
<table>
  <thead>
    <tr>
      <th style="width:31%">Ato da Narrativa</th>
      <th style="width:12%">Slides</th>
      <th style="width:11%">Completa</th>
      <th style="width:11%">Expressa</th>
      <th style="width:35%">Mensagem Central / Ajuste de Tempo</th>
    </tr>
  </thead>
  <tbody>
    {atos_rows}
    <tr style="font-weight:bold;background:#e6f4ec">
      <td>TOTAL (+ 5 a 10 min para Perguntas)</td>
      <td>22 slides</td>
      <td>20,0 min</td>
      <td>10,2 min</td>
      <td>Ritmo leve, conversacional e com pausas nos casos reais</td>
    </tr>
  </tbody>
</table>

<div class="warn-box">
  <b>3 Regras de Ouro para Conquistar Plateias Leigas e Gestores Públicos:</b>
  <ul style="margin:3pt 0 0 14pt;padding:0">
    <li><b>Regra 1 — Nunca use jargão sem analogia:</b> em vez de começar falando "Isolation Forest com contaminação 0,0085", comece com <i>"imagine 1.000 notas de oficina na mesa — quem destoa fica sozinho na primeira pergunta"</i>.</li>
    <li><b>Regra 2 — Repita sempre: Anomalia ≠ Fraude:</b> deixe claro no Slide 09 que a IA é uma <i>lanterna de prioridade</i> (pode ser sinistro legítimo, erro de cadastro ou gasto antieconômico) e que o servidor público decide sempre.</li>
    <li><b>Regra 3 — Honestidade radical com dinheiro público:</b> separe com clareza os <b>R$ 60,05 milhões de glosas históricas da SEA/SC</b> (mérito dos servidores, não da IA) da <b>economia simulada de 13,66% / R$ 6,99 milhões do MILP</b> (cenário contrafactual S0).</li>
  </ul>
</div>

<!-- ==================== SEÇÃO 2: DICIONÁRIO TRADUTOR ==================== -->
<h1>2. Dicionário "Tradutor": Termo Técnico → Linguagem Simples</h1>
<p>Consulte esta tabela antes de entrar na sala para traduzir automaticamente qualquer termo da dissertação em frases que um leigo entende de primeira:</p>
<table>
  <thead>
    <tr><th style="width:28%">Termo Técnico da Pesquisa</th><th>Como Explicar para um Leigo em 1 Frase</th></tr>
  </thead>
  <tbody>
    {gloss_rows}
  </tbody>
</table>

<!-- ==================== SEÇÃO 3: SLIDE A SLIDE ==================== -->
<h1 class="pb">3. Roteiro Detalhado Slide a Slide (Slides 01 a 22)</h1>
{''.join(cards_html)}

<!-- ==================== SEÇÃO 4: FAQ BLINDADO E CHECKLIST ==================== -->
<h1 class="pb">4. Banco de Perguntas Difíceis (FAQ Blindado) e Checklist Final</h1>
<p>Estas são as 5 perguntas que mais costumam surgir quando apresentamos detecção de anomalias com IA em dados reais do setor público — e como respondê-las com tranquilidade, elegância e rigor:</p>
{faq_html}

<h2>Checklist Rápido — 5 Minutos Antes de Começar</h2>
<table>
  <thead>
    <tr><th style="width:8%">Check</th><th style="width:32%">Item de Verificação</th><th>Ação Prática</th></tr>
  </thead>
  <tbody>
    <tr><td style="text-align:center"><b>[ &nbsp; ]</b></td><td><b>Modo Apresentador ativo</b></td><td>Confirmar que a tela do projetor mostra apenas o slide e a sua tela mostra as <i>Observações Privadas</i>.</td></tr>
    <tr><td style="text-align:center"><b>[ &nbsp; ]</b></td><td><b>Tempo disponível da plateia</b></td><td>Se tiver 20 min, apresentar os 6 casos; se tiver 10 min, focar nos Casos 1, 2 e 4 (S11, S12, S14).</td></tr>
    <tr><td style="text-align:center"><b>[ &nbsp; ]</b></td><td><b>Números-chave na ponta da língua</b></td><td>77.867 OSs · R$ 198,8M orçados (R$ 60M glosa + R$ 138,8M pagos) · 662 anomalias (~30× mais caras) · 84,3% sem glosa.</td></tr>
    <tr><td style="text-align:center"><b>[ &nbsp; ]</b></td><td><b>Postura colaborativa</b></td><td>Valorizar o trabalho dos fiscais da SEA/SC (Slide 03 e Caso 3) — a IA entra como copiloto, nunca como substituta.</td></tr>
    <tr><td style="text-align:center"><b>[ &nbsp; ]</b></td><td><b>Plano B offline</b></td><td>Levar este PDF + <code>apresentacao_anomalias_didatica.pptx</code> num pen drive caso o computador da sala não tenha internet.</td></tr>
  </tbody>
</table>

</body>
</html>
"""


def main():
    print("=" * 76)
    print("GERAÇÃO DO MANUAL DA APRESENTAÇÃO DE ANOMALIAS (Eduardo Lopes Jonker)")
    print("=" * 76)
    n_thumbs = len(list(THUMBS_DIR.glob("slide-*.png"))) if THUMBS_DIR.exists() else 0
    print(f"1. Miniaturas reais encontradas em {THUMBS_DIR}: {n_thumbs}/22")
    assert n_thumbs == 22, f"Esperado 22 miniaturas, encontradas {n_thumbs}!"

    html_txt = montar_html()
    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(html_txt, encoding="utf-8")
    print(f"✓ HTML salvo em: {SAIDA_HTML}")

    print("2. Renderizando PDF com WeasyPrint (com Declaração de Uso Ético de IA)...")
    weasyprint.HTML(string=html_txt, base_url=str(ROOT)).write_pdf(SAIDA_PDF)
    print(f"✓ PDF gerado: {SAIDA_PDF} ({SAIDA_PDF.stat().st_size / (1024*1024):.2f} MB)")

    destinos = [
        ROOT / "manual da apresentação de anomalias.pdf",
        ROOT / "relatorios_pdf" / "manual_apresentacao_anomalias.pdf",
        ROOT / "Documentos" / "manual_apresentacao_anomalias.pdf",
    ]
    for dst in destinos:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PDF, dst)
        print(f"✓ Cópia espelhada: {dst}")

    print("=" * 76)
    print("MANUAL DA APRESENTAÇÃO DE ANOMALIAS CONCLUÍDO COM SUCESSO!")
    print("=" * 76)


if __name__ == "__main__":
    main()
