#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera manual_apresentacao_orientadores.pdf: Manual completo, roteiro de fala,
leitura técnica de gráficos e guia de arguição para cada um dos 40 slides
de orientadores.pptx (PPGCAP / CCT / UDESC).

Inclui miniaturas visuais reais dos 40 slides (se previamente renderizadas em
/tmp/orientadores_preview/slide-*.png), gestão de tempo por bloco (versão 40 min
e versão expressa 20 min), script natural de fala, preparação para perguntas dos
orientadores e mapa de arquivos-fonte de auditoria.

Saídas:
  - manual_apresentacao_orientadores.pdf (raiz)
  - relatorios_pdf/manual_apresentacao_orientadores.pdf
  - Documentos/manual_apresentacao_orientadores.pdf
  - relatorios/manual_apresentacao_orientadores.html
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
THUMBS_DIR = Path("/tmp/orientadores_preview")
SAIDA_PDF = ROOT / "manual_apresentacao_orientadores.pdf"
SAIDA_HTML = ROOT / "relatorios" / "manual_apresentacao_orientadores.html"

e = html.escape


# Base completa e detalhada dos 40 slides de orientadores.pptx
SLIDES_GUIA = [
    # ==================== BLOCO 1 ====================
    {
        "n": 1, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "Capa Institucional — Acompanhamento aos Orientadores",
        "objetivo": "Abrir a reunião situando o escopo da dissertação, a data de auditoria dos dados (13/12/2026) e a robustez já alcançada em números-chave.",
        "fala": "Bom dia/boa tarde, Profa. Vivian e Prof. Yuri. Esta apresentação consolida o estado real da nossa pesquisa em dezembro de 2026. Todos os números aqui são lidos diretamente dos logs auditados em disco — sem estimativas manuais. Já temos a base censitária de 350.737 itens saneada, o estudo de robustez com 1.000 repetições concluído, 245 estudos na PBS e um ecossistema de 210 scripts com 112 rotas FastAPI.",
        "dados": "Os 5 KPIs da faixa inferior resumem os pilares do trabalho: 350.737 itens (77.867 OSs, R$ 138,76M liquidados), 1.000× bootstrap (100% de estabilidade decisória em H1–H4), 245 estudos na PBS (PRISMA 2020 + PICOC), 13,66% de economia contrafactual no MILP S0 (R$ 6,99M) e 210 scripts / 75.413 linhas.",
        "qa": "P: 'Esses números já incorporam as correções recentes de novembro e dezembro?' — R: 'Sim, todo o pipeline 01–09 foi reexecutado e certificado em 13/12/2026.'",
        "transicao": "Antes de entrar nos detalhes técnicos, montei no slide seguinte um resumo executivo separando o que já está fechado do que precisa da decisão de vocês hoje.",
        "fontes": "certificado_reprodutibilidade_cientifica.json; orientadores.pdf"
    },
    {
        "n": 2, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "1,5 min", "prio": "Decisão",
        "titulo": "Resumo Executivo: O Que Já Está Fechado vs. Onde Preciso de Validação",
        "objetivo": "Dar aos orientadores, logo no início, clareza total entre o que está concluído ('certo') e o que depende de pactuação ('dúvidas').",
        "fala": "Para otimizar o tempo da nossa reunião, dividi o status em duas colunas. À esquerda está o núcleo experimental e de software, já auditado e acima de 92% de maturidade — incluindo 1.000 repetições bootstrap, Neo4j validado e pré-registro das hipóteses E1–E3. À direita estão os seis pontos que precisamos alinhar hoje: Kappa humano da PBS, decisão sobre ACM DL, expansão dos capítulos curtos no Overleaf, recorte da base de 2026, prioridade de artigos e pequenos saneamentos de código.",
        "dados": "Contrasta 6 blocos consolidados (verde) com 6 pendências objetivas (azul). Permite que os orientadores já mentalizem as deliberações do Slide 39 durante toda a exposição.",
        "qa": "P: 'Qual é hoje o maior risco para o prazo de defesa?' — R: 'Não é experimental — é consolidar a redação no Overleaf, fazer a dupla revisão humana da PBS e eliminar divergências legadas.'",
        "transicao": "Veja no próximo slide como organizei a apresentação em 8 blocos para percorrer cada evidência até chegarmos às decisões finais.",
        "fontes": "certificado_reprodutibilidade_cientifica.json; PBS.pdf; docs/hipoteses/"
    },
    {
        "n": 3, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "0,5 min", "prio": "Roteiro",
        "titulo": "Estrutura da Apresentação: 8 Blocos da Pesquisa de Mestrado",
        "objetivo": "Apresentar o mapa lógico dos 40 slides, situando onde estão metodologia, PBS, resultados, robustez e plano de fechamento.",
        "fala": "A exposição segue 8 blocos encadeados: começamos pelo problema e objetivos, passamos pela PBS e pelo Biblio-now, detalhamos a metodologia, apresentamos os resultados de ML, anomalias, XAI, MILP, grafos e LOA, mostramos a robustez de 1.000 repetições e fechamos com andamento, gargalos e as 5 decisões para a defesa.",
        "dados": "Mapa visual em grade 2×4 relacionando cada bloco aos números de slides correspondentes.",
        "qa": "P: 'Podemos ir direto para os resultados ou seguir na ordem?' — R: 'A estrutura em blocos permite tanto a leitura linear quanto saltar diretamente ao bloco desejado.'",
        "transicao": "Começando pelo Bloco 1, vamos relembrar a dimensão empírica do problema na SEA/SC.",
        "fontes": "scripts/gerar_apresentacao_orientadores_pptx.py"
    },
    {
        "n": 4, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "O Problema: Gestão Reativa em uma Frota Estadual de R$ 198,8 Milhões",
        "objetivo": "Demonstrar a materialidade concreta do problema de pesquisa em Santa Catarina e a equação contábil exata da base.",
        "fala": "Na SEA/SC, a manutenção da frota estadual ainda opera majoritariamente de forma reativa: o veículo vai à oficina depois da falha — tanto que a prevalência de falha corretiva no mês seguinte chega a 83,78%. Entre 2020 e 2026, foram 350.737 itens em 77.867 ordens de serviço, somando R$ 198,81 milhões orçados: R$ 60,05 milhões foram retidos em glosas técnicas pela fiscalização e R$ 138,76 milhões foram efetivamente liquidados.",
        "dados": "Os 4 KPIs superiores fecham contabilmente sem ambiguidade: Orçado Bruto (R$ 198,81M) = Glosas (R$ 60,05M; 30,2%) + Liquidado (R$ 138,76M; 69,8%). Os 3 cartões decompõem o problema em: Decisão Reativa, Silos Administrativos e Exigência de Auditoria.",
        "qa": "P: 'Esses R$ 60 milhões de glosa são economia gerada pelo seu modelo?' — R: 'Não! Deixamos isso explícito no texto: glosa é o controle administrativo histórico da própria SEA/SC, jamais atribuído ao nosso modelo.'",
        "transicao": "Essa escala financeira se conecta diretamente às três dimensões que justificam a pesquisa.",
        "fontes": "relatorio_auditoria_dados_brutos.json; tabela_unica_resultados_oficiais.md (M01–M08)"
    },
    {
        "n": 5, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "1,0 min", "prio": "Essencial",
        "titulo": "Justificativa em Três Dimensões: Econômica, Jurídica e Científica",
        "objetivo": "Fundamentar por que o tema é relevante para o Estado (dinheiro e lei) e inédito para a academia (lacuna da PBS).",
        "fala": "A justificativa se sustenta em três pilares. Economicamente, falamos de R$ 138,76 milhões liquidados e 242 veículos cuja manutenção já ultrapassou 40% do valor contábil. Juridicamente, a LRF, a Lei 14.133/2021 e o art. 20 da LGPD impõem planejamento, economicidade e direito à explicação com supervisão humana. Cientificamente, nossa PBS provou que 86,1% dos estudos apenas preveem, só 3,3% prescrevem e apenas 1 estudo no mundo fecha o PICOC completo no setor público.",
        "dados": "Três colunas equilibradas: Econômica (SEA/SC), Jurídico-Legal (LC 101/2000, Lei 14.133/2021, LGPD) e Científica (estatísticas dos 245 estudos da PBS).",
        "qa": "P: 'Por que citar o art. 20 da LGPD para frota de veículos?' — R: 'Porque ordens de serviço envolvem condutores, fiscais e responsabilização administrativa; a revisão humana de recomendações algorítmicas é um princípio de governança pública auditável.'",
        "transicao": "Com o problema e a justificativa delimitados, vejamos como a pergunta central se desdobra nos 7 objetivos específicos.",
        "fontes": "overleaf_dissertacao_udesc/Textuais/Secao01_ProblemaObjetivos.tex; revisao_sistematica/picoc_resumo.json"
    },
    {
        "n": 6, "bloco": "Bloco 1 · Abertura e Problema", "tempo": "1,5 min", "prio": "Essencial",
        "titulo": "Pergunta Norteadora e Cruzamento: Objetivos Específicos × Evidências",
        "objetivo": "Mostrar rastreabilidade imediata entre cada objetivo específico (OE-a a OE-g), sua hipótese vinculada e a evidência já produzida.",
        "fala": "Aqui cruzamos a pergunta central com os 7 objetivos específicos. Dos 7 objetivos, 6 já estão integralmente atendidos com código e logs auditados (OE-a, OE-c, OE-d, OE-e, OE-f e OE-g). O único objetivo parcialmente atendido é o OE-b: já certificamos a estabilidade do Isolation Forest em 50 sementes, mas deixamos o teste confirmatório da aderência às glosas para a base cega de 2026, sob a hipótese E2.",
        "dados": "Caixa superior com a pergunta literal da dissertação + tabela de 7 linhas vinculando OE-a→P1, OE-b→E2, OE-c→H2, OE-d→H1, OE-e→H4, OE-f→H3 e OE-g→E1.",
        "qa": "P: 'H2 e H4 foram refutadas; mesmo assim OE-c e OE-e estão atendidos?' — R: 'Sim! O objetivo científico é testar e medir rigorosamente, não forçar confirmação. Refutar H2 e H4 com 100% de robustez atende integralmente os objetivos.'",
        "transicao": "Passamos agora ao Bloco 2, detalhando como construímos a fundamentação teórica e a Pesquisa Bibliográfica Sistemática.",
        "fontes": "overleaf_dissertacao_udesc/Textuais/Secao01_ProblemaObjetivos.tex; Secao13_Objetivos.tex"
    },

    # ==================== BLOCO 2 ====================
    {
        "n": 7, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "0,3 min", "prio": "Divisor",
        "titulo": "Divisor — Referencial Teórico, PBS (PRISMA 2020) e Biblio-Now",
        "objetivo": "Sinalizar a transição para o estado da arte e a metodologia de revisão sistemática.",
        "fala": "Neste segundo bloco, apresento a base teórica de 40 obras, o protocolo e os números atualizados da PBS (agora com 245 estudos incluídos e modelo estatístico de qualidade) e o sistema Biblio-now.",
        "dados": "Slide divisor com 4 marcos-chave do bloco.",
        "qa": "Sem arguição esperada; usar apenas como respiro narrativo.",
        "transicao": "Começamos pela conciliação das 40 obras norteadoras com a arquitetura prática.",
        "fontes": "overleaf_dissertacao_udesc/Textuais/Secao02_PBS.tex"
    },
    {
        "n": 8, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Conciliação Prático-Teórica: 5 Eixos e 40 Obras Seminais Verificadas",
        "objetivo": "Demonstrar domínio do referencial clássico e contemporâneo, conectando autores centrais a cada módulo do sistema.",
        "fala": "Estruturamos 40 obras norteadoras em cinco eixos que guiam diretamente o código: Analítica Prescritiva e Valor Público (Davenport, Lepenioti, Moore, Janssen); ML e Estatística Não Paramétrica (Friedman, Liu/IForest, DeLong, Passing-Bablok); XAI (Arrieta, Lundberg/SHAP, Ribeiro/LIME, Molnar); Pesquisa Operacional e Grafos (HiGHS, Louvain, Maslov-Sneppen); e Governança/Teoria da Agência (Jensen & Meckling, Cavoukian, O’Neil e marco legal).",
        "dados": "5 faixas horizontais coloridas associando cada eixo às suas obras canônicas. Todas as 40 obras foram auditadas bidirecionalmente em conciliacao_teorico_pratica.pdf.",
        "qa": "P: 'Essas 40 obras são a mesma coisa que a PBS?' — R: 'Não: deixamos claro no Cap. 2 que as 40 obras são o referencial teórico estruturado por aderência conceitual, enquanto a PBS é a revisão sistemática protocolada.'",
        "transicao": "Vejamos agora como a PBS propriamente dita foi protocolada sob SSF e PICOC.",
        "fontes": "conciliação do trabalho prático com o referencial teórico.pdf; overleaf_dissertacao_udesc/referencias.bib"
    },
    {
        "n": 9, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,2 min", "prio": "Evidência",
        "titulo": "Protocolo Auditável da PBS: Método SSF (2025), PRISMA 2020 e PICOC",
        "objetivo": "Mostrar rigor metodológico na formulação da pergunta da PBS e honestidade ao expor duas fragilidades detectadas pelo PICOC.",
        "fala": "A PBS foi executada por código em scripts/rsl_prisma.py seguindo Ferenhof & Fernandes (2016 e 2025), PRISMA 2020 e PICOC. Ao decompor nossa pergunta primária em PICOC, identificamos duas fragilidades que declaramos abertamente: o contexto (setor público) divide o Bloco 3 com governança via operador OR, tornando-o opcional (por isso só 17,1% dos incluídos são do setor público), e comparação/desfecho foram extraídos posteriormente dos textos completos.",
        "dados": "Tabela PICOC de 5 linhas (População, Intervenção, Comparação, Desfecho, Contexto) + cartão inferior resumindo as 4 fases do SSF e o corte fixo em 25/11/2026.",
        "qa": "P: 'Por que manter o OR entre governança e setor público?' — R: 'Para não perder frameworks sólidos de governança e privacidade de outros setores; declaramos o efeito na taxa de 17,1% com transparência.'",
        "transicao": "Vamos ver os números exatos do funil PRISMA 2020 gerados em 13/12/2026.",
        "fontes": "revisao_sistematica/picoc_resumo.json; overleaf_dissertacao_udesc/Textuais/Secao02_PBS.tex"
    },
    {
        "n": 10, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Funil Auditado da PBS: 5.330 Registros Identificados → 245 Incluídos",
        "objetivo": "Apresentar o funil oficial vigente (245 incluídos) e explicitar a atualização frente à execução preliminar anterior (274).",
        "fala": "Na execução consolidada de 13/12/2026, partimos de 5.330 registros identificados — 691 de bases (Scopus e IEEE) e 4.639 de outros métodos — mais 5.451 referências via snowballing. Após deduplicação (3.020 únicos), critérios objetivos (2.151) e triagem (855 + 297 do snowballing), buscamos 1.152 textos completos, recuperamos 316 e incluímos 245 estudos finais. Ressalto que esse número oficial substitui a versão anterior de 274 estudos, que precisaremos sincronizar no artigo da PBS.",
        "dados": "Figura oficial fig_funil.png à esquerda + cartão de leitura rápida à direita. Retenção global das buscas: 3,6%. Taxa de recuperação de PDFs: 27,4% (72,6% bloqueados por paywall).",
        "qa": "P: 'Por que caiu de 274 para 245 estudos?' — R: 'Porque refinamos os critérios objetivos e de elegibilidade em 13/12/2026, eliminando falsos positivos e preprints residuais.'",
        "transicao": "Além de contar os 245 estudos, aplicamos um modelo estatístico para auditar a qualidade e o viés da nossa própria revisão.",
        "fontes": "revisao_sistematica/resultados_prisma.json; revisao_sistematica/modelo_qualidade/fig_funil.png"
    },
    {
        "n": 11, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,2 min", "prio": "Evidência",
        "titulo": "Modelo Estatístico de Qualidade da PBS e Viés de Disponibilidade",
        "objetivo": "Mostrar sofisticação metodológica ao auditar viés de paywall (χ²) e viés de extensão do texto (Spearman) na própria PBS.",
        "fala": "Construímos um modelo de avaliação da qualidade da PBS (Q1 a Q4, de 0 a 8 pontos). A média foi 6,80. Duas auditorias merecem destaque: primeiro, detectamos viés de disponibilidade significante (χ² = 20,40, p < 0,0001), pois bases comerciais recuperam menos PDFs abertos (18,7%) que repositórios abertos (32,5%). Segundo, a nota Q original correlacionava com o tamanho do artigo (ρ = 0,485); ao ajustar por densidade por mil palavras, o viés caiu para ρ = 0,052 e todas as lacunas se mantiveram estáveis.",
        "dados": "Figura oficial fig_qualidade.png à esquerda + 5 achados estatísticos à direita. Na faixa de qualidade alta ajustada, 57,8% ainda não validam XAI e só 9,6% trazem caso real.",
        "qa": "P: 'Mas a triagem ainda é 100% automática?' — R: 'Sim, e deixamos registrado no relatório: o modelo já calculou a amostra necessária para o Kappa humano (n = 88 ou 196), que é uma das decisões de hoje.'",
        "transicao": "Qual é, então, a síntese do que esses 245 estudos nos dizem nas cinco perguntas secundárias?",
        "fontes": "revisao_sistematica/modelo_qualidade/RELATORIO.md; fig_qualidade.png"
    },
    {
        "n": 12, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "As 3 Grandes Lacunas (SQ1–SQ5) que Definem o Ineditismo da Dissertação",
        "objetivo": "Amarrar os resultados da PBS diretamente às escolhas arquiteturais da dissertação.",
        "fala": "Este slide resume o coração da nossa justificativa científica. A literatura está saturada de modelos preditivos (86,1%), mas quase não prescreve decisões otimizadas (3,3%). SHAP e LIME aparecem muito, porém 61,6% dos estudos nunca validam a fidelidade ou estabilidade das explicações. E apenas 17,1% atuam no setor público — com somente 1 estudo em 245 fechando o ciclo PICOC completo no governo. É exatamente esse vazio que nossa dissertação ocupa.",
        "dados": "Faixa de 4 KPIs críticos + tabela respondendo SQ1 a SQ5 com implicação direta para cada capítulo da dissertação.",
        "qa": "P: 'E quanto à Mineração de Processos (SQ2)?' — R: 'Apareceu em apenas 1 estudo integrado à decisão; como nossa base SEA/SC não traz logs granulares de eventos de processo, registramos essa integração formalmente como trabalho futuro.'",
        "transicao": "Fechando o Bloco 2, mostro o sistema Biblio-now que construímos para dar suporte auditável à coleta contínua de literatura.",
        "fontes": "revisao_sistematica/dados/09_extracao_qualidade.csv; picoc_resumo.json"
    },
    {
        "n": 13, "bloco": "Bloco 2 · Literatura e PBS", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Ecossistema Biblio-Now e Protocolo SIGMA: Coleta Contínua Auditável",
        "objetivo": "Demonstrar o ferramental de engenharia criado para garantir integridade criptográfica e conformidade legal na coleta bibliográfica.",
        "fala": "Separado do corte fixo da PBS, desenvolvemos o Biblio-now: um sistema local em Python que consulta APIs oficiais — Scopus/Elsevier com API Key autenticada, OpenAlex, Semantic Scholar e Crossref — sem raspagem ilegal e sem bibliotecas-sombra. Ele normaliza e deduplica pelo DOI, protege downloads contra SSRF, guarda credenciais em cofre Fernet e encadeia o SHA-256 de cada PDF no Protocolo SIGMA. Hoje o acervo contínuo já soma 1.196 PDFs abertos e 5.447 registros vistos.",
        "dados": "Diagrama arquitetural arquitetura_biblio_now_integridade.png + 5 garantias de segurança e integridade.",
        "qa": "P: 'Os novos artigos diários do Biblio-now contaminam o funil de 245 da PBS?' — R: 'Não! Eles ficam estritamente isolados fora do corte fixo de 25/11/2026 e só entrariam numa atualização formal registrada.'",
        "transicao": "Vencida a literatura, entramos no Bloco 3 para detalhar nossa metodologia, a base censitária e as salvaguardas científicas.",
        "fontes": "biblio_now/biblionow/base.py; seguranca.py; artigos/protocolo_sigma.pdf"
    },

    # ==================== BLOCO 3 ====================
    {
        "n": 14, "bloco": "Bloco 3 · Metodologia e Dados", "tempo": "0,3 min", "prio": "Divisor",
        "titulo": "Divisor — Triangulação Metodológica, Base SEA/SC e Blindagem Científica",
        "objetivo": "Introduzir a arquitetura epistemológica e experimental da pesquisa.",
        "fala": "No Bloco 3, apresento nossa triangulação metodológica, a anatomia dos dados da SEA/SC, a confirmação da premissa P1 e os protocolos anti-vazamento e LGPD.",
        "dados": "Slide divisor com 4 pontos estruturantes.",
        "qa": "Sem arguição esperada.",
        "transicao": "Começamos explicando por que mesclamos Gil, Volpato e Ferenhof.",
        "fontes": "overleaf_dissertacao_udesc/Textuais/Capitulo03_Metodologia.tex"
    },
    {
        "n": 15, "bloco": "Bloco 3 · Metodologia e Dados", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Triangulação Metodológica: Por que Gil + Volpato + Ferenhof (e Não Apenas Um)",
        "objetivo": "Justificar epistemologicamente a combinação dos três autores metodológicos sobre o ciclo CRISP-DM.",
        "fala": "Nenhum autor isoladamente cobre todo o escopo de uma dissertação em Computação Aplicada. Gil nos dá a taxonomia estrutural do estudo de caso aplicado censitário; Volpato impõe o rigor lógico dedutivo, a falseabilidade das hipóteses e a vedação total a HARKing e p-hacking; e Ferenhof & Fernandes (2016/2025) fornecem o método operacional SSF com uso ético de IA para a revisão sistemática. Juntos, eles blindam cada etapa do CRISP-DM.",
        "dados": "Infográfico tripartite completo em alta resolução (articulacao_tripartite_gil_volpato_ferenhof.png) mostrando papel, local na dissertação e por que a mescla é produtiva.",
        "qa": "P: 'Isso já está harmonizado no texto da dissertação e no artigo da PBS?' — R: 'Sim, já consta no PBS.pdf, no artigo da PBS e no orientadores.pdf; falta apenas espelhar integralmente no Cap. 3 do Overleaf.'",
        "transicao": "Vamos agora olhar os dados empíricos concretos da SEA/SC que alimentam esse método.",
        "fontes": "dissertacao_frotas/resultados/figuras/articulacao_tripartite_gil_volpato_ferenhof.png"
    },
    {
        "n": 16, "bloco": "Bloco 3 · Metodologia e Dados", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Censo de Manutenção SEA/SC (2020–2026): Evolução Mensal e Fechamento",
        "objetivo": "Mostrar a série histórica real das despesas mensais e o saneamento sem perda silenciosa de registros.",
        "fala": "O gráfico mostra a trajetória mensal das despesas de manutenção da frota estadual de 2020 a 2026, evidenciando tendência de alta e picos recorrentes de encerramento de exercício. A auditoria das 77.867 OSs confirma 77,2% cobradas e 14,8% reprovadas tecnicamente. No painel longitudinal, acompanhamos 5.914 veículos em 42.278 instâncias veículo-mês. Também destaco que removemos uma trava antiga no código de indicadores e hoje a contagem real de veículos acima de 40% do valor contábil é de 242 veículos.",
        "dados": "Série temporal serie_temporal_mensal_despesas.png + cartão com números exatos do painel longitudinal e da triagem de desfazimento.",
        "qa": "P: 'Por que a série cai nos últimos meses de 2025/2026?' — R: 'Por incompletude de liquidação recente (OSs ainda em trânsito); no experimento da LOA definimos regra objetiva de corte em set/2025.'",
        "transicao": "O primeiro teste formal sobre esses custos é a nossa Premissa P1.",
        "fontes": "dissertacao_frotas/resultados/figuras/serie_temporal_mensal_despesas.png; rastreabilidade_saneamento.json"
    },
    {
        "n": 17, "bloco": "Bloco 3 · Metodologia e Dados", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Premissa P1 Sustentada: Custos Extremamente Assimétricos e Não Normais",
        "objetivo": "Provar que a distribuição de custos tem cauda pesada severa, justificando todas as escolhas não paramétricas subsequentes.",
        "fala": "A Premissa P1 testa se os custos de manutenção fogem da normalidade. O resultado é inequívoco: KS = 0,2905 (p < 10⁻¹⁵), assimetria de 9,83 e curtose de 228,75. Na prática, poucas ordens de grande porte puxam drasticamente a média. Por isso adotamos MAE, mediana, Wilcoxon pareado e bootstrap percentil em todo o pipeline — e isso também explicará, adiante, por que o SVR-RBF venceu os ensembles na regressão.",
        "dados": "Gráfico distribuicao_custos_log_boxplot.png (escala log e boxplot) + cartão com implicações metodológicas e pendência transparente (tornar aleatória a amostra de 5.000 OSs do KS).",
        "qa": "P: 'Usar as 5.000 primeiras linhas no KS não pode ser criticado pela banca?' — R: 'Sim! Por isso já listamos no certificado e na lista de correções técnicas a substituição por amostra aleatória estratificada ou teste sobre a população inteira.'",
        "transicao": "Para garantir validade interna sobre essa série temporal, implementamos três camadas de blindagem metodológica.",
        "fontes": "distribuicao_custos_log_boxplot.png; certificado_reprodutibilidade_cientifica.json"
    },
    {
        "n": 18, "bloco": "Bloco 3 · Metodologia e Dados", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Blindagem Contra Vazamento Temporal, Privacidade (LGPD) e Anti-HARKing",
        "objetivo": "Convencer a banca da solidez experimental: zero lookahead, anonimização rigorosa e transparência total com desvios.",
        "fala": "Três salvaguardas protegem a credibilidade da dissertação. Primeira: validação estritamente temporal — Walk-Forward em 5 dobras com embargo de 30 dias entre treino e teste, mais Holdout out-of-time (treino até dez/2024, teste em 2025–2026). Segunda: privacidade por concepção, mantendo dados brutos fora do Git e pseudonimizando placas e oficinas com HMAC-SHA-256 e Presidio. Terceira: rigor anti-HARKing, com pré-registros assinados em SHA-256 e registro explícito de 8 correções em desvios_do_protocolo.md.",
        "dados": "Três cartões estruturais: Validação Temporal Estrita, Privacidade por Concepção e Integridade Anti-HARKing.",
        "qa": "P: 'Por que 30 dias de embargo?' — R: 'Para expurgar ordens de serviço abertas no fim do treino cujo custo só é faturado semanas depois, evitando vazamento de informação futura.'",
        "transicao": "Com a metodologia blindada, entramos agora no Bloco 4: os resultados reais de Aprendizado de Máquina, Anomalias e XAI.",
        "fontes": "docs/hipoteses/desvios_do_protocolo.md; Capitulo03_Metodologia.tex"
    },

    # ==================== BLOCO 4 ====================
    {
        "n": 19, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "0,3 min", "prio": "Divisor",
        "titulo": "Divisor — Aprendizado de Máquina, Anomalias e Explicabilidade",
        "objetivo": "Preparar a audiência para o bloco experimental principal (H1, H2, Isolation Forest e H4).",
        "fala": "No Bloco 4, apresento os resultados auditados de classificação de risco, regressão de custos (H2), ablação multimodal (H1), detecção de anomalias e explicabilidade XAI (H4) — incluindo nossas duas hipóteses refutadas.",
        "dados": "Slide divisor com 5 pontos de prévia.",
        "qa": "Sem arguição esperada.",
        "transicao": "Começamos pela tarefa onde os ensembles de gradiente mais se destacaram: a classificação calibrada de risco.",
        "fontes": "dissertacao_frotas/resultados/logs/relatorio_modelagem_preditiva.json"
    },
    {
        "n": 20, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,3 min", "prio": "Essencial",
        "titulo": "Predição de Risco de Falha: HistGradientBoosting Calibrado é o Campeão",
        "objetivo": "Mostrar excelente poder discriminativo e calibração probabilística (ECE < 2%) para alimentar o modelo prescritivo.",
        "fala": "Na previsão binária de falha corretiva no mês seguinte (4.754 instâncias out-of-time), o HistGradientBoosting foi o campeão em todas as métricas: ROC-AUC de 0,8737, PR-AUC de 0,9510 e F1 de 0,9111. Pelo teste exato de DeLong, ele supera a Regressão Logística com z = 7,74 (p = 9,8×10⁻¹⁵). Mais importante para o MILP: após calibração isotônica, o erro esperado de calibração (ECE) caiu para 0,0189 — menos de 2% de desvio entre probabilidade prevista e frequência real.",
        "dados": "Curvas ROC e PR (curvas_roc_pr_classificacao.png) + tabela comparativa de 5 classificadores + cartão de DeLong e Walk-Forward (PR-AUC 0,8941 ± 0,0089).",
        "qa": "P: 'Por que o PR-AUC é tão alto (0,9510) enquanto o ROC-AUC é 0,8737?' — R: 'Porque a prevalência da classe positiva (manutenção corretiva) é alta (83,8%); por isso reportamos ambos os indicadores mais Brier e ECE.'",
        "transicao": "Na classificação o ensemble venceu com folga. Mas o que aconteceu na regressão de custos ao testarmos H2?",
        "fontes": "relatorio_modelagem_preditiva.json; curvas_roc_pr_classificacao.png"
    },
    {
        "n": 21, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,3 min", "prio": "Essencial",
        "titulo": "H2 Não Sustentada: Ensembles Vencem na Classificação, mas Perdem para SVR-RBF em MAE",
        "objetivo": "Apresentar com maturidade científica a refutação de H2 e extrair sua lição arquitetural (modelo híbrido).",
        "fala": "A Hipótese H2 previa que algum ensemble seria não inferior ao SVR/SVC-RBF nas duas tarefas. Na classificação, o HistGB realmente venceu o SVC-RBF (+0,0463 AUC). Porém, na regressão de custos sob subamostra controlada de 12.000 linhas em 5 sementes, o SVR-RBF atingiu MAE de R$ 2.032,76 contra R$ 2.253,97 do HistGB — um erro 8,65% maior do ensemble. Por isso, H2 foi formalmente refutada. A causa é clara: a perda ε-insensível do SVR resiste melhor à cauda pesada de P1. O ganho prático é recomendar uma arquitetura híbrida: HistGB para risco e SVR/robusto para custo.",
        "dados": "Gráfico dispersao_regressao_passing_bablok.png + cartão diagnóstico contrastando classificação, regressão, tempo de treino (0,3 s vs 5,9 s) e redução de RMSE (−10,23% vs mediana).",
        "qa": "P: 'Por que não treinar o SVR na base completa de 37.524 linhas?' — R: 'Pela complexidade quadrática O(N²) do kernel RBF; para comparação justa, treinamos todos os modelos na mesma subamostra de 12.000 linhas em 5 sementes (e em 1.000× no estudo de robustez).'",
        "transicao": "Vejamos agora o teste da Hipótese H1: quanto ajuda fundir os dados patrimoniais às ordens de serviço?",
        "fontes": "relatorio_h2_svr.json; dispersao_regressao_passing_bablok.png"
    },
    {
        "n": 22, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "H1 Parcialmente Sustentada: Patrimônio Ajuda no Risco, mas Pouco no Custo",
        "objetivo": "Mostrar o estudo de ablação M vs. M+P e justificar por que H1 é classificada como PARCIALMENTE SUSTENTADA.",
        "fala": "No estudo de ablação (script 04b), comparamos modelos usando apenas manutenção (M) contra manutenção + patrimônio (M+P). A fusão melhora a classificação de risco de forma estatisticamente significante: +0,0095 na ROC-AUC, com IC 95% positivo de 0,0045 a 0,0146 — atendendo ao critério do anteprojeto. Porém, na regressão, o ganho no MAE foi de apenas 0,62% (IC 95% inclui zero), muito abaixo da meta de 15% da qualificação. Dois motivos explicam isso: apenas 21,9% dos bens têm valor líquido patrimonial preenchido, e a base de abastecimentos cobre 2019–2022, sem sobreposição ao teste de 2025–2026.",
        "dados": "Gráfico ablacao_h1_m_vs_mp.png + cartão detalhando ROC-AUC, MAE, limitação da base de abastecimentos e estabilidade em 1.000× bootstrap.",
        "qa": "P: 'Isso significa que integrar dados não vale a pena?' — R: 'Significa que o cadastro patrimonial atual tem baixa granularidade de uso; para grandes ganhos no MAE seria preciso telemetria embarcada (OBD-II/GPS) e abastecimento atualizado.'",
        "transicao": "Passando da modelagem supervisionada para a auditoria não supervisionada, analisemos o detector de anomalias.",
        "fontes": "relatorio_ablacao_h1.json; ablacao_h1_m_vs_mp.png"
    },
    {
        "n": 23, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Isolation Forest Calibrado: Alta Estabilidade Multissemente em ν = 0,85%",
        "objetivo": "Demonstrar que a lista de ordens de serviço anômalas é estável e não fruto de aleatoriedade de semente.",
        "fala": "Para priorizar a fila de auditoria da SEA/SC, calibramos a taxa de contaminação do Isolation Forest testando a estabilidade em 50 sementes aleatórias. Em ν = 0,85%, o modelo isola 662 ordens de serviço (somando R$ 16,58 milhões aprovados) com índice de Jaccard médio de 0,8055 — acima do limiar de certificação de 0,80. Isso garante ao gestor que a priorização de auditoria é consistente e reproduzível.",
        "dados": "Curva estabilidade_jaccard_contaminacao.png (ν de 0,5% a 5%) + cartão de métricas da etapa 05.",
        "qa": "P: 'Por que escolher 0,85% em vez de 5%?' — R: 'Porque 5% geraria 3.894 OSs — volume inviável para auditoria humana; 0,85% (662 OSs) é o menor patamar com estabilidade certificada > 0,80.'",
        "transicao": "Mas surge a pergunta natural: essas 662 anomalias estatísticas coincidem com as glosas reais da fiscalização?",
        "fontes": "relatorio_deteccao_anomalias.json; estabilidade_jaccard_contaminacao.png"
    },
    {
        "n": 24, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Anomalias Estatísticas e Glosas Fiscais Medem Fenômenos Distintos",
        "objetivo": "Evidenciar a dissociação entre anomalia estatística e glosa contratual, justificando a hipótese confirmatória E2.",
        "fala": "Ao cruzar os escores do Isolation Forest com as glosas fiscais reais, encontramos um resultado muito esclarecedor: nas 662 OSs anômalas, a retenção por glosa foi de apenas 3,0% (R$ 513 mil), contra 30,2% na base geral. O algoritmo detecta sinistros e reparos estruturais de porte atípico, enquanto o fiscal glosa sobrepreço unitário de peça ou mão de obra. Ou seja, os dois mecanismos são complementares — e transformamos essa descoberta na hipótese confirmatória E2 para testar de forma cega em 2026.",
        "dados": "Gráfico distribuicao_scores_anomalia_glosas.png + cartão explicando a dissociação e o critério de E2 (IC 95% da ROC-AUC entre 0,40 e 0,60).",
        "qa": "P: 'Isso enfraquece o uso do Isolation Forest?' — R: 'Pelo contrário: evita a falsa narrativa de que ML substitui fiscais e posiciona o detector como filtro complementar de eventos atípicos.'",
        "transicao": "E quando precisamos explicar por que o modelo previu alto risco para um veículo? Entramos na Hipótese H4 (XAI).",
        "fontes": "relatorio_deteccao_anomalias.json; preregistro_hipoteses_exploratorias_2026.md"
    },
    {
        "n": 25, "bloco": "Bloco 4 · ML, Anomalias e XAI", "tempo": "1,5 min", "prio": "Essencial",
        "titulo": "H4 Não Sustentada: SHAP É Exato e Estável, mas LIME Falha em Fidelidade Local",
        "objetivo": "Apresentar um dos achados científicos mais fortes da tese: a refutação empírica de H4 pela baixa fidelidade local do LIME.",
        "fala": "Na avaliação de explicabilidade (H4), testamos SHAP e LIME contra quatro critérios objetivos. O SHAP TreeExplainer foi impecável: erro aditivo de 4,5×10⁻¹⁵ e estabilidade de 0,979, apontando falhas corretivas recentes (46%), valor do bem (8,3%) e idade (8,0%) como principais fatores. Já o LIME, embora estável (1,000), apresentou fidelidade local R² de apenas 0,243 — muito abaixo do mínimo de 0,50 — e a concordância SHAP×LIME ficou em Spearman 0,448 e Jaccard 42,9% (abaixo de 0,85). Refutamos H4 e fundamentamos uma recomendação clara para o setor público: adotar SHAP como apoio à revisão humana e jamais basear ato administrativo isoladamente em LIME.",
        "dados": "Duas figuras lado a lado (figura_xai_shap_beeswarm.png + figura_xai_comparativo_local_shap_lime.png) + faixa de 4 KPIs (F1 ✓, E2 ✓, F2 ✗, Concordância ✗).",
        "qa": "P: 'Não dava para ajustar o kernel do LIME para passar?' — R: 'Ajustar hiperparâmetros depois de ver o resultado negativo seria p-hacking/HARKing; reportar a fragilidade do LIME padrão em dados tabulares de frota é uma contribuição muito mais valiosa (e conversa direto com a Lacuna 2 da PBS).'",
        "transicao": "Superado o bloco preditivo e explicável, avançamos ao Bloco 5: a camada prescritiva (MILP), os grafos Neo4j e a projeção LOA 2026.",
        "fontes": "relatorio_explicabilidade_xai.json; relatorio_h4_fidelidade_estabilidade.json"
    },

    # ==================== BLOCO 5 ====================
    {
        "n": 26, "bloco": "Bloco 5 · MILP, Grafos e LOA", "tempo": "0,3 min", "prio": "Divisor",
        "titulo": "Divisor — Otimização Prescritiva (H3), Grafos Neo4j e LOA 2026",
        "objetivo": "Introduzir as contribuições prescritivas, topológicas e orçamentárias do trabalho.",
        "fala": "Neste bloco, mostro como convertemos risco previsto em plano ótimo de manutenção (H3), como mapeamos a rede de oficinas em Neo4j e como projetamos o orçamento de 2026.",
        "dados": "Slide divisor com 4 pontos.",
        "qa": "Sem arguição esperada.",
        "transicao": "Começamos pelo modelo MILP no solver HiGHS.",
        "fontes": "relatorio_otimizacao_milp.json; relatorio_analise_grafos_neo4j.json"
    },
    {
        "n": 27, "bloco": "Bloco 5 · MILP, Grafos e LOA", "tempo": "1,5 min", "prio": "Essencial",
        "titulo": "H3 Sustentada em S0: MILP Reduz Custo em 13,66% (R$ 6,99M) com Gap 0,00044%",
        "objetivo": "Apresentar a sustentação formal de H3 com rigor poliedral e total honestidade quanto à instância semissintética e à heurística gulosa.",
        "fala": "Na etapa 08, resolvemos 36 problemas mensais sobre 2.000 veículos (72.000 variáveis binárias) usando o solver HiGHS sem limite artificial de tempo. O ótimo inteiro custou R$ 44,19 milhões em 9,24 segundos, com gap de integralidade quase nulo (0,00044% ou R$ 193,27) e 100% das manutenções obrigatórias cumpridas — gerando economia de 13,66% (R$ 6,99 milhões) frente à prática reconstruída BL0 (R$ 51,18M). Faço questão de destacar duas ressalvas honestas: a instância S0 é semissintética (economia contrafactual) e a heurística gulosa ficou a apenas R$ 848 do ótimo. Além disso, a análise dual mostrou que o gargalo real é o orçamento mensal (ativo em 58,3% dos meses), não a capacidade das oficinas (0%).",
        "dados": "Figura figura_milp_trajetoria_financeira.png + tabela comparando BL0, Heurística, MILP e LP + cartão de gargalos duais e ressalvas.",
        "qa": "P: 'Se a heurística gulosa chegou tão perto, qual o valor do MILP?' — R: 'O MILP nos dá o certificado matemático de otimalidade global (limite dual LP), os preços-sombra dos gargalos orçamentários e prova formalmente que a heurística gulosa é uma alternativa operacional leve quase ótima neste cenário.'",
        "transicao": "Olhando além do veículo isolado, investigamos a estrutura de mercado das oficinas usando Teoria dos Grafos em Neo4j.",
        "fontes": "relatorio_otimizacao_milp.json; figura_milp_trajetoria_financeira.png"
    },
    {
        "n": 28, "bloco": "Bloco 5 · MILP, Grafos e LOA", "tempo": "1,2 min", "prio": "Evidência",
        "titulo": "Rede Veículos–Oficinas em Neo4j: 18–19 Comunidades Estáveis (Q = 0,565)",
        "objetivo": "Mostrar a implementação real em banco de grafos Neo4j (Docker local) com integridade validada pelos testes T1–T3.",
        "fala": "Persistimos a rede bipartida de 7.291 veículos e 1.039 oficinas em Neo4j 5.26 rodando localmente, usando apenas chaves HMAC pseudonimizadas. Na projeção oficina–oficina (oficinas que compartilham pelo menos dois veículos), temos 803 nós e 6.937 arestas. Os testes de integridade T1, T2 e T3 foram 100% aprovados (zero pesos divergentes). Executando Louvain em 30 sementes, obtivemos modularidade forte Q = 0,5649 ± 0,0002 com altíssima estabilidade de partição (ARI = 0,983).",
        "dados": "Visualização da rede rede_oficinas_comunidades_louvain.png + cartão com contagens exatas verificadas no Neo4j em 13/12/2026.",
        "qa": "P: 'Essas 18–19 comunidades indicam cartel?' — R: 'Não! Deixamos explícito que comunidades refletem primariamente regionalização geográfica e especialização técnica (concessionárias, pneus, mecânica); servem para segmentar auditoria, não acusar ilícito.'",
        "transicao": "Mas como provar que essa modularidade Q = 0,565 não ocorre por mero acaso dado o grau das oficinas?",
        "fontes": "relatorio_analise_grafos_neo4j.json; rede_oficinas_comunidades_louvain.png"
    },
    {
        "n": 29, "bloco": "Bloco 5 · MILP, Grafos e LOA", "tempo": "1,2 min", "prio": "Evidência",
        "titulo": "Estrutura Não Aleatória (z = 39,9) e Alta Concentração do Gasto (Gini 0,803)",
        "objetivo": "Apresentar a validação estatística contra 30 redes nulas (Maslov-Sneppen) e os achados econômicos de concentração.",
        "fala": "No gráfico da esquerda, comparamos a modularidade observada (0,565) com 30 redes nulas geradas por troca dupla de arestas preservando os graus: o Q nulo médio foi 0,3917, resultando em z = 39,9 (p < 0,032) — estrutura fortemente não aleatória. Economicamente, os 10% maiores fornecedores concentram 69,7% dos R$ 131,5 milhões gastos (Gini = 0,803), embora o HHI global (116) indique ausência de monopólio agregado. À direita, a centralidade de intermediação correlaciona-se positivamente com taxa de anomalia (ρ = 0,186, p = 0,0007) e proporção glosada (ρ = 0,172) — efeito de escala, não causalidade.",
        "dados": "Duas figuras oficiais lado a lado: grafos_modelo_nulo_e_concentracao.png e grafos_centralidade_vs_glosa.png.",
        "qa": "P: 'Por que Gini alto (0,803) e HHI baixo (116)?' — R: 'Porque há 1.039 estabelecimentos (muitas lavagens e pequenas borracharias com gasto mínimo) ao lado de oficinas e concessionárias de grande porte que concentram os reparos pesados.'",
        "transicao": "Por fim neste bloco, mostramos a aplicação direta em séries temporais para o planejamento orçamentário de 2026.",
        "fontes": "relatorio_analise_grafos_neo4j.json; grafos_modelo_nulo_e_concentracao.png; grafos_centralidade_vs_glosa.png"
    },
    {
        "n": 30, "bloco": "Bloco 5 · MILP, Grafos e LOA", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Projeção LOA/PCA 2026: SARIMA Acerta 2024 com Erro de −4,29%",
        "objetivo": "Demonstrar o valor aplicado para o planejamento orçamentário estadual e o registro da hipótese confirmatória E3.",
        "fala": "No experimento de planejamento orçamentário (LOA/PCA 2026), testamos modelos de séries temporais retrospectivamente. No backtest BT1 (prevendo 2024 inteiro contra R$ 32,36M realizados), o SARIMA em log obteve erro total de apenas −4,29% (contra +70,2% do ETS). Com base nisso, congelamos em 15/11/2026 a projeção de R$ 33.594.176,58 para 2026, registrada em SHA-256 como nossa hipótese confirmatória E3 (sucesso se erro final < 10%).",
        "dados": "Duas figuras lado a lado: fig_avaliacao_retrospectiva.png e fig_serie_previsao.png (geradas em 13/12/2026).",
        "qa": "P: 'O que acontece se a base de 2026 vier incompleta?' — R: 'O pré-registro já prevê comparação mês a mês exclusivamente sobre os meses completos pela mesma regra de corte.'",
        "transicao": "No Bloco 6, consolidamos todas as hipóteses, a prova de robustez em 1.000 repetições e o ecossistema de software entregue.",
        "fontes": "resultados_loa_pca_2026/resultado_experimento.json; preregistro_hipoteses_exploratorias_2026.md"
    },

    # ==================== BLOCO 6 ====================
    {
        "n": 31, "bloco": "Bloco 6 · Robustez e Sistemas", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Síntese Oficial das Hipóteses (P1, H1–H4): Regra Dupla Sem HARKing",
        "objetivo": "Apresentar em uma única tabela limpa o veredito final de todas as hipóteses do certificado de reprodutibilidade.",
        "fala": "Esta é a matriz oficial consolidada em 13/12/2026. Aplicando a regra dupla — critério do anteprojeto mais limiar pré-registrado da qualificação — temos: P1 e H3 sustentadas, H1 parcialmente sustentada e H2 e H4 não sustentadas. Manter integralmente as refutações de H2 e H4, explicando suas causas estatísticas e geométricas, dá ao trabalho enorme credibilidade científica segundo Volpato.",
        "dados": "Tabela limpa de 5 linhas (P1, H1, H2, H3, H4) diretamente lida de certificado_reprodutibilidade_cientifica.json.",
        "qa": "P: 'Uma banca pode achar ruim ter duas hipóteses não sustentadas?' — R: 'Na ciência séria, hipóteses falseáveis que resistem a 1.000 repetições geram contribuições mais sólidas (arquitetura híbrida e limitação do LIME) do que números artificiais.'",
        "transicao": "Mas essas decisões mudam se variarmos a amostra de treino ou as sementes? O próximo slide responde com 1.000 repetições.",
        "fontes": "certificado_reprodutibilidade_cientifica.json; docs/hipoteses/resumo_hipoteses.md"
    },
    {
        "n": 32, "bloco": "Bloco 6 · Robustez e Sistemas", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Estudo Pré-Registrado de 1.000 Repetições Bootstrap: 100% de Consistência",
        "objetivo": "Provar que nenhuma decisão das hipóteses H1–H4 é fruto de acaso ou sorte de semente.",
        "fala": "Para blindar definitivamente nossas conclusões, pré-registramos com SHA-256 um estudo de sensibilidade com 1.000 repetições bootstrap variando simultaneamente dados de treino, sementes dos modelos e instâncias do MILP. Primeiro, o controle r = 0 passou em 34 de 34 verificações exatas. Nas 1.000 repetições, TODAS as quatro decisões oficiais se repetiram em 1.000 de 1.000 rodadas — 100% de robustez estatística.",
        "dados": "Figura gerada em R (fig_r_hipoteses_1000.png) + cartão com médias e percentis das 1.000 repetições para H1, H2, H3 e H4.",
        "qa": "P: 'Por que fazer em Python e plotar em R?' — R: 'Para reforçar reprodutibilidade independente multi-linguagem com ambiente R congelado em renv.lock e gráficos de qualidade editorial.'",
        "transicao": "O slide seguinte mostra a estabilidade dos modelos e como as métricas convergem de 1× até 1.000×.",
        "fontes": "resultados_robustez_100/resultado_robustez.json; dissertacao_frotas/resultados/figuras_r/fig_r_hipoteses_1000.png"
    },
    {
        "n": 33, "bloco": "Bloco 6 · Robustez e Sistemas", "tempo": "0,8 min", "prio": "Evidência",
        "titulo": "Desempenho dos Modelos e Convergência nos Níveis 1×, 10×, 100× e 1.000×",
        "objetivo": "Demonstrar estabilidade dos classificadores/regressores e convergência assintótica dos intervalos de confiança.",
        "fala": "À esquerda vemos a distribuição de desempenho de todos os modelos nas 1.000 repetições — confirmando a liderança consistente do HistGradientBoosting em ROC-AUC (692 vitórias) e PR-AUC (625 vitórias). À direita, a curva de convergência nos níveis 1×, 10×, 100× e 1.000× prova que nossas estimativas já estabilizam em 100× e se estreitam com precisão total em 1.000×.",
        "dados": "Duas figuras oficiais em R lado a lado: fig_r_desempenho_modelos_1000.png e fig_r_convergencia_niveis.png.",
        "qa": "P: 'Quanto tempo levou para rodar 1.000 repetições?' — R: 'Foi paralelizado em workers dedicados com sementes determinísticas (1000 + r), garantindo replicação exata.'",
        "transicao": "Além dos experimentos científicos, vale destacar o produto de engenharia de software entregue pela pesquisa.",
        "fontes": "R/graficos_robustez.R; dissertacao_frotas/resultados/figuras_r/"
    },
    {
        "n": 34, "bloco": "Bloco 6 · Robustez e Sistemas", "tempo": "1,0 min", "prio": "Evidência",
        "titulo": "Além dos Modelos: Um Ecossistema Executável, Testado e Documentado",
        "objetivo": "Evidenciar a dimensão aplicada em Computação Aplicada (sistemas FastAPI, testes, relatórios automatizados e artigos).",
        "fala": "Um diferencial importante no PPGCAP é que não entregamos apenas notebooks soltos: o repositório ativo soma 210 arquivos e 75.413 linhas de código em Python, R e Shell, com 112 rotas HTTP em dois backends FastAPI, camada enterprise (RBAC, WAF, ledger SHA-256, LGPD), 10 testes automatizados 100% aprovados em pytest, relatórios gerados por código e 11 manuscritos científicos estruturados (5 SBC e 6 internacionais).",
        "dados": "4 KPIs de engenharia + 3 cartões (Sistemas e Segurança, Relatórios Gerados por Código, Produção Científica).",
        "qa": "P: 'Precisamos colocar todo esse software dentro da dissertação?' — R: 'Não: na dissertação focamos no núcleo científico e referenciamos o sistema executável e o repositório público como produto técnico e apêndice.'",
        "transicao": "Chegamos agora ao Bloco 7: o retrato fiel do andamento atual, do que falta e dos gargalos a sanear.",
        "fontes": "PBS.pdf; tests/; sistema_gestao_frotas/; SBC/; artigos_internacionais/"
    },

    # ==================== BLOCO 7 ====================
    {
        "n": 35, "bloco": "Bloco 7 · Andamento e Gargalos", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "Painel de Maturidade: Onde Estamos em Cada Frente (Dezembro/2026)",
        "objetivo": "Oferecer visão executiva instantânea do percentual de conclusão de cada uma das 10 frentes do mestrado.",
        "fala": "Este painel resume o estágio real do mestrado hoje. As frentes 1 a 6 — dados, modelos, MILP, Neo4j, robustez 1.000× e software — estão entre 90% e 100%. A PBS está em 75% (falta a dupla validação humana). A redação no Overleaf está em 55% (estrutura pronta, mas capítulos experimentais precisam ser expandidos). E as frentes finais são o teste confirmatório de 2026 (20%, condicionado à chegada da base) e a submissão de artigos/defesa (35%).",
        "dados": "Gráfico horizontal progresso_pesquisa_orientadores.png gerado em 13/12/2026 com barras coloridas por faixa de maturidade.",
        "qa": "P: 'Por que a redação está em 55% se já existem tantos relatórios PDF?' — R: 'Porque muito conteúdo técnico está nos relatórios auxiliares e precisa ser consolidado, revisado e harmonizado diretamente nos capítulos .tex do Overleaf.'",
        "transicao": "Com esse mapa de maturidade, vejamos exatamente quais perguntas estão respondidas e quais ainda estão em aberto.",
        "fontes": "dissertacao_frotas/resultados/figuras/progresso_pesquisa_orientadores.png"
    },
    {
        "n": 36, "bloco": "Bloco 7 · Andamento e Gargalos", "tempo": "1,2 min", "prio": "Essencial",
        "titulo": "O Que Já Foi Respondido vs. O Que Ainda Não Foi Respondido",
        "objetivo": "Estabelecer fronteira cristalina entre resultados fechados, resultados preliminares e itens em aberto ou trabalhos futuros.",
        "fala": "Nesta matriz separamos três níveis: em 'Respondida', estão P1, H1–H4 e toda a análise de grafos (OE-g). Em 'Parcial', estão a PBS (falta Kappa humano) e a aderência de anomalias às glosas (aguarda E2). Em 'Não Respondida', estão as hipóteses confirmatórias E1–E3 (dependem da base fechada de 2026) e três frentes que propomos delimitar como Trabalhos Futuros: avaliação de XAI com auditores reais, piloto de campo do MILP e acoplamento de Mineração de Processos.",
        "dados": "Tabela de 7 linhas classificadas por Categoria (Respondida / Parcial / Não Respondida) e Status.",
        "qa": "P: 'Conseguimos responder avaliação com usuários reais antes da defesa?' — R: 'Dependeria de protocolo comitê/agendamento com fiscais da SEA/SC; por isso trazemos para decisão hoje se mantemos como trabalho futuro.'",
        "transicao": "Para fechar o que falta com excelência, fizemos uma auditoria franca dos 4 gargalos técnicos e documentais.",
        "fontes": "overleaf_dissertacao_udesc/Textuais/Secao13_TrabalhosFuturos.tex; orientadores.pdf"
    },
    {
        "n": 37, "bloco": "Bloco 7 · Andamento e Gargalos", "tempo": "1,5 min", "prio": "Decisão",
        "titulo": "Auditoria Franca: 4 Gargalos que Precisamos Sanear Antes da Banca",
        "objetivo": "Demonstrar autocrítica e controle absoluto sobre cada pendência concreta detectada no repositório.",
        "fala": "Antes que qualquer banca aponte fragilidades, já auditamos quatro gargalos concretos: (1) sete capítulos .tex no Overleaf ainda são esqueletos curtos de 5 a 16 linhas; (2) existem 11 métricas marcadas como 'digitado no script' na Tabela Única — que vamos recalcular ou remover — além de sincronizar números antigos (17,51%→13,66%, 274→245 PBS, 313→242 veículos e art. 44 do Decreto MG); (3) falta executar o Kappa humano nas planilhas já prontas da PBS e formalizar ACM/strings; e (4) quatro ajustes técnicos rápidos: KS aleatório em P1, senha de demonstração em env var, remover constantes no GFI/SQLite e refazer homologação Linux×Windows.",
        "dados": "4 cartões em grade 2×2 separando gargalos críticos (vermelho) e técnicos/protocolares (âmbar).",
        "qa": "P: 'Quanto tempo leva para sanear os itens 2 e 4?' — R: 'Os saneamentos de código e harmonização numérica levam cerca de 1 a 2 semanas de foco; o caminho crítico maior é a redação dos capítulos no Overleaf e a dupla revisão da PBS.'",
        "transicao": "Com base nesses gargalos, consolidamos no próximo slide nosso critério objetivo de conclusão do mestrado.",
        "fontes": "tabela_unica_resultados_oficiais.md; PBS.pdf (Seção 7); revisao_sistematica/validacao_humana/"
    },
    {
        "n": 38, "bloco": "Bloco 7 · Andamento e Gargalos", "tempo": "1,2 min", "prio": "Decisão",
        "titulo": "O Que Falta para Considerarmos a Pesquisa de Mestrado Completa",
        "objetivo": "Definir um 'Definition of Done' claro em 3 faixas: Crítico (bloqueante), Alta Prioridade e Trabalhos Futuros.",
        "fala": "Para considerarmos a pesquisa pronta para defesa no PPGCAP, proponho esta divisão em três camadas. Na faixa Crítica (obrigatória antes do depósito): fechar os capítulos 4–13 no Overleaf, zerar divergências numéricas e as 11 métricas legadas, concluir o Kappa da PBS e aplicar os 4 saneamentos técnicos. Na faixa Alta Prioridade: submeter 1–2 artigos em 2027, rodar E1–E3 se a base de 2026 chegar a tempo e ensaiar a defesa. E na terceira coluna, delimitar formalmente os 4 Trabalhos Futuros.",
        "dados": "3 colunas coloridas (Crítico em vermelho, Alta Prioridade em âmbar, Trabalhos Futuros em azul), cada uma com 4 entregáveis objetivos.",
        "qa": "P: 'Vocês concordam com esse critério de pronto para agendar qualificação/defesa?' — R: 'Abrir escuta ativa aos orientadores para ajustes.'",
        "transicao": "Entramos no último bloco com as 5 decisões objetivas que preciso pactuar hoje e o cronograma até a defesa.",
        "fontes": "orientadores.pdf (Seção 5.2)"
    },

    # ==================== BLOCO 8 ====================
    {
        "n": 39, "bloco": "Bloco 8 · Deliberações e Encerramento", "tempo": "2,0 min", "prio": "Decisão",
        "titulo": "5 Decisões Solicitadas aos Orientadores e Cronograma até a Defesa",
        "objetivo": "Conduzir a tomada de decisão prática da reunião e pactuar marcos de entrega de Dez/2026 a Mai/2027.",
        "fala": "Para sairmos da reunião com um plano fechado, trago 5 decisões objetivas: (D1) fechamos a dissertação com a base 2020–2025/26 parcial ou aguardamos o fechado de 2026 para E1–E3? (D2) adotamos n = 88 ou n = 196 para o Kappa da PBS e quem será o segundo avaliador? (D3) mantemos ACM DL como desvio declarado ou fazemos busca complementar? (D4) quais 1 ou 2 artigos priorizamos para 2027 (PBS, MILP, Grafos ou XAI)? e (D5) confirmamos piloto real, usuários XAI e PM+MILP como Trabalhos Futuros? À direita está a proposta de cronograma fechando em Abr–Mai/2027.",
        "dados": "Cartão azul com D1–D5 à esquerda + tabela de cronograma em 4 marcos (Dez/26–Jan/27, Jan–Fev/27, Mar/27, Abr–Mai/27) à direita.",
        "qa": "Este é o slide principal de diálogo aberto — anotar cada decisão dos orientadores para registrar em ata.",
        "transicao": "Para encerrar, deixo registrada nossa conformidade ética e os documentos completos disponíveis para consulta.",
        "fontes": "orientadores.pdf (Seções 5.3 e 5.4)"
    },
    {
        "n": 40, "bloco": "Bloco 8 · Deliberações e Encerramento", "tempo": "0,8 min", "prio": "Essencial",
        "titulo": "Compromisso de Integridade, Uso Ético de IA (UDESC 2025) e Contato",
        "objetivo": "Encerrar com conformidade formal ao Guia de IA da UDESC (2025), lista de documentos de suporte e agradecimento.",
        "fala": "Encerro reafirmando nossa conformidade integral com o Guia de Uso de IA da UDESC (2025), CAPES/CNPq e LGPD: separamos rigorosamente a IA como objeto científico das ferramentas generativas de apoio de código e formatação, sem nenhum dado artificial oculto, sem resultados inventados e com revisão autoral integral. Todos os documentos — incluindo orientadores.pdf de 19 páginas, o certificado de reprodutibilidade, PBS.pdf e a declaração formal de IA — já estão disponíveis para vocês. Muito obrigado!",
        "dados": "Cartão de conformidade ética (Guia UDESC 2025) + cartão de artefatos disponíveis + faixa institucional de agradecimento.",
        "qa": "Abrir espaço final para comentários gerais, recomendações de leitura e agendamento da próxima reunião.",
        "transicao": "Fim da apresentação — retornar ao Slide 39 caso desejem revisar algum ponto da pauta de decisões.",
        "fontes": "declaraçãode uso de ia.pdf; scripts/uso_etico_ia.py; orientadores.pdf"
    },
]


CSS = """
@page {
    size: A4;
    margin: 16mm 14mm 16mm 14mm;
    @top-left {
        content: "MANUAL DA APRESENTAÇÃO (40 SLIDES) — PPGCAP / CCT / UDESC";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #5b6b64;
    }
    @top-right {
        content: "orientadores.pptx · Eduardo Lopes Jonker";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #5b6b64;
    }
    @bottom-left {
        content: "Roteiro de Fala, Leitura Técnica de Gráficos e Guia de Arguição";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #5b6b64;
    }
    @bottom-right {
        content: "Página " counter(page) " de " counter(pages);
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        font-weight: bold;
        color: #00693e;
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
    font-size: 8.6pt;
    line-height: 1.42;
    color: #1f2937;
    margin: 0;
}
.capa {
    page-break-after: always;
    background: linear-gradient(155deg, #004d2c 0%, #00693e 55%, #0c3b5e 100%);
    color: #ffffff;
    min-height: 297mm;
    padding: 25mm 20mm 20mm 20mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.capa-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1pt solid rgba(255,255,255,0.45);
    padding: 3pt 10pt;
    border-radius: 12pt;
    font-size: 8.5pt;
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
    font-size: 11.5pt;
    font-weight: normal;
    line-height: 1.48;
    color: #e6f4ee;
    margin: 0 0 8mm 0;
}
.capa-box {
    background: rgba(0,0,0,0.22);
    border-left: 3.5pt solid #ffe082;
    padding: 10pt 13pt;
    border-radius: 0 4pt 4pt 0;
    font-size: 9pt;
    line-height: 1.55;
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
    font-size: 15pt;
    color: #ffe082;
}
.capa-stat span {
    font-size: 7.8pt;
    color: #f0fdf4;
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
    font-size: 10.2pt;
    color: #0c3b5e;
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
    background: #00693e;
    color: #ffffff;
    text-align: left;
    padding: 4pt 5pt;
    border: 0.5pt solid #005733;
}
td {
    border: 0.5pt solid #cbd5e1;
    padding: 3.5pt 5pt;
    vertical-align: top;
}
tr:nth-child(even) td { background: #f6faf8; }
.slide-card {
    border: 0.9pt solid #b7cfc3;
    border-radius: 5pt;
    margin-bottom: 9pt;
    background: #ffffff;
    page-break-inside: avoid;
    overflow: hidden;
}
.slide-hdr {
    background: #004d2c;
    color: #ffffff;
    padding: 5pt 8pt;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.slide-hdr-left {
    font-weight: bold;
    font-size: 9.2pt;
}
.slide-hdr-right {
    font-size: 7.4pt;
    color: #ffe082;
    white-space: nowrap;
}
.slide-body {
    padding: 6.5pt 8.5pt;
}
.slide-top {
    display: flex;
    gap: 8pt;
    margin-bottom: 5pt;
    align-items: flex-start;
}
.slide-thumb {
    flex: 0 0 62mm;
    text-align: center;
}
.slide-thumb img {
    width: 61mm;
    border: 0.7pt solid #94a3b8;
    border-radius: 2pt;
    display: block;
}
.slide-meta-right {
    flex: 1;
}
.lbl {
    font-size: 7.4pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.3pt;
    color: #00693e;
    margin: 3.5pt 0 1pt 0;
}
.lbl-blue { color: #1d4ed8; }
.lbl-amber { color: #b45309; }
.txt {
    margin: 0 0 3.5pt 0;
    text-align: justify;
    font-size: 8.2pt;
}
.fala-box {
    background: #f4f9f6;
    border-left: 2.8pt solid #00693e;
    padding: 4.5pt 7pt;
    margin: 2pt 0 4.5pt 0;
    font-size: 8.2pt;
    text-align: justify;
    border-radius: 0 2pt 2pt 0;
}
.qa-box {
    background: #fffbeb;
    border-left: 2.8pt solid #d97706;
    padding: 4pt 7pt;
    margin: 2pt 0 4pt 0;
    font-size: 8.0pt;
    text-align: justify;
    border-radius: 0 2pt 2pt 0;
}
.foot-meta {
    display: flex;
    justify-content: space-between;
    gap: 8pt;
    border-top: 0.6pt dashed #cbd5e1;
    padding-top: 3.5pt;
    margin-top: 3pt;
    font-size: 7.4pt;
    color: #4b5563;
}
code {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 7.2pt;
    background: #eef3f0;
    padding: 0.4pt 2pt;
    border-radius: 2pt;
    color: #0f3d29;
}
.badge {
    display: inline-block;
    padding: 1pt 4.5pt;
    border-radius: 3pt;
    font-size: 7pt;
    font-weight: bold;
    text-transform: uppercase;
    margin-left: 4pt;
}
.b-ess { background: #dcfce7; color: #166534; }
.b-dec { background: #fee2e2; color: #991b1b; }
.b-evi { background: #dbeafe; color: #1e40af; }
.b-div { background: #e5e7eb; color: #374151; }
.tip-box {
    background: #eff6ff;
    border-left: 3.2pt solid #1d4ed8;
    padding: 6.5pt 9pt;
    margin: 6pt 0;
    font-size: 8.3pt;
    border-radius: 0 3pt 3pt 0;
}
.pb { page-break-before: always; }
"""


def _badge_cls(prio: str) -> str:
    if prio == "Essencial":
        return "b-ess"
    if prio == "Decisão":
        return "b-dec"
    if prio == "Evidência":
        return "b-evi"
    return "b-div"


def montar_html() -> str:
    hoje = datetime.now().strftime("%d/%m/%Y")

    # Resumo de blocos e tempos
    blocos_resumo = [
        ("Bloco 1 — Abertura, Contexto e Problema", "Slides 01–06", "6,5 min", "S01, S02, S04, S06"),
        ("Bloco 2 — Referencial Teórico, PBS e Biblio-Now", "Slides 07–13", "7,1 min", "S10, S11, S12"),
        ("Bloco 3 — Metodologia, Dados e LGPD", "Slides 14–18", "4,7 min", "S15, S17, S18"),
        ("Bloco 4 — ML, Anomalias e XAI (H1, H2, H4)", "Slides 19–25", "7,5 min", "S20, S21, S22, S25"),
        ("Bloco 5 — Prescrição MILP (H3), Grafos e LOA", "Slides 26–30", "5,2 min", "S27, S28, S29"),
        ("Bloco 6 — Robustez 1.000× e Engenharia", "Slides 31–34", "4,2 min", "S31, S32"),
        ("Bloco 7 — Andamento, Perguntas e Gargalos", "Slides 35–38", "5,1 min", "S35, S36, S37, S38"),
        ("Bloco 8 — Deliberações, Cronograma e Ética", "Slides 39–40", "2,8 min", "S39, S40"),
    ]
    rows_blocos = "".join(
        f"<tr><td><b>{e(b)}</b></td><td>{e(sl)}</td><td>{e(tm)}</td><td>{e(exp)}</td></tr>"
        for b, sl, tm, exp in blocos_resumo
    )

    cards_html = []
    for sl in SLIDES_GUIA:
        n = sl["n"]
        thumb = THUMBS_DIR / f"slide-{n:02d}.png"
        if not thumb.exists():
            # fallback para formato sem zero à esquerda
            thumb_alt = THUMBS_DIR / f"slide-{n}.png"
            thumb = thumb_alt if thumb_alt.exists() else thumb

        thumb_block = (
            f"<div class='slide-thumb'><img src='{thumb.resolve().as_uri()}' alt='Slide {n:02d}'></div>"
            if thumb.exists()
            else ""
        )

        card = f"""
        <div class="slide-card">
          <div class="slide-hdr">
            <div class="slide-hdr-left">SLIDE {n:02d} — {e(sl['titulo'])} <span class="badge {_badge_cls(sl['prio'])}">{e(sl['prio'])}</span></div>
            <div class="slide-hdr-right">{e(sl['bloco'])} · ⏱ {e(sl['tempo'])}</div>
          </div>
          <div class="slide-body">
            <div class="slide-top">
              {thumb_block}
              <div class="slide-meta-right">
                <div class="lbl">Objetivo do Slide</div>
                <p class="txt">{e(sl['objetivo'])}</p>
                <div class="lbl">Roteiro de Fala Sugerido (Em Voz Alta)</div>
                <div class="fala-box">“{e(sl['fala'])}”</div>
              </div>
            </div>
            <div class="lbl lbl-blue">Leitura Técnica dos Dados, Tabelas e Gráficos</div>
            <p class="txt">{e(sl['dados'])}</p>
            <div class="lbl lbl-amber">Possível Pergunta dos Orientadores e Resposta Recomendada</div>
            <div class="qa-box">{e(sl['qa'])}</div>
            <div class="foot-meta">
              <div><b>Transição:</b> <i>{e(sl['transicao'])}</i></div>
              <div style="white-space:nowrap"><b>Fontes:</b> <code>{e(sl['fontes'])}</code></div>
            </div>
          </div>
        </div>
        """
        cards_html.append(card)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Manual Completo da Apresentação (40 Slides) — PPGCAP/UDESC</title>
<style>{CSS}</style>
</head>
<body>

<!-- ==================== CAPA ==================== -->
<section class="capa">
  <div>
    <div class="capa-tag">Manual de Condução, Roteiro de Fala e Guia de Arguição</div>
    <h1>Manual Completo da Apresentação aos Orientadores (40 Slides)</h1>
    <h2>Guia detalhado slide a slide para <code>orientadores.pptx</code> — com miniaturas visuais reais, script de fala natural, explicação técnica de cada gráfico/tabela, respostas para possíveis objeções e mapa de fontes auditadas</h2>

    <div class="capa-stats">
      <div class="capa-stat"><b>40 slides</b><span>Explicados individualmente com miniatura real</span></div>
      <div class="capa-stat"><b>~43 min</b><span>Tempo total estimado (ou ~20 min na versão expressa)</span></div>
      <div class="capa-stat"><b>8 blocos</b><span>Do problema empírico às 5 decisões para defesa</span></div>
      <div class="capa-stat"><b>100% auditado</b><span>Sincronizado com logs de 13/12/2026</span></div>
    </div>
  </div>

  <div class="capa-box">
    <b>Apresentação Vinculada:</b> <code>orientadores.pptx</code> (40 slides, 16:9 widescreen, 23 figuras reais)<br>
    <b>Relatório Complementar:</b> <code>orientadores.pdf</code> (19 páginas, padrão ABNT NBR 10719)<br>
    <b>Mestrando:</b> Eduardo Lopes Jonker · <b>Programa:</b> PPGCAP / CCT / UDESC<br>
    <b>Orientadores:</b> Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes<br>
    <b>Data de Emissão:</b> {hoje}
  </div>
</section>

<!-- ==================== GUIA DE CONDUÇÃO E TEMPO ==================== -->
<h1>Guia Rápido de Condução, Gestão de Tempo e Postura na Reunião</h1>

<p>Este manual foi desenhado para dois usos complementares: (1) <b>preparação e condução ao vivo</b> da apresentação <code>orientadores.pptx</code> junto aos orientadores; e (2) <b>material de consulta offline</b>, permitindo que qualquer leitor compreenda profundamente cada slide, número, gráfico e arquivo-fonte sem depender de explicações externas.</p>

<h2>1. Distribuição de Tempo por Bloco (Versão Completa ~43 min × Versão Expressa ~20 min)</h2>
<table>
  <thead>
    <tr><th style="width:37%">Bloco Temático</th><th style="width:14%">Slides</th><th style="width:15%">Tempo Sugerido</th><th style="width:34%">Slides-Chave (Versão Expressa ~20 min)</th></tr>
  </thead>
  <tbody>
    {rows_blocos}
    <tr style="font-weight:bold;background:#e6f4ee">
      <td>TOTAL (Exposição + Margem de 15–20 min para Deliberação)</td><td>40 slides</td><td>43,1 min</td><td>22 slides prioritários (~20 min)</td>
    </tr>
  </tbody>
</table>

<div class="tip-box">
  <b>Estratégias-Chave para Brilhar na Reunião de Orientação:</b>
  <ul style="margin:3pt 0 0 14pt;padding:0">
    <li><b>Comece pelo Slide 02 (“Certo” vs. “Dúvidas”):</b> orientadores valorizam enormemente quando o mestrando já separa o que está resolvido de onde precisa de decisão.</li>
    <li><b>Valorize as hipóteses refutadas (H2 e H4):</b> nunca apresente H2 e H4 em tom defensivo. Enfatize que refutá-las com 1.000× repetições e zero HARKing gera duas das contribuições mais úteis do mestrado (arquitetura híbrida HistGB+SVR e alerta contra LIME isolado).</li>
    <li><b>Seja proativo nas ressalvas:</b> antecipe voluntariamente que a instância S0 do MILP é semissintética, que a PBS precisa de Kappa humano e que 7 capítulos no Overleaf precisam de expansão — isso transforma vulnerabilidades em demonstração de rigor científico.</li>
    <li><b>Reserve ao menos 15 minutos no Slide 39:</b> anote formalmente as 5 decisões (D1–D5) pactuadas com a Profa. Vivian e o Prof. Yuri.</li>
  </ul>
</div>

<!-- ==================== FICHA DETALHADA DOS 40 SLIDES ==================== -->
<h1 class="pb">Explicação Detalhada Slide a Slide (Slides 01 a 40)</h1>
{''.join(cards_html)}

</body>
</html>
"""


def main():
    print("=" * 75)
    print("GERAÇÃO DO MANUAL COMPLETO DA APRESENTAÇÃO (manual_apresentacao_orientadores.pdf)")
    print("=" * 75)
    n_thumbs = len(list(THUMBS_DIR.glob("slide-*.png"))) if THUMBS_DIR.exists() else 0
    print(f"1. Miniaturas de slides detectadas em {THUMBS_DIR}: {n_thumbs}/40")

    html_txt = montar_html()
    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(html_txt, encoding="utf-8")
    print(f"✓ HTML salvo em: {SAIDA_HTML}")

    print("2. Renderizando PDF com WeasyPrint (inclui Declaração de Uso Ético de IA)...")
    weasyprint.HTML(string=html_txt, base_url=str(ROOT)).write_pdf(SAIDA_PDF)
    print(f"✓ PDF gerado: {SAIDA_PDF} ({SAIDA_PDF.stat().st_size / (1024*1024):.2f} MB)")

    print("3. Espelhando cópias em relatorios_pdf/, Documentos/ e alias na raiz...")
    destinos = [
        ROOT / "manual da apresentação.pdf",
        ROOT / "relatorios_pdf" / "manual_apresentacao_orientadores.pdf",
        ROOT / "Documentos" / "manual_apresentacao_orientadores.pdf",
    ]
    for dst in destinos:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PDF, dst)
        print(f"✓ Cópia espelhada em: {dst}")

    print("=" * 75)
    print("MANUAL DA APRESENTAÇÃO CONCLUÍDO COM 100% DE SUCESSO!")
    print("=" * 75)


if __name__ == "__main__":
    main()
