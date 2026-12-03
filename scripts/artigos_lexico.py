# -*- coding: utf-8 -*-
"""Léxicos para classificar os artigos do acervo por eixo temático, método, domínio e desenho de estudo.
A classificação é automática (contagem de termos em título, resumo e corpo) e serve para organizar e priorizar a leitura."""

EIXOS = [
    ("04_Manutencao_Confiabilidade_e_Frotas", "Manutenção, confiabilidade e frotas",
     "Artigos sobre manutenção preventiva, preditiva e prescritiva, confiabilidade, vida útil remanescente, frotas e transporte. Núcleo do problema de gestão estudado."),
    ("03_Analitica_Prescritiva_e_Otimizacao", "Analítica prescritiva e otimização",
     "Programação matemática, otimização, escalonamento e apoio à decisão. Base do modelo MILP e da hipótese H3."),
    ("07_Anomalias_Fraude_e_Auditoria", "Anomalias, fraude e auditoria",
     "Detecção de outliers, fraude e irregularidades. Base do uso do Isolation Forest como triagem de auditoria."),
    ("08_Grafos_e_Redes_Complexas", "Grafos e redes complexas",
     "Grafos, comunidades, centralidade e grafos de conhecimento. Base da análise veículo–oficina."),
    ("09_Series_Temporais_e_Previsao", "Séries temporais e previsão",
     "Previsão de séries, sazonalidade e modelos como ARIMA, Prophet e LSTM. Base da projeção orçamentária."),
    ("06_Setor_Publico_e_Governo_Digital", "Setor público e governo digital",
     "Uso de dados e IA na administração pública, compras e políticas. Contexto institucional da pesquisa."),
    ("05_Governanca_Etica_e_Privacidade_de_IA", "Governança, ética e privacidade de IA",
     "Governança de dados e de IA, privacidade (LGPD e GDPR), equidade e responsabilização. Base do uso ético da IA."),
    ("02_Explicabilidade_XAI", "Explicabilidade (XAI)",
     "SHAP, LIME, interpretabilidade e avaliação de explicações. Base da hipótese H4."),
    ("01_Aprendizado_de_Maquina_e_Analitica_Preditiva", "Aprendizado de máquina e analítica preditiva",
     "Classificação, regressão, ensembles e avaliação de modelos preditivos. Base das hipóteses H1 e H2."),
    ("10_Metodologia_e_Revisoes_de_Literatura", "Metodologia e revisões de literatura",
     "Revisões sistemáticas, mapeamentos e métodos de pesquisa. Base do método SSF e do PRISMA."),
    ("11_Outros_e_Texto_Nao_Extraivel", "Outros e texto não extraível",
     "Arquivos sem texto legível (por exemplo, páginas de acesso negado) ou fora dos eixos do projeto."),
]
PRIORIDADE = ["04", "03", "07", "08", "09", "06", "05", "02", "01", "10"]  # em caso de empate, vence o eixo mais específico

TERMOS = {
    "01": ["machine learning", "deep learning", "neural network", "random forest", "gradient boosting", "xgboost", "lightgbm", "support vector",
           "classifier", "classification", "predictive model", "prediction", "regression", "supervised", "cross-validation", "decision tree",
           "ensemble", "feature engineering", "overfitting", "aprendizado de máquina", "classificação", "regressão"],
    "02": ["explainab", "interpretab", r"re:\bshap\b", r"re:\blime\b(?! ?stone)", "shapley", "saliency", "counterfactual", "feature importance", "grad-cam", "post-hoc",
           "black box", "black-box", r"re:\bxai\b", "explicabilidade", "interpretabilidade"],
    "03": ["prescriptive", "optimization", "optimisation", "milp", "integer programming", "linear programming", "decision support",
           "scheduling", "resource allocation", "operations research", "heuristic", "otimização", "prescritiv"],
    "04": ["maintenance", "fleet", "reliability", "prognostic", "remaining useful life", "predictive maintenance", "condition-based",
           "fault diagnosis", "manutenção", "frota", "confiabilidade"],
    "05": ["governance", "ethic", "privacy", "gdpr", "lgpd", "accountab", "fairness", "bias", "regulat", "compliance", "responsible ai",
           "trustworth", "governança", "privacidade", "ética"],
    "06": ["public sector", "government", "public administration", "e-government", "municipal", "public procurement", "civil service",
           "smart city", "public policy", "administração pública", "setor público", "governo"],
    "07": ["anomaly detection", "outlier", "fraud", "isolation forest", "intrusion", "irregularit", "abnormal", "anomalia", "fraude", "auditoria"],
    "08": [r"re:\bgraphs?\b", "network analysis", "community detection", "louvain", "centrality", "complex network",
           "grafo", "rede complexa"],
    "09": ["time series", "time-series", "forecast", r"re:\barima\b", r"re:\bprophet\b", "seasonal", "séries temporais", "previsão"],
    "10": ["systematic review", "literature review", "prisma", "scoping review", "meta-analysis", "mapping study", "bibliometric",
           "research method", "revisão sistemática", "revisão de literatura"],
}

METODOS = {
    "Random Forest": r"random forest", "Gradient Boosting / XGBoost / LightGBM": r"gradient boost|xgboost|lightgbm|catboost",
    "Redes neurais / aprendizado profundo": r"neural network|deep learning|\bcnn\b|\blstm\b|transformer",
    "SVM": r"support vector|\bsvm\b|\bsvr\b", "Regressão linear / logística": r"logistic regression|linear regression",
    "Árvores de decisão": r"decision tree", "SHAP": r"\bshap\b|shapley", "LIME": r"\blime\b(?! ?stone)",
    "Importância por permutação": r"permutation importance", "Contrafactuais": r"counterfactual",
    "Grad-CAM / saliência": r"grad-?cam|saliency", "Isolation Forest / detecção de outliers": r"isolation forest|outlier detection|anomaly detection",
    "Otimização (MILP / programação matemática)": r"\bmilp\b|integer programming|linear programming|mixed[- ]integer",
    "Algoritmos genéticos / metaheurísticas": r"genetic algorithm|metaheuristic|particle swarm|simulated annealing",
    "Aprendizado por reforço": r"reinforcement learning", "Séries temporais (ARIMA / Prophet)": r"\barima\b|\bprophet\b|exponential smoothing",
    "Grafos / comunidades": r"\bgraphs?\b|louvain|community detection|complex network", "Mineração de processos": r"process mining",
    "Bootstrap / reamostragem": r"bootstrap|resampling", "Validação cruzada": r"cross[- ]validation|k-fold",
    "Testes estatísticos não paramétricos": r"wilcoxon|mann-whitney|kruskal", "Revisão sistemática (PRISMA / SSF)": r"prisma|systematic (literature )?review|snowballing",
    "Estudo com usuários / entrevistas": r"user study|interview|questionnaire|focus group|participants",
    "Estudo de caso": r"case study", "Simulação": r"\bsimulation\b|monte carlo",
    "Aprendizado federado / privacidade diferencial": r"federated learning|differential privacy",
}

DOMINIOS = {
    "Saúde": r"health|clinical|patient|medical|disease|hospital|diagnos", "Finanças e crédito": r"financ|credit|bank|loan|insurance|fintech",
    "Cibersegurança": r"cyber|intrusion|malware|security threat", "Setor público": r"public sector|government|public administration|municipal",
    "Manutenção e indústria": r"maintenance|manufactur|industr|fleet|vehicle|machinery", "Educação": r"education|student|university|learning analytics",
    "Energia e infraestrutura": r"energy|power grid|infrastructure|bridge|building", "Agricultura e meio ambiente": r"agricult|climate|environment|forest",
    "Direito e regulação": r"legal|law |regulation|court|judicial",
}

DESENHOS = {
    "Revisão / mapeamento da literatura": r"systematic review|literature review|scoping review|mapping study|survey of|a survey|state[- ]of[- ]the[- ]art review|bibliometric",
    "Estudo experimental com dados": r"experiment|dataset|benchmark|we train|trained on|accuracy|auc|f1[- ]score",
    "Proposta de framework ou arquitetura": r"framework|architecture|we propose|proposed (approach|method|model)",
    "Estudo de caso": r"case study", "Estudo conceitual / ensaio": r"conceptual|position paper|perspective|viewpoint|we argue",
    "Pesquisa com usuários": r"user study|interview|questionnaire|survey respondents|participants",
}

CONEXOES = {
    "04": "Ligação direta com o problema: apoia a discussão sobre estratégias de manutenção, confiabilidade e custo (Capítulos 2 e 3 do livro; hipóteses H1 a H3).",
    "03": "Apoia a formulação do MILP e a discussão de decisão sob restrições (Capítulo 14 do livro; hipótese H3).",
    "07": "Apoia o uso de detecção de anomalias como triagem de auditoria e a cautela de não tratar anomalia como irregularidade (Capítulo 9 do livro).",
    "08": "Apoia a análise de grafos veículo–oficina, comunidades e concentração (Capítulo 15 do livro).",
    "09": "Apoia a previsão de séries e a projeção orçamentária (Capítulo 12 do livro).",
    "06": "Situa o trabalho no contexto de dados e IA na administração pública, governança e compras (Capítulos 5 e 19 do livro).",
    "05": "Apoia a seção de uso ético da IA, a pseudonimização e a prestação de contas (Capítulo 5 do livro e seção de ética da qualificação).",
    "02": "Apoia a avaliação de explicações com SHAP e LIME, fidelidade e estabilidade (Capítulo 13 do livro; hipótese H4).",
    "01": "Apoia a escolha e a avaliação dos modelos preditivos e a calibração (Capítulos 10 e 11 do livro; hipóteses H1 e H2).",
    "10": "Apoia o método de revisão e o relato de resultados (Capítulos 7 e 19 do livro; método SSF e PRISMA).",
}
