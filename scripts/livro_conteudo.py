# -*- coding: utf-8 -*-
"""Texto autoral reutilizável do livro: explicação dos testes, métodos estatísticos, glossário e errata."""

TESTES_PYTEST = {
    "test_iam_authentication_and_rbac": dict(
        modulo="Identidade e acesso (src/enterprise/iam.py)",
        objetivo="Verificar o ciclo completo de um usuário: cadastro, autenticação, emissão de token JWT e autorização por perfil (RBAC).",
        passos=[
            "Gera um sufixo a partir do relógio e monta CPF e e-mail únicos. Isso evita colisão com execuções anteriores, porque o cadastro persiste.",
            "<code>cadastrar_usuario</code> com perfil <code>GESTOR_FROTA</code> e MFA desligado. A asserção <code>novo[\"sucesso\"] is True</code> confirma o cadastro.",
            "<code>autenticar(email, senha)</code> devolve um <code>access_token</code>. O teste exige sucesso e token não nulo.",
            "<code>decodificar_jwt_token</code> deve recuperar o e-mail e o perfil que foram gravados no token.",
            "<code>verificar_autorizacao(token, \"frota:ler\")</code> deve autorizar o perfil de gestor a ler dados da frota.",
        ],
        limites=["O MFA (TOTP) fica desligado; o segundo fator não é exercitado.",
                 "Não há caso negativo: nenhum perfil sem permissão tenta uma ação proibida, e nenhum token expirado ou adulterado é apresentado.",
                 "Cada execução cria um usuário novo; sem limpeza, a base de usuários cresce."]),
    "test_api_gateway_rate_limiting_and_waf": dict(
        modulo="API Gateway e WAF (src/enterprise/gateway.py)",
        objetivo="Verificar que uma requisição legítima passa com cabeçalhos de segurança e que dois ataques clássicos são bloqueados.",
        passos=[
            "<code>GET /api/v2/frota/veiculos</code> de 127.0.0.1 deve devolver 200 e conter os cabeçalhos <code>X-RateLimit-Limit</code> e <code>X-Frame-Options</code>.",
            "O caminho <code>/api/v2/frota/../../etc/passwd</code> simula <em>path traversal</em>. O WAF deve responder 403 citando “Path Traversal”.",
            "A consulta <code>q=' UNION SELECT 1--</code> simula injeção SQL. O WAF deve responder 403 citando “Injeção SQL”.",
        ],
        limites=["Apesar do nome, o teste só confere a <em>presença</em> do cabeçalho de limite de taxa. Ele não dispara requisições em excesso para ver o bloqueio por taxa.",
                 "Cobre dois padrões de ataque. Variações codificadas (por exemplo, URL-encode duplo) e XSS no gateway não são testadas.",
                 "Os cabeçalhos são verificados por nome, não por valor."]),
    "test_immutable_audit_trail_hash_chain": dict(
        modulo="Trilha de auditoria imutável (src/enterprise/audit_trail.py)",
        objetivo="Verificar que cada evento vira um bloco com hash SHA-256 e que a cadeia inteira permanece íntegra.",
        passos=[
            "<code>registrar_evento</code> grava ator, ação, recurso, detalhes e IP de origem, e devolve o bloco.",
            "<code>sequencia &gt; 0</code> confirma que o bloco recebeu posição na cadeia.",
            "<code>len(hash_bloco) == 64</code>: um SHA-256 em hexadecimal tem 64 caracteres.",
            "<code>verificar_integridade()</code> recalcula a cadeia e deve devolver íntegro, com ao menos um bloco.",
        ],
        limites=["Não há teste de adulteração: nenhum bloco é alterado para provar que a verificação <em>detecta</em> a fraude. Um teste negativo seria a melhoria mais útil.",
                 "Hash encadeado dá evidência de alteração, não impede alteração nem garante quem escreveu (não há assinatura digital no teste)."]),
    "test_fleet_engine_operations": dict(
        modulo="Motor de frota (src/enterprise/fleet_engine.py)",
        objetivo="Verificar consultas de painel, filtros de economicidade e cadastro de motoristas sobre a base carregada.",
        passos=[
            "<code>obter_estatisticas_painel_frota()</code> deve informar veículos cadastrados e elegíveis a leilão, ambos maiores que zero.",
            "<code>listar_veiculos(economicidade=\"leilao\", limite=10)</code> deve devolver registros, e o primeiro deve ter <code>elegivel_leilao == 1</code>.",
            "<code>listar_motoristas()</code> deve devolver ao menos 5 motoristas.",
        ],
        limites=["O teste depende do conteúdo da base local. Em um ambiente sem os dados, ele falharia por ausência de dados, não por defeito do código.",
                 "Confere apenas o primeiro item da lista filtrada, não todos."]),
    "test_storage_cache_and_disaster_recovery": dict(
        modulo="Armazenamento, cache e recuperação de desastres (src/enterprise/storage.py)",
        objetivo="Verificar cache em memória, armazenamento de documentos NoSQL e o ciclo backup–restauração.",
        passos=[
            "<code>cache_global.set</code> com TTL de 10 s e <code>get</code> imediato devolvem o mesmo dicionário.",
            "<code>nosql_global.salvar_documento</code> e <code>obter_documento</code> fazem o ciclo de gravar e ler na coleção <code>configuracoes</code>.",
            "<code>executar_backup_snapshot()</code> deve produzir um snapshot com status <code>VALIDADO_INTEGRO</code> e tamanho maior que zero.",
            "<code>testar_restauracao_disaster_recovery(arquivo)</code> deve restaurar com sucesso e reportar <code>100% OPERACIONAL</code>.",
        ],
        limites=["A expiração do TTL não é testada: o teste lê antes de 10 s.",
                 "Cria arquivos de snapshot no disco a cada execução (o projeto mantém <code>dados/backups_dr</code>).",
                 "A restauração é simulada contra o próprio snapshot; não mede tempo (RTO) nem perda de dados (RPO)."]),
    "test_compliance_and_lgpd": dict(
        modulo="Conformidade, LGPD e criptografia (src/enterprise/compliance.py)",
        objetivo="Verificar mascaramento de CPF, sanitização de XSS, validação de placa e criptografia reversível AES-GCM.",
        passos=[
            "<code>mascarar_cpf(\"042.881.992-10\")</code> deve devolver exatamente <code>***.881.992-**</code>: oculta o primeiro e o último bloco.",
            "<code>sanitizar_texto_xss</code> remove a tag <code>&lt;script&gt;</code> e preserva o texto legítimo.",
            "<code>validar_placa(\"ABC1D23\")</code> é verdadeiro (padrão Mercosul) e <code>\"INVALIDA\"</code> é falso.",
            "Cifrar e decifrar “SegredoInstitucional2026” com AES-GCM deve devolver o texto original.",
        ],
        limites=["O docstring cita validação de CPF, mas o teste valida apenas placa.",
                 "A criptografia é testada só no caminho de ida e volta. Não se verifica que adulterar o texto cifrado faz a decifragem falhar (propriedade de autenticação do GCM).",
                 "A chave de criptografia vem da configuração; o teste não avalia sua gestão."]),
    "test_i18n_translations": dict(
        modulo="Internacionalização (src/enterprise/i18n.py)",
        objetivo="Verificar que os dicionários de tradução em português, inglês e espanhol expõem a mesma chave de interface.",
        passos=[
            "Obtém os dicionários <code>pt-BR</code>, <code>en-US</code> e <code>es-ES</code>.",
            "Para a chave <code>tab_veiculos</code>, espera “Gestão de Veículos”, “Fleet Vehicle” e “Gestión de Vehículos”.",
        ],
        limites=["Verifica uma única chave. Chaves ausentes em outro idioma passariam despercebidas."]),
}

TESTES_NEO4J = {
    "test_builds_pseudonymous_bipartite_edges_and_shared_workshop_projection": dict(
        modulo="Carga do grafo (graphdb/load_graph.py)",
        objetivo="Verificar a contagem de nós e arestas do grafo bipartido veículo–oficina, a soma de valores e a ausência de dados pessoais no payload.",
        passos=[
            "O <em>fixture</em> tem 4 linhas: 3 com status COBRADAS e 1 CANCELADAS. Só as cobradas entram no grafo (<code>charged_rows == 3</code>).",
            "As 3 cobradas envolvem 2 veículos (<code>vehicle-private-1</code> e <code>-2</code>) e 2 oficinas (101 e 102): <code>vehicle_count == 2</code>, <code>workshop_count == 2</code>.",
            "Há 3 arestas de serviço (<code>service_edge_count == 3</code>), e a soma aprovada é 125,5 + 74,5 + 25 = 225,0.",
            "A oficina 101 atendeu os dois veículos e a 102 atendeu só o primeiro. Compartilham apenas 1 veículo. A regra exige 2, então não há projeção (<code>projected_workshop_count == 0</code>).",
            "Por fim, <code>repr(payload)</code> não pode conter “vehicle-private”, a observação do gestor nem o nome do motorista: o payload não carrega dado pessoal.",
        ],
        limites=["Usa 4 linhas sintéticas. Não testa desempenho nem a gravação real no Neo4j (apenas a construção do payload).",
                 "A checagem de privacidade procura três cadeias de texto. Ela não prova a ausência de qualquer outro identificador."]),
    "test_projection_requires_two_shared_vehicles": dict(
        modulo="Carga do grafo (graphdb/load_graph.py)",
        objetivo="Verificar o limiar de projeção: duas oficinas só se ligam se compartilham ao menos dois veículos.",
        passos=[
            "Acrescenta ao <em>fixture</em> o veículo 2 atendido também na oficina 102.",
            "Agora 101 e 102 atendem ambos os veículos. A projeção deve ter 1 aresta, com <code>shared_vehicle_count == 2</code>.",
        ],
        limites=["Testa só a fronteira 1 → 2. Valores maiores e vários pares de oficinas não são exercitados."]),
    "test_pseudonyms_are_stable_salted_and_namespaced": dict(
        modulo="Pseudonimização (graphdb/load_graph.py)",
        objetivo="Verificar as quatro propriedades do pseudônimo: estável, dependente do segredo, separado por espaço de nomes e sem vazar o identificador.",
        passos=[
            "Mesmo prefixo, mesmo identificador e mesmo segredo geram o mesmo pseudônimo (estabilidade, necessária para reconstruir arestas).",
            "Um segredo diferente gera pseudônimo diferente (o segredo funciona como sal; sem ele não se inverte por dicionário).",
            "O prefixo <code>workshop</code> em vez de <code>vehicle</code> gera pseudônimo diferente (espaços de nomes separados).",
            "O identificador de origem não aparece no pseudônimo.",
        ],
        limites=["Não mede a resistência a ataque de força bruta; ela depende do comprimento e do sigilo do segredo.",
                 "No projeto, o pseudônimo usa HMAC-SHA-256 (ver Capítulo 15)."]),
}

ESTAT_EXPLICA = [
    ("Normalidade (Shapiro–Wilk, Lilliefors/KS, D’Agostino–Pearson)",
     "Testam a hipótese nula de que a amostra vem de uma distribuição normal. Shapiro–Wilk é adequado para amostras menores; "
     "o pipeline troca para Lilliefors quando n ≥ 2.000 (limiar configurável). D’Agostino–Pearson combina assimetria e curtose. "
     "Em custos de manutenção, a rejeição é esperada: poucos serviços muito caros puxam a cauda direita. "
     "Consequência prática: preferir testes não paramétricos e relatar mediana, não só média."),
    ("Wilcoxon de postos sinalizados com correção de Holm",
     "Compara dois modelos nos mesmos casos (pareado) sem supor normalidade, usando os postos das diferenças de erro. Ao comparar vários pares, "
     "a chance de falso positivo cresce; a correção de Holm ajusta os p-valores sequencialmente e controla a taxa de erro da família."),
    ("DeLong",
     "Compara duas AUC-ROC calculadas nos mesmos dados, estimando a covariância entre elas. É o teste padrão para dizer se um classificador discrimina melhor que outro."),
    ("Bootstrap BCa",
     "Reamostra os dados com reposição (aqui, 10.000 vezes) para obter intervalo de confiança de métricas sem fórmula fechada, com correção de viés e aceleração."),
    ("Mann–Whitney, Kruskal–Wallis e Dunn",
     "Mann–Whitney compara duas amostras independentes; Kruskal–Wallis, três ou mais grupos; Dunn localiza quais pares diferem após Kruskal–Wallis. Todos operam em postos."),
    ("Qui-quadrado e V de Cramér",
     "O qui-quadrado testa independência entre duas variáveis categóricas; o V de Cramér (0 a 1) mede a força da associação, independente do tamanho da amostra."),
    ("Spearman, Kendall e Pearson",
     "Pearson mede associação linear e é sensível a outliers. Spearman e Kendall medem associação monotônica por postos. Quando Spearman supera muito Pearson, há relação monotônica escondida pelos outliers."),
    ("Passing–Bablok",
     "Regressão não paramétrica para comparar dois métodos de medida: estima inclinação e intercepto com intervalos de confiança, robustos a outliers, e testa linearidade (CUSUM). Inclinação 1 e intercepto 0 indicam concordância."),
    ("Regressão quantílica",
     "Em vez de prever a média, prevê quantis (por exemplo 10%, 50% e 90%) do custo. Dá faixas de custo para planejamento e funciona bem com caudas pesadas."),
    ("Weibull, lognormal e exponencial (AIC/BIC)",
     "Ajustam distribuições de tempo até a falha por máxima verossimilhança. AIC e BIC pontuam ajuste com penalidade pela complexidade; menor valor é melhor."),
    ("ADF, KPSS e Ljung–Box",
     "ADF e KPSS testam estacionariedade de uma série (hipóteses nulas opostas; usar os dois ajuda a decidir). Ljung–Box testa autocorrelação dos resíduos de um modelo."),
    ("Jaccard",
     "Mede a sobreposição entre dois conjuntos: tamanho da interseção dividido pelo da união. Aqui mede se duas execuções do Isolation Forest, com sementes diferentes, apontam as mesmas ordens como anômalas."),
    ("Louvain, modularidade, ARI/NMI e HHI",
     "Louvain agrupa nós de um grafo maximizando a modularidade Q (quanto as arestas se concentram dentro dos grupos, comparado ao acaso). ARI e NMI comparam duas partições. "
     "O HHI (soma dos quadrados das participações) mede concentração de gasto entre oficinas."),
    ("Gap de integralidade e preço-sombra",
     "O gap compara a solução inteira do MILP com a relaxação linear (que ignora a exigência de 0/1): gap pequeno indica que a formulação é justa. "
     "O preço-sombra de uma restrição indica quanto o objetivo melhora por unidade extra daquele recurso (por exemplo, orçamento)."),
]

GLOSSARIO = [
    ("Anomalia", "Observação rara ou atípica no espaço dos atributos. Não é, por si, irregularidade."),
    ("Brier score", "Erro quadrático médio entre a probabilidade prevista e o resultado (0 ou 1). Menor é melhor."),
    ("Calibração / ECE", "Concordância entre probabilidade prevista e frequência observada. ECE é o erro de calibração esperado."),
    ("Contrafactual", "Resultado simulado do que teria ocorrido sob outra política. Não é economia observada."),
    ("Disponibilidade", "Fração do tempo em que o veículo está apto a operar."),
    ("Embargo temporal", "Intervalo entre treino e teste (30 dias) para impedir vazamento de informação do futuro."),
    ("Glosa", "Recusa total ou parcial de um valor cobrado por não conformidade com o contrato ou a necessidade."),
    ("Heurística gulosa", "Regra que escolhe sempre o melhor benefício/custo imediato, sem garantia de ótimo global."),
    ("HiGHS", "Solucionador de programação linear e inteira usado via <code>scipy.optimize.milp</code>."),
    ("Isolation Forest", "Algoritmo que isola observações por cortes aleatórios; as anômalas exigem poucos cortes."),
    ("LGPD", "Lei Geral de Proteção de Dados (Lei nº 13.709/2018)."),
    ("LIME", "Explicador local que ajusta um modelo linear simples em torno de uma previsão. [12]"),
    ("LOA", "Lei Orçamentária Anual."),
    ("MILP", "Programação linear inteira mista: otimização com variáveis contínuas e inteiras."),
    ("MTBF / MTTR", "Tempo médio entre falhas e tempo médio de reparo."),
    ("OS", "Ordem de serviço de manutenção."),
    ("PBS", "Pesquisa Bibliográfica Sistemática, conduzida pelo método SSF e reportada por PRISMA 2020. [14], [27]"),
    ("PCA", "Plano de Contratações Anual."),
    ("PR-AUC / ROC-AUC", "Áreas sob as curvas precisão–revocação e ROC. A PR-AUC é mais informativa com classes desbalanceadas."),
    ("Pré-registro", "Documento que fixa hipóteses, critérios e análises antes de ver os resultados, com hash SHA-256 para provar o conteúdo na data."),
    ("Prescritiva", "Analítica que recomenda a ação ótima sob restrições. [8]"),
    ("Pseudonimização", "Troca de identificadores por códigos não reversíveis sem o segredo (HMAC-SHA-256)."),
    ("Rolling-origin", "Validação em que o conjunto de treino cresce no tempo e o teste é sempre posterior."),
    ("SHAP", "Atribuição aditiva de contribuição de cada atributo a uma previsão, baseada em valores de Shapley. [9]"),
    ("SSF", "SystematicSearchFlow, método de revisão sistemática de Ferenhof e Fernandes. [21], [22], [27]"),
    ("TCO", "Custo total de propriedade ao longo da vida útil ou do horizonte analisado."),
    ("XAI", "Inteligência artificial explicável. [4]"),
]

ERRATA = [
    ("Figura 2 (tipos de manutenção)",
     "A legenda do catálogo cita 99,99% de corretivas e o diagnóstico cita 77,1%. Os dois números são reais e vêm de campos diferentes: o campo de tipo da ordem classifica 350.731 de 350.737 itens como corretiva, "
     "e o código do serviço dá 270.510 corretivas (77,1%), 37.897 preventivas (10,8%) e 32.474 itens sem código (9,3%). Este livro usa o código do serviço e informa a diferença."),
    ("Regressões de hodômetro",
     "Os textos do projeto citam 6.841 saltos negativos em 3.116 veículos, e a tabela oficial cita 8.816 registros (3,22%), ambos sem fonte reproduzível. Uma medição independente feita para este livro, por ordens consecutivas "
     "ordenadas pela data de entrada na oficina, deu 6.059 saltos em 2.904 veículos. O critério de ordenação muda a contagem; definir e fixar um critério único no script de saneamento."),
    ("Número de figuras",
     "O pedido era de 100 figuras; o dicionário de figuras da dissertação tem 101 (fig01 a fig101). O livro inclui as 101."),
    ("Catálogo de 97 figuras",
     "O catálogo detalhado (diagnóstico, causa, impacto, prescrição) cobre as figuras 1 a 97. As figuras 98 a 101 têm título e legenda na dissertação; "
     "as explicações desta edição para elas partem dessas legendas e dos KPIs de abastecimento."),
    ("Contagem de anomalias de combustível",
     "O arquivo <code>dados/abastecimentos_kpis.json</code> soma 67.559 anomalias por três regras univariadas (volume, km/L e preço). A figura 100 usa o Isolation Forest multivariado e a legenda cita 13.936. São critérios diferentes."),
    ("Resultados antigos em resultados_modelagem/",
     "Os JSONs de <code>resultados_modelagem/</code> (por exemplo, <code>resultados_consolidados_experimentos.json</code>, <code>relatorio_metodologias_nao_parametricas.json</code>, "
     "<code>pipeline_metodologico_estatistico.json</code> e <code>previsao_orcamentaria_trienal_inflacao.json</code>) são de 01/11/2026, anteriores às correções, e divergem dos arquivos atuais "
     "(por exemplo, ROC-AUC do Random Forest 0,8016 contra 0,8693 no controle de robustez). Este livro usa os arquivos gerados depois de 16/11/2026."),
    ("Teste de Wilcoxon contra a linha de base",
     "Em <code>dissertacao_frotas/resultados/tabelas/comparacao_regressao_wilcoxon.csv</code>, a linha “HistGradientBoosting vs Baseline Mediana” tem p = 0,99999999875 "
     "e “significativo = False”, mas a coluna de conclusão afirma redução de erros com significância extrema. A conclusão é um texto fixo, e o número prevalece. Convém gerá-la a partir do p-valor."),
    ("JSON de grafos antigo",
     "<code>resultados_modelagem/analise_grafos_redes_complexas.json</code> tem carimbo de hora redondo (08:15:00) e números pequenos (73 nós, 164 arestas) que não conferem com a base real. "
     "Para grafos, usar <code>dissertacao_frotas/resultados/tabelas/metricas_rede_grafos_oficinas.csv</code> e <code>scripts/analise_grafos_frotas.py</code>."),
    ("Autoria nos scripts 08 e 09",
     "Os cabeçalhos de <code>08_otimizacao_milp.py</code> e <code>09_validacao_estatistica.py</code> citam também outro nome de autor, enquanto o resto do projeto cita Eduardo Lopes Jonker. Padronizar antes de publicar."),
    ("Cartilha GFI e Decreto nº 47.539/2018",
     "O arquivo <code>Documentos/gfi_cartilha_abr26.pdf</code> é o guia da Secretaria de Estado de Planejamento e Gestão de Minas Gerais (Seplag-MG) e cita o Decreto estadual mineiro nº 47.539/2018. "
     "Os documentos do projeto o descrevem como cartilha da SEA/SC com 38 indicadores e ligam o limite de 40% ao art. 5º do decreto; no guia, o art. 5º trata da política de indicadores e a regra da manutenção onerosa considera os 12 últimos meses e o valor venal. "
     "A nota de verificação do projeto localiza a regra no art. 44. Conferir a atribuição e, se houver regra catarinense equivalente, citá-la no lugar."),
    ("Calibração isotônica",
     "Os textos da qualificação e o catálogo de figuras mencionam “ajuste isotônico” e “Brier pós-calibração”. O código mede a calibração (Brier e ECE), mas não implementa recalibração isotônica ou de Platt. Conferir antes de citar."),
    ("Probabilidades do MILP na instância S0",
     "Na instância S0 do MILP, a probabilidade de falha vem de uma fórmula (ciclo mensal e quilometragem), e não do classificador do Capítulo 10. Os textos que descrevem o MILP “orientado por probabilidades calibradas” descrevem o desenho pretendido, e não o que o código faz."),
    ("Correções de 15–16/11/2026",
     "Valores de patrimônio estavam cerca de mil vezes menores; a figura local SHAP×LIME usava um fator aleatório; a etapa 09 usava valores digitados; o limite de tempo do solver variava o custo. "
     "O documento <code>docs/hipoteses/desvios_do_protocolo.md</code> descreve cada correção. Textos escritos antes dessas datas podem conter valores antigos."),
]

REFS_METODO = [
    "Liu, F.T.; Ting, K.M.; Zhou, Z.-H. Isolation Forest. In: IEEE International Conference on Data Mining (ICDM), 2008.",
    "Taylor, S.J.; Letham, B. Forecasting at scale. The American Statistician, v. 72, n. 1, p. 37–45, 2018.",
    "Wilcoxon, F. Individual comparisons by ranking methods. Biometrics Bulletin, v. 1, n. 6, p. 80–83, 1945.",
    "Holm, S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, v. 6, n. 2, p. 65–70, 1979.",
    "DeLong, E.R.; DeLong, D.M.; Clarke-Pearson, D.L. Comparing the areas under two or more correlated receiver operating characteristic curves. Biometrics, v. 44, n. 3, p. 837–845, 1988.",
    "Blondel, V.D.; Guillaume, J.-L.; Lambiotte, R.; Lefebvre, E. Fast unfolding of communities in large networks. Journal of Statistical Mechanics, P10008, 2008.",
    "Passing, H.; Bablok, W. A new biometrical procedure for testing the equality of measurements from two different analytical methods. Journal of Clinical Chemistry and Clinical Biochemistry, v. 21, p. 709–720, 1983.",
    "Shapiro, S.S.; Wilk, M.B. An analysis of variance test for normality (complete samples). Biometrika, v. 52, p. 591–611, 1965.",
    "Koenker, R.; Bassett, G. Regression quantiles. Econometrica, v. 46, n. 1, p. 33–50, 1978.",
]
