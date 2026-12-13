#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera "relatorios/principais/livro de frotas.pdf": Gestão de Frotas em Tempos de Inteligência Artificial – analítica prescritiva para reduzir custos e fortalecer a governança, com estudo de caso em Santa Catarina.

Todos os números de tabelas são lidos dos arquivos de resultado no momento da execução.
Texto autoral: livro_cap_a.py, livro_cap_b.py e livro_conteudo.py.

Uso: .venv/bin/python scripts/gerar_livro_gestao_frotas.py
"""
from __future__ import annotations
import ast
import csv
import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import docx
import markdown
import weasyprint
from PIL import Image

import uso_etico_ia
from livro_cap_a import CAPITULOS_A
from livro_cap_b import CAPITULOS_B
from livro_cap_c import CAP_C, VINCULOS, tese_html
from livro_cap_d import CAP_D
from livro_conteudo import (ERRATA, ESTAT_EXPLICA, GLOSSARIO, REFS_METODO,
                            TESTES_NEO4J, TESTES_PYTEST)

SAIDA = ROOT / "relatorios/principais/livro de frotas.pdf"
LOGS = ROOT / "logs_livro"
CACHE = LOGS / "img_cache"
CHARTS = ROOT / "charts"
e = html.escape


# ───────────────────────── utilidades ─────────────────────────
def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(x, d=2):
    return "R$ " + num(x, d)


def sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def jload(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def tabela(cab, linhas, classe="tab", legenda=None, fonte=None):
    h = [f'<div class="tabwrap">']
    if legenda:
        h.append(f'<p class="cap">{legenda}</p>')
    h.append(f'<table class="{classe}"><tr>' + "".join(f"<th>{c}</th>" for c in cab) + "</tr>")
    for l in linhas:
        h.append("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>")
    h.append("</table>")
    if fonte:
        h.append(f'<p class="fonte">Fonte: {fonte}</p>')
    h.append("</div>")
    return "".join(h)


def imagem(nome_arquivo: Path, largura=1700) -> str:
    """Reduz a imagem e devolve uma URI de arquivo (cache em JPEG)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / (nome_arquivo.stem + ".jpg")
    if not dest.exists():
        im = Image.open(nome_arquivo)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            fundo = Image.new("RGB", im.size, "white")
            fundo.paste(im, mask=im.split()[-1])
            im = fundo
        else:
            im = im.convert("RGB")
        if im.width > largura:
            im = im.resize((largura, int(im.height * largura / im.width)), Image.LANCZOS)
        im.save(dest, "JPEG", quality=86)
    return dest.resolve().as_uri()


# ───────────────────────── dados do projeto ─────────────────────────
def carregar_figuras():
    t = (HERE / "compilar_dissertacao_mestrado_completa.py").read_text(encoding="utf-8")
    pad = re.compile(r'^\s*(\d{1,3}): \("(fig[^"]+\.png)", "([^"]*)", "([^"]*)"\)', re.M)
    return {int(n): dict(arquivo=a, titulo=ti, desc=de) for n, a, ti, de in pad.findall(t)}


def carregar_catalogo():
    from catalogo_explicacoes_detalhadas_97 import CATALOGO_DETALHADO_97
    return CATALOGO_DETALHADO_97


EXCLUIR_SCRIPTS = ("catalogo_explicacoes", "compilar_dissertacao_mestrado", "gerar_dicionario_dados", "livro_", "gerar_livro")


def mapa_scripts(figs):
    fontes = [p for d in ("scripts", "src", "dissertacao_frotas/src") for p in (ROOT / d).rglob("*.py")
              if not any(x in p.name for x in EXCLUIR_SCRIPTS) and "__pycache__" not in str(p)]
    textos = {p: p.read_text(encoding="utf-8", errors="ignore") for p in fontes}
    out = {}
    for n, f in figs.items():
        stem = Path(f["arquivo"]).stem
        out[n] = [str(p.relative_to(ROOT)) for p, t in textos.items() if stem in t][:3]
    return out


def ler_referencias_pbs():
    art = ROOT / "Metodologia de Pesquisa" / "artigo_pbs_prescritiva_xai_governanca.docx"
    d = docx.Document(str(art))
    refs, dentro = {}, False
    for p in d.paragraphs:
        t = p.text.strip()
        if p.style.name.startswith("Heading") and t.startswith("Refer"):
            dentro = True
            continue
        if dentro and t.startswith("["):
            m = re.match(r"\[(\d+)\]\s*(.*)", t, re.S)
            if m:
                refs[int(m.group(1))] = m.group(2)
        if dentro and p.style.name.startswith("Heading") and not t.startswith("Refer"):
            break
    return refs


def ler_bib():
    t = (ROOT / "referencias" / "Base de Dados Mestrado.bib").read_text(encoding="utf-8", errors="ignore")
    itens = []
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", t, re.S):
        corpo = m.group(2)

        def campo(nome):
            mm = re.search(rf"\b{nome}\s*=\s*\{{(.*?)\}},?\s*\n", corpo, re.S | re.I)
            return " ".join(mm.group(1).split()) if mm else ""
        itens.append((campo("author"), campo("year"), campo("title"), campo("journal") or campo("booktitle")))
    itens.sort(key=lambda x: sem_acento(x[0]))
    return itens


# ───────────────────────── tabelas de resultados ─────────────────────────
def tabela_hipoteses():
    linhas = []
    for l in (ROOT / "docs/hipoteses/resumo_hipoteses.md").read_text(encoding="utf-8").splitlines():
        if l.startswith("|") and not l.startswith("|---") and not l.startswith("|  |"):
            linhas.append([c.strip() for c in l.strip("|").split("|")])
    cab = ["", "Hipótese", "Critério do anteprojeto", "Atende", "Limiar pré-registrado", "Atende", "Decisão"]
    return tabela(cab, linhas, "tab pequena", "Quadro – decisão sobre as hipóteses",
                  "docs/hipoteses/resumo_hipoteses.md (gerado por scripts/gerar_blocos_hipoteses.py).")


def tabela_if():
    with open(ROOT / "dissertacao_frotas/resultados/tabelas/estabilidade_isolation_forest_sementes.csv", encoding="utf-8") as f:
        r = list(csv.DictReader(f, delimiter=";"))
    linhas = [[num(float(x["contaminacao_pct"]), 2) + "%", num(int(x["anomalias_detectadas"]), 0), num(float(x["jaccard_medio_sementes"]), 4),
               "sim" if x["estabilidade_certificada"] == "True" else "não"] for x in r]
    return tabela(["Contaminação", "Ordens sinalizadas", "Jaccard médio entre sementes", "Estável (J ≥ 0,80)"], linhas, "tab",
                  "Quadro – Isolation Forest em 77.867 ordens: contaminação, sinalizações e estabilidade",
                  "dissertacao_frotas/resultados/tabelas/estabilidade_isolation_forest_sementes.csv (17/11/2026).")


def tabela_classificacao():
    det = {d["verificacao"]: d["obtido"] for d in jload("resultados_robustez_100/resultado_robustez.json")["controle_r0"]["detalhe"]}
    modelos = [("HistGradientBoosting", "Gradient Boosting (histograma)"), ("RandomForest", "Random Forest"),
               ("ExtraTrees", "Extra Trees"), ("DecisionTree", "Árvore de decisão"), ("LogisticRegression", "Regressão logística")]
    linhas = [[nome, num(det[f"ROC-AUC {k} (etapa 04)"], 4), num(det[f"F1 {k} (etapa 04)"], 4), num(det[f"ECE {k} (etapa 04)"], 4)]
              for k, nome in modelos]
    return tabela(["Modelo", "ROC-AUC", "F1", "ECE"], linhas, "tab",
                  "Quadro – classificação do risco de corretiva no mês seguinte (repetição de controle)",
                  "resultados_robustez_100/resultado_robustez.json (controle_r0).")


def tabela_projecao():
    d = jload("resultados_loa_pca_2026/resultado_experimento.json")
    linhas = [[a, brl(v / 1e6, 2) + " mi", "realizado"] for a, v in d["realizado_anual"].items()]
    linhas.append(["2025", brl(d["ano_2025_observado_mais_presumido"] / 1e6, 2) + " mi", "observado até set/2025 + meses presumidos"])
    inc = d["incerteza_2026"]["SARIMA (log)"]
    linhas.append(["2026", brl(d["total_2026"] / 1e6, 2) + " mi", f"previsão SARIMA (log); intervalo de 80%: {brl(inc['10'] / 1e6, 2)} a {brl(inc['90'] / 1e6, 2)} mi"])
    return tabela(["Ano", "Gasto anual de manutenção", "Situação"], linhas, "tab",
                  "Quadro – gasto anual de manutenção: realizado e previsão para 2026",
                  "resultados_loa_pca_2026/resultado_experimento.json (24/11/2026).")


def tabela_milp():
    m = jload("dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json")
    c = m["confronto_inercial"]
    linhas = [
        ["Instância", f"{num(m['dimensoes']['veiculos'], 0)} veículos × {m['dimensoes']['periodos_meses']} meses ({num(m['dimensoes']['total_variaveis_decisao'], 0)} variáveis)"],
        ["Solução inteira (MILP)", brl(m["solucao_inteira_mip_brl"])],
        ["Relaxação linear (LP)", brl(m["relaxacao_linear_lp_brl"])],
        ["Gap de integralidade", f"{brl(m['integrality_gap_absoluto_brl'])} ({num(m['integrality_gap_relativo'] * 100, 5)}%)"],
        ["Prática reconstruída (só obrigatórias)", brl(c["custo_inercial_as_is_brl"])],
        ["Heurística gulosa", brl(c["custo_heuristica_gulosa_brl"])],
        ["Economia sobre a prática reconstruída", f"{brl(c['economia_prescritiva_brl'])} ({num(c['economia_pct'])}%)"],
        ["Economia sobre a heurística", brl(c["economia_vs_heuristica_brl"])],
        ["Restrição orçamentária ativa", f"{num(m['gargalos_ativos']['restricao_orcamentaria_pct_periodos'])}% dos meses"],
        ["Restrição de oficina ativa", f"{num(m['gargalos_ativos']['restricao_oficina_pct_periodos'])}% dos meses"],
        ["Tempo de solução (MILP / LP)", f"{num(m['tempo_mip_s'])} s / {num(m['tempo_lp_s'])} s"],
    ]
    return tabela(["Item", "Valor"], linhas, "tab", "Quadro – cenário de referência S0 (semissintético)",
                  "dissertacao_frotas/results/metrics/experimento_milp_cenario_s0.json.")


def tabela_grafo():
    linhas = []
    with open(ROOT / "dissertacao_frotas/resultados/tabelas/metricas_rede_grafos_oficinas.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            v = float(r["valor"])
            linhas.append([e(r["metrica"]), num(v, 0) if v == int(v) else num(v, 4)])
    return tabela(["Métrica", "Valor"], linhas, "tab", "Quadro – projeção oficina–oficina",
                  "dissertacao_frotas/resultados/tabelas/metricas_rede_grafos_oficinas.csv.")


def csv_tabela(rel, legenda, cols=None, fmt=None, maxl=20):
    with open(ROOT / rel, encoding="utf-8") as f:
        rd = list(csv.DictReader(f, delimiter=";" if ";" in open(ROOT / rel, encoding="utf-8").readline() else ","))
    cols = cols or list(rd[0].keys())
    linhas = []
    for r in rd[:maxl]:
        linha = []
        for c in cols:
            v = r[c]
            try:
                x = float(v)
                v = f"{x:.3g}" if abs(x) < 1e-3 else num(x, 4 if abs(x) < 100 else 1)
            except ValueError:
                pass
            linha.append(e(str(v)))
        linhas.append(linha)
    return tabela([e(c) for c in cols], linhas, "tab pequena", legenda, rel + ".")


def tabela_normalidade_pipeline():
    p1 = jload("resultados_modelagem/pipeline_metodologico_estatistico.json")["passo_1_normalidade"]
    linhas = [[e(k), num(v["n"], 0), e(v["test_applied"]), num(v["statistic"], 4), f"{v['p_value']:.2g}",
               num(v["skewness"], 2), num(v["kurtosis"], 1), e(v["decision"])] for k, v in p1.items()]
    return tabela(["Variável", "n", "Teste", "Estat.", "p", "Assim.", "Curt.", "Decisão"], linhas, "tab pequena",
                  "Quadro – passo 1 do pipeline: normalidade adaptativa pelo tamanho da amostra",
                  "resultados_modelagem/pipeline_metodologico_estatistico.json.")


def tabela_convergencia():
    n = jload("resultados_robustez_100/resultado_robustez.json")["niveis"]
    linhas = []
    for k in ("1", "10", "100", "1000"):
        m = n[k]["matriz_desempenho"]["cls"]["HistGradientBoosting"]["roc_auc"]
        linhas.append([k, num(m["media"], 4), num(m["dp"], 4), f"{num(m['p2_5'], 4)} a {num(m['p97_5'], 4)}"])
    return tabela(["Repetições", "ROC-AUC média", "Desvio-padrão", "Faixa 2,5%–97,5%"], linhas, "tab",
                  "Quadro – Gradient Boosting: o resultado se estabiliza com o número de repetições",
                  "resultados_robustez_100/resultado_robustez.json.")


def tabela_criterios_robustez():
    c = jload("resultados_robustez_100/resultado_robustez.json")["criterios"]
    nomes = {"robustez_fracao_minima": "Fração mínima de repetições que sustentam a conclusão",
             "H1_ganho_mae_limiar": "H1: ganho mínimo no MAE", "H2_dif_mae_rel_max": "H2: diferença relativa máxima de MAE vs SVR",
             "H2_dif_auc_min": "H2: diferença mínima de AUC vs SVC", "H3_economia_limiar": "H3: economia mínima sobre a prática reconstruída",
             "H4_lime_r2_min": "H4: R² local mínimo do LIME", "H4_erro_aditivo_max": "H4: erro máximo de aditividade do SHAP",
             "H4_spearman_limiar": "H4: Spearman SHAP×LIME mínimo", "H4_jaccard_limiar": "H4: Jaccard SHAP×LIME mínimo"}
    linhas = [[nomes.get(k, k), num(v, 3)] for k, v in c.items()]
    return tabela(["Critério pré-registrado", "Valor"], linhas, "tab", "Quadro – critérios fixados antes da execução",
                  "resultados_robustez_100/resultado_robustez.json.")


# ───────────────────────── capítulos ─────────────────────────
def substituir_placeholders(h):
    mapa = {"@@TABELA_HIPOTESES@@": tabela_hipoteses, "@@TABELA_IF@@": tabela_if, "@@TABELA_CLASSIFICACAO@@": tabela_classificacao,
            "@@TABELA_PROJECAO@@": tabela_projecao, "@@TABELA_MILP@@": tabela_milp, "@@TABELA_GRAFO@@": tabela_grafo}
    for k, fn in mapa.items():
        if k in h:
            h = h.replace(f"<p>{k}</p>", k).replace(k, fn())
    return h


class Livro:
    def __init__(self):
        self.figs = carregar_figuras()
        self.cat = carregar_catalogo()
        self.smap = mapa_scripts(self.figs)
        self.caps = []          # (id, numero, titulo, parte)
        self.partes = {}
        self.refs = ler_referencias_pbs()

    # relação figura × capítulo
    def figs_do_cap(self, regex):
        if regex == r"^$":
            return []
        pad = re.compile(regex)
        return [n for n, f in self.figs.items() if pad.search(sem_acento(f["arquivo"] + " " + f["titulo"]))]

    def bloco_roteiro(self, c):
        figs = self.figs_do_cap(c["figs"])
        h = ['<div class="roteiro"><h4>Roteiro de estudo</h4>']
        if figs:
            lista = ", ".join(f'<a class="ref" href="#fig{n}">{n}</a>' for n in figs)
            h.append(f"<p><strong>Figuras relacionadas (Parte V):</strong> {lista}.</p>")
        if c.get("scripts"):
            h.append("<p><strong>Código no repositório:</strong> " + ", ".join(f"<code>{e(s)}</code>" for s in c["scripts"]) + ".</p>")
        h.append("<p><strong>Para fixar:</strong></p><ol>" + "".join(f"<li>{e(q)}</li>" for q in c["perguntas"]) + "</ol></div>")
        return "".join(h)

    def capitulo(self, c, numero):
        self.caps.append((c["id"], numero, c["titulo"], c["parte"]))
        bruto = c["html"]() if callable(c["html"]) else c["html"]
        corpo = substituir_placeholders(bruto) + VINCULOS.get(c["id"], "")
        return (f'<section class="chap" id="{c["id"]}"><h1 class="cap" data-h="Capítulo {numero} · {e(c["titulo"])}">Capítulo {numero}<br>{e(c["titulo"])}</h1>'
                f'{corpo}{self.bloco_roteiro(c)}</section>')

    # ───── Parte IV ─────
    def cap_testes_software(self, numero):
        log = (LOGS / "pytest_execucao_20261202.txt").read_text(encoding="utf-8")
        resultado = {m.group(1): m.group(2) for m in re.finditer(r"::(\w+) (PASSED|FAILED|ERROR)", log)}
        resumo = re.search(r"=+ (\d+ passed.*?) =+", log)
        h = [f'<section class="chap" id="c16"><h1 class="cap">Capítulo {numero}<br>Testes de software: o que passa e o que fica sem cobertura</h1>']
        h.append("""
<p>Um teste automatizado é um pequeno programa que chama uma parte do sistema com uma entrada conhecida e confere, por meio de
<em>asserções</em>, se a saída é a esperada. Se alguma asserção falha, o teste falha. Um conjunto de testes funciona como rede de proteção
contra regressões: depois de qualquer mudança, rodar os testes mostra o que quebrou.</p>
<p>Este capítulo explica os dez testes do projeto, executados em 02/12/2026 com <code>pytest</code>. Para cada um aparecem o objetivo,
o código, o passo a passo das asserções, o resultado da execução e os limites do que foi verificado. A suíte tem sete testes
da plataforma (arquivo <code>tests/test_enterprise_platform.py</code>) e três do carregador de grafos
(<code>tests/test_neo4j_graph_loader.py</code>).</p>""")
        h.append(f'<div class="caso"><h4>Resultado da execução</h4><p>{e(resumo.group(1) if resumo else "ver log")}. Saída completa em '
                 "<code>logs_livro/pytest_execucao_20261202.txt</code>.</p></div>")
        h.append("<h3>Como ler um teste</h3><ul><li><strong>Arrange</strong> (preparar): criar os dados de entrada.</li>"
                 "<li><strong>Act</strong> (agir): chamar a função testada.</li><li><strong>Assert</strong> (afirmar): conferir o resultado.</li></ul>")

        def fonte_funcao(arquivo, nome):
            src = (ROOT / arquivo).read_text(encoding="utf-8")
            tree = ast.parse(src)
            linhas = src.splitlines()
            for nd in ast.walk(tree):
                if isinstance(nd, ast.FunctionDef) and nd.name == nome:
                    return "\n".join(linhas[nd.lineno - 1:nd.end_lineno])
            return ""

        def bloco(arq, nome, d, idx):
            st = resultado.get(nome, "não executado")
            cls = "ok" if st == "PASSED" else "falha"
            return (f'<div class="teste"><h3>{numero}.{idx} <code>{e(nome)}</code></h3>'
                    f'<p class="mod">{e(d["modulo"])} · resultado: <span class="{cls}">{st}</span></p>'
                    f'<p><strong>Objetivo.</strong> {d["objetivo"]}</p>'
                    f'<pre class="code">{e(fonte_funcao(arq, nome))}</pre>'
                    f'<p><strong>Passo a passo.</strong></p><ol>' + "".join(f"<li>{p}</li>" for p in d["passos"]) + "</ol>"
                    f'<p><strong>O que o teste não prova.</strong></p><ul>' + "".join(f"<li>{p}</li>" for p in d["limites"]) + "</ul></div>")
        i = 1
        h.append("<h2>Plataforma: segurança, conformidade e operação</h2>")
        for nome, d in TESTES_PYTEST.items():
            h.append(bloco("tests/test_enterprise_platform.py", nome, d, i)); i += 1
        h.append("<h2>Grafo veículo–oficina e privacidade</h2>")
        for nome, d in TESTES_NEO4J.items():
            h.append(bloco("tests/test_neo4j_graph_loader.py", nome, d, i)); i += 1
        h.append("""<h3>Lacunas e próximos testes</h3>
<p>Os dez testes cobrem caminhos felizes e dois ataques simulados. Os testes mais valiosos que faltam são negativos: adulterar um bloco da
trilha de auditoria e verificar que a integridade falha; apresentar um token expirado; exceder o limite de taxa; decifrar um texto
alterado; e testar perfis sem permissão. Para os modelos de dados, a cobertura equivalente são os testes estatísticos e o controle de
reprodutibilidade dos Capítulos 17 e 18.</p></section>""")
        return "".join(h)

    def cap_testes_estatisticos(self, numero):
        h = [f'<section class="chap" id="c17"><h1 class="cap">Capítulo {numero}<br>Testes estatísticos: o que cada um responde</h1>']
        h.append("""
<p>Os testes estatísticos do projeto respondem a perguntas diferentes: os dados são normais? Um modelo é melhor que outro? Duas
variáveis estão associadas? A estrutura de um grafo é diferente do acaso? A escolha do teste depende da pergunta e do formato dos dados.
Este capítulo apresenta primeiro cada teste de forma conceitual e depois mostra resultados reais do projeto.</p>
<h2>17.1 Os testes, um a um</h2>""".replace("17.1", f"{numero}.1"))
        for t, d in ESTAT_EXPLICA:
            h.append(f'<div class="metodo"><h4>{e(t)}</h4><p>{e(d)}</p></div>')
        h.append(f"<h2>{numero}.2 Scripts que executam os testes</h2>")
        scripts = [
            ("scripts/executar_bateria_testes_estatisticos_avancados.py", "Bateria de testes inferenciais: normalidade, Levene, Mann–Whitney, Kruskal–Wallis, Dunn, qui-quadrado, Cramér, bootstrap BCa (10.000 iterações), DeLong, Weibull/lognormal/exponencial, ADF/KPSS/Ljung–Box e Monte Carlo do MILP (1.000 iterações)."),
            ("scripts/executar_metodologias_nao_parametricas.py", "Não normalidade (Shapiro–Wilk, D’Agostino–Pearson), Passing–Bablok, correlações de Spearman e Kendall frente a Pearson, regressão quantílica e árvores/Random Forest contra a linha de base OLS."),
            ("scripts/pipeline_metodologico_estatistico.py", "Pipeline parametrizável: passo 1 de normalidade com regra amostral adaptativa, passo 2 de testes de hipóteses, passo 3 de processos estocásticos e séries temporais."),
            ("scripts/executar_validacao_temporal_5dobras.py", "Validação temporal em 5 dobras com embargo de 30 dias, para classificação e regressão sem vazamento de dados."),
            ("dissertacao_frotas/src/09_validacao_estatistica.py", "Testa formalmente as quatro hipóteses (não normalidade, superioridade dos modelos de boosting por DeLong e Wilcoxon, valor econômico do MILP e robustez da explicabilidade) e emite o certificado de reprodutibilidade."),
            ("scripts/analisar_matematica_milp_avancada.py", "Auditoria matemática do MILP: relaxação linear, gap de integralidade, restrições ativas e sensibilidade orçamentária."),
            ("scripts/analise_grafos_frotas.py", "Testes T1 a T3 (integridade, projeção, reprodução do Louvain) e análises A1 a A5 (estabilidade, significância contra redes nulas, concentração, centralidade × glosa, oficinas por veículo × custo)."),
        ]
        h.append("<ul>" + "".join(f"<li><code>{e(s)}</code>: {e(d)}</li>" for s, d in scripts) + "</ul>")
        h.append(f"<h2>{numero}.3 Resultados reais, lidos com cuidado</h2>")
        h.append("<h3>Normalidade</h3><p>Todos os testes rejeitam a normalidade dos custos e das durações, como se espera de variáveis com cauda pesada.</p>")
        h.append(csv_tabela("dissertacao_frotas/resultados/tabelas/testes_normalidade_shapiro.csv", "Quadro – testes de normalidade (amostra de 5.000)"))
        h.append("<h3>Comparação entre grupos (Mann–Whitney)</h3><p>Corretiva e preventiva têm medianas de custo próximas (R$ 1.274,60 e R$ 1.227,13), mas o teste, com amostras grandes, acusa diferença significativa. Pesados e leves diferem com enorme folga (R$ 2.017,18 contra R$ 992,94). Moral: significância estatística depende do tamanho da amostra; a decisão de gestão também deve olhar a diferença prática.</p>")
        h.append(csv_tabela("dissertacao_frotas/resultados/tabelas/comparacao_nao_parametrica_mannwhitney.csv", "Quadro – Mann–Whitney"))
        h.append("<h3>Comparação entre modelos (Wilcoxon)</h3>")
        h.append(csv_tabela("dissertacao_frotas/resultados/tabelas/comparacao_regressao_wilcoxon.csv", "Quadro – Wilcoxon pareado entre modelos de regressão", ["comparacao", "w_statistic", "p_value", "significativo_alpha_005"]))
        h.append('<div class="alerta"><h4>Atenção ao ler este quadro</h4><p>Na primeira linha, o p-valor é 0,99999999875 e a coluna “significativo” é falsa. O texto de conclusão gravado no arquivo CSV afirma o contrário (“significância estatística extrema”). O número prevalece, e o texto deve ser gerado a partir do p-valor. O caso mostra por que conclusões não devem ser digitadas à mão (Apêndice D).</p></div>')
        h.append("<h3>Estabilidade e significância em grafos</h3><p>O Louvain na projeção de oficinas produz modularidade Q; o teste relevante compara Q com redes nulas de mesmo grau. Q alto sozinho não prova estrutura: é preciso superar o acaso.</p>")
        h.append("</section>")
        return "".join(h)

    def cap_robustez(self, numero):
        r = jload("resultados_robustez_100/resultado_robustez.json")
        c0 = r["controle_r0"]
        h = [f'<section class="chap" id="c18"><h1 class="cap">Capítulo {numero}<br>Robustez e reprodutibilidade</h1>']
        h.append(f"""
<p>Um resultado obtido uma vez pode ser sorte. O estudo de robustez repete o experimento {num(r['repeticoes_disponiveis'], 0)} vezes
com reamostragem (bootstrap) e verifica se as conclusões se mantêm. O desenho foi registrado antes da execução, em um pré-registro e em um
aditivo, e ambos têm o hash SHA-256 gravado junto do resultado.</p>
<h3>{numero}.1 Níveis de repetição</h3>
<p>O estudo roda em quatro níveis (1, 10, 100 e 1.000 repetições). Se a média e o desvio-padrão deixam de mudar quando o número de
repetições cresce, a estimativa convergiu. O quadro abaixo mostra o Gradient Boosting na classificação.</p>""")
        h.append(tabela_convergencia())
        h.append(f"""<h3>{numero}.2 Critérios fixados antes</h3>
<p>Cada hipótese tem limiar numérico definido antes de ver os resultados. Uma conclusão só é considerada robusta se pelo menos 95% das
repetições a sustentam.</p>""")
        h.append(tabela_criterios_robustez())
        h.append(f"""<h3>{numero}.3 O controle r = 0</h3>
<p>A repetição 0 usa a configuração oficial, sem bootstrap e com semente 42. Ela precisa reproduzir os números das etapas 04, 04b, 04c,
07b e 08. No arquivo de resultado, foram feitas {c0['verificacoes']} verificações e {c0['aprovadas']} foram aprovadas
({len(c0['falhas'])} falhas). Exemplos de verificação: ROC-AUC do Gradient Boosting (esperado 0,8737), custo do MILP, custo da
prática reconstruída e R² do LIME. Se uma verificação falhasse, o estudo pararia, porque mudaria o código ou os dados sem aviso.</p>""")
        h.append(f"""<h3>{numero}.4 Lições de método</h3>
<ul><li>Fixe critérios antes de executar e grave um hash do documento.</li>
<li>Inclua um controle que reproduza o resultado oficial.</li>
<li>Reporte o que não se sustentou. As hipóteses H2 e H4 não foram sustentadas e permanecem no relato.</li>
<li>Registre desvios entre o planejado e o executado (<code>docs/hipoteses/desvios_do_protocolo.md</code>).</li></ul>""")
        for nome, leg in (("fig_convergencia_niveis.png", "Convergência por nível de repetição"),
                          ("fig_matriz_desempenho_100.png", "Matriz de desempenho nas repetições"),
                          ("fig_boxplot_modelos_100.png", "Distribuição das métricas por modelo"),
                          ("fig_distribuicoes_hipoteses_100.png", "Distribuições dos testes das hipóteses")):
            p = ROOT / "resultados_robustez_100" / nome
            if p.exists():
                h.append(f'<figure class="tex"><img src="{imagem(p)}" alt=""><figcaption>{e(leg)}<br><span class="fonte">Fonte: resultados_robustez_100/{nome}</span></figcaption></figure>')
        h.append("</section>")
        return "".join(h)

    # ───── Parte V ─────
    def galeria(self):
        h = []
        reverse = {}
        regexes = {c["id"]: (c["figs"], c["titulo"]) for c in CAPITULOS_A + CAPITULOS_B}
        numeros = {cid: n for cid, n, _t, _p in self.caps}
        for n in sorted(self.figs):
            f = self.figs[n]
            cat = self.cat.get(n)
            img = CHARTS / f["arquivo"]
            rel = [f'<a class="ref" href="#{cid}">Cap. {numeros[cid]}</a>' for cid, (rx, _t) in regexes.items()
                   if cid in numeros and rx != r"^$" and re.search(rx, sem_acento(f["arquivo"] + " " + f["titulo"]))]
            h.append(f'<section class="fig" id="fig{n}"><h3 class="figt">Figura {n}. {e(cat["titulo"] if cat else f["titulo"])}</h3>')
            h.append(f'<img src="{imagem(img)}" alt="Figura {n}">')
            if cat:
                for rot, k in (("O que mostra", "desc"), ("Diagnóstico", "diag"), ("Causa raiz", "causa"), ("Impacto", "impacto"), ("Prescrição", "presc")):
                    h.append(f'<p class="blk"><strong>{rot}.</strong> {e(cat[k])}</p>')
            else:
                h.append(f'<p class="blk"><strong>O que mostra.</strong> {e(f["desc"])}</p>')
                h.append(f'<p class="blk"><strong>Leitura.</strong> {e(self.leitura_extra(n))}</p>')
            sc = self.smap.get(n) or []
            h.append('<p class="ficha"><strong>Ficha técnica.</strong> Arquivo: <code>charts/' + e(f["arquivo"]) + "</code>."
                     + (" Scripts: " + ", ".join(f"<code>{e(s)}</code>" for s in sc) + "." if sc else "")
                     + (" Capítulos relacionados: " + ", ".join(rel) + "." if rel else "") + "</p></section>")
        return "".join(h)

    @staticmethod
    def leitura_extra(n):
        k = jload("dados/abastecimentos_kpis.json")["kpis"]
        textos = {
            98: "Prophet modela a série diária de gasto com tendência, feriados e bandas de incerteza. A base de abastecimento vai de 01/01/2019 a 05/02/2022, então a projeção "
                "de 24 meses é extrapolação e o intervalo de 95% deve ser lido como faixa de planejamento, não como previsão pontual.",
            99: "A decomposição separa tendência de longo prazo, ciclo semanal e efeito anual. Quando o ciclo semanal é estável nos dias úteis, desvios em dias não úteis são candidatos a verificação de uso indevido.",
            100: f"Cada ponto é um abastecimento. Os azuis são operação normal; os vermelhos, isolados pelo detector multivariado. Dois padrões se destacam: volumes altos (acima de 100 L) em viaturas leves e preço por litro muito acima da referência de mercado. "
                 f"As três regras univariadas simples do projeto sinalizaram {num(k['anomalias']['total_anomalias_detectadas'], 0)} ocorrências, critério diferente do detector multivariado, que isolou 13.936.",
            101: f"A base soma {brl(k['total_gasto_reais'])} em {num(k['total_litros'], 0)} litros, de {num(k['veiculos_unicos'], 0)} veículos e {num(k['postos_unicos'], 0)} postos. "
                 "A estratificação por categoria e corporação indica onde concentrar o controle: a ação mais barata é auditar primeiro as categorias de maior gasto.",
        }
        return textos.get(n, "")

    # ───── Parte VI ─────
    def cap_literatura(self, numero):
        h = [f'<section class="chap" id="c19"><h1 class="cap">Capítulo {numero}<br>A literatura e os artigos do projeto</h1>']
        arts = sorted((ROOT / "artigos").glob("*.pdf"))
        anos = {}
        for p in arts:
            m = re.match(r"(\d{4})_", p.name)
            if m:
                anos[m.group(1)] = anos.get(m.group(1), 0) + 1
        h.append(f"""
<p>Um livro de método precisa dizer em que literatura se apoia e como ela foi encontrada. A revisão do projeto seguiu o método
SystematicSearchFlow [27] e foi reportada conforme PRISMA 2020 [14]. Esta seção resume o que a Pesquisa Bibliográfica Sistemática (PBS)
encontrou e apresenta os artigos produzidos pelo projeto.</p>
<h3>{numero}.1 O que a PBS encontrou</h3>
<ul>
<li>A busca identificou 5.320 registros (691 de bases de dados e 4.629 de outros métodos) e resultou em 245 estudos incluídos.</li>
<li>SHAP aparece em 135 estudos (49,3%) e LIME em 87 (31,8%).</li>
<li>Apenas 58 estudos (21,2%) têm contexto governamental ou público; 40 estudos tratam de transporte e frotas.</li>
<li>Apenas 55 estudos (20,1%) validaram a explicação com usuários.</li>
<li>A busca encontrou apenas um estudo que integrava explicitamente mineração de processos a um modelo decisório prescritivo.</li>
<li>Nenhuma das 245 inclusões tinha sido validada por avaliador independente na data de geração do artigo. Os resultados são preliminares.</li>
</ul>
<p>A principal lacuna é a distância entre explicação técnica e decisão pública: há muitos métodos de explicação, e poucos avaliados com quem decide.
Para frotas, isso significa que a explicação de uma recomendação de manutenção precisa ligar entrada, regra, ação possível e consequência.</p>
<h3>{numero}.2 O acervo</h3>
<p>A pasta <code>artigos/</code> reúne {num(len(arts), 0)} PDFs, nomeados como ano_autor_título. A distribuição por ano de publicação, lida dos nomes dos arquivos, é:</p>""")
        h.append(tabela(["Ano", "Artigos"], [[a, num(n, 0)] for a, n in sorted(anos.items())], "tab estreita"))
        h.append(f"<h3>{numero}.3 Artigos produzidos pelo projeto</h3>")
        pastas = [("01_artigo1_analitica_prescritiva_milp_pt", "resumo_expandido_artigo1_milp.md", "Artigo 1 – analítica prescritiva com MILP"),
                  ("03_artigo2_auditoria_xai_redes_complexas_pt", "resumo_expandido_artigo2_xai_grafos.md", "Artigo 2 – auditoria de IA com XAI e redes complexas"),
                  ("05_artigo3_regressoes_lineares_comparativo_pt", "resumo_expandido_artigo3_regressoes.md", "Artigo 3 – regressões lineares comparadas"),
                  ("06_artigo_consad_gestao_publica_iot_prescritiva", "resumo_expandido_artigo_consad.md", "Artigo CONSAD – gestão pública, IoT e analítica prescritiva")]
        for pasta, arq, tit in pastas:
            p = ROOT / "artigos_internacionais" / pasta / arq
            if not p.exists():
                continue
            md = p.read_text(encoding="utf-8")
            md = re.sub(r"^#\s.*\n", "", md, count=1)
            md = re.sub(r"^(#+)", r"####", md, flags=re.M)
            h.append(f'<div class="artigo"><h4>{e(tit)}</h4>' + markdown.markdown(md, extensions=["tables"]) +
                     f'<p class="fonte">Fonte: artigos_internacionais/{e(pasta)}/{e(arq)}</p></div>')
        h.append("</section>")
        return "".join(h)

    # ───── Apêndices ─────
    def apendices(self):
        h = ['<section class="chap" id="apA"><h1 class="cap" data-h="Apêndice A">Apêndice A<br>Como reproduzir</h1>']
        h.append("""<p>O código está em <a href="https://github.com/Edujonker/public-fleet-prescriptive-analytics">github.com/Edujonker/public-fleet-prescriptive-analytics</a>.
Os dados administrativos não são públicos; para reproduzir com dados próprios, as colunas esperadas estão em <code>dados/dicionario_de_dados_banco.md</code>.</p>
<pre class="code">python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
scripts/executar_tudo.sh                    # roda executar_todos_os_scripts.py (pipeline completo)
.venv/bin/python -m pytest tests -v     # testes automatizados (Capítulo 16)
.venv/bin/python scripts/estudo_robustez_100.py status   # andamento do estudo de robustez</pre>
<p>As credenciais (por exemplo, <code>OPENALEX_API_KEY</code>) são lidas de variáveis de ambiente e nunca são versionadas.</p></section>""")
        # Apêndice B – código
        src = (ROOT / "graphdb/load_graph.py").read_text(encoding="utf-8").splitlines()
        h.append('<section class="chap" id="apB"><h1 class="cap" data-h="Apêndice B">Apêndice B<br>Trechos de código</h1>')
        h.append("<p>Trechos extraídos do repositório. Cada listagem indica o arquivo e as linhas.</p>")
        for tit, arq, a, b in (("Pseudonimização com HMAC-SHA-256", "graphdb/load_graph.py", 89, 93),
                               ("Construção do grafo bipartido e da projeção entre oficinas", "graphdb/load_graph.py", 103, 207),
                               ("Critérios de inclusão da revisão sistemática como expressões regulares", "scripts/rsl_prisma.py", 109, 131),
                               ("Deduplicação por DOI e título normalizado", "scripts/rsl_prisma.py", 489, 527)):
            linhas = (ROOT / arq).read_text(encoding="utf-8").splitlines()[a - 1:b]
            h.append(f'<h3>{e(tit)}</h3><p class="fonte">{e(arq)}, linhas {a} a {b}</p><pre class="code">{e(chr(10).join(linhas))}</pre>')
        h.append("</section>")
        # C – glossário
        h.append('<section class="chap" id="apC"><h1 class="cap" data-h="Apêndice C">Apêndice C<br>Glossário</h1><dl>' +
                 "".join(f"<dt>{e(t)}</dt><dd>{d}</dd>" for t, d in sorted(GLOSSARIO, key=lambda x: sem_acento(x[0]))) + "</dl></section>")
        # D – errata
        h.append('<section class="chap" id="apD"><h1 class="cap" data-h="Apêndice D">Apêndice D<br>Errata e pontos a conferir</h1>'
                 "<p>Divergências encontradas ao reunir o material do projeto. Servem como exercício de leitura crítica de dados e como lista de correções antes de publicar.</p><ol>" +
                 "".join(f"<li><strong>{e(t)}.</strong> {d}</li>" for t, d in ERRATA) + "</ol></section>")
        return "".join(h)

    def referencias(self):
        h = ['<section class="chap refs" id="apE"><h1 class="cap">Referências</h1>']
        h.append("<h3>Referências do artigo da PBS (numeração usada nas citações [n])</h3><ol class='refl'>")
        for n in sorted(self.refs):
            h.append(f'<li value="{n}">{e(self.refs[n])}</li>')
        h.append("</ol>")
        h.append("<h3>Referências de método</h3><p class='fonte'>Citadas de memória do autor deste texto, fora do acervo anexado; conferir os dados bibliográficos antes de usar em trabalho formal.</p><ul>")
        h.extend(f"<li>{e(r)}</li>" for r in REFS_METODO)
        h.append("</ul><h3>Bibliografia complementar da base do projeto</h3><ul>")
        for a, y, t, j in ler_bib():
            h.append(f"<li>{e(a)} ({e(y)}). {e(t)}." + (f" {e(j)}." if j else "") + "</li>")
        h.append("</ul></section>")
        return "".join(h)

    # ───── Montagem ─────
    def montar(self):
        corpo = []
        num_cap = 0
        partes_titulo = {"I": "Parte I – Fundamentos de gestão de frotas", "II": "Parte II – Dados e método",
                         "III": "Parte III – Métodos analíticos", "IV": "Parte IV – Validação e testes",
                         "V": "Parte V – Galeria de figuras", "VI": "Parte VI – Literatura",
                         "VII": "Parte VII – IA, política pública e economicidade",
                         "VIII": "Parte VIII – Guia para o leitor leigo"}
        partes_desc = {
            "I": "O que é uma frota, quanto custa, como se mantém e como se governa.",
            "II": "Como tornar os dados confiáveis e como desenhar um estudo que resista à crítica.",
            "III": "Estatística, anomalias, classificação, regressão, séries, explicabilidade, otimização e grafos.",
            "IV": "Testes de software, testes estatísticos e controle de reprodutibilidade.",
            "V": "As 101 figuras do projeto, uma por página, com análise e script de origem.",
            "VI": "A revisão sistemática e os artigos do projeto.",
            "VII": "O inventário de técnicas de IA e algoritmos e a sua ligação com a política pública e a economicidade.",
            "VIII": "Os conceitos, cada tipo de algoritmo e a discussão dos resultados, sem fórmulas.",
        }
        parte_atual = None
        toc = []

        def abre_parte(p):
            corpo.append(f'<div class="divparte" id="p{p}"><h1 class="part">{partes_titulo[p]}</h1><p>{partes_desc[p]}</p></div>')
            toc.append(("parte", f"p{p}", partes_titulo[p]))
        # registra numeração antes (para links Cap. N na galeria)
        ordem = [(c, "cap") for c in CAPITULOS_A + CAPITULOS_B]
        numero = {}
        for i, (c, _) in enumerate(ordem, 1):
            numero[c["id"]] = i
        n_pyt, n_est, n_rob, n_lit = len(ordem) + 1, len(ordem) + 2, len(ordem) + 3, len(ordem) + 4
        for c, _ in ordem:
            self.caps.append((c["id"], numero[c["id"]], c["titulo"], c["parte"]))
        self.caps_prontos = list(self.caps)
        self.caps = []
        galeria_html = None
        for c, _ in ordem:
            if c["parte"] != parte_atual:
                parte_atual = c["parte"]; abre_parte(parte_atual)
            n = numero[c["id"]]
            corpo.append(self.capitulo(c, n))
            toc.append(("cap", c["id"], f"Capítulo {n}. {c['titulo']}"))
        # para a galeria saber os números
        self.caps = list(self.caps_prontos)
        abre_parte("IV")
        for fn, cid, n, t in ((self.cap_testes_software, "c16", n_pyt, "Testes de software"),
                              (self.cap_testes_estatisticos, "c17", n_est, "Testes estatísticos"),
                              (self.cap_robustez, "c18", n_rob, "Robustez e reprodutibilidade")):
            corpo.append(fn(n)); toc.append(("cap", cid, f"Capítulo {n}. {t}"))
        abre_parte("V")
        corpo.append(self.galeria())
        toc.append(("cap", "fig1", "Galeria: figuras 1 a 101"))
        abre_parte("VI")
        corpo.append(self.cap_literatura(n_lit)); toc.append(("cap", "c19", f"Capítulo {n_lit}. A literatura e os artigos do projeto"))
        abre_parte("VII")
        for k, cc in enumerate(CAP_C, 1):
            nn = n_lit + k
            corpo.append(self.capitulo(cc, nn)); toc.append(("cap", cc["id"], f"Capítulo {nn}. {cc['titulo']}"))
        abre_parte("VIII")
        for k, cc in enumerate(CAP_D, 1):
            nn = n_lit + len(CAP_C) + k
            corpo.append(self.capitulo(cc, nn)); toc.append(("cap", cc["id"], f"Capítulo {nn}. {cc['titulo']}"))
        corpo.append('<div class="divparte" id="pAp"><h1 class="part">Apêndices</h1></div>')
        toc.append(("parte", "pAp", "Apêndices"))
        corpo.append(self.apendices())
        for cid, t in (("apA", "Apêndice A. Como reproduzir"), ("apB", "Apêndice B. Trechos de código"), ("apC", "Apêndice C. Glossário"), ("apD", "Apêndice D. Errata e pontos a conferir")):
            toc.append(("cap", cid, t))
        corpo.append(self.referencias())
        toc.append(("cap", "apE", "Referências"))
        return corpo, toc

    def html_final(self):
        corpo, toc = self.montar()
        capa = f"""
<div class="capa"><div class="capa-in"><p class="inst">Programa de Pós-Graduação em Computação Aplicada · UDESC</p>
<h1 class="titulo">Gestão de Frotas em Tempos de Inteligência Artificial</h1><h2 class="sub">Analítica prescritiva para reduzir custos e fortalecer a governança</h2>
<p class="sub2">Estudo de caso: a frota pública de Santa Catarina</p><p class="autor">Eduardo Lopes Jonker</p>
<p class="data">Florianópolis · dezembro de 2026</p></div></div>"""
        rosto = f"""
<section class="rosto"><h1>Gestão de Frotas em Tempos de Inteligência Artificial</h1><h2>Analítica prescritiva para reduzir custos e fortalecer a governança. Estudo de caso: a frota pública de Santa Catarina</h2>
<p class="autor">Eduardo Lopes Jonker</p>
<p>Material de estudo para fixação do conhecimento do autor. Reúne os fundamentos de gestão de frotas, os métodos analíticos aplicados
e os testes que validam cada resultado, com 101 figuras e referências aos artigos do acervo.</p>
<p>Código: <a href="https://github.com/Edujonker/public-fleet-prescriptive-analytics">github.com/Edujonker/public-fleet-prescriptive-analytics</a></p></section>"""
        prefacio = f"""
<section class="chap" id="pref"><h1 class="cap">Prefácio</h1>
<p>Este livro é um instrumento de estudo sobre gestão de frotas em um tempo em que a inteligência artificial chega à rotina do gestor. Ele parte de uma pergunta geral: como gerir bem uma frota de veículos? As respostas aparecem como
conceitos (custo total de propriedade, estratégias de manutenção, governança de dados) e como métodos (estatística, aprendizado de máquina,
otimização, grafos). Um estudo real, com dados de manutenção e abastecimento de uma frota pública de Santa Catarina, serve de campo de
prova: cada método vem acompanhado de um quadro de estudo de caso, de figuras e do código que as produz.</p>
{tese_html()}
<h3>Como o livro está organizado</h3>
<ul>
<li><strong>Parte I – Fundamentos</strong> (Capítulos 1 a 5): o que é gestão de frotas, ciclo de vida e TCO, estratégias de manutenção, combustível e governança.</li>
<li><strong>Parte II – Dados e método</strong> (Capítulos 6 e 7): qualidade dos dados e desenho de estudos reprodutíveis, incluindo o resultado das quatro hipóteses.</li>
<li><strong>Parte III – Métodos analíticos</strong> (Capítulos 8 a 15): um método por capítulo, com o conceito, o uso, os cuidados e um caso real.</li>
<li><strong>Parte IV – Validação e testes</strong> (Capítulos 16 a 18): testes de software, testes estatísticos e robustez, explicados.</li>
<li><strong>Parte V – Galeria</strong>: as 101 figuras do projeto, uma por página.</li>
<li><strong>Parte VI – Literatura</strong> (Capítulo 19): a revisão sistemática e os artigos do projeto.</li>
<li><strong>Parte VII – IA, política pública e economicidade</strong> (Capítulos 20 e 21): o inventário de todas as técnicas de IA e de algoritmos, com arquivo e linha do código, e a ligação de cada uma com a política pública e a economicidade.</li>
<li><strong>Parte VIII – Guia para o leitor leigo</strong> (Capítulos 22 a 24): os conceitos básicos, cada tipo de algoritmo explicado com analogia e exemplo numérico, e a discussão dos resultados em linguagem simples. <em>Quem não é da área pode ler o Capítulo 1 e seguir direto para os Capítulos 22 a 24.</em></li>
<li><strong>Apêndices</strong>: reprodução, trechos de código, glossário, errata e referências.</li>
</ul>
<h3>Como estudar com este livro</h3>
<p>Os capítulos de método trazem ainda um quadro de <em>vínculo com a política pública e a economicidade</em>. Cada capítulo termina com um <em>roteiro de estudo</em>: figuras relacionadas, arquivos de código e três perguntas de fixação. Responda às perguntas antes
de reler o capítulo. Nas páginas de figuras, cubra os blocos de causa, impacto e prescrição, observe a imagem e tente reconstruí-los. Nos capítulos de teste,
leia o código, preveja o resultado e só depois confira.</p>
<h3>Sobre os números</h3>
<p>Os textos do projeto foram escritos em momentos diferentes, e em 15 e 16/11/2026 foram corrigidos erros que afetavam resultados. Quando duas fontes
divergem, vale o arquivo gerado pelo código após essas datas. O Apêndice D lista as divergências encontradas na montagem deste livro. As quatro hipóteses
da pesquisa aparecem com os resultados reais, inclusive as duas que não se sustentaram.</p>
<p>Citações no formato [n] remetem à lista de referências do artigo da PBS, reproduzida nas Referências.</p></section>"""
        toc_html = ['<section class="toc"><h1 class="cap nonum">Sumário</h1><ul>']
        for tipo, id_, t in toc:
            toc_html.append(f'<li class="{tipo}"><a href="#{id_}">{e(t)}</a></li>')
        toc_html.append("</ul></section>")
        # lista de figuras
        lf = ['<section class="toc lof"><h1 class="cap nonum">Lista de figuras</h1><ul>']
        for n in sorted(self.figs):
            f = self.figs[n]
            t = self.cat[n]["titulo"] if n in self.cat else f["titulo"]
            lf.append(f'<li><a href="#fig{n}">Figura {n}. {e(t)}</a></li>')
        lf.append("</ul></section>")
        css = (HERE / "livro.css").read_text(encoding="utf-8")
        doc = (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Gestão de Frotas em Tempos de Inteligência Artificial</title><style>{css}</style></head><body>'
               + capa + rosto + "".join(toc_html) + "".join(lf) + prefacio + "".join(corpo) + "</body></html>")

        def cabecalho(m):
            interno = m.group(1)
            texto = html.unescape(re.sub(r"<[^>]+>", "", interno.replace("<br>", " · ")))
            return f'<h1 class="cap" data-h="{e(texto)}">{interno}</h1>'
        return re.sub(r'<h1 class="cap"(?: data-h="[^"]*")?>(.*?)</h1>', cabecalho, doc, flags=re.S)


def main():
    LOGS.mkdir(exist_ok=True)
    livro = Livro()
    doc = livro.html_final()
    (LOGS / "livro.html").write_text(doc, encoding="utf-8")
    uso_etico_ia.ativar()
    pdf = weasyprint.HTML(string=doc, base_url=str(ROOT)).write_pdf()
    SAIDA.write_bytes(pdf)
    import pymupdf
    d = pymupdf.open(SAIDA)
    print("OK:", SAIDA.name, d.page_count, "páginas,", round(SAIDA.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
