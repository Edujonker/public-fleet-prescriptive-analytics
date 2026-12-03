# -*- coding: utf-8 -*-
"""Capítulos 20 e 21 do livro e quadros de vínculo (política pública e economicidade) dos capítulos de método.

Capítulo 20: inventário de IA e algoritmos. Cada técnica é conferida no código no momento da geração: o arquivo e a linha
vêm de uma busca por padrão, e uma técnica que não for encontrada aparece marcada como "não localizada".
Capítulo 21: política pública e economicidade. Números lidos dos arquivos de resultado.
"""
from __future__ import annotations
import html
import importlib.metadata as md
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(x, d=2):
    return "R$ " + num(x, d)


def jload(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def tab(cab, linhas, classe="tab pequena", legenda=None, fonte=None):
    h = ['<div class="tabwrap">']
    if legenda:
        h.append(f'<p class="cap">{legenda}</p>')
    h.append(f'<table class="{classe}"><tr>' + "".join(f"<th>{c}</th>" for c in cab) + "</tr>")
    h += ["<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas]
    h.append("</table>")
    if fonte:
        h.append(f'<p class="fonte">Fonte: {fonte}</p>')
    return "".join(h) + "</div>"


def _v(pacote):
    try:
        return md.version(pacote)
    except Exception:
        return "—"


# ───────────────────────── Inventário de IA e algoritmos ─────────────────────────
# id, técnica, família, é IA?, pacote (versão), arquivo, padrão, finalidade e saída, papel, atenção, risco, salvaguarda, capítulo
INV = [
    ("A01", "Isolation Forest", "Aprendizado não supervisionado", "Sim", "scikit-learn", "dissertacao_frotas/src/05_deteccao_anomalias.py", r"IsolationForest\(",
     "Isola ordens de serviço multivariadamente atípicas (oito atributos: custos aprovado e orçado, peças, mão de obra, quilometragem, duração, idade e itens). Saída: escore de anomalia e lista para conferência.",
     "Triagem", "Médio", "Tratar anomalia como irregularidade; sinal fraco sobre glosa (teste t de Welch 26,08).", "Conferência humana; estabilidade por Jaccard entre sementes; texto proíbe imputar dolo.", "9"),
    ("A02", "Gradient Boosting em histograma (classificação)", "Aprendizado supervisionado", "Sim", "scikit-learn", "dissertacao_frotas/src/04_modelos_preditivos.py", r"HistGradientBoostingClassifier\(",
     "Estima a probabilidade de manutenção corretiva no mês seguinte, por veículo. Saída: probabilidade entre 0 e 1.",
     "Apoio ao planejamento", "Médio", "Probabilidade mal calibrada; vazamento temporal; desempenho inflado por classes desbalanceadas.", "Validação temporal com embargo de 30 dias; Brier e ECE medidos; intervalos de confiança.", "10"),
    ("A03", "Random Forest, Extra Trees, árvore de decisão e regressão logística (classificação)", "Aprendizado supervisionado", "Sim", "scikit-learn", "dissertacao_frotas/src/04_modelos_preditivos.py", r"RandomForestClassifier\(",
     "Modelos de comparação e linha de base para a classificação do risco. Saída: probabilidade por modelo.", "Referência de comparação", "Baixo", "Escolher o modelo pela métrica errada.", "Mesmo protocolo de validação; teste de DeLong e Wilcoxon com correção de Holm.", "10"),
    ("A04", "Modelos de regressão de custo (Gradient Boosting, Random Forest, Extra Trees, árvore) e mediana histórica", "Aprendizado supervisionado", "Sim", "scikit-learn", "dissertacao_frotas/src/04_modelos_preditivos.py", r"HistGradientBoostingRegressor\(",
     "Prevê o custo de manutenção do mês seguinte por veículo. Saída: valor em reais. A mediana histórica da classe é a linha de base.", "Apoio ao planejamento", "Médio", "Erro maior nos custos altos (heterocedasticidade); previsão comprimida em torno da média.", "Linha de base honesta; MAE, RMSE e R²; resíduos examinados.", "11"),
    ("A05", "SVR-RBF e SVC-RBF", "Aprendizado supervisionado", "Sim", "scikit-learn", "dissertacao_frotas/src/04c_comparacao_svr_h2.py", r"\bSVR\(",
     "Adversário dos ensembles na hipótese H2. Saída: custo previsto (SVR) e classe (SVC).", "Referência de comparação", "Baixo", "Subamostragem de 12.000 linhas por custo computacional.", "Estudo de robustez com repetições e reamostragem.", "11"),
    ("A06", "Regressão quantílica (QuantReg e Gradient Boosting quantílico)", "Estatística e aprendizado supervisionado", "Parcial", "statsmodels; scikit-learn", "scripts/executar_metodologias_nao_parametricas.py", r"QuantReg\(",
     "Prevê faixas de custo (por exemplo, percentis 10, 50 e 90). Saída: intervalo de custo.", "Apoio ao planejamento", "Baixo", "Cobertura empírica das faixas diferente da nominal.", "Conferência da cobertura observada contra a nominal.", "11"),
    ("A07", "SHAP (TreeExplainer)", "Explicabilidade", "Sim", "shap", "dissertacao_frotas/src/07_explicabilidade_xai.py", r"shap\.TreeExplainer\(",
     "Atribui a cada atributo sua contribuição à previsão do modelo de árvores. Saída: valores de Shapley locais e globais.", "Explicação", "Médio", "Explicação mal compreendida ou usada como justificativa causal.", "Fidelidade (aditividade) e estabilidade medidas e relatadas (H4).", "13"),
    ("A08", "LIME (tabular)", "Explicabilidade", "Sim", "lime", "dissertacao_frotas/src/07_explicabilidade_xai.py", r"LimeTabularExplainer\(",
     "Ajusta um modelo linear local em torno de uma previsão. Saída: pesos locais por atributo.", "Explicação", "Médio", "Baixa fidelidade local e instabilidade entre sementes.", "R² local e Jaccard do top-5 medidos e relatados (H4).", "13"),
    ("A09", "Prophet", "Previsão de séries (modelo aditivo)", "Parcial", "prophet", "src/02_treinar_iforest_prophet.py", r"Prophet\(",
     "Decompõe a série de gasto ou de ordens em tendência, sazonalidade anual e feriados. Saída: previsão com banda de incerteza.", "Apoio ao planejamento", "Baixo", "Extrapolação além do observado; resíduos autocorrelacionados.", "Diagnóstico de resíduos; leitura da previsão como faixa.", "12"),
    ("A10", "ETS amortecido e SARIMA", "Previsão de séries (estatística)", "Não", "statsmodels", "scripts/planejamento_loa_pca_2026.py", r"SARIMAX\(",
     "Projeta o gasto anual de manutenção para a proposta orçamentária. Saída: total anual e intervalo de 80%.", "Apoio ao planejamento", "Baixo", "Escolha do modelo pelo ajuste, e não pelo erro fora da amostra.", "Dois testes retrospectivos (treino até dez/2023 e dez/2024); escolha pelo menor erro no total.", "12"),
    ("A11", "Programação linear inteira mista (MILP)", "Otimização matemática", "Não", "SciPy (HiGHS)", "dissertacao_frotas/src/08_otimizacao_milp.py", r"=\s*milp\(",
     "Decide quais veículos entram em manutenção preventiva em cada mês, sob orçamento e capacidade de oficina. Saída: plano de intervenções.", "Prescrição", "Alto", "Parâmetros simulados tomados como realidade; economia contrafactual lida como economia realizada.", "Linha de base e heurística; gap de integralidade; manutenções obrigatórias como restrição; instância rotulada como semissintética.", "14"),
    ("A12", "Relaxação linear e preços-sombra", "Otimização matemática", "Não", "SciPy", "scripts/analisar_matematica_milp_avancada.py", r"\blinprog\(",
     "Mede o gap de integralidade e identifica as restrições ativas. Saída: gap e gargalos.", "Auditoria do modelo", "Baixo", "Interpretar o preço-sombra fora da faixa de validade.", "Análise de sensibilidade.", "14"),
    ("A13", "Heurística gulosa benefício/custo", "Algoritmo guloso", "Não", "NumPy", "dissertacao_frotas/src/08_otimizacao_milp.py", r"sorted\(cand, key=lambda i: r_it",
     "Linha de base: escolhe veículos pela razão benefício/custo até esgotar o orçamento. Saída: plano alternativo.", "Referência de comparação", "Baixo", "Concluir que o ótimo exato é desnecessário.", "Comparação explícita com o MILP (diferença de R$ 848,32 no cenário S0).", "14"),
    ("A14", "Louvain (detecção de comunidades)", "Grafos (agrupamento não supervisionado)", "Parcial", "NetworkX", "dissertacao_frotas/src/06_teoria_grafos.py", r"louvain_communities\(",
     "Agrupa oficinas que atendem os mesmos veículos. Saída: comunidades e modularidade.", "Triagem", "Médio", "Ler comunidade como conluio; rotular fornecedores.", "Comparação com redes nulas; pseudonimização; uso restrito à priorização de auditoria.", "15"),
    ("A15", "Modelo nulo por troca dupla de arestas", "Estatística em grafos", "Não", "NetworkX", "scripts/analise_grafos_frotas.py", r"double_edge_swap\(",
     "Gera redes aleatórias de mesmo grau para testar se a modularidade supera o acaso. Saída: distribuição nula.", "Auditoria do modelo", "Baixo", "Número insuficiente de redes nulas.", "30 redes nulas e 30 sementes de Louvain.", "15"),
    ("A16", "Reconhecimento de entidades (Presidio e spaCy)", "Processamento de linguagem natural", "Sim", "presidio-analyzer; spaCy", "src/anonimizacao_lgpd.py", r"AnalyzerEngine\(",
     "Detecta e mascara dados pessoais em textos livres. Saída: texto anonimizado.", "Proteção de dados", "Médio", "Falso negativo deixa dado pessoal passar.", "Pseudonimização por HMAC; dados fora do repositório; revisão por amostra.", "5"),
    ("A17", "Pseudonimização por HMAC-SHA-256", "Criptografia", "Não", "biblioteca padrão", "graphdb/load_graph.py", r"hmac\.new\(",
     "Troca identificadores de veículos e oficinas por códigos estáveis que só se reconstroem com o segredo. Saída: pseudônimo.", "Proteção de dados", "Baixo", "Segredo curto ou vazado permite reverter por dicionário.", "Segredo local fora do Git; teste automatizado das quatro propriedades do pseudônimo.", "15"),
    ("A18", "Filtro de requisições (WAF) por regras", "Segurança por regras", "Não", "biblioteca padrão", "src/enterprise/gateway.py", r"Path Traversal",
     "Bloqueia padrões de ataque (path traversal, injeção de SQL e XSS). Saída: 403 ou repasse.", "Proteção da plataforma", "Baixo", "Variações codificadas não cobertas.", "Teste automatizado com dois ataques simulados; lacunas descritas no Capítulo 16.", "16"),
    ("A19", "Assistente em linguagem natural (FleetAIAssistant)", "Assistente baseado em regras e memória", "Não", "biblioteca padrão", "src/ai_assistant.py", r"class FleetAIAssistant",
     "Responde perguntas sobre os resultados por correspondência de padrões e memória de conceitos. Não usa modelo de linguagem de grande porte.", "Consulta", "Baixo", "Resposta fora do escopo apresentada como análise.", "Validação e limite de domínio da entrada; respostas a partir de resultados salvos.", "5"),
    ("A20", "Regra de antieconomicidade (gasto ÷ valor de referência ≥ 0,40)", "Regra determinística", "Não", "pandas", "src/indicadores_gfi.py", r"razao_gasto_venal'\]\s*>=\s*0\.40",
     "Marca veículos cujo gasto acumulado atinge 40% do valor de referência. Saída: lista para análise de desfazimento.", "Triagem", "Alto", "Aplicar um critério de outro ente como se fosse norma local; valor de referência impreciso.", "Rótulo de triagem; conferência cadastral e decisão motivada (Capítulo 21).", "21"),
    ("A21", "Critérios de inclusão da revisão sistemática por expressões regulares", "Regras de triagem", "Não", "biblioteca padrão", "scripts/rsl_prisma.py", r"^CI = \{",
     "Classifica registros bibliográficos pelos critérios CI1 a CI4. Saída: segue ou não para texto completo.", "Triagem", "Baixo", "Falso negativo exclui um estudo relevante.", "Log com o motivo de cada exclusão; validação por avaliador independente pendente.", "19"),
    ("A22", "Testes estatísticos (Lilliefors, Shapiro–Wilk, Wilcoxon, DeLong, bootstrap, Passing–Bablok)", "Estatística inferencial", "Não", "SciPy; statsmodels", "scripts/pipeline_metodologico_estatistico.py", r"lilliefors\(",
     "Verificam normalidade, comparam modelos e quantificam incerteza. Saída: estatística, p-valor e intervalo.", "Auditoria do modelo", "Baixo", "Tomar significância por relevância prática.", "Limiares de relevância fixados antes (pré-registro).", "17"),
    ("A23", "Criptografia AES-GCM e trilha de auditoria com hash encadeado", "Criptografia e integridade", "Não", "cryptography", "src/enterprise/compliance.py", r"AESGCM\(",
     "Cifra dados sensíveis e registra eventos de modo que a alteração seja detectável. Saída: texto cifrado e cadeia de hashes.", "Proteção da plataforma", "Baixo", "Cadeia de hashes não impede alteração; só a evidencia.", "Verificação periódica da cadeia; teste negativo recomendado (Capítulo 16).", "16"),
]


def _achar(arquivo: str, padrao: str):
    p = ROOT / arquivo
    if not p.exists():
        return None
    rx = re.compile(padrao)
    for i, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if l.strip().startswith("#"):
            continue
        if rx.search(l):
            return i
    return None


def _verificar():
    out = []
    for r in INV:
        linha = _achar(r[5], r[6])
        out.append((r, linha))
    return out


def _versao(pacotes: str) -> str:
    nomes = {"scikit-learn": "scikit-learn", "statsmodels": "statsmodels", "shap": "shap", "lime": "lime", "prophet": "prophet", "SciPy (HiGHS)": "scipy",
             "SciPy": "scipy", "NetworkX": "networkx", "NumPy": "numpy", "pandas": "pandas", "cryptography": "cryptography", "spaCy": "spacy",
             "presidio-analyzer": "presidio-analyzer", "SciPy; statsmodels": None}
    partes = []
    for p in re.split(r";\s*", pacotes):
        if p == "biblioteca padrão":
            partes.append("biblioteca padrão")
            continue
        d = nomes.get(p, p.lower())
        v = _v(d) if d else "—"
        partes.append(f"{p} {v}" if v != "—" else p)
    return "; ".join(partes).replace("(HiGHS) ", "").replace("SciPy (HiGHS)", "SciPy")


def inventario_html() -> str:
    ver = _verificar()
    faltam = [r[0] for r, l in ver if l is None]
    reg = jload("docs/registro_uso_ia/resumo_uso_ia.json")
    tools = reg["ferramentas"]
    contagem = {"Sim": sum(1 for r, _ in ver if r[3] == "Sim"), "Parcial": sum(1 for r, _ in ver if r[3] == "Parcial"), "Não": sum(1 for r, _ in ver if r[3] == "Não")}
    h = ["""
<p>Um livro sobre IA no setor público precisa dizer, com precisão, <em>quais</em> técnicas foram usadas, <em>onde</em> estão no código, <em>para que decisão</em> servem e
<em>que cuidado</em> exigem. Este capítulo reúne esse inventário. Ele serve também como lista de verificação para quem audita o sistema: para cada técnica, há o arquivo e a linha
onde ela é chamada, a biblioteca e a versão instalada, o papel na decisão e a salvaguarda associada.</p>
<h3>20.1 O que o livro chama de IA</h3>
<p>Neste livro, <strong>IA</strong> designa as técnicas que aprendem a partir de dados (aprendizado de máquina supervisionado e não supervisionado), as que explicam esses modelos (XAI)
e as de processamento de linguagem natural. A <strong>otimização matemática</strong> (MILP), a <strong>estatística inferencial</strong>, os <strong>algoritmos de grafos</strong>, as <strong>regras
determinísticas</strong> e a <strong>criptografia</strong> são algoritmos, mas não aprendem com os dados. Aparecem no inventário porque fazem parte da mesma cadeia de decisão e porque a regulação
e o controle olham para a cadeia inteira, e não só para o modelo. A coluna “É IA?” registra a classificação: <em>Sim</em>, <em>Não</em> ou <em>Parcial</em> (técnicas estatísticas ou de agrupamento
que as fontes tratam como aprendizado de máquina em alguns usos).</p>
<div class="alerta"><h4>Duas distinções que protegem a leitura</h4><ul>
<li>O MILP <strong>não</strong> é aprendizado de máquina: ele resolve um problema de decisão com as probabilidades e os custos que recebe. O mesmo ocorre na seção de uso ético de IA do projeto.</li>
<li>O assistente em linguagem natural do projeto (<code>FleetAIAssistant</code>) <strong>não</strong> usa modelo de linguagem de grande porte: responde por correspondência de padrões e por uma memória de conceitos. O código não importa nenhuma biblioteca de modelos de linguagem.</li></ul></div>
"""]
    h.append(f"<h3>20.2 Inventário de algoritmos e IA ({len(INV)} técnicas)</h3>"
             f"<p>Das {len(INV)} técnicas, {contagem['Sim']} são IA no sentido adotado, {contagem['Parcial']} são parciais e {contagem['Não']} não são aprendizado de máquina. "
             "O arquivo e a linha foram obtidos por busca no código na data de geração do livro; "
             + ("todas foram localizadas.</p>" if not faltam else f"não foram localizadas: {', '.join(faltam)}.</p>"))
    linhas = []
    for r, l in ver:
        onde = f"<code>{e(r[5])}:{l}</code>" if l else f"<code>{e(r[5])}</code> (não localizada)"
        linhas.append([f'<span style="white-space:nowrap">{r[0]}</span>', f"<strong>{e(r[1])}</strong>", e(r[2]), f'<span style="white-space:nowrap">{e(r[3])}</span>', e(_versao(r[4])), onde])
    h.append(tab(["ID", "Técnica", "Família", "É IA?", "Biblioteca e versão", "Onde está no código"], linhas, "tab pequena",
                 "Quadro 20.1 – Inventário de técnicas, com arquivo e linha", "varredura do código do repositório e metadados dos pacotes instalados (03/12/2026)."))
    h.append("<h3>20.3 Finalidade, saída e papel na decisão</h3><p>O <strong>papel</strong> diz até onde a técnica interfere na decisão. <em>Triagem</em> aponta casos para conferência humana. "
             "<em>Apoio ao planejamento</em> alimenta uma previsão ou um orçamento. <em>Prescrição</em> propõe uma ação. <em>Explicação</em>, <em>proteção</em> e <em>auditoria do modelo</em> não decidem, mas condicionam a confiança.</p>")
    h.append(tab(["ID", "Finalidade e saída", "Papel", "Capítulo"], [[f'<span style="white-space:nowrap">{r[0]}</span>', e(r[7]), e(r[8]), r[12]] for r, _ in ver], "tab pequena", "Quadro 20.2 – Finalidade, saída e papel na decisão"))
    h.append("<h3>20.4 Riscos e salvaguardas por técnica</h3><p>O <strong>nível de atenção</strong> é uma avaliação qualitativa deste livro, e não uma classificação legal. Combina três critérios: a técnica pode afetar terceiros "
             "(fornecedores ou servidores), pode orientar uma decisão com efeito financeiro e é de difícil explicação. Deve ser revisada pelo autor e pelo controle.</p>")
    h.append(tab(["ID", "Atenção", "Risco principal", "Salvaguarda adotada"], [[f'<span style="white-space:nowrap">{r[0]}</span>', e(r[9]), e(r[10]), e(r[11])] for r, _ in ver], "tab pequena", "Quadro 20.3 – Riscos e salvaguardas"))
    h.append("<h3>20.5 Fichas mínimas dos três componentes de maior efeito</h3><p>Uma ficha mínima de modelo registra o que o componente faz, com que dados, como foi validado e o que não faz. "
             "Os números vêm dos arquivos de resultado indicados.</p>")
    try:
        rob = jload("resultados_robustez_100/resultado_robustez.json")
        ctrl = {d["verificacao"]: d["obtido"] for d in rob["controle_r0"]["detalhe"]}
        auc = f"{num(ctrl['ROC-AUC HistGradientBoosting (etapa 04)'], 4)}"
        ece = f"{num(ctrl['ECE HistGradientBoosting (etapa 04)'], 4)}"
    except Exception:
        auc = ece = "—"
    milp = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")
    ficha = [
        ["Finalidade", "Probabilidade de corretiva no mês seguinte.", "Isolar OS atípicas para conferência.", "Escolher as intervenções preventivas de cada mês."],
        ["Dados", "Painel veículo-mês (manutenção e patrimônio), pseudonimizado.", "77.867 ordens de serviço com custo, duração, quilometragem, idade e itens.", "2.000 veículos reais sorteados (semente 42); custos e probabilidades gerados por fórmulas."],
        ["Validação", "Rolling-origin com embargo de 30 dias; 1.000 repetições.", "Estabilidade por Jaccard em três sementes.", "Comparação com a prática reconstruída e com a heurística gulosa."],
        ["Resultado de referência", f"ROC-AUC {auc}; ECE {ece} na repetição de controle.", "Jaccard 0,8055 com ν = 0,85% (662 ordens).", f"Gap de {num(milp['integrality_gap_relativo'] * 100, 5)}%; economia contrafactual de {num(milp['confronto_inercial']['economia_pct'])}% sobre a prática reconstruída."],
        ["Não faz", "Não indica causa nem recomenda ação.", "Não prova irregularidade nem prediz glosa.", "Não mede economia realizada; não usa probabilidades do classificador na instância S0."],
        ["Supervisão humana", "O gestor decide o que fazer com o risco.", "A fiscalização confere cada caso.", "O gestor aprova o plano e responde por ele."]]
    h.append(tab(["Item", "Classificador de risco (A02)", "Detector de anomalias (A01)", "MILP (A11)"], [[f"<strong>{r[0]}</strong>"] + [e(x) for x in r[1:]] for r in ficha], "tab pequena",
                 "Quadro 20.4 – Fichas mínimas de modelo", "resultados_robustez_100/resultado_robustez.json; dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json; docs/hipoteses/."))
    h.append('<div class="alerta"><h4>Lacunas do inventário</h4><ul>'
             "<li><strong>Calibração:</strong> o código mede a calibração (Brier e ECE), mas não aplica recalibração (Platt ou isotônica). Textos anteriores do projeto falavam em “ajuste isotônico”; não há implementação correspondente.</li>"
             "<li><strong>Elo entre previsão e prescrição:</strong> na instância S0 do MILP, a probabilidade de falha vem de uma fórmula (ciclo mensal e quilometragem), e não do classificador. Ligar os dois é o desenho pretendido e um trabalho futuro.</li>"
             "<li><strong>Segundo avaliador:</strong> a triagem automática da revisão sistemática (A21) não teve validação independente.</li></ul></div>")
    # IA generativa
    h.append("<h3>20.6 IA generativa usada no desenvolvimento do trabalho</h3><p>Ferramentas de IA generativa auxiliaram a escrever e a corrigir código e a redigir relatórios. Elas não geraram dados, resultados, figuras, hipóteses nem critérios. "
             "O registro abaixo é gerado dos históricos locais de cada ferramenta, no formato do Guia da UDESC para uso ético de IA generativa, e os pedidos do autor ficam em <code>docs/registro_uso_ia/prompts/</code> (fora do Git).</p>")
    lin = []
    for t in tools:
        per = f"{t.get('inicio', '—')} a {t.get('fim', '—')}" if t.get("inicio") else "sem registro local"
        lin.append([e(t["ferramenta"]), e(t.get("desenvolvedor", "")), e(str(t.get("versao", "—"))), e(per), e(str(t["pedidos"]) if t.get("pedidos") is not None else "—"), e(t.get("finalidade", ""))])
    h.append(tab(["Ferramenta", "Desenvolvedor", "Versão", "Período", "Pedidos", "Finalidade"], lin, "tab pequena", "Quadro 20.5 – IA generativa no desenvolvimento",
                 f"docs/registro_uso_ia/resumo_uso_ia.json (gerado em {reg['gerado_em'][:10]})."))
    h.append('<div class="caso"><h4>Declaração sobre a produção deste livro</h4><p>Este livro foi redigido com o apoio do Kiro IDE (agente de IA) a partir de textos, código e resultados do projeto. '
             "Os números das tabelas são lidos de arquivos de resultado na hora da geração, e os trechos de código e as ligações com arquivos e linhas são conferidos por busca no repositório. "
             "O autor deve revisar o texto e assume a responsabilidade pelo conteúdo, conforme a seção “Uso ético de inteligência artificial” ao final do livro.</p></div>")
    return "".join(h)


# ───────────────────────── Política pública e economicidade ─────────────────────────
def politica_html() -> str:
    aud = jload("dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.json")
    ind34 = None
    for bloco in jload("resultados_modelagem/indicadores_gfi_consolidados.json").values():
        if isinstance(bloco, dict) and "IND-34" in bloco:
            ind34 = bloco["IND-34"]
    milp = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")["confronto_inercial"]
    loa = jload("resultados_loa_pca_2026/resultado_experimento.json")
    f = aud["auditoria_financeira"]
    sarima = loa["erro_medio_abs_total"]["SARIMA (log)"]
    h = ["""
<p>Um algoritmo só tem valor público quando serve a uma decisão pública. Este capítulo liga as técnicas do inventário (Capítulo 20) às normas que orientam a despesa e ao critério
que o controle usa para avaliá-la: a <strong>economicidade</strong>. O objetivo é que o leitor consiga responder, para cada técnica: que decisão ela apoia, em que norma ou princípio
essa decisão se apoia, que indicador de economicidade mostra se ela ajudou e que limite deve ser respeitado.</p>
<h3>21.1 Economicidade: o conceito e o que ela não é</h3>
<p>A <strong>economicidade</strong> avalia a despesa pública pela relação entre o custo e o resultado obtido: o resultado desejado foi alcançado com o menor custo compatível com a qualidade e a
segurança exigidas? A Constituição a nomeia como um dos parâmetros da fiscalização contábil, financeira, orçamentária, operacional e patrimonial, ao lado da legalidade e da legitimidade (art. 70),
e o modelo federal de fiscalização dos Tribunais de Contas é de observância pelos Estados (art. 75). A Lei nº 14.133/2021 a inclui entre os princípios (art. 5º) e fixa como objetivo da contratação
o resultado mais vantajoso para a Administração, <em>inclusive quanto ao ciclo de vida do objeto</em> (art. 11, inciso I). Esse último ponto é o fundamento legal do custo total de propriedade
(Capítulo 2): comparar apenas o preço de compra ou de contrato desconsidera manutenção, combustível, indisponibilidade e valor residual.</p>
<p>Economicidade não é menor preço. Reduzir gasto com manutenção pode elevar o risco de falha e a indisponibilidade, e o custo total sobe. Por isso o modelo de otimização do Capítulo 14 trata as
manutenções obrigatórias como restrição, e não como custo a cortar. A tabela distingue quatro conceitos que costumam ser misturados.</p>
"""]
    h.append(tab(["Conceito", "Pergunta que responde", "Exemplo em gestão de frota", "Indicador possível"],
                 [["<strong>Eficiência</strong>", "Os processos fazem bem o que fazem, sem desperdício?", "Tempo entre a entrada na oficina e a liberação do veículo.", "Tempo médio de reparo (MTTR); downtime médio."],
                  ["<strong>Eficácia</strong>", "O objetivo foi alcançado?", "A frota esteve disponível quando a missão exigiu.", "Disponibilidade; cumprimento das manutenções obrigatórias."],
                  ["<strong>Efetividade</strong>", "A ação produziu o efeito esperado na sociedade?", "Atendimentos realizados, tempo de resposta de uma viatura.", "Indicadores da política finalística do órgão."],
                  ["<strong>Economicidade</strong>", "O resultado custou o mínimo compatível com qualidade e segurança?", "Custo por veículo disponível, ao longo do ciclo de vida.", "TCO; razão entre gasto acumulado e valor do bem; erro de orçamento."]],
                 "tab pequena", "Quadro 21.1 – Eficiência, eficácia, efetividade e economicidade"))
    h.append("<h3>21.2 Onde cada algoritmo entra no ciclo da política pública</h3><p>A gestão de frota pode ser lida como um ciclo: diagnosticar, planejar o orçamento, executar, controlar e avaliar. "
             "Cada etapa tem uma pergunta de gestão e técnicas que a apoiam.</p>")
    h.append(tab(["Etapa do ciclo", "Pergunta de gestão", "Técnicas (IDs do Capítulo 20)", "Saída para a decisão"],
                 [["Diagnóstico", "Como está a frota e a despesa?", "Estatística descritiva e testes (A22); regra de antieconomicidade (A20)", "Perfil de custo, concentração, lista de veículos para análise."],
                  ["Planejamento do orçamento", "Quanto vai custar o próximo exercício?", "ETS e SARIMA (A10); Prophet (A09); regressão de custo (A04, A06)", "Proposta de LOA e PCA com faixa de incerteza."],
                  ["Execução", "Que veículos entram em preventiva neste mês?", "Classificador de risco (A02, A03); MILP (A11, A12, A13)", "Plano de intervenções sob orçamento e capacidade."],
                  ["Controle", "Que ordens merecem conferência antes do pagamento?", "Isolation Forest (A01); Louvain (A14, A15)", "Lista de casos e de oficinas para priorizar a fiscalização."],
                  ["Avaliação e prestação de contas", "A decisão pode ser explicada e contestada?", "SHAP (A07); LIME (A08); trilha de auditoria (A23)", "Justificativa por caso e registro da decisão."],
                  ["Proteção de dados", "Os dados pessoais foram protegidos?", "Presidio (A16); HMAC (A17); WAF (A18)", "Base pseudonimizada e plataforma protegida."]],
                 "tab pequena", "Quadro 21.2 – Ciclo da política de frota e técnicas de apoio"))
    h.append("<h3>21.3 Marco normativo e como o livro se relaciona com ele</h3>"
             "<p>O quadro resume as normas que sustentam a discussão. A coluna <em>Conferência</em> informa o que foi verificado em fonte pública na elaboração deste livro (03/12/2026) e o que deve ser conferido "
             "no texto oficial antes de qualquer uso formal. O resumo de cada norma é uma paráfrase do livro.</p>")
    ok, cf = "verificado em fonte pública (03/12/2026)", "citado pelo projeto; texto não reconsultado nesta edição"
    h.append(tab(["Norma", "O que estabelece (resumo)", "Relação com o livro", "Conferência"],
                 [["Constituição Federal, art. 37, caput", "Princípios da administração pública, entre eles a eficiência.", "Fundamento da exigência de resultado e de bom uso do recurso.", cf],
                  ["Constituição Federal, art. 70", "A fiscalização da despesa observa legalidade, legitimidade e economicidade.", "Economicidade como critério de controle da despesa de manutenção.", ok],
                  ["Constituição Federal, art. 75", "O modelo federal de fiscalização dos Tribunais de Contas se aplica aos Estados (entendimento do STF).", "Autoriza ler a economicidade como critério também para o controle estadual.", ok],
                  ["Lei nº 14.133/2021, art. 5º", "Lista os princípios da contratação pública, entre eles planejamento, motivação, transparência e economicidade.", "Planejamento e motivação sustentam a previsão, a explicação e o registro das decisões.", ok],
                  ["Lei nº 14.133/2021, art. 11, I e parágrafo único", "Resultado mais vantajoso, inclusive quanto ao ciclo de vida do objeto; governança das contratações com gestão de riscos e controles internos.", "Base legal do custo total de propriedade e da governança dos sistemas de apoio à decisão.", ok],
                  ["Lei nº 14.133/2021, arts. 12, VII e 18", "Plano de contratações anual e fase preparatória compatível com ele.", "Base do uso de previsão de gasto para propor o PCA e a LOA.", ok],
                  ["Lei Complementar nº 101/2000 (LRF)", "Gestão fiscal planejada e transparente.", "Orçamento como restrição do MILP; previsão de gasto.", cf],
                  ["Lei nº 13.709/2018 (LGPD), art. 20", "Direito de solicitar a revisão de decisões tomadas unicamente com base em tratamento automatizado de dados pessoais.", "O desenho mantém decisão humana: nenhum resultado é decisão automatizada.", ok],
                  ["Lei nº 13.709/2018 (LGPD), art. 6º", "Princípios do tratamento: finalidade, necessidade, transparência, segurança, não discriminação, responsabilização.", "Pseudonimização, minimização e trilha de auditoria.", cf],
                  ["Santa Catarina: Decretos nº 311/2011 e nº 577/2016", "Sistema de gerenciamento de veículos e equipamentos na administração estadual.", "Contexto institucional do estudo de caso.", cf],
                  ["Santa Catarina: LOA 2026 (Lei nº 19.683/2026) e PCA-E 2026", "Orçamento e plano de contratações do Estado.", "Base do experimento de planejamento (Capítulo 12).", "arquivos do projeto consultados (leis_e_normativas/ e docs/)"],
                  ["Referência comparativa: Decreto MG nº 47.539/2018 e guia GFI da Seplag-MG", "Gestão de frota por indicadores; avaliação de manutenção quando a soma dos últimos 12 meses ultrapassa 40% do valor venal.", "Fonte do critério de antieconomicidade usado como referência (seção 21.5).", "guia (24 páginas) lido do arquivo do projeto; decreto não reconsultado"]],
                 "tab pequena", "Quadro 21.3 – Marco normativo"))
    h.append('<div class="alerta"><h4>Atenção à origem do critério de 40%</h4><p>O guia de indicadores de frota usado como referência neste projeto (arquivo <code>gfi_cartilha_abr26.pdf</code>) é da Secretaria de Estado de Planejamento e Gestão de <strong>Minas Gerais</strong> (Seplag-MG) '
             "e cita o Decreto estadual mineiro nº 47.539/2018. Os documentos do projeto o descrevem como cartilha da SEA/SC e ligam o limite de 40% ao art. 5º do decreto. No guia, o art. 5º trata da política de indicadores; "
             "a nota de verificação do projeto (18/11/2026) localiza a regra do 40% no art. 44. Em consequência, o critério é aqui uma <strong>referência comparativa de outro ente federativo</strong>, e não norma de Santa Catarina. "
             "Se o Estado adotou regra equivalente, ela deve ser identificada e citada no lugar. Veja o Apêndice D.</p></div>")
    h.append("<h3>21.4 Economicidade medida: indicadores do estudo de caso</h3><p>Nenhum indicador isolado mede economicidade. O quadro reúne os que o projeto calculou, o que cada um mede e o que ele não mede.</p>")
    ind_txt = f"{ind34['valor_fmt']}" if ind34 else "—"
    h.append(tab(["Indicador", "Como se calcula", "Valor no estudo de caso", "O que mede e o que não mede"],
                 [["Orçado × aprovado", "Valor orçado pelas oficinas menos valor aprovado.", f"{brl(f['total_orcado_bruto_itens'])} − {brl(f['total_aprovado_bruto_itens'])} = {brl(f['total_glosas_fiscalizacao'])} ({num(f['taxa_glosa_percentual'], 1)}% do orçado)",
                   "Mede a distância entre a cotação e o pago, que inclui glosas e correções. Não separa o que era sobrepreço do que era item indevido."],
                  ["Mix de manutenção", "Itens preventivos ÷ itens corretivos, pelo código do serviço.", "10,8% preventivos e 77,1% corretivos (9,3% sem código).", "Mede a maturidade preventiva. Não diz se mais preventiva reduz o custo total."],
                  ["Razão gasto acumulado ÷ valor de referência", "Gasto aprovado acumulado ÷ valor contábil (ou de entrada) do veículo; marca ≥ 0,40.", ind_txt,
                   "Aponta veículos para análise de desfazimento. O cálculo usa todo o período e valor contábil, e não 12 meses e valor venal; é triagem."],
                  ["Erro da previsão orçamentária", "Erro médio absoluto no total, em dois testes retrospectivos.", f"{num(sarima * 100)}% (SARIMA em escala logarítmica).", "Mede a confiabilidade da proposta de orçamento. Não mede se o orçamento foi bem gasto."],
                  ["Economia contrafactual do MILP", "Custo da prática reconstruída menos custo do MILP, na instância S0.", f"{brl(milp['economia_prescritiva_brl'])} ({num(milp['economia_pct'])}%); frente à heurística, {brl(milp['economia_vs_heuristica_brl'])}.",
                   "Mede o efeito da política sob parâmetros simulados. Não é economia realizada."]],
                 "tab pequena", "Quadro 21.4 – Indicadores de economicidade e seus limites",
                 "dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.json; resultados_modelagem/indicadores_gfi_consolidados.json; resultados_loa_pca_2026/resultado_experimento.json; dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json."))
    h.append("""<h3>21.5 Exemplo trabalhado: triagem de antieconomicidade</h3>
<p>Um veículo é antieconômico quando manter custa tanto quanto uma parte relevante do que ele vale. O exemplo mostra como o algoritmo mais simples do inventário (A20) se liga à política pública.</p>
<ol>
<li><strong>Calcular</strong> a razão entre o gasto aprovado acumulado e o valor de referência do veículo.</li>
<li><strong>Marcar</strong> os veículos com razão de 0,40 ou mais. No estudo de caso, são <strong>""" + (ind34["valor_fmt"] if ind34 else "—") + """</strong>.</li>
<li><strong>Conferir</strong> o cadastro: valor venal, veículo locado, duplicidade de ordens e valores inferiores a R$ 1,00, que o guia exclui do cálculo.</li>
<li><strong>Decidir</strong> com motivação: manter com justificativa, recuperar ou propor o desfazimento por leilão, que segue as regras de alienação da Lei nº 14.133/2021.</li>
<li><strong>Registrar</strong> a decisão e o critério, para que o controle possa reproduzir o caminho.</li>
</ol>
<p>A técnica é uma regra determinística, não uma IA, e é justamente por isso que ela é explicável por inteira. O risco está no critério, e não no cálculo: usar valor contábil em lugar do valor venal, ou todo o período em lugar de 12 meses,
muda a lista. Por isso o livro a trata como <em>triagem</em>, nunca como decisão.</p>
<div class="caso"><h4>Exercício</h4><p>Reescreva a regra para 12 meses e valor venal de mercado. Que dados novos seriam necessários? Que parte da lista de """ + (ind34["valor_fmt"].split(" ")[0] if ind34 else "—") + """ veículos mudaria de natureza?</p></div>""")
    h.append("<h3>21.6 Matriz: da técnica à política pública e à economicidade</h3><p>O quadro é o resumo operacional do capítulo. Para cada técnica, liga a decisão pública que ela apoia ao princípio ou à norma, ao indicador e ao limite.</p>")
    h.append(tab(["Técnica (ID)", "Decisão pública apoiada", "Princípio ou norma", "Indicador de economicidade", "Limite e salvaguarda"],
                 [["Isolation Forest (A01)", "Que ordens de serviço conferir antes de pagar.", "Controle da despesa (CF art. 70); motivação (Lei 14.133, art. 5º).", "Orçado × aprovado; taxa de glosa.", "Anomalia não é irregularidade; conferência humana."],
                  ["Classificador de risco (A02)", "Quais veículos têm maior risco de corretiva no mês seguinte.", "Planejamento (Lei 14.133, art. 5º e 18).", "Mix preventiva/corretiva; indisponibilidade.", "Calibração e validação temporal; decisão humana."],
                  ["Regressão de custo (A04, A06)", "Quanto orçar por veículo e por órgão.", "Planejamento; LRF; PCA (Lei 14.133, art. 12, VII).", "Erro da previsão orçamentária.", "Faixas de custo; erro maior nos custos altos."],
                  ["ETS e SARIMA (A10); Prophet (A09)", "Proposta de LOA e de PCA para a manutenção.", "Planejamento e transparência (LRF; Lei 14.133).", "Erro médio absoluto no total.", "Escolha pelo erro fora da amostra; leitura como faixa."],
                  ["MILP (A11)", "Que preventivas executar sob o orçamento e a capacidade das oficinas.", "Resultado mais vantajoso no ciclo de vida (Lei 14.133, art. 11, I).", "Custo esperado; economia contrafactual.", "Obrigatórias como restrição; parâmetros simulados; não é economia realizada."],
                  ["SHAP e LIME (A07, A08)", "Por que o sistema recomendou algo em um caso.", "Motivação e transparência (Lei 14.133, art. 5º); LGPD art. 6º.", "Tempo e custo de revisão do caso.", "Fidelidade e estabilidade medidas; LIME com baixa fidelidade (H4)."],
                  ["Louvain e redes nulas (A14, A15)", "Que oficinas e comunidades priorizar na fiscalização.", "Prevenção de sobrepreço e superfaturamento (Lei 14.133, art. 11, III).", "Concentração (HHI); glosa por comunidade.", "Comunidade não é conluio; pseudonimização."],
                  ["Regra de antieconomicidade (A20)", "Que veículos analisar para desfazimento.", "Economicidade (CF art. 70); alienação por leilão (Lei 14.133).", "Razão gasto ÷ valor de referência.", "Critério comparativo de outro ente; triagem."],
                  ["Presidio, HMAC e AES-GCM (A16, A17, A23)", "Como usar os dados sem expor pessoas.", "LGPD art. 6º; segurança e prevenção.", "Incidentes e acessos auditados.", "Falso negativo da anonimização; segredo local."]],
                 "tab pequena", "Quadro 21.5 – Matriz técnica, política pública e economicidade"))
    h.append(dois_eixos_html())
    h.append("""<h3>21.7 Riscos de política pública no uso de IA</h3>
<ul>
<li><strong>Economicidade aparente.</strong> Cortar manutenção reduz o gasto do mês e aumenta o risco e o custo do trimestre. A restrição de obrigatórias e o horizonte de 36 meses existem para evitar essa leitura.</li>
<li><strong>Decisão automatizada.</strong> Quando uma saída de modelo afeta uma pessoa, a LGPD (art. 20) garante a revisão. O projeto evita o problema pelo desenho: toda saída é apoio a uma decisão humana, registrada e explicável.</li>
<li><strong>Efeito sobre fornecedores.</strong> A priorização de fiscalização pode pesar mais sobre oficinas pequenas ou de menos dados. É necessário estratificar e revisar o critério.</li>
<li><strong>Captura pelo indicador.</strong> Um indicador usado como meta tende a ser otimizado em si mesmo. Convém acompanhar um conjunto de indicadores e a qualidade do registro, e não um número só.</li>
<li><strong>Falso conforto técnico.</strong> Um resultado simulado ou preliminar apresentado sem o rótulo adequado vira argumento de política. Todo resultado contrafactual deste livro é rotulado.</li>
<li><strong>Transferência indevida de critérios.</strong> Regras de outro ente ou de outro setor (por exemplo, o limite de 40% mineiro) exigem validação local antes de virarem norma.</li>
</ul>
<h3>21.8 Roteiro do gestor: do sinal à decisão motivada</h3>
<ol>
<li><strong>Sinal:</strong> o sistema aponta um caso (anomalia, risco alto, veículo antieconômico, oficina concentrada).</li>
<li><strong>Verificação dos dados:</strong> o registro é confiável? Há duplicidade, hodômetro inconsistente ou valor faltante?</li>
<li><strong>Explicação:</strong> que atributos pesaram? A explicação tem fidelidade medida?</li>
<li><strong>Contraponto:</strong> que alternativa existe e quanto custa no ciclo de vida?</li>
<li><strong>Decisão humana motivada:</strong> quem decide, com que fundamento, e que norma se aplica?</li>
<li><strong>Registro e avaliação:</strong> a decisão e o critério ficam guardados; depois de um período, compara-se o resultado com o esperado.</li>
</ol>
<h3>Fontes consultadas para as normas</h3>
<p class="fonte">Constituição Federal, arts. 70 e 75, e Lei nº 14.133/2021, arts. 5º, 11, 12 e 18, e Lei nº 13.709/2018, art. 20: texto conferido em consulta a fontes públicas em 03/12/2026 (por exemplo, o portal do Planalto, o Governo Digital do gov.br e portais jurídicos). Para citar em trabalho formal, usar a versão oficial do Planalto.</p>""")
    return "".join(h)


def _num_milp():
    m = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")["confronto_inercial"]
    return m


def tese_html() -> str:
    """Caixa de abertura do prefácio: a tese do livro, com números lidos dos resultados."""
    m = _num_milp()
    loa = jload("resultados_loa_pca_2026/resultado_experimento.json")
    erro = loa["erro_medio_abs_total"]["SARIMA (log)"]
    return (
        '<div class="caso"><h4>A tese do livro</h4>'
        "<p>A frota pública é um problema de decisão sob restrições: um orçamento fixo, uma rede de oficinas e uma obrigação de prestar contas. "
        "A <strong>analítica prescritiva</strong> responde à pergunta que a descrição e a previsão deixam em aberto: <em>o que fazer, em que ordem e com que justificativa</em>. "
        "Este livro defende que ela serve a dois objetivos ao mesmo tempo, e que o segundo sustenta o primeiro.</p>"
        "<ul><li><strong>Reduzir custo.</strong> Ao escolher, mês a mês, quais veículos recebem manutenção preventiva sob o orçamento e a capacidade das oficinas, e ao orientar a fiscalização para onde há atipicidade. "
        f"No cenário de referência do estudo de caso, a política otimizada custa {num(m['economia_pct'])}% menos que a prática reconstruída ({brl(m['economia_prescritiva_brl'])}). "
        "Essa economia é <em>contrafactual</em>: vale sob parâmetros simulados e não é economia realizada.</li>"
        "<li><strong>Aumentar a governança.</strong> Porque uma recomendação prescritiva precisa ser reproduzível, explicável e registrada: restrições explícitas, critérios fixados antes da execução, "
        "explicação medida por fidelidade e estabilidade, dados pseudonimizados e uma trilha de decisão. A previsão do orçamento do estudo de caso erra, em média, "
        f"{num(erro * 100)}% no total, e esse erro é conhecido e relatado.</li></ul>"
        "<p>O livro não promete que a IA reduz custos por si só. Ele mostra <em>por qual mecanismo</em> cada técnica pode fazê-lo, <em>que evidência</em> o estudo de caso oferece e <em>onde termina</em> o que a evidência permite afirmar.</p></div>")


def dois_eixos_html() -> str:
    m = _num_milp()
    loa = jload("resultados_loa_pca_2026/resultado_experimento.json")
    erro = loa["erro_medio_abs_total"]["SARIMA (log)"]
    ind34 = None
    for bloco in jload("resultados_modelagem/indicadores_gfi_consolidados.json").values():
        if isinstance(bloco, dict) and "IND-34" in bloco:
            ind34 = bloco["IND-34"]
    rob = jload("resultados_robustez_100/resultado_robustez.json")
    ctrl = {d["verificacao"]: d["obtido"] for d in rob["controle_r0"]["detalhe"]}
    auc = num(ctrl["ROC-AUC HistGradientBoosting (etapa 04)"], 4)
    h = ["<h3>21.9 Os dois eixos: reduzir custo e aumentar a governança</h3>"
         "<p>O quadro responde, para cada técnica, a quatro perguntas: por qual <strong>mecanismo</strong> ela pode reduzir custo, como ela <strong>aumenta a governança</strong>, "
         "que <strong>evidência</strong> o estudo de caso oferece e qual é o <strong>limite</strong> do que se pode afirmar.</p>"]
    h.append(tab(["Técnica (ID)", "Mecanismo de redução de custo", "Ganho de governança", "Evidência no estudo de caso", "Limite"],
                 [["Classificador de risco (A02)", "Antecipar a preventiva onde a probabilidade de falha é maior reduz paradas e reparos emergenciais.", "Decisão por probabilidade, com validação temporal e calibração medida.", f"ROC-AUC {auc} na repetição de controle.", "Não mostra redução de custo real; associação, e não causa."],
                  ["Previsão de custo e de gasto (A04, A09, A10)", "Orçamento mais exato evita suplementações e sobras.", "Planejamento transparente (LOA e PCA) com erro conhecido.", f"Erro médio de {num(erro * 100)}% no total anual (SARIMA).", "Extrapolação; ler como faixa."],
                  ["MILP (A11, A12, A13)", "Escolher as intervenções de cada mês sob orçamento e capacidade, com as obrigatórias como restrição.", "Restrições explícitas, plano reprodutível, gap de integralidade e sensibilidade.",
                   f"{brl(m['economia_prescritiva_brl'])} ({num(m['economia_pct'])}%) sobre a prática reconstruída; a heurística gulosa fica a {brl(m['economia_vs_heuristica_brl'])} do ótimo.",
                   "Instância semissintética; economia não realizada; ganho vem sobretudo de decidir por risco e custo."],
                  ["Isolation Forest (A01)", "Concentrar a fiscalização onde há atipicidade pode evitar pagamento indevido (potencial, não medido).", "Triagem com conferência humana e registro do caso.", "662 ordens sinalizadas (0,85%); estabilidade J = 0,8055.", "Não prova irregularidade; sinal fraco sobre glosa."],
                  ["Louvain e concentração (A14, A15)", "Ver a concentração do gasto apoia a negociação e a diversificação da rede credenciada.", "Transparência do mercado de oficinas.", "18 comunidades; modularidade 0,5646.", "Comunidade não é conluio."],
                  ["SHAP e LIME (A07, A08)", "Menos tempo e custo para revisar e contestar uma recomendação.", "Motivação do ato e explicação medida (fidelidade e estabilidade).", "SHAP exato e estável; LIME de baixa fidelidade (H4 não sustentada).", "O LIME não deve sustentar justificativa isolada."],
                  ["Regra de antieconomicidade (A20)", "Evita novos gastos em veículos que já custaram muito frente ao que valem.", "Decisão de desfazimento motivada e reproduzível.", (ind34["valor_fmt"] + " na triagem") if ind34 else "—", "Critério comparativo de outro ente; é triagem."],
                  ["Pseudonimização, anonimização e auditoria (A16, A17, A23)", "Evita o custo de incidentes de dados (não medido).", "Conformidade com a LGPD e trilha de auditoria.", "10 testes automatizados aprovados.", "Faltam testes negativos."]],
                 "tab pequena", "Quadro 21.6 – Custo e governança, técnica por técnica"))
    h.append("<p>A leitura do quadro tem uma consequência prática. As colunas de governança têm evidência própria (testes, medidas de fidelidade, registros), enquanto as de custo dependem de simulação ou de mecanismos plausíveis. "
             "A governança, portanto, é a parte do ganho que já pode ser demonstrada, e é também a condição para que o ganho de custo, quando medido em uso real, seja confiável.</p>"
             "<h4>O que seria preciso para afirmar economia realizada</h4><ol>"
             "<li>Um <strong>piloto</strong> em uma parte da frota, com um grupo de comparação equivalente (por família, idade e órgão).</li>"
             "<li><strong>Indicadores definidos antes</strong>: custo por veículo disponível, mix preventiva/corretiva, indisponibilidade e razão entre orçado e aprovado.</li>"
             "<li><strong>Probabilidades do classificador</strong> alimentando o MILP, com calibração aplicada, no lugar da fórmula da instância de referência.</li>"
             "<li><strong>Período de acompanhamento</strong> suficiente para cobrir a sazonalidade e o fechamento do exercício.</li>"
             "<li><strong>Registro</strong> de cada decisão, para separar o efeito da política do efeito de outras mudanças.</li></ol>")
    return "".join(h)


# ───────────────────────── Quadros de vínculo dos capítulos de método ─────────────────────────
def _box(decisao, norma, indicador, cuidado):
    return ('<div class="politica"><h4>Vínculo com a política pública e a economicidade</h4><ul>'
            f"<li><strong>Decisão pública apoiada:</strong> {decisao}</li><li><strong>Norma ou princípio:</strong> {norma}</li>"
            f"<li><strong>Indicador de economicidade:</strong> {indicador}</li><li><strong>Cuidado:</strong> {cuidado} <em>(Capítulos 20 e 21.)</em></li></ul></div>")


VINCULOS = {
    "c02": _box("Comprar, alugar ou desfazer um veículo.", "Resultado mais vantajoso no ciclo de vida do objeto (Lei nº 14.133/2021, art. 11, I).", "Custo total de propriedade no horizonte da decisão.",
                "Comparar horizontes diferentes ou omitir a indisponibilidade distorce a conclusão."),
    "c03": _box("Quanto e quando investir em manutenção preventiva e como controlar a despesa da rede credenciada.", "Planejamento e motivação (Lei nº 14.133/2021, art. 5º); controle da despesa (Constituição, art. 70).", "Mix preventiva/corretiva; diferença entre orçado e aprovado.",
                "Mais preventiva não reduz o custo por si só; o efeito deve ser medido."),
    "c04": _box("Quais abastecimentos conferir e como orçar o combustível.", "Controle da despesa e transparência (Constituição, art. 70; LRF).", "Preço médio por litro frente à referência; consumo por veículo.",
                "Regras e detectores sinalizam casos; a conclusão exige conferência."),
    "c08": _box("Onde concentrar a auditoria e como resumir o custo.", "Controle e motivação dos atos (Lei nº 14.133/2021, art. 5º).", "Concentração do gasto (Pareto); mediana e percentis do custo.",
                "Média e desvio-padrão enganam em custos de cauda pesada."),
    "c09": _box("Que ordens de serviço ou abastecimentos conferir antes de pagar.", "Controle da despesa (Constituição, art. 70) e prevenção de sobrepreço e superfaturamento (Lei nº 14.133/2021, art. 11, III).", "Valor orçado e aprovado nas ordens sinalizadas; taxa de glosa.",
                "Anomalia não é irregularidade; a conclusão depende de processo com contraditório."),
    "c10": _box("Quais veículos têm maior risco de corretiva no mês seguinte.", "Planejamento (Lei nº 14.133/2021, arts. 5º e 18).", "Mix preventiva/corretiva; indisponibilidade evitada.",
                "O pipeline mede a calibração, mas não a corrige; a decisão é humana."),
    "c11": _box("Quanto orçar por veículo, família e órgão.", "Planejamento e LRF; PCA (Lei nº 14.133/2021, art. 12, VII).", "Erro da previsão de custo; cobertura das faixas quantílicas.",
                "O modelo comprime a variação dos custos; usar faixas, e não um valor único."),
    "c12": _box("Qual valor propor à LOA e ao PCA para a manutenção.", "Planejamento e transparência (LRF; Lei nº 14.133/2021, arts. 12, VII e 18).", "Erro médio absoluto no total (SARIMA: ver Capítulo 21).",
                "Projeções além do observado são ordem de grandeza."),
    "c13": _box("Como justificar uma recomendação perante o gestor e o controle.", "Motivação e transparência (Lei nº 14.133/2021, art. 5º); LGPD, art. 6º.", "Tempo e custo de revisão de cada caso.",
                "Explicação sem fidelidade medida dá falsa confiança."),
    "c14": _box("Que intervenções preventivas executar sob o orçamento e a capacidade das oficinas.", "Resultado mais vantajoso no ciclo de vida (Lei nº 14.133/2021, art. 11, I); LRF.", "Custo esperado; economia contrafactual frente à prática reconstruída.",
                "Na instância S0, as probabilidades vêm de fórmula, e não do classificador; a economia não é realizada."),
    "c15": _box("Que oficinas e comunidades priorizar na fiscalização.", "Controle da despesa e prevenção de sobrepreço (Lei nº 14.133/2021, art. 11, III); LGPD, art. 6º.", "Concentração do gasto (HHI); glosa por comunidade.",
                "Comunidade não é conluio; pseudonimizar antes de analisar."),
}

CAP_C = [
    dict(id="c20", parte="VII", titulo="Inventário de IA e algoritmos", figs=r"^$", html=inventario_html,
         scripts=["src/", "dissertacao_frotas/src/", "docs/registro_uso_ia/resumo_uso_ia.md", "scripts/uso_etico_ia.py"],
         perguntas=["Que técnicas do projeto são IA, no sentido adotado, e quais são otimização, estatística ou regras?",
                    "Por que o MILP não é aprendizado de máquina e por que isso importa para a regulação?",
                    "Que lacuna separa a previsão de risco da prescrição na instância S0?"]),
    dict(id="c21", parte="VII", titulo="Política pública e economicidade", figs=r"orcado_vs_aprovado|tco|locacao|pca|loa|patrimonio_liquido|glosas|pareto", html=politica_html,
         scripts=["src/indicadores_gfi.py", "scripts/planejamento_loa_pca_2026.py", "dissertacao_frotas/src/08_otimizacao_milp.py", "Documentos/gfi_cartilha_abr26.pdf"],
         perguntas=["Que diferença há entre eficiência, eficácia, efetividade e economicidade?",
                    "Por que o limite de 40% é uma referência comparativa e não uma norma catarinense?",
                    "Que cuidado separa economicidade de simples redução de gasto?"]),
]


EIXO_BOX = {"c02": "Custo", "c03": "Custo e governança", "c04": "Governança e custo", "c08": "Governança", "c09": "Governança e custo", "c10": "Custo e governança",
            "c11": "Custo", "c12": "Custo e governança", "c13": "Governança", "c14": "Custo, com governança", "c15": "Governança e custo"}
VINCULOS = {k: v.replace("<li><strong>Decisão pública apoiada:", f"<li><strong>Eixo do livro:</strong> {EIXO_BOX.get(k, '—')}</li><li><strong>Decisão pública apoiada:", 1) for k, v in VINCULOS.items()}
