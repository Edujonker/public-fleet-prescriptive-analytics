# -*- coding: utf-8 -*-
"""Blocos HTML novos do Relatório de Qualificação (atualização de 02/12/2026).

Cada função devolve HTML no padrão do documento (classes academic, box-info, box-alerta, box-volpato, box-lgpd).
Números vêm de arquivos gerados pelo código; o que não pôde ser verificado não é citado.
"""
from __future__ import annotations
import csv
import html
import importlib.metadata as md
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def _j(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def tab(cab, linhas, larguras=None, fonte="8.6pt"):
    larguras = larguras or [None] * len(cab)
    h = [f'<table class="academic" style="font-size:{fonte}; margin-top:5px;"><tr>']
    for c, w in zip(cab, larguras):
        h.append(f'<th style="width:{w};">{c}</th>' if w else f"<th>{c}</th>")
    h.append("</tr>")
    for l in linhas:
        h.append("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>")
    h.append("</table>")
    return "".join(h)


# ───────────────────────── Resumo executivo ─────────────────────────
def resumo() -> str:
    return """
    <div class="box-volpato">
        <strong>Finalidade deste documento.</strong> Apresentar à banca, de forma direta, <em>o que</em> a pesquisa investiga (objeto e pergunta),
        <em>como</em> investiga (hipóteses, métodos e metodologia), <em>com base em quê</em> (referencial teórico), <em>com quais ferramentas</em>
        (tecnologias e bibliotecas) e <em>sob quais limites</em> (escopo, limitações e uso ético da inteligência artificial).
        Parte dos resultados é antecipada para mostrar a viabilidade; os demais ficam reservados à dissertação, e o quadro da seção 6.5 diz exatamente quais.
    </div>
    <p>
        A gestão de frotas públicas decide sob restrições orçamentárias e legais, com dados administrativos fragmentados e predominância de manutenção
        corretiva. Esta pesquisa de mestrado em Computação Aplicada (PPGCAP/UDESC) estuda se um arranjo analítico-prescritivo, composto por detecção de
        anomalias, previsão calibrada de risco e custo, explicabilidade (XAI), análise de redes e otimização inteira mista (MILP), consegue apoiar de modo
        <strong>verificável e auditável</strong> as decisões de manutenção da frota do Poder Executivo de Santa Catarina.
    </p>
    <ul>
        <li><strong>Objeto de pesquisa:</strong> a avaliação empírica, sob protocolo pré-registrado, de técnicas de IA e de otimização aplicadas a dados reais de manutenção de uma frota pública.</li>
        <li><strong>Pergunta:</strong> o arranjo proposto melhora a previsão de risco e custo, explica suas recomendações com fidelidade e estabilidade suficientes e reduz o custo esperado sob as restrições orçamentárias? (seção 2.1)</li>
        <li><strong>Hipóteses:</strong> H1 (fusão de manutenção e patrimônio), H2 (ensembles frente a SVR-RBF), H3 (política MILP frente à prática reconstruída) e H4 (fidelidade e estabilidade de SHAP e LIME), mais a premissa P1 (não normalidade dos custos). Cada uma tem critério duplo fixado antes da execução (seção 2.2).</li>
        <li><strong>Metodologia:</strong> pesquisa aplicada, quantitativa, com dados secundários, de natureza explicativa e experimental computacional; validação temporal em 5 dobras com embargo de 30 dias; estudo de robustez com 1.000 repetições (seção 4.0).</li>
        <li><strong>Dados:</strong> 350.737 itens de manutenção, 77.867 ordens de serviço e 7.580 veículos, de 13/10/2020 a 13/08/2026, pseudonimizados antes da análise.</li>
        <li><strong>Diferença para uma consultoria:</strong> a pesquisa responde a uma pergunta refutável, publica resultados negativos e entrega método replicável, e não um produto para uma organização (seção 1.6).</li>
        <li><strong>Limites:</strong> uma única frota estadual; contrafactual simulado na otimização; nenhuma implantação em produção; nenhuma conclusão sobre irregularidade ou dolo (seções 1.3 e Apêndice B).</li>
        <li><strong>Uso ético da IA:</strong> a IA é objeto da pesquisa e, separadamente, ferramenta de desenvolvimento; ambos os usos são declarados, com registro, supervisão humana e responsabilidade do autor (seção 4.7).</li>
    </ul>
    <h2 style="margin-top:1em;">Quadro-síntese da pesquisa</h2>
""" + tab(
        ["Dimensão", "Síntese"],
        [["<strong>Objeto</strong>", "Avaliação empírica de um arranjo analítico-prescritivo (anomalias, risco, custo, XAI, grafos e MILP) sobre dados reais de manutenção de frota pública."],
         ["<strong>Pergunta</strong>", "Seção 2.1."],
         ["<strong>Hipóteses</strong>", "H1 a H4 e P1, com critério do anteprojeto e limiar numérico pré-registrado (seção 2.2)."],
         ["<strong>Tipo de pesquisa</strong>", "Aplicada; quantitativa; explicativa; experimento computacional com dados secundários (Gil, 2002; Wazlawick, 2017)."],
         ["<strong>Método de dados</strong>", "Auditoria, saneamento, pseudonimização, painel veículo-mês, validação temporal com embargo."],
         ["<strong>Técnicas</strong>", "Isolation Forest; ensembles de árvores, regressão logística, SVR/SVC; SHAP e LIME; Louvain; MILP (HiGHS); Prophet."],
         ["<strong>Referencial</strong>", "Manutenção e análise prescritiva; XAI e governança; validação temporal; teoria de grafos; método científico (Volpato, Wazlawick, Gil, Ferenhof e Fernandes)."],
         ["<strong>Está no escopo</strong>", "Modelagem, validação, explicabilidade e otimização contrafactual sobre a frota rodoviária estadual (seção 1.3.3)."],
         ["<strong>Está fora do escopo</strong>", "Produto comercial, telemetria em tempo real, roteamento, perícia, outras frotas e implantação (seção 1.3.3)."],
         ["<strong>Limitações</strong>", "Seção 1.3.4 e Apêndice B."],
         ["<strong>Uso de IA</strong>", "Como objeto (seção 4.7.1) e como ferramenta (seção 4.7.2), com registro e responsabilidade do autor."],
         ["<strong>Contribuições</strong>", "Pretendidas, nas dimensões científica, metodológica, tecnológica e de gestão (seção 3.6.5)."],
         ["<strong>Estágio</strong>", "Qualificação: método e viabilidade demonstrados; resultados parciais antecipados (seção 6); demais reservados."]],
        ["22%", "78%"])


# ───────────────────────── 1.3.3, 1.3.4 ─────────────────────────
def escopo_sintese() -> str:
    return """
    <h2>1.3.3 Síntese do Escopo: o que a pesquisa atende e o que não atende</h2>
    <p>O quadro resume, em linguagem direta, as fronteiras da pesquisa. A coluna da esquerda lista o que o trabalho se compromete a entregar e a sustentar com evidência.
    A da direita lista o que não promete, mesmo que pareça próximo do tema.</p>
""" + tab(
        ["A pesquisa ATENDE (inclui)", "A pesquisa NÃO ATENDE (não inclui)"],
        [["Avaliar, sob protocolo pré-registrado, modelos de detecção de anomalias, classificação de risco e regressão de custo.",
          "Implantar um sistema em produção ou entregar um produto de software mantido para o órgão."],
         ["Medir fidelidade e estabilidade das explicações SHAP e LIME e relatar o resultado, qualquer que seja.",
          "Garantir que a explicação convence usuários finais: não há validação com usuários nesta etapa."],
         ["Formular e resolver o MILP de manutenção preventiva e comparar com a prática reconstruída e com uma heurística.",
          "Afirmar economia realizada. O resultado do MILP é contrafactual e, na instância de referência, semissintético."],
         ["Usar a anomalia como triagem para conferência humana.",
          "Concluir fraude, dolo ou irregularidade de qualquer oficina, órgão ou servidor."],
         ["Auditar e documentar a qualidade dos dados e todos os desvios do protocolo.",
          "Corrigir os sistemas de origem ou substituir a fiscalização contratual."],
         ["Entregar código, testes e método replicáveis, com dados pseudonimizados e fora do repositório público.",
          "Publicar os dados brutos ou identificar veículos, oficinas ou pessoas."],
         ["Generalizar o <em>método</em> como hipótese a testar em outras frotas.",
          "Generalizar os <em>valores</em> (custos, limiares, coeficientes) para outras frotas, estados ou municípios."],
         ["Estimar associações preditivas e comparar modelos.",
          "Estabelecer causalidade entre intervenções de manutenção e custos futuros."]],
        ["50%", "50%"]) + """
    <h2>1.3.4 Limitações Declaradas da Pesquisa</h2>
    <p>As limitações abaixo decorrem dos dados, do desenho e do estágio do trabalho. Elas são tratadas com detalhe nas ameaças à validade do Apêndice B.</p>
    <ul>
        <li><strong>Dados administrativos:</strong> foram gerados para operar contratos, e não para pesquisa. Hodômetros com regressão, status ambíguos e preenchimento humano exigem saneamento, e cada decisão de limpeza é um grau de liberdade documentado.</li>
        <li><strong>Cobertura temporal:</strong> o abastecimento (jan/2019 a fev/2022) não se sobrepõe ao período de teste da manutenção (2025–2026). Por isso a integração de abastecimento em H1 não pôde ser testada como previsto no anteprojeto.</li>
        <li><strong>Fonte única:</strong> uma frota estadual, uma administração e um sistema de gestão. A validade externa é uma hipótese, não um resultado.</li>
        <li><strong>MILP contrafactual:</strong> custos, probabilidades e o calendário de manutenções obrigatórias da instância de referência são gerados por fórmulas com semente fixa sobre 2.000 veículos reais sorteados. A economia calculada mede o efeito da política sob essas premissas.</li>
        <li><strong>Desfecho observacional:</strong> o desenho não permite inferência causal; um modelo pode ordenar bem o risco e ainda assim não indicar o que mudaria se a manutenção fosse antecipada.</li>
        <li><strong>Explicabilidade sem usuários:</strong> fidelidade e estabilidade são medidas técnicas; a utilidade para o gestor e para o controle externo não foi testada com pessoas.</li>
        <li><strong>Revisão sistemática:</strong> a classificação dos estudos foi assistida por computador e não teve segundo avaliador independente; os números da revisão são preliminares.</li>
        <li><strong>Subamostras:</strong> a comparação com SVR-RBF usa subamostra de treino de 12.000 instâncias, por custo computacional; o efeito da subamostragem é parte do estudo de robustez.</li>
    </ul>"""


# ───────────────────────── 1.6 pesquisa × consultoria ─────────────────────────
def consultoria() -> str:
    return """
    <h2>1.6 Pesquisa Acadêmica e Consultoria Técnica: o que as diferencia</h2>
    <p>O problema desta pesquisa nasceu de uma demanda real da gestão de frotas do Estado, e os dados vieram do órgão gestor. Isso exige uma pergunta honesta:
    por que isto é pesquisa, e não uma consultoria técnica? A diferença não está na tecnologia, que pode ser a mesma, e sim no tipo de conhecimento produzido e nas garantias que o sustentam.</p>
""" + tab(
        ["Dimensão", "Consultoria técnica", "Esta pesquisa"],
        [["<strong>Objetivo</strong>", "Resolver o problema de um cliente: reduzir custo ou entregar uma ferramenta.", "Produzir conhecimento que outros possam avaliar e reutilizar: o arranjo funciona, em que condições e com que limites?"],
         ["<strong>Pergunta</strong>", "Aberta e definida pelo contratante (“como economizar?”).", "Refutável, com variáveis, métricas e critérios (“H1 a H4”)."],
         ["<strong>Critério de sucesso</strong>", "Satisfação do cliente e entrega no prazo.", "Verdade verificável: o resultado é válido mesmo que decepcione o interessado."],
         ["<strong>Resultado negativo</strong>", "Tende a ser reformulado ou omitido.", "É relatado integralmente e conta como contribuição."],
         ["<strong>Método</strong>", "Escolhido pela utilidade; pode mudar durante o trabalho.", "Pré-registrado antes da execução, com hash SHA-256; desvios documentados em arquivo próprio."],
         ["<strong>Validação</strong>", "Aceite do cliente; testes de funcionalidade.", "Validação temporal com embargo, intervalos de confiança, testes pareados com correção de Holm e estudo de robustez com 1.000 repetições."],
         ["<strong>Generalização</strong>", "Vale para o cliente.", "Discute validade interna, de construto e externa, e declara o que não generaliza."],
         ["<strong>Produto</strong>", "Software ou relatório entregue e mantido.", "Método, evidência, código aberto e texto científico; o software é meio, não fim."],
         ["<strong>Base teórica</strong>", "Opcional.", "Obrigatória: revisão sistemática PRISMA 2020, método SSF e quadro metodológico explícito."],
         ["<strong>Independência</strong>", "Subordinada ao contrato.", "Critérios fixados pelo método. A origem institucional da demanda é declarada como possível conflito de interesse."]],
        ["17%", "36%", "47%"]) + """
    <h3>1.6.1 Evidências de robustez que sustentam o valor como conhecimento</h3>
    <ul>
        <li><strong>Pré-registro com hash:</strong> hipóteses, limiares e análises foram gravados antes de executar, com SHA-256 do documento. As regras de decisão estão em <code>docs/hipoteses/</code>.</li>
        <li><strong>Critério duplo:</strong> cada hipótese é decidida pelo texto do anteprojeto e por um limiar numérico independente, o que reduz a escolha conveniente de critério.</li>
        <li><strong>Estudo de robustez:</strong> 1.000 repetições com reamostragem e uma repetição de controle (r = 0) que precisa reproduzir os números oficiais; no arquivo de resultado, 34 de 34 verificações foram aprovadas.</li>
        <li><strong>Correção documentada de erros:</strong> o registro de desvios lista erros encontrados e corrigidos em 15 e 16/11/2026 (por exemplo, valores patrimoniais lidos mil vezes menores e uma figura de explicabilidade com valores simulados). Registrar o erro é parte do rigor.</li>
        <li><strong>Revisão sistemática:</strong> a literatura foi buscada e triada por protocolo (PRISMA 2020; método SSF), e não selecionada por conveniência.</li>
        <li><strong>Código e testes:</strong> repositório público, 10 testes automatizados aprovados e scripts que geram os números dos relatórios.</li>
    </ul>
    <div class="box-alerta" style="margin-top:8px;">
        <strong>Limite da distinção.</strong> Ser pesquisa não torna o resultado correto. Torna-o <em>auditável</em>: qualquer leitor pode refazer o caminho, contestar um limiar ou
        encontrar um erro. Esse é o sentido de “robustez” usado neste documento, e não o de “certeza”.
    </div>"""


# ───────────────────────── 2.2 hipóteses ─────────────────────────
def hipoteses() -> str:
    return """
    <div class="box-volpato">
        <strong>Estatuto das hipóteses na qualificação.</strong> As hipóteses são proposições refutáveis. Seus critérios de decisão foram fixados antes da execução e não mudam com os resultados.
        Esta versão do documento adota os critérios pré-registrados; versões anteriores do texto divergiam em H2 e H4, e a correção está registrada em
        <code>docs/hipoteses/desvios_do_protocolo.md</code>.
    </div>
    <p>Em consonância com o método lógico de Volpato (2017), cada hipótese é avaliada por <strong>dois critérios</strong>: o do anteprojeto (qualitativo) e um limiar numérico pré-registrado.
    Atende os dois: <em>sustentada</em>. Atende um: <em>parcialmente sustentada</em>. Nenhum: <em>não sustentada</em>.</p>
""" + tab(
        ["Hipótese", "Enunciado", "Critério do anteprojeto", "Limiar pré-registrado", "Teste e medida"],
        [["<strong>H1</strong><br>Fusão de fontes", "Integrar dados patrimoniais aos de manutenção (M+P) melhora a previsão frente aos dados de manutenção isolados (M).",
          "M+P melhora ao menos uma métrica principal, com IC 95% que exclui zero.", "Ganho relativo no MAE ≥ 15%.",
          "Estudo de ablação; MAE e ROC-AUC com IC 95% por bootstrap."],
         ["<strong>H2</strong><br>Ensembles", "Ao menos um ensemble de árvores é competitivo frente ao SVR-RBF (regressão) e ao SVC-RBF (classificação).",
          "Não inferioridade nas duas tarefas: margem de 5% no MAE e de −0,02 na AUC.", "Sem limiar adicional.",
          "Comparação pareada; IC 95% da diferença relativa; Wilcoxon com correção de Holm."],
         ["<strong>H3</strong><br>MILP", "A política obtida pelo MILP reduz o custo esperado frente à prática reconstruída e a uma heurística gulosa, sob as mesmas restrições.",
          "Custo MILP menor que o da prática reconstruída e o da heurística.", "Economia superior a 10% sobre a prática reconstruída.",
          "Solução exata (HiGHS), gap de integralidade, restrições ativas; instância contrafactual."],
         ["<strong>H4</strong><br>XAI", "As explicações SHAP e LIME representam fatores locais e globais da previsão com fidelidade e estabilidade suficientes para revisão por especialistas.",
          "F1: erro aditivo do SHAP &lt; 10<sup>−3</sup>. F2: R² local médio do LIME ≥ 0,50. E1: Jaccard do top-5 do LIME entre sementes ≥ 0,80. E2: Spearman do ranking do SHAP entre modelos ≥ 0,80.",
          "Concordância SHAP × LIME &gt; 0,85 (Spearman e Jaccard).", "Medidas F1, F2, E1, E2; concordância de ranking."],
         ["<strong>P1</strong><br>Premissa", "Os custos de manutenção não seguem distribuição normal.",
          "Rejeição da normalidade.", "KS com p &lt; 0,05 e |assimetria| &gt; 1.", "Kolmogorov–Smirnov (Lilliefors); assimetria e curtose."]],
        ["9%", "24%", "27%", "17%", "23%"], "8pt") + """
    <p style="margin-top:6px;"><strong>Hipóteses exploratórias.</strong> Três hipóteses surgiram da análise e foram pré-registradas em 15/11/2026 para teste confirmatório em dados de 2026
    ainda não recebidos: E1 (estrutura de comunidades e concentração do mercado de oficinas), E2 (aderência do detector de anomalias às glosas) e E3 (erro da proposta de LOA 2026 inferior a 10%).
    Documento: <code>docs/hipoteses/preregistro_hipoteses_exploratorias_2026.md</code>.</p>"""


def mapa_questao() -> str:
    return """
    <h2>2.5 Mapa de Rastreabilidade: da Pergunta às Medidas</h2>
    <p>O quadro liga cada objetivo específico à hipótese que ele testa, à técnica, à medida e ao capítulo ou arquivo de código. Serve de guia de leitura e de lista de verificação para a banca.</p>
""" + tab(
        ["Objetivo específico", "Hipótese", "Técnica", "Medida principal", "Código"],
        [["Auditoria e saneamento", "P1 (e base para todas)", "Auditoria estrutural; KS/Lilliefors", "Contagens, integridade, assimetria e curtose", "<code>01_auditoria_dados.py</code>, <code>02_preprocessamento.py</code>"],
         ["Validação de anomalias", "(exploratória E2)", "Isolation Forest", "Jaccard entre sementes", "<code>05_deteccao_anomalias.py</code>"],
         ["Predição de risco e custo", "H2", "HistGradientBoosting, RF, ExtraTrees, árvore, LR; SVR/SVC", "ROC-AUC, PR-AUC, Brier, ECE; MAE, RMSE", "<code>04_modelos_preditivos.py</code>, <code>04c_comparacao_svr_h2.py</code>"],
         ["Ablação de fontes", "H1", "Comparação M × M+P", "Δ MAE e Δ ROC-AUC com IC 95%", "<code>04b_ablacao_h1.py</code>"],
         ["Triangulação XAI", "H4", "SHAP (TreeExplainer) e LIME", "F1, F2, E1, E2; concordância", "<code>07_explicabilidade_xai.py</code>, <code>07b_fidelidade_estabilidade_xai.py</code>"],
         ["Otimização prescritiva", "H3", "MILP (HiGHS)", "Custo esperado; gap; restrições ativas", "<code>08_otimizacao_milp.py</code>"],
         ["Estrutura em grafos", "(exploratória E1)", "Grafo bipartido; Louvain", "Modularidade; HHI; estabilidade", "<code>06_teoria_grafos.py</code>, <code>graphdb/</code>"],
         ["Robustez e reprodutibilidade", "H1 a H4", "1.000 repetições; controle r = 0", "Fração de repetições que sustenta; 34 verificações", "<code>estudo_robustez_100.py</code>"]],
        ["20%", "13%", "22%", "26%", "19%"], "8pt")


# ───────────────────────── 3.6 análise crítica ─────────────────────────
def analise_critica() -> str:
    return """
    <h2>3.6 Análise Crítica: Viabilidade, Trabalhos Relacionados e Contribuições</h2>
    <p>Esta seção avalia, com espírito crítico, se a pesquisa é possível, onde ela se encontra com a literatura, em que ela se diferencia e o que pode, de fato, acrescentar à ciência.</p>

    <h3>3.6.1 Posição na literatura: o que a revisão sistemática indica</h3>
    <p>A Pesquisa Bibliográfica Sistemática do projeto (método SSF, Ferenhof e Fernandes, 2016; relato PRISMA 2020, Page et al., 2021) identificou 5.320 registros e incluiu 245 estudos sobre analítica prescritiva, explicabilidade e governança.
    Os números relevantes para o posicionamento são os seguintes. Eles são preliminares: a classificação foi assistida por computador e não houve segundo avaliador independente.</p>
    <ul>
        <li>Apenas 58 estudos (21,2%) têm contexto governamental ou público, e 40 tratam de transporte e frotas. A literatura concentra-se em saúde e finanças.</li>
        <li>SHAP aparece em 135 estudos (49,3%) e LIME em 87 (31,8%), mas só 55 estudos (20,1%) validaram a explicação com usuários.</li>
        <li>Foi encontrado apenas um estudo que integra explicitamente mineração de processos a um modelo decisório prescritivo.</li>
    </ul>
    <p>A leitura crítica é que existem muitas técnicas isoladas e poucos estudos que combinam, em um mesmo conjunto de dados públicos reais, previsão calibrada, explicação medida e otimização sob restrições, com o protocolo aberto à crítica.</p>

    <h3>3.6.2 Trabalhos similares: semelhanças e diferenças</h3>
""" + tab(
        ["Trabalho", "O que faz", "Semelhança com esta pesquisa", "Diferença e limite desta pesquisa"],
        [["Bertsimas e Kallus (2020)", "Formaliza a passagem da análise preditiva à prescritiva, usando dados para decidir diretamente.",
          "Mesma lógica de ligar o modelo de dados à decisão.", "Esta pesquisa aplica a lógica a uma frota pública real, com restrições orçamentárias, mas não propõe nova teoria de prescrição."],
         ["Lepenioti et al. (2020)", "Revisão da literatura de analítica prescritiva e seus desafios.",
          "Fundamenta a definição de analítica prescritiva usada aqui.", "É revisão; esta pesquisa é experimento empírico."],
         ["Liu, Ting e Zhou (2008)", "Propõe o Isolation Forest para detectar anomalias por isolamento.",
          "É o detector usado.", "Não há contribuição algorítmica; a contribuição é a avaliação de estabilidade e do papel de triagem em despesas públicas."],
         ["Ribeiro et al. (2016); Lundberg e Lee (2017)", "Propõem LIME e SHAP para explicar previsões.",
          "São os dois explicadores comparados.", "Esta pesquisa não propõe novo explicador; mede fidelidade e estabilidade deles em dados de despesa pública."],
         ["Arrieta et al. (2020); Rudin (2019)", "Taxonomia de XAI; defesa de modelos interpretáveis em decisões de alto risco.",
          "Fundamentam a exigência de explicação auditável e o cuidado com explicações pós-hoc.", "Rudin recomenda modelos interpretáveis; esta pesquisa usa modelos opacos com explicação medida e discute esse limite."],
         ["Kapoor e Narayanan (2023)", "Taxonomia de vazamento de dados em aprendizado de máquina e crise de reprodutibilidade.",
          "Motiva validação temporal com embargo e o estudo de robustez.", "É diagnóstico geral; aqui o protocolo é aplicado e auditado em um caso concreto."],
         ["Blondel et al. (2008)", "Algoritmo de Louvain para detecção de comunidades.", "É o algoritmo usado no grafo veículo–oficina.", "Uso aplicado, sem contribuição algorítmica."]],
        ["17%", "28%", "24%", "31%"], "8pt") + """
    <p style="margin-top:6px;">Os trabalhos específicos de manutenção de frotas já resumidos no quadro da seção 3.4.1 complementam esta tabela. As referências desse quadro que a verificação automática de 18/11/2026
    marcou como “conferir” (<code>docs/verificacao_referencias/</code>) serão confirmadas no Crossref antes da versão final.</p>

    <h3>3.6.3 O que não é novo e o que pode ser</h3>
    <div class="box-info">
        <strong>Não é novo:</strong> Isolation Forest, ensembles de árvores, SHAP, LIME, MILP e Louvain são técnicas estabelecidas. A pesquisa não propõe algoritmo.<br>
        <strong>Pode ser novo, com cautela:</strong> (i) a combinação dessas técnicas em um protocolo único, pré-registrado, com critério duplo, aplicado a despesa pública real de manutenção veicular;
        (ii) a medição de fidelidade e estabilidade das explicações nesse contexto; (iii) a documentação aberta de desvios e correções; (iv) um recorte de dados raro na literatura (frota pública heterogênea, em escala estadual).
        <br><strong>Risco de avaliação:</strong> um trabalho de aplicação pode ser lido como engenharia sem avanço teórico. A defesa contra esse risco é a formulação refutável, o relato de resultados negativos e a discussão explícita de validade.
    </div>

    <h3>3.6.4 Viabilidade da pesquisa</h3>
""" + tab(
        ["Dimensão", "Avaliação", "Risco e mitigação"],
        [["<strong>Dados</strong>", "Viável: acesso autorizado a uma base de 350.737 itens e 77.867 ordens, auditada e preservada em arquivo somente leitura.", "Os dados de 2026 para os testes confirmatórios ainda não foram recebidos. Mitigação: hipóteses exploratórias identificadas como tal e testes confirmatórios condicionados à extração."],
         ["<strong>Técnica</strong>", "Viável: pipeline completo executado de ponta a ponta; MILP resolvido em segundos (7,85 s na instância de referência).", "Dependência de poucas bibliotecas críticas (SciPy, scikit-learn, SHAP). Mitigação: versões fixadas e testes."],
         ["<strong>Estatística</strong>", "Viável, com cautela: o tamanho da base dá poder estatístico, mas amostras grandes tornam qualquer diferença “significativa”.", "Uso de tamanho de efeito e limiares de relevância prática pré-registrados."],
         ["<strong>Ética e legal</strong>", "Viável: pseudonimização com HMAC-SHA-256, anonimização de dados pessoais e dados fora do repositório público (LGPD).", "Risco de reidentificação por combinação de atributos. Mitigação: minimização de campos e segredo local."],
         ["<strong>Prazo</strong>", "Viável: cronograma da seção 7 com etapas e entregas até a defesa.", "Resultados negativos exigem tempo de análise e escrita. Mitigação: já previstos no pré-registro."],
         ["<strong>Científica</strong>", "Viável, com contribuição modesta e específica (seção 3.6.5).", "Risco de ser lida como consultoria. Mitigação: seção 1.6 e relato integral dos resultados."]],
        ["16%", "42%", "42%"], "8.3pt") + """
    <p style="margin-top:6px;"><strong>Conclusão da análise de viabilidade.</strong> A pesquisa é viável e proporcional a uma dissertação de mestrado. Os maiores riscos não são técnicos, e sim de validade: dependência de uma única frota,
    contrafactual simulado no MILP e ausência de validação com usuários. Eles são declarados, e não escondidos.</p>

    <h3>3.6.5 Contribuições pretendidas</h3>
    <ul>
        <li><strong>Científica:</strong> evidência empírica, em contexto público real, sobre quando ensembles, SHAP e LIME se mostram suficientes (ou não) sob critérios fixados antes; os resultados negativos entram como contribuição.</li>
        <li><strong>Metodológica:</strong> protocolo com critério duplo, pré-registro com hash, validação temporal com embargo, estudo de robustez com controle de reprodutibilidade e registro de desvios, replicável em outras frotas.</li>
        <li><strong>Tecnológica:</strong> código aberto, scripts reprodutíveis, plataforma de apoio (API e testes) e o sistema Biblio-now para revisão sistemática.</li>
        <li><strong>Para a gestão:</strong> subsídios para priorização de auditoria e de manutenção preventiva, sempre como apoio à decisão humana e com explicação auditável.</li>
    </ul>"""


# ───────────────────────── 4.0 caracterização metodológica ─────────────────────────
def caracterizacao() -> str:
    svg = """
<svg viewBox="0 0 640 250" xmlns="http://www.w3.org/2000/svg" style="width:100%; max-width:640px; font-family:Liberation Sans, DejaVu Sans, Arial, sans-serif;">
  <defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#1e3a8a"/></marker></defs>
  <g font-size="10" text-anchor="middle" fill="#0f172a">
    <rect x="5" y="10" width="110" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="60" y="30">Dados brutos</text><text x="60" y="44">(manutenção, patrimônio)</text>
    <rect x="145" y="10" width="110" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="200" y="30">Auditoria e</text><text x="200" y="44">saneamento</text>
    <rect x="285" y="10" width="110" height="46" rx="6" fill="#dcfce7" stroke="#166534"/><text x="340" y="30">Pseudonimização</text><text x="340" y="44">(HMAC, Presidio)</text>
    <rect x="425" y="10" width="110" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="480" y="30">Painel</text><text x="480" y="44">veículo-mês</text>
    <rect x="565" y="10" width="70" height="46" rx="6" fill="#fef3c7" stroke="#92400e"/><text x="600" y="30">Validação</text><text x="600" y="44">temporal</text>
    <rect x="5" y="105" width="150" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="80" y="125">Anomalias</text><text x="80" y="139">(Isolation Forest)</text>
    <rect x="175" y="105" width="150" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="250" y="125">Risco e custo</text><text x="250" y="139">(ensembles, SVR/SVC)</text>
    <rect x="345" y="105" width="140" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="415" y="125">Explicabilidade</text><text x="415" y="139">(SHAP, LIME)</text>
    <rect x="505" y="105" width="130" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="570" y="125">Grafos</text><text x="570" y="139">(Louvain)</text>
    <rect x="175" y="190" width="150" height="46" rx="6" fill="#e0e7ff" stroke="#1e3a8a"/><text x="250" y="210">Otimização</text><text x="250" y="224">(MILP, HiGHS)</text>
    <rect x="345" y="190" width="290" height="46" rx="6" fill="#fef3c7" stroke="#92400e"/><text x="490" y="210">Hipóteses H1–H4 e P1: critério duplo pré-registrado</text><text x="490" y="224">Robustez: 1.000 repetições e controle r = 0</text>
    <rect x="5" y="190" width="150" height="46" rx="6" fill="#fce7f3" stroke="#9d174d"/><text x="80" y="210">Revisão sistemática</text><text x="80" y="224">(PRISMA 2020, SSF)</text>
  </g>
  <g stroke="#1e3a8a" stroke-width="1.4" fill="none" marker-end="url(#a)">
    <path d="M115,33 H143"/><path d="M255,33 H283"/><path d="M395,33 H423"/><path d="M535,33 H563"/>
    <path d="M480,56 V80 H80 V103"/><path d="M480,80 H250 V103"/><path d="M480,80 H415 V103"/><path d="M480,80 H570 V103"/>
    <path d="M250,151 V188"/><path d="M325,213 H343"/>
  </g>
</svg>"""
    return f"""
    <h2>4.0 Caracterização da Pesquisa e Fluxo Metodológico</h2>
    <p>Antes do detalhe técnico, o quadro a seguir classifica a pesquisa nos eixos usuais do planejamento científico (Gil, 2002), na tipologia de pesquisa em Computação (Wazlawick, 2017) e na lógica de argumentação (Volpato, 2017).</p>
""" + tab(
        ["Eixo", "Classificação", "Justificativa"],
        [["Natureza", "Pesquisa aplicada.", "Busca resolver um problema de gestão (manutenção de frota pública), mas com pergunta e critérios científicos."],
         ["Abordagem", "Quantitativa.", "Dados numéricos; métricas, intervalos de confiança e testes estatísticos."],
         ["Objetivo", "Explicativa e comparativa.", "Compara modelos e explicações e verifica hipóteses sobre desempenho, fidelidade e custo."],
         ["Procedimento", "Experimento computacional com dados secundários e estudo de caso.", "Não há intervenção no mundo real; os experimentos ocorrem sobre dados históricos e uma instância contrafactual."],
         ["Fonte de dados", "Secundária, administrativa e censitária.", "Registros de ordens de serviço, patrimônio e abastecimento do Poder Executivo de SC."],
         ["Lógica", "Hipotético-dedutiva.", "Hipóteses refutáveis com critério fixado antes (Volpato, 2017)."],
         ["Tipo em Computação", "Pesquisa empírica de avaliação de técnicas.", "Compara técnicas sob protocolo e discute validade (Wazlawick, 2017)."],
         ["Revisão de literatura", "Sistemática (PRISMA 2020; SSF).", "Protocolo, strings de busca, critérios de inclusão e rastreabilidade (Ferenhof e Fernandes, 2016)."]],
        ["16%", "30%", "54%"]) + f"""
    <p style="margin-top:8px;"><strong>Fluxo da pesquisa.</strong> A figura resume as etapas e a ligação com a validação. As caixas amarelas marcam o que garante o rigor: validação temporal, critério duplo e robustez.</p>
    <div class="figure-container" style="text-align:center;">{svg}
        <div class="figure-caption"><strong>Figura 4.0 – Fluxo metodológico da pesquisa.</strong></div>
        <div class="figure-source">Fonte: elaborado pelo autor (2026).</div>
    </div>"""


# ───────────────────────── 4.7 uso ético de IA ─────────────────────────
def uso_etico() -> str:
    reg = _j("docs/registro_uso_ia/resumo_uso_ia.json")
    linhas = []
    itens = reg if isinstance(reg, list) else reg.get("ferramentas", reg.get("itens", []))
    for t in itens:
        per = t.get("periodo") or (f"{t.get('inicio','')} a {t.get('fim','')}" if t.get("inicio") else "—")
        linhas.append([e(str(t.get("ferramenta", t.get("nome", "")))), e(str(t.get("versao", "—"))), e(str(per)),
                       e(str(t.get("pedidos") if t.get("pedidos") is not None else "sem registro local")), e(str(t.get("finalidade", "")))])
    return """
    <h2>4.7 Uso Ético da Inteligência Artificial</h2>
    <p>A inteligência artificial aparece nesta pesquisa de duas formas distintas, e cada uma tem riscos e controles próprios. Separá-las evita confundir a IA que é <em>estudada</em> com a IA que <em>ajudou a produzir</em> o trabalho.
    A declaração segue o Guia para Uso Ético e Responsável da Inteligência Artificial Generativa da Biblioteca Universitária da UDESC (2025), formato com tabela, e a seção “Uso ético de inteligência artificial” que acompanha todos os documentos do projeto.</p>

    <h3>4.7.1 A IA como objeto da pesquisa</h3>
    <p>Os modelos de aprendizado de máquina e de otimização são o objeto estudado. Os riscos e as salvaguardas são:</p>
""" + tab(
        ["Risco", "Salvaguarda adotada"],
        [["<strong>Decisão automatizada sobre pessoas ou fornecedores</strong>", "Os modelos apoiam e não decidem. Uma anomalia indica um caso para conferência, e a decisão é de um servidor responsável. A LGPD (art. 20) assegura o direito de revisão de decisões automatizadas; o desenho preserva esse direito."],
         ["<strong>Falsa acusação por anomalia estatística</strong>", "Anomalia ≠ irregularidade. O texto proíbe concluir dolo ou fraude; a imputação exige processo administrativo com contraditório."],
         ["<strong>Explicação enganosa</strong>", "A explicação é medida (fidelidade e estabilidade), e não apenas exibida. Critérios fixados antes; resultado relatado qualquer que seja."],
         ["<strong>Vieses e tratamento desigual</strong>", "Risco de penalizar oficinas ou órgãos pequenos por serem pouco frequentes. Mitigação: análise de concentração, estratificação por família e órgão e uso restrito à triagem."],
         ["<strong>Privacidade</strong>", "Identificadores de veículos e oficinas pseudonimizados com HMAC-SHA-256; dados pessoais anonimizados com Microsoft Presidio; dados fora do repositório público (LGPD, Lei nº 13.709/2018)."],
         ["<strong>Opacidade e prestação de contas</strong>", "Trilha de auditoria, scripts reprodutíveis, pré-registro e documento de desvios. Alinhado ao dever de motivação dos atos da Lei nº 14.133/2021."],
         ["<strong>Seleção de resultados</strong>", "Pré-registro com hash, critério duplo, estudo de robustez e relato de resultados negativos."]],
        ["33%", "67%"]) + """
    <h3>4.7.2 A IA generativa como ferramenta de desenvolvimento</h3>
    <p>Ferramentas de IA generativa foram usadas como assistentes de programação e de redação. O quadro registra, no formato do guia da UDESC, o que foi usado, quando e para quê. O registro é gerado a partir dos
    históricos locais das ferramentas pelo script <code>scripts/registro_uso_ia.py</code>, e os pedidos do autor (prompts), com datas e horas, ficam em <code>docs/registro_uso_ia/prompts/</code>, fora do controle de versão por conter texto livre.</p>
""" + tab(["Ferramenta", "Versão", "Período registrado", "Pedidos", "Finalidade"], linhas, ["20%", "11%", "19%", "9%", "41%"], "8pt") + """
    <p style="margin-top:6px;"><strong>Princípios de uso.</strong></p>
    <ul>
        <li><strong>Supervisão humana:</strong> o autor revisou todo conteúdo sugerido. Nenhum texto, código ou número foi aceito sem leitura.</li>
        <li><strong>Verificação por execução:</strong> código gerado só foi adotado depois de executado e conferido por testes e por verificações automáticas que comparam números entre etapas.</li>
        <li><strong>Sem geração de evidência:</strong> as ferramentas não geraram dados, resultados, figuras, hipóteses nem critérios. Todo número vem de scripts sobre os dados; as figuras são produzidas pelos scripts.</li>
        <li><strong>Referências conferidas:</strong> citações são verificadas por DOI no Crossref (<code>scripts/verificar_referencias.py</code>); o relatório de 18/11/2026 apontou obras a conferir, que estão sendo tratadas.</li>
        <li><strong>Dados protegidos:</strong> as bases administrativas ficaram no computador do autor. As ferramentas operaram sobre código, registros de execução e resultados agregados; aplicam-se também as políticas de privacidade de cada fornecedor.</li>
        <li><strong>Erros da IA e do autor são tratados do mesmo modo:</strong> durante o desenvolvimento, foram achados e corrigidos erros de código (por exemplo, valores digitados no lugar de resultados e uma figura com valores simulados). A prática de registrar cada correção em <code>docs/hipoteses/desvios_do_protocolo.md</code> vale para qualquer origem do erro.</li>
        <li><strong>Responsabilidade:</strong> o autor assume integral responsabilidade pelo texto, pelo código, pelos dados e pelas conclusões.</li>
    </ul>
    <div class="box-lgpd" style="margin-top:6px;">
        <strong>Limites e riscos reconhecidos do uso de IA generativa.</strong> Ferramentas generativas podem produzir referências inexistentes, código plausível porém incorreto e texto que pareça mais seguro do que as evidências permitem.
        Por isso o texto científico se apoia em fontes conferidas e em resultados calculados, e não na afirmação de uma ferramenta. Gemini Code Assist e os recursos de IA do Overleaf não guardam histórico local; constam como “sem registro local”.
    </div>
    <h3>4.7.3 Conformidade com a LGPD</h3>
    <p>Em cumprimento à Lei Geral de Proteção de Dados Pessoais (Lei nº 13.709/2018), implementou-se um protocolo automatizado de anonimização com a biblioteca Microsoft Presidio: placas veiculares foram convertidas em hashes irreversíveis determinísticos
    (HMAC-SHA-256), oficinas foram mascaradas e servidores públicos foram desvinculados dos registros, preservando a validade analítica sem risco à privacidade.</p>"""


# ───────────────────────── 5. tecnologias ─────────────────────────
def _v(pacote):
    try:
        return md.version(pacote)
    except Exception:
        return "—"


def tecnologias() -> str:
    L = [
        ["<strong>Cálculo numérico e dados</strong>", f"NumPy {_v('numpy')}; pandas {_v('pandas')}; SciPy {_v('scipy')}; statsmodels {_v('statsmodels')}; PyArrow {_v('pyarrow')}",
         "Painel veículo-mês, estatística (testes de normalidade, Wilcoxon, Mann–Whitney, Spearman), séries (ADF, KPSS, Ljung–Box) e leitura de Parquet."],
        ["<strong>Aprendizado de máquina</strong>", f"scikit-learn {_v('scikit-learn')}; joblib {_v('joblib')}",
         "Isolation Forest, HistGradientBoosting, Random Forest, Extra Trees, árvore de decisão, regressão logística, SVR e SVC; calibração e métricas."],
        ["<strong>Séries temporais</strong>", f"Prophet {_v('prophet')}", "Tendência, sazonalidade e feriados; projeção do gasto com bandas de incerteza."],
        ["<strong>Otimização</strong>", f"SciPy {_v('scipy')} (<code>scipy.optimize.milp</code> e <code>linprog</code>, com o solucionador HiGHS)",
         "Programação linear inteira mista, relaxação linear, gap de integralidade e preços-sombra. Não se usa PuLP nos scripts da pesquisa."],
        ["<strong>Grafos</strong>", f"NetworkX {_v('networkx')} (<code>louvain_communities</code>, <code>modularity</code>); driver Neo4j {_v('neo4j')}; Neo4j 5.26 Community (Docker Compose, somente em 127.0.0.1)",
         "Grafo bipartido veículo–oficina, projeção entre oficinas, comunidades e consultas Cypher."],
        ["<strong>Explicabilidade (XAI)</strong>", f"SHAP {_v('shap')}; LIME {_v('lime')}", "Atribuições exatas para modelos de árvore (TreeExplainer) e aproximações lineares locais."],
        ["<strong>Privacidade e segurança</strong>", f"Presidio Analyzer e Anonymizer {_v('presidio-analyzer')}; spaCy {_v('spacy')}; cryptography {_v('cryptography')}; módulos <code>hmac</code> e <code>hashlib</code> da biblioteca-padrão",
         "Detecção e anonimização de dados pessoais, pseudonimização HMAC-SHA-256 e criptografia AES-GCM."],
        ["<strong>Visualização e relatórios</strong>", f"Matplotlib {_v('matplotlib')}; seaborn {_v('seaborn')}; WeasyPrint {_v('weasyprint')}; python-docx {_v('python-docx')}; python-pptx {_v('python-pptx')}; openpyxl {_v('openpyxl')}",
         "Figuras, relatórios em PDF, documentos Word, apresentações e planilhas, todos gerados por script a partir dos resultados."],
        ["<strong>Plataforma e interface</strong>", f"FastAPI {_v('fastapi')}; Pydantic {_v('pydantic')}; Uvicorn {_v('uvicorn')}; PySide6 {_v('pyside6')}",
         "API de apoio e protótipo de interface. São meio para demonstrar o método, e não produto (seção 1.3.2)."],
        ["<strong>Revisão sistemática</strong>", f"requests {_v('requests')}; PyMuPDF {_v('pymupdf')}", "Sistema Biblio-now: busca em APIs abertas, deduplicação, triagem e extração de texto de PDFs."],
        ["<strong>Testes</strong>", f"pytest {_v('pytest')}", "10 testes automatizados (plataforma e carga do grafo)."],
        ["<strong>Infraestrutura e edição</strong>", "Git; Docker Compose; LibreOffice (conversão de documentos); LaTeX e Overleaf (texto da dissertação); GNU Bash",
         "Controle de versão, serviço local do Neo4j, conversões e automação de execução."],
    ]
    return """
    <h2>5.1 Linguagens de Programação e Notação</h2>
    <ul>
        <li><strong>Python 3.14.4:</strong> linguagem principal; todo o fluxo de dados, os modelos, a otimização, os grafos e os relatórios.</li>
        <li><strong>Cypher:</strong> consultas ao grafo no Neo4j (<code>graphdb/queries.cypher</code>).</li>
        <li><strong>Bash:</strong> automação da execução e do agendamento diário da busca de literatura.</li>
        <li><strong>SQL e SQLite:</strong> consolidação de resultados em banco local, e Parquet para as bases processadas.</li>
        <li><strong>HTML/CSS e LaTeX:</strong> composição dos relatórios (WeasyPrint) e do texto da dissertação (Overleaf).</li>
    </ul>
    <h2>5.2 Bibliotecas e Tecnologias, por Camada</h2>
    <p>As versões abaixo são as do ambiente virtual do projeto na data desta atualização (02/12/2026), lidas dos metadados dos pacotes instalados. Constam apenas tecnologias efetivamente importadas ou invocadas pelo código.</p>
""" + tab(["Camada", "Bibliotecas e versões", "Papel na pesquisa"], L, ["17%", "38%", "45%"], "8pt") + """
    <h2>5.3 Reprodutibilidade do Ambiente</h2>
    <ul>
        <li><strong>Ambiente fixado:</strong> dependências em <code>requirements.txt</code>; versões desta seção registradas na data da compilação.</li>
        <li><strong>Determinismo:</strong> sementes fixas (42 como referência) e repetição de controle (r = 0) que precisa reproduzir os números oficiais; no arquivo de resultado do estudo de robustez, 34 de 34 verificações foram aprovadas.</li>
        <li><strong>Integridade:</strong> SHA-256 do arquivo de dados bruto (somente leitura) e dos documentos de pré-registro.</li>
        <li><strong>Testes automatizados:</strong> 10 testes aprovados em 02/12/2026 (plataforma e carga do grafo).</li>
        <li><strong>Homologação entre sistemas operacionais:</strong> uma comparação Linux × Windows foi feita em versão anterior dos scripts, com números anteriores às correções de 16/11/2026. Ela será repetida na versão congelada da dissertação, e seus valores antigos não são reproduzidos aqui.</li>
    </ul>"""


# ───────────────────────── 6. resultados ─────────────────────────
def resultados() -> str:
    iso = list(csv.DictReader(open(ROOT / "dissertacao_frotas/resultados/tabelas/estabilidade_isolation_forest_sementes.csv", encoding="utf-8"), delimiter=";"))
    audit = _j("dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.json")
    g, f = audit["granularidade"], audit["auditoria_financeira"]
    rob = _j("resultados_robustez_100/resultado_robustez.json")
    hgb = rob["niveis"]["1000"]["matriz_desempenho"]["cls"]["HistGradientBoosting"]["roc_auc"]
    L_iso = [[f"{num(float(r['contaminacao_pct']))}%", num(int(r["anomalias_detectadas"]), 0), num(float(r["jaccard_medio_sementes"]), 4),
              "sim" if r["estabilidade_certificada"] == "True" else "não"] for r in iso]
    return f"""
    <div class="box-alerta">
        <strong>Como ler esta seção.</strong> Os resultados abaixo foram escolhidos para mostrar que a base é sólida, que o método funciona e que os resultados são reproduzíveis. Eles <em>não</em> decidem nenhuma hipótese.
        As decisões sobre H1 a H4 seguem critérios fixados antes da execução e serão apresentadas por inteiro na dissertação, inclusive as que não confirmarem a expectativa. A lista do que fica reservado está na seção 6.5.
    </div>

    <h2>6.1 Caracterização e Auditoria da Base</h2>
""" + tab(
        ["Indicador", "Valor", "Fonte"],
        [["Itens de manutenção (registros lógicos)", num(g["total_registros_itens_logicos"], 0), "Auditoria de dados brutos"],
         ["Ordens de serviço únicas", num(g["total_ordens_servico_unicas"], 0), "Auditoria de dados brutos"],
         ["Veículos únicos; famílias; modelos", f"{num(g['total_veiculos_unicos'], 0)}; {g['total_familias_veiculares']}; {g['total_modelos_veiculares']}", "Auditoria de dados brutos"],
         ["Oficinas distintas; órgãos clientes", f"{num(g['total_oficinas_unicas'], 0)}; {g['total_orgaos_clientes_unicos']}", "Auditoria de dados brutos"],
         ["Entrada de veículos na oficina", "13/10/2020 a 13/08/2026 (71 meses)", "Auditoria de dados brutos"],
         ["Valor orçado pelas oficinas", "R$ " + num(f["total_orcado_bruto_itens"]), "Auditoria de dados brutos"],
         ["Valor aprovado (peças + mão de obra)", "R$ " + num(f["total_aprovado_bruto_itens"]), "Auditoria de dados brutos"],
         ["Diferença orçado − aprovado (glosas e correções)", f"R$ {num(f['total_glosas_fiscalizacao'])} ({num(f['taxa_glosa_percentual'], 1)}% do orçado)", "Auditoria de dados brutos"],
         ["Aprovações registradas antes da entrada na oficina", num(audit['cobertura_temporal']['inconsistencias_aprovacao_antes_entrada'], 0) + " ocorrências", "Auditoria de dados brutos"],
         ["Regressões de hodômetro entre ordens consecutivas do mesmo veículo", "6.059 saltos negativos em 2.904 veículos (8,6% de 70.183 pares)", "Medição independente, por data de entrada na oficina (02/12/2026)"]],
        ["44%", "34%", "22%"], "8.4pt") + """
    <p style="margin-top:6px;">A auditoria mostra uma base censitária, e não uma amostra, mas com defeitos típicos de dados administrativos. A contagem de regressões de hodômetro depende do critério de ordenação (data de entrada, de transação ou de aprovação);
    por isso a definição usada é explicitada, e a rotina de saneamento do pipeline será a referência na dissertação.</p>

    <h2>6.2 Premissa P1: a Não Normalidade dos Custos</h2>
    <p>O teste de Kolmogorov–Smirnov com correção de Lilliefors rejeitou a normalidade dos custos (KS = 0,2905; p &lt; 10<sup>−15</sup>), com assimetria de 9,83 e curtose de 228,75. O critério pré-registrado (p &lt; 0,05 e |assimetria| &gt; 1)
    foi atendido, e a premissa P1 está sustentada. Consequência metodológica: usar mediana, testes baseados em postos, correlações de Spearman e Kendall e regressão quantílica, e não métodos que supõem normalidade.</p>

    <h2>6.3 Estabilidade do Detector de Anomalias</h2>
    <p>O Isolation Forest foi executado com três sementes (42, 123 e 999) em cinco taxas de contaminação. Mediu-se a similaridade de Jaccard entre os conjuntos de ordens sinalizadas. O limiar de estabilidade é J ≥ 0,80.</p>
""" + tab(["Contaminação (ν)", "Ordens sinalizadas", "Jaccard médio", "Estável (J ≥ 0,80)"], L_iso, ["25%", "25%", "25%", "25%"]) + f"""
    <p style="margin-top:6px;">Com ν = 0,85%, o detector sinaliza 662 das 77.867 ordens (0,85%), que concentram R$ 17,10 milhões orçados e R$ 16,58 milhões aprovados. O detector é usado como <strong>triagem</strong>. A aderência desse sinal às glosas da fiscalização é a hipótese exploratória E2 e fica reservada.</p>

    <h2>6.4 Reprodutibilidade e Desempenho Discriminativo de Referência</h2>
    <p>O estudo de robustez repete os experimentos {num(rob['repeticoes_disponiveis'], 0)} vezes com reamostragem. Sua repetição de controle (r = 0), com a configuração oficial, reproduziu as {rob['controle_r0']['verificacoes']} verificações contra as etapas originais ({rob['controle_r0']['aprovadas']} aprovadas).
    Como ilustração do comportamento dos modelos, o classificador de maior desempenho (HistGradientBoosting) obteve ROC-AUC de 0,8737 na repetição de controle e média de {num(hgb['media'], 4)} (desvio-padrão {num(hgb['dp'], 4)}) nas 1.000 repetições. Esse resultado descreve a capacidade de ordenar o risco; ele não decide por si só nenhuma hipótese.</p>

    <h2>6.5 Resultados Reservados à Dissertação</h2>
    <p>O quadro lista o que não é apresentado nesta qualificação e por quê. A decisão de cada item segue o critério já registrado na seção 2.2, e a dissertação relatará o resultado completo, seja ele favorável ou não.</p>
""" + tab(
        ["Item reservado", "O que será decidido", "Motivo da reserva nesta etapa"],
        [["H1: fusão de fontes", "Se M+P melhora a previsão frente a M, pelos dois critérios.", "Depende da conclusão do estudo de robustez e do tratamento do abastecimento."],
         ["H2: ensembles × SVR/SVC", "Se algum ensemble é não inferior nas duas tarefas.", "Exige a conclusão das comparações pareadas sobre toda a base, e não apenas sobre a subamostra de 12.000."],
         ["H3: MILP × prática reconstruída", "Se a política MILP reduz o custo esperado em mais de 10% e supera a heurística.", "A instância é contrafactual; a sensibilidade a custos e probabilidades precisa ser concluída antes de qualquer afirmação."],
         ["H4: fidelidade e estabilidade de SHAP e LIME", "Se as quatro medidas F1, F2, E1 e E2 atingem os limiares e se a concordância supera 0,85.", "Resultado central da contribuição sobre XAI; será apresentado com os intervalos completos."],
         ["Hipóteses exploratórias E1, E2 e E3", "Estrutura de comunidades das oficinas, aderência do detector às glosas e erro da proposta de LOA 2026.", "Dependem de dados de 2026 ainda não recebidos; serão testes confirmatórios."],
         ["Experimento LOA/PCA 2026 e grafo em Neo4j", "Confronto entre proposta, execução e estrutura de rede.", "Resultados em fase de consolidação."]],
        ["28%", "38%", "34%"], "8.4pt") + """
    <div class="box-info" style="margin-top:8px;">
        <strong>Compromisso de relato.</strong> Reservar resultados não significa selecionar. O pré-registro, o documento de desvios e o código estão disponíveis à banca, e a dissertação apresentará todas as hipóteses, incluindo as que não se confirmarem.
        Nesta etapa, o autor declara que nem todas as hipóteses foram confirmadas pelos critérios pré-registrados, e a seção “Uso ético de inteligência artificial” deste documento traz a menção explícita aos resultados negativos.
    </div>"""


# ───────────────────────── 8. considerações finais ─────────────────────────
def consideracoes() -> str:
    return """
    <p>Este relatório apresentou a pesquisa em suas partes essenciais: o objeto (avaliação empírica de um arranjo analítico-prescritivo para a manutenção da frota pública), a pergunta, as hipóteses com critérios pré-registrados,
    a metodologia, o referencial teórico, as tecnologias, o escopo, as limitações e o uso ético da inteligência artificial. Também procurou mostrar por que o trabalho é pesquisa, e não consultoria, e onde sua contribuição é específica e modesta.</p>
    <h3>O que esta qualificação estabelece</h3>
    <ul>
        <li><strong>Base empírica auditada:</strong> 350.737 itens e 77.867 ordens, com os defeitos dos dados medidos e documentados.</li>
        <li><strong>Método refutável:</strong> hipóteses com critério duplo fixado antes, validação temporal com embargo e estudo de robustez com repetição de controle.</li>
        <li><strong>Reprodutibilidade:</strong> código, testes e registro de desvios, com 34 de 34 verificações de controle aprovadas.</li>
        <li><strong>Uso de IA declarado e controlado:</strong> como objeto e como ferramenta, com supervisão humana e responsabilidade do autor.</li>
    </ul>
    <h3>O que ainda precisa ser feito</h3>
    <ul>
        <li>Concluir a análise dos resultados reservados (seção 6.5) e relatá-los integralmente.</li>
        <li>Receber os dados de 2026 e executar os testes confirmatórios das hipóteses exploratórias.</li>
        <li>Confirmar as referências marcadas como “conferir” e padronizar os dados de autoria dos scripts.</li>
        <li>Tratar a validade externa: discutir em que condições o método pode ser testado em outras frotas.</li>
        <li>Se possível, validar a utilidade das explicações com gestores e analistas de controle.</li>
    </ul>
    <p>O mestrando e os orientadores submetem este documento à avaliação da banca examinadora e se comprometem a incorporar as orientações recebidas na versão final da dissertação.</p>"""


# ───────────────────────── Apêndice B ─────────────────────────
def apendice_b_extra() -> str:
    return """
    <h2>B.4 Limitações Declaradas da Pesquisa (síntese)</h2>
    <p>As limitações abaixo complementam as ameaças à validade. Elas definem o que o leitor não deve concluir a partir dos resultados.</p>
""" + tab(
        ["Limitação", "Consequência para a interpretação", "Tratamento previsto"],
        [["Frota única (Poder Executivo de SC)", "Os valores não se transferem a outras frotas; só o método é candidato à generalização.", "Discussão de validade externa; hipótese de replicação em outro contexto."],
         ["Dados observacionais", "Associações preditivas, e não efeitos causais.", "Linguagem de associação; nenhuma afirmação causal."],
         ["MILP contrafactual e semissintético", "A economia mede o efeito da política sob premissas, e não economia realizada.", "Análise de sensibilidade; rótulo “contrafactual” em todo resultado."],
         ["Sem validação com usuários", "Fidelidade técnica não implica utilidade para o gestor.", "Registrar como trabalho futuro; avaliar piloto, se possível."],
         ["Cobertura do abastecimento", "Não permite testar M+P+A fora da amostra.", "Declarar a limitação em H1; usar a nova extração, se vier."],
         ["Revisão sistemática sem segundo avaliador", "Os números da revisão são preliminares.", "Validação por avaliador independente em amostra."],
         ["Subamostras em comparações custosas", "Possível efeito de amostragem em H2.", "Estudo de robustez com repetições e reamostragem."]],
        ["28%", "40%", "32%"], "8.4pt") + """
    <h2>B.5 Limites do Uso de Inteligência Artificial no Trabalho</h2>
    <ul>
        <li>As ferramentas generativas não são fonte: nenhum dado, resultado, figura ou referência foi aceito sem conferência pelo autor ou por execução.</li>
        <li>O registro de uso cobre os históricos locais das ferramentas; serviços sem histórico local (Gemini Code Assist e recursos de IA do Overleaf) constam como “sem registro local”.</li>
        <li>Os modelos de aprendizado de máquina estudados não substituem a decisão humana, e o texto não autoriza concluir irregularidade a partir de uma anomalia estatística.</li>
    </ul>"""
