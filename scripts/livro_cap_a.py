# -*- coding: utf-8 -*-
"""Capítulos 1 a 7 do livro: fundamentos de gestão de frotas, dados e desenho metodológico.
Citações [n] seguem as Referências do artigo da PBS. Números de estudo de caso vêm de JSONs do projeto."""

CAPITULOS_A = []


def cap(**kw):
    CAPITULOS_A.append(kw)


cap(id="c01", parte="I", titulo="O que é gestão de frotas", figs=r"status|tipos_manutencao|evolucao_temporal|top10_orgaos",
    scripts=["README.md"],
    perguntas=["Quais decisões são estratégicas, táticas e operacionais em uma frota?",
               "Por que os indicadores de uma frota pública diferem dos de uma frota privada?",
               "O que torna a gestão de frotas um problema de decisão sob restrições?"],
    html="""
<p>Gestão de frotas é o conjunto de decisões e controles que mantém veículos disponíveis, seguros e economicamente
sustentáveis para cumprir uma missão. Em uma transportadora, a missão é entregar carga. Em uma frota pública, é viabilizar
policiamento, saúde, fiscalização, transporte de servidores e outros serviços. Em ambos os casos, o gestor administra um
sistema com quatro elementos: <strong>veículos</strong>, <strong>pessoas</strong> (motoristas, mecânicos, gestores),
<strong>fornecedores</strong> (oficinas, postos, concessionárias, locadoras) e <strong>regras</strong> (orçamento, contratos, normas).</p>

<h3>1.1 Três níveis de decisão</h3>
<p>As decisões de frota se organizam por horizonte de tempo.</p>
<ul>
<li><strong>Estratégicas</strong> (anos): tamanho e composição da frota, comprar ou alugar, política de renovação, contratos-quadro com a rede de oficinas.</li>
<li><strong>Táticas</strong> (meses): orçamento anual, calendário de manutenção preventiva, distribuição de veículos entre unidades, metas de indicadores.</li>
<li><strong>Operacionais</strong> (dias): autorizar uma ordem de serviço, escolher a oficina, controlar um abastecimento, substituir um veículo parado.</li>
</ul>
<p>Os métodos analíticos deste livro apoiam sobretudo os níveis tático e operacional. A análise prescritiva, em particular,
pergunta qual ação tomar dado um orçamento, e não apenas o que provavelmente acontecerá [8].</p>

<h3>1.2 Indicadores básicos</h3>
<p>Um conjunto pequeno de indicadores sustenta a maior parte das conversas de gestão.</p>
<ul>
<li><strong>Custo por quilômetro</strong>: custo total (combustível, manutenção, seguro, depreciação) dividido pela distância rodada. Permite comparar veículos de famílias diferentes.</li>
<li><strong>Disponibilidade</strong>: fração do tempo em que o veículo está apto a operar. Cai com paradas corretivas longas.</li>
<li><strong>MTBF</strong> (tempo médio entre falhas) e <strong>MTTR</strong> (tempo médio de reparo): o primeiro mede confiabilidade; o segundo, capacidade de resposta.</li>
<li><strong>Mix de manutenção</strong>: proporção entre intervenções preventivas e corretivas.</li>
<li><strong>Taxa de glosa</strong>: parcela de valores cobrados por oficinas que a fiscalização recusa total ou parcialmente.</li>
<li><strong>Consumo</strong> (km/L) e <strong>preço médio</strong> do combustível por litro.</li>
</ul>
<p>Cada indicador responde a uma pergunta diferente, e nenhum deve ser lido sozinho. Um custo por quilômetro alto pode vir de
envelhecimento da frota, de uso severo ou de preço abusivo em uma oficina. Distinguir essas causas é o trabalho dos
capítulos de método.</p>

<h3>1.3 Por que a frota pública é um caso instrutivo</h3>
<p>A frota pública reúne características que tornam visíveis problemas presentes em qualquer frota grande: orçamento anual
rígido, compras reguladas, rede de fornecedores credenciados, necessidade de prestar contas e dados espalhados em
sistemas diferentes. A pesquisa que originou este livro trabalhou com dados reais de manutenção e patrimônio de uma frota
estadual de Santa Catarina. Os estudos de caso aparecem em quadros destacados, para que o conceito geral venha primeiro e
o exemplo depois.</p>
<div class="caso"><h4>Estudo de caso – tamanho do problema</h4>
<p>A base de manutenção do estudo cobre as entradas de veículos em oficina de 13/10/2020 a 13/08/2026 e contém 350.737 itens de manutenção ligados a
77.867 ordens de serviço únicas, de 7.580 veículos. O valor aprovado soma R$ 138.759.653,82. Pelo código do serviço, a manutenção corretiva
corresponde a 270.510 itens (77,1%) e a preventiva a 37.897 (10,8%); 9,3% dos itens não têm código. O campo de tipo da ordem classifica quase tudo como corretiva
(350.731 de 350.737 itens), por isso o código do serviço é o critério adotado. Esse desequilíbrio entre corretiva e preventiva motiva
boa parte dos métodos apresentados adiante.</p></div>
""")

cap(id="c02", parte="I", titulo="Ciclo de vida e custo total de propriedade", figs=r"idade_veiculo|composicao_custos|evolucao_anual|tco|locacao|patrimonio",
    scripts=["scripts/planejamento_loa_pca_2026.py", "scripts/previsao_orcamentaria_inflacao.py"],
    perguntas=["Que componentes entram no custo total de propriedade (TCO)?",
               "Por que o custo de manutenção tende a crescer com a idade do veículo?",
               "Quando alugar é mais vantajoso que comprar?"],
    html="""
<p>O preço de compra é a menor parte da história. O <strong>custo total de propriedade</strong> (TCO, <em>total cost of
ownership</em>) soma tudo o que o veículo custa do momento da aquisição ao descarte, trazido a valor presente quando o horizonte
é longo.</p>

<h3>2.1 Componentes do TCO</h3>
<ul>
<li><strong>Aquisição</strong>: preço, impostos, emplacamento, adaptações (por exemplo, caracterização policial).</li>
<li><strong>Operação</strong>: combustível, pneus, lubrificantes, pedágios, seguro, licenciamento.</li>
<li><strong>Manutenção</strong>: preventiva programada e corretiva imprevista, incluindo peças e mão de obra.</li>
<li><strong>Indisponibilidade</strong>: custo de oportunidade do veículo parado, como a diária de um veículo substituto.</li>
<li><strong>Depreciação e valor residual</strong>: perda de valor ao longo do uso e receita na venda ou leilão.</li>
</ul>
<p>Em frotas públicas, o valor residual depende de leilão, e a regra de elegibilidade (idade, quilometragem, custo acumulado
de manutenção) define o momento de desfazimento. Quando o gasto acumulado em oficina supera o valor contábil do bem, a
permanência do veículo precisa de justificativa.</p>

<h3>2.2 Idade, desgaste e a curva da banheira</h3>
<p>A taxa de falhas de equipamentos mecânicos costuma seguir a chamada <em>curva da banheira</em>: falhas iniciais por defeito
de montagem, um período estável e uma fase final de desgaste em que a taxa sobe. A distribuição de Weibull é a ferramenta
clássica para modelar essa evolução. Seu parâmetro de forma (β) indica a fase: β &lt; 1, mortalidade infantil; β ≈ 1, falhas
aleatórias; β &gt; 1, desgaste. Quando β é bem maior que 1, cada ano adicional de uso eleva o risco de forma acelerada, o que
sustenta políticas de renovação por idade.</p>

<h3>2.3 Comprar ou alugar</h3>
<p>Comprar exige capital inicial e transfere ao proprietário o risco de manutenção e de valor residual. Alugar converte o
investimento em despesa recorrente e transfere parte dos riscos ao locador, mas inclui a margem dele no preço. A comparação
correta usa o TCO no mesmo horizonte (por exemplo, cinco anos), com a mesma utilização anual e as mesmas premissas de
inflação e de taxa de desconto. Dois cuidados evitam conclusões erradas: incluir a indisponibilidade em ambas as opções e
tratar a incerteza das premissas como faixa, e não como valor único.</p>
<div class="caso"><h4>Estudo de caso – idade e inflação setorial</h4>
<p>No estudo de caso, a idade dos veículos, a inflação setorial de peças e de mão de obra e a aceleração de Weibull entram como parâmetros do
planejamento do gasto. Os valores dessas estimativas foram calculados em execução anterior às correções de 16/11/2026 e estão em reavaliação;
por isso não são reproduzidos aqui. O ponto conceitual permanece: um parâmetro de forma de Weibull acima de 1 indica fase de desgaste.</p></div>
""")

cap(id="c03", parte="I", titulo="Estratégias de manutenção", figs=r"tipos_manutencao|tempo_reparo|mtbf|glosas|descontos|pareto_gastos",
    scripts=["dissertacao_frotas/src/03_analise_descritiva.py"],
    perguntas=["Qual a diferença entre manutenção preventiva, preditiva e corretiva?",
               "Por que manter muita corretiva costuma custar mais?",
               "O que é glosa e como ela protege o orçamento?"],
    html="""
<p>A estratégia de manutenção define quando intervir no veículo. Existem quatro abordagens principais, e uma frota madura combina
todas.</p>

<h3>3.1 Corretiva, preventiva, preditiva e baseada em condição</h3>
<ul>
<li><strong>Corretiva</strong>: age depois da falha. É inevitável em parte dos casos, mas costuma ser mais cara, porque envolve parada não planejada, reboque, peças de urgência e, às vezes, danos em cascata.</li>
<li><strong>Preventiva</strong>: age em intervalos fixos de tempo ou de quilometragem, conforme o manual do fabricante. É previsível e fácil de orçar, mas pode trocar peças ainda boas.</li>
<li><strong>Baseada em condição</strong>: age quando uma medição (desgaste, vibração, temperatura, código de falha) indica degradação.</li>
<li><strong>Preditiva</strong>: usa modelos estatísticos ou de aprendizado de máquina para estimar a probabilidade ou o prazo da falha e antecipar a intervenção.</li>
</ul>
<p>A escolha é econômica. Para cada componente, compara-se o custo de falhar com o custo de prevenir, ponderado pela
probabilidade de falha. A preventiva compensa quando o custo da falha é alto e a probabilidade cresce com o uso. Quando a falha é
barata e aleatória, a corretiva pode ser a melhor política.</p>

<h3>3.2 Rede credenciada e controle de despesa</h3>
<p>Muitas frotas, públicas ou privadas, não têm oficina própria e compram serviços de uma rede de oficinas. Isso cria três
riscos de gestão: pedido de serviço sem necessidade técnica, preço acima da referência e cobrança de itens não executados. O
controle clássico é a análise da ordem de serviço antes do pagamento, com <strong>glosa</strong> (recusa) do que não se
justifica. Dois indicadores acompanham esse controle: a taxa de glosa por oficina e o desconto médio obtido sobre o orçado.</p>

<h3>3.3 Mix e orçamento</h3>
<p>O mix preventiva/corretiva é um indicador de maturidade. Elevar a preventiva exige recurso no início para reduzir gasto
imprevisto depois, e a relação precisa ser testada com dados, não presumida. O Capítulo 14 mostra como formular essa escolha como
problema de otimização.</p>
<div class="caso"><h4>Estudo de caso – mix e desfecho das ordens</h4>
<p>No estudo de caso, a corretiva responde por 77,1% dos itens e a preventiva por 10,8%; lavagem, peças isoladas e preditiva
completam o restante. Quanto ao desfecho, a base registra 267.358 itens cobrados e 55.259 reprovados, o que mostra que o
controle de glosa atua sobre um volume relevante de despesa.</p></div>
""")

cap(id="c04", parte="I", titulo="Combustível, telemetria e controle de abastecimento", figs=r"abastecimento|combustiv|prophet_abastecimento",
    scripts=["scripts/processar_abastecimentos.py", "scripts/gerar_relatorio_abastecimentos_pdf.py"],
    perguntas=["Que regras simples detectam um abastecimento suspeito?",
               "Por que o preço por litro precisa de uma referência externa?",
               "Qual a diferença entre uma regra univariada e um detector multivariado?"],
    html="""
<p>Combustível é, em muitas frotas, a maior despesa recorrente e a mais exposta a desvios, porque envolve dinheiro, tanque
físico e terceiros (postos). O controle depende de três tipos de informação: <em>quanto</em> foi abastecido, <em>por quanto</em> e
<em>quanto o veículo rodou</em> desde o último abastecimento.</p>

<h3>4.1 Regras de verificação</h3>
<ul>
<li><strong>Capacidade do tanque</strong>: volume maior que o tanque do modelo é impossível ou indica abastecimento de terceiros.</li>
<li><strong>Consumo (km/L)</strong>: valor muito acima ou abaixo da faixa do modelo sugere erro de hodômetro ou desvio.</li>
<li><strong>Preço por litro</strong>: comparado a uma referência externa (por exemplo, pesquisa semanal de preços de combustíveis) e à mediana da região e da data.</li>
<li><strong>Frequência</strong>: dois abastecimentos em curto intervalo no mesmo veículo.</li>
</ul>
<p>Essas regras são simples e explicáveis, mas tratam uma variável por vez. Um detector multivariado, como o Isolation
Forest do Capítulo 9, considera litros, preço, valor, consumo e distância ao mesmo tempo e encontra combinações incomuns que
nenhuma regra isolada captura.</p>

<h3>4.2 Telemetria</h3>
<p>Dispositivos de bordo registram posição, velocidade, ignição e, em alguns casos, consumo e códigos de falha. A telemetria
fecha o ciclo de controle: confirma o hodômetro, mede ociosidade e alimenta a manutenção baseada em condição. Sua
adoção exige tratar dados de localização como dados pessoais quando permitem identificar o condutor, o que aciona os
requisitos de governança do Capítulo 5.</p>
<div class="caso"><h4>Estudo de caso – base de abastecimento</h4>
<p>A base de abastecimento do estudo tem 1.000.000 de registros entre 01/01/2019 e 05/02/2022, 12.291 veículos, 1.722 postos e
614 cidades. O gasto total é de R$ 153.488.476,96 para 34.311.319 litros, com preço médio de R$ 4,47 por litro. Três regras
univariadas (volume, km/L e preço) sinalizaram 67.559 ocorrências; o Isolation Forest multivariado da Figura 100 isolou
13.936 abastecimentos. Os dois números medem coisas diferentes e não devem ser somados.</p></div>
""")

cap(id="c05", parte="I", titulo="Governança, privacidade e prestação de contas", figs=r"^$",
    scripts=["src/enterprise/iam.py", "src/enterprise/compliance.py", "src/enterprise/audit_trail.py", "src/anonimizacao_lgpd.py"],
    perguntas=["O que significa privacidade desde a concepção? [5]",
               "Por que um modelo preciso, mas inexplicável, é problemático no setor público?",
               "Como uma trilha de auditoria com hashes encadeados dá evidência de adulteração?"],
    html="""
<p>Quem decide com dados responde por essas decisões. A governança de dados reúne regras sobre quem acessa o quê, com que
finalidade, por quanto tempo e com qual registro. Em frotas, os dados sensíveis são placas e identificação de motoristas,
localização, CPF e relatos de gestores.</p>

<h3>5.1 Princípios</h3>
<ul>
<li><strong>Minimização</strong>: coletar e manter apenas o necessário para a finalidade.</li>
<li><strong>Privacidade desde a concepção</strong>: embutir proteção no desenho do sistema, e não acrescentá-la depois [5].</li>
<li><strong>Pseudonimização</strong>: trocar identificadores por códigos que só se reconstroem com um segredo. No projeto, o código usa HMAC-SHA-256.</li>
<li><strong>Controle de acesso por perfil (RBAC)</strong>: cada perfil recebe apenas as permissões do seu papel.</li>
<li><strong>Trilha de auditoria</strong>: registro de quem fez o quê e quando, de forma que alterações posteriores sejam detectáveis.</li>
<li><strong>Base legal</strong>: no Brasil, a LGPD (Lei nº 13.709/2018) e, na Europa, o GDPR [20].</li>
</ul>

<h3>5.2 Explicabilidade como requisito público</h3>
<p>Uma recomendação que afeta orçamento ou fiscalização precisa ser justificável. A literatura distingue modelos
interpretáveis por construção (regressão, árvores pequenas) de explicações <em>pós-hoc</em> de modelos complexos, como SHAP e
LIME [4], [9], [12]. Para o gestor público, a explicação útil relaciona entrada, regra, ação possível e consequência. Explicações
sem validação com usuários ou sem medidas de fidelidade podem dar falsa confiança [17].</p>

<h3>5.3 Segurança da plataforma</h3>
<p>Uma plataforma de frota deve combinar autenticação (com segundo fator), autorização por perfil, filtro de requisições
maliciosas, criptografia de dados sensíveis, trilha de auditoria e plano de recuperação de desastres. Esses controles são
testados no Capítulo 16, que também mostra o que cada teste deixa de cobrir.</p>

<h3>5.4 Planejamento orçamentário</h3>
<p>Órgãos públicos planejam o gasto em instrumentos anuais, como a lei orçamentária e o plano de contratações. O ponto de
atenção é a distância entre o <em>orçado</em>, o <em>aprovado</em> e o <em>executado</em>. Séries históricas e modelos de projeção ajudam
a dimensionar o próximo orçamento, e a otimização ajuda a distribuí-lo entre veículos e períodos.</p>
""")

cap(id="c06", parte="II", titulo="Qualidade e auditoria dos dados", figs=r"hodometro|status|perfil|correlacao_features",
    scripts=["dissertacao_frotas/src/01_auditoria_dados.py", "dissertacao_frotas/src/02_preprocessamento.py", "scripts/criar_tabela_veiculos_consolidada.py"],
    perguntas=["Que inconsistências de hodômetro são esperadas em bases reais?",
               "Por que auditar antes de modelar?",
               "Como um erro de formato (vírgula e ponto) pode distorcer uma variável por um fator de mil?"],
    html="""
<p>Modelos herdam os defeitos dos dados. Antes de qualquer previsão, uma auditoria estrutural responde a perguntas simples:
quantos registros existem, em que período, quais são as chaves, o que significa cada status, quais campos têm valores
impossíveis. Essa etapa costuma revelar mais do que o modelo.</p>

<h3>6.1 Problemas típicos</h3>
<ul>
<li><strong>Hodômetro que diminui</strong>: troca de painel, digitação errada ou fraude. Quebra variáveis como quilometragem por período.</li>
<li><strong>Duplicidade</strong>: o mesmo evento em dois registros ou uma ordem de serviço dividida em vários itens, o que obriga a escolher a unidade de análise (item ou ordem).</li>
<li><strong>Status ambíguos</strong>: ordens canceladas, bloqueadas e reprovadas têm significados administrativos distintos.</li>
<li><strong>Formato numérico</strong>: valores como “48,010.00” lidos com separadores trocados.</li>
<li><strong>Cobertura temporal desigual</strong>: fontes que não se sobrepõem no tempo (por exemplo, abastecimento até 2022 e manutenção até 2026) impedem juntar tudo em um só modelo.</li>
</ul>

<h3>6.2 Registrar o que foi corrigido</h3>
<p>Cada correção deve ser reproduzível e documentada, com contagem do que mudou. A rastreabilidade das etapas de saneamento
permite que outra pessoa refaça o caminho e confira se uma conclusão depende de uma decisão de limpeza.</p>
<div class="caso"><h4>Estudo de caso – hodômetro e erro de formato</h4>
<p>Medindo-se a quilometragem de ordens consecutivas do mesmo veículo, ordenadas pela data de entrada na oficina, há 6.059 saltos negativos em 2.904 veículos (8,6% de 70.183 pares). A contagem depende do critério de ordenação, e os textos anteriores do projeto citavam 6.841 em 3.116 veículos, sem fonte reproduzível. Em outra etapa, a leitura de valores
patrimoniais como “R$ 48,010.00” interpretava o número como 48,01, deixando os valores cerca de mil vezes menores. O erro foi
detectado na revisão de 15/11/2026, corrigido e registrado no documento de desvios do protocolo. O episódio ilustra por que
a auditoria e a revisão de código fazem parte do método, e não são cerimônia.</p></div>
""")

cap(id="c07", parte="II", titulo="Desenho metodológico: hipóteses, validação e reprodutibilidade", figs=r"matriz_desempenho|convergencia|distribuicoes_hipoteses|aprendizado",
    scripts=["docs/hipoteses/preregistro_hipoteses_exploratorias_2026.md", "docs/hipoteses/desvios_do_protocolo.md", "scripts/estudo_robustez_100.py"],
    perguntas=["Por que fixar critérios antes de ver os resultados (pré-registro)?",
               "O que é vazamento de dados em séries temporais e como o embargo ajuda?",
               "Por que relatar uma hipótese não sustentada fortalece o trabalho?"],
    html="""
<p>Um método sólido separa o que se esperava, o que se mediu e o que se concluiu. Este capítulo descreve quatro práticas que
aparecem em todos os métodos dos capítulos seguintes.</p>

<h3>7.1 Pergunta, hipótese e critério</h3>
<p>Uma hipótese útil é refutável: diz qual medida, em que direção e com que margem. Por exemplo, “o modelo A erra no máximo 5%
a mais que o modelo B” pode falhar. “O modelo A é bom” não pode. Gil classifica o delineamento, Volpato organiza a lógica do
argumento, Ferenhof e Fernandes operacionalizam a revisão de literatura e Wazlawick adapta o método à computação [21]–[28].</p>

<h3>7.2 Validação temporal</h3>
<p>Dados de manutenção têm ordem no tempo. Sortear linhas aleatoriamente para treino e teste mistura passado e futuro e infla o
desempenho. A validação <em>rolling-origin</em> treina com o passado e testa no período seguinte, avançando a janela em dobras. Um
<strong>embargo</strong> (aqui, 30 dias) separa treino e teste para impedir que informação de um vaze para o outro.</p>

<h3>7.3 Pré-registro e relato de resultados negativos</h3>
<p>No pré-registro, os critérios de decisão são gravados antes da primeira execução e protegidos por um hash SHA-256, que
prova o conteúdo na data. Cada hipótese passa a ser avaliada por dois critérios: o do anteprojeto e um limiar numérico
fixado antecipadamente. Atende os dois, <em>sustentada</em>; atende um, <em>parcialmente sustentada</em>; nenhum, <em>não sustentada</em>.</p>

<h3>7.4 Reprodutibilidade e controle</h3>
<p>O estudo de robustez repete os experimentos com 1.000 reamostragens e inclui uma repetição de controle (r = 0) com a
configuração oficial. Se o controle não reproduzir os números das etapas originais, o estudo para. Esse mecanismo detecta
mudanças acidentais de código ou de dados.</p>
<div class="caso"><h4>Estudo de caso – o resultado das quatro hipóteses</h4>
<p>A tabela a seguir foi gerada a partir de <code>docs/hipoteses/resumo_hipoteses.md</code>. Duas hipóteses não se sustentaram, e o
projeto as manteve no relato. A explicação de cada resultado aparece nos capítulos 11 (H1, H2), 13 (H4) e 14 (H3).</p>
@@TABELA_HIPOTESES@@
<ul>
<li><strong>H1</strong>: incluir o patrimônio melhora a ROC-AUC em +0,0095 (IC 95% 0,0045 a 0,0146), mas reduz o MAE em apenas 0,62% (IC 95% −0,26% a 1,52%), abaixo da meta de 15%.</li>
<li><strong>H2</strong>: os ensembles superam o SVC-RBF na classificação (AUC +0,0463), mas erram 8,65% a mais que o SVR-RBF na regressão de custos (IC 95% 6,83% a 10,52%).</li>
<li><strong>H3</strong>: no cenário S0, a política MILP custa R$ 44.190.036,47, 13,66% (R$ 6,99 milhões) abaixo da prática reconstruída de R$ 51.180.733,62. A heurística gulosa chega a R$ 848,32 do ótimo, e a instância é semissintética.</li>
<li><strong>H4</strong>: o SHAP é exato e estável (estabilidade 0,979), mas o LIME tem R² local de 0,243 e a concordância SHAP×LIME é Spearman 0,4481 e Jaccard 42,86%, abaixo de 0,85.</li>
<li><strong>P1</strong> (não normalidade dos custos): KS = 0,2905 (p &lt; 1e-15), assimetria 9,83 e curtose 228,75.</li>
</ul></div>
""")
