#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Elementos de estrutura do TCC exigidos pela NBR 14724 e pelo roteiro de escrita acadêmica, numa fonte única
para o PDF (scripts/compilar_dissertacao_mestrado_completa.py) e para o Overleaf (overleaf_dissertacao_udesc/):

  Introdução    1.1 problema e pergunta de pesquisa, 1.2 justificativa, 1.3 objetivos geral e específicos,
                e, ao fim do capítulo, a estrutura do trabalho
  Metodologia   3.1 caracterização da pesquisa (natureza, abordagem, objetivo, procedimento, fonte, lógica,
                universo, coleta e análise)
  Conclusão     13.1 retomada dos objetivos e resposta à pergunta; 13.4 limitações e trabalhos futuros

Pergunta, objetivos e classificação vêm da qualificação (relatorios/qualificacao_pesquisa.html), em versão mais curta.
Os números da justificativa são só os marcados como "calculado" na tabela única de resultados oficiais
(dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.md) e os da PBS (scripts/pbs_secao.py).

Marcação dos textos: *itálico* (termos em inglês), {cite:chave} (citação narrativa, "Gil (2002)").
Uso: .venv/bin/python scripts/tcc_estrutura.py   (grava os .tex do Overleaf e as entradas BibTeX que faltam)
"""
from __future__ import annotations

import html as _html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
OV = ROOT / "overleaf_dissertacao_udesc"

REF = {  # chave: (citação narrativa, referência ABNT em HTML)
    "gil2002": ("Gil (2002)", "GIL, A. C. <strong>Como elaborar projetos de pesquisa</strong>. 4. ed. São Paulo: Atlas, 2002."),
    "wazlawick2017": ("Wazlawick (2017)", "WAZLAWICK, R. S. <strong>Metodologia de pesquisa em ciência da computação</strong>. Rio de Janeiro: Campus/Elsevier, 2017."),
    "volpato2017": ("Volpato (2017)", "VOLPATO, G. L. <strong>Método lógico para redação científica</strong>. 2. ed. rev. e atual. Botucatu: Best Writing, 2017."),
}
BUSCA_REF = {"gil2002": "como elaborar projetos de pesquisa", "wazlawick2017": "metodologia de pesquisa em ciência da computação",
             "volpato2017": "método lógico para redação científica"}

PERGUNTA = ("Como conceber, validar e avaliar uma arquitetura computacional analítico-prescritiva orientada por dados empíricos censitários "
            "que integre aprendizado de máquina calibrado, inteligência artificial explicável, teoria dos grafos e otimização inteira mista, "
            "de modo a antecipar falhas críticas, minimizar custos de manutenção sob restrições fiscais estritas e fornecer suporte à decisão "
            "auditável para a gestão de frotas no setor público?")

OBJETIVOS = [
    ("a", "Auditar e sanear a base de ordens de serviço, patrimônio e abastecimento, corrigindo hodômetros inconsistentes e classificações de manutenção divergentes.", "3"),
    ("b", "Avaliar a estabilidade do detector de anomalias *Isolation Forest* entre sementes aleatórias e sua aderência às glosas da fiscalização.", "4"),
    ("c", "Treinar, calibrar e comparar modelos de aprendizado de máquina que preveem o risco de falha e o custo da manutenção, sob validação temporal.", "5 e 6"),
    ("d", "Medir o ganho preditivo de integrar o cadastro patrimonial e o abastecimento às ordens de serviço.", "6"),
    ("e", "Comparar as explicações de SHAP e LIME quanto à fidelidade, à estabilidade e à concordância entre os dois métodos.", "8"),
    ("f", "Formular e resolver um modelo de programação linear inteira mista que planeje as intervenções sob limites de orçamento e de capacidade das oficinas.", "9"),
    ("g", "Mapear a rede entre veículos e oficinas credenciadas e identificar comunidades e concentração de mercado.", "10"),
]
ENTREGAS = {
    "a": "Base auditada e saneada, com a correção dos hodômetros e o registro de cada exclusão.",
    "b": "Detector calibrado, com estabilidade medida entre sementes. A aderência às glosas ficou para o teste confirmatório com os dados de 2026.",
    "c": "Modelos de risco e de custo comparados sob validação temporal. O resultado da hipótese H2 está na síntese das hipóteses, a seguir.",
    "d": "Estudo de ablação das fontes de dados. O resultado da hipótese H1 está na síntese das hipóteses, a seguir.",
    "e": "Medidas de fidelidade, estabilidade e concordância das explicações. O resultado da hipótese H4 está na síntese das hipóteses, a seguir.",
    "f": "Modelo resolvido de forma exata no cenário S0, comparado à prática reconstruída e a uma heurística. O resultado da hipótese H3 está na síntese das hipóteses, a seguir.",
    "g": "Rede bipartida entre veículos e oficinas, com detecção de comunidades e medida de concentração.",
}
CLASSIFICACAO = [
    ["Natureza", "Aplicada", "Busca resolver um problema concreto de gestão, a manutenção da frota pública, com pergunta e critérios científicos."],
    ["Abordagem", "Quantitativa", "Os dados são numéricos, e a análise usa métricas, intervalos de confiança e testes estatísticos."],
    ["Objetivo", "Explicativa e comparativa", "Compara modelos e explicações e testa hipóteses sobre desempenho, fidelidade e custo."],
    ["Procedimento", "Estudo de caso com experimento computacional", "Os experimentos usam dados históricos de um único ente e uma instância contrafactual, sem intervenção na operação real."],
    ["Fonte dos dados", "Secundária e documental", "Registros administrativos de ordens de serviço, patrimônio e abastecimento do Poder Executivo de Santa Catarina."],
    ["Lógica", "Hipotético-dedutiva", "As hipóteses são refutáveis, e o critério de decisão de cada uma foi fixado antes dos testes."],
    ["Tipo em Computação", "Avaliação empírica de técnicas", "Compara técnicas sob um protocolo definido e discute a validade dos resultados."],
]


def _pbs():
    try:
        import pbs_secao
        return pbs_secao.dados()
    except Exception as ex:                                  # a introdução não depende da PBS para existir
        print(f"aviso: dados da PBS indisponíveis ({ex})", file=sys.stderr)
        return None


def _pct(a, b):
    return f"{100 * a / b:.1f}".replace(".", ",") + "%" if b else "–"


# ───────────────────────── blocos ─────────────────────────
def intro() -> list:
    D = _pbs()
    B = [("h2", "1.1", "Problema e pergunta de pesquisa"),
         ("p", "Na frota do Poder Executivo de Santa Catarina, a decisão de manutenção ainda é, em grande parte, reativa. O veículo vai à oficina depois da falha, "
               "e a escolha entre consertar, manter em uso ou retirar da frota raramente se apoia em uma previsão de custo e de risco. "
               "Os dados para outra prática existem, mas ficam em sistemas separados: as ordens de serviço das oficinas credenciadas, o cadastro patrimonial e o registro de abastecimentos."),
         ("p", "O problema de pesquisa é a falta de um método que transforme esses registros em recomendações de manutenção que respeitem o orçamento e possam ser explicadas a gestores e a órgãos de controle. "
               "Delimitado desse modo, o problema leva à seguinte pergunta de pesquisa:"),
         ("pergunta", PERGUNTA),
         ("h2", "1.2", "Justificativa"),
         ("p", "A justificativa tem três dimensões. A primeira é econômica. Entre outubro de 2020 e agosto de 2026, a base reúne 77.867 ordens de serviço e R$ 138,76 milhões liquidados em manutenção. "
               "Com esse volume, decisões tomadas sem previsão pesam diretamente no orçamento, e mesmo ganhos percentuais pequenos têm valor absoluto relevante."),
         ("p", "A segunda dimensão é jurídica e de governança. A Lei Complementar nº 101/2000 exige planejamento e controle da despesa, e a Lei nº 14.133/2021 inclui o planejamento, a eficiência e a economicidade entre os princípios das contratações públicas. "
               "Um modelo que apoie essas decisões precisa ser auditável. A Lei nº 13.709/2018, no art. 20, garante ao titular dos dados o direito de pedir a revisão de decisões tomadas apenas com base em tratamento automatizado, o que reforça a exigência de explicação e de decisão humana final.")]
    if D:
        n, k = D["n"], (D.get("picoc") or {}).get("cruzamentos", {}).get("picoc completo no setor público")
        frase_k = ("" if k is None else
                   f" Apenas {'um estudo reúne' if k == 1 else f'{k} estudos reúnem'}, no setor público, comparação com outra abordagem, avaliação da explicação e medida do resultado da decisão.")
        B.append(("p", "A terceira dimensão é científica. A pesquisa bibliográfica sistemática do capítulo 2 mostra que a literatura que combina aprendizado de máquina e explicabilidade prevê muito e prescreve pouco: "
                       f"{_pct(D['problema'].get('Previsão', 0), n)} dos {n} estudos incluídos tratam de previsão, e {_pct(D['problema'].get('Otimização e prescrição', 0), n)} de otimização ou prescrição. "
                       f"Só {_pct(D['v_usuarios'], n)} testam a explicação com usuários, e {_pct(D['publico_ctx'], n)} tratam do setor público.{frase_k} "
                       "A pesquisa ocupa esse espaço com um estudo de caso sobre dados reais de uma frota pública."))
    B += [("h2", "1.3", "Objetivos"),
          ("h3", "1.3.1", "Objetivo geral"),
          ("p", "Desenvolver, calibrar, avaliar e documentar uma arquitetura computacional analítico-prescritiva de apoio à decisão para a manutenção da frota veicular do setor público, "
                "com base em dados longitudinais do Estado de Santa Catarina, integrando detecção de anomalias, previsão calibrada de risco e de custo, explicabilidade algorítmica, "
                "análise de redes e otimização inteira mista sob restrições de orçamento e de capacidade."),
          ("h3", "1.3.2", "Objetivos específicos"),
          ("ol", [(l, t) for l, t, _ in OBJETIVOS]),
          ("p", "O objetivo c testa a hipótese H2, o objetivo d testa a hipótese H1, o objetivo e testa a hipótese H4, e o objetivo f testa a hipótese H3. As hipóteses são apresentadas adiante, neste capítulo.")]
    return B


def estrutura_trabalho(numero: str) -> list:
    return [("h2", numero, "Estrutura do trabalho"),
            ("p", "O capítulo 2 apresenta o marco regulatório, a revisão estruturada de 40 trabalhos e a pesquisa bibliográfica sistemática. "
                  "O capítulo 3 caracteriza a pesquisa e descreve a base de dados, o saneamento e os protocolos de validação. "
                  "Os capítulos 4 a 10 apresentam os resultados de cada componente: detecção de anomalias, classificação de risco, regressão de custos, modelagem temporal, explicabilidade, otimização prescritiva e análise de redes. "
                  "O capítulo 11 relaciona os resultados à governança pública e aos indicadores de gestão de frota. "
                  "O capítulo 12 reúne as figuras da pesquisa, e o capítulo 13 retoma os objetivos, avalia as hipóteses e aponta limitações e trabalhos futuros.")]


def metodo() -> list:
    return [("h2", "3.1", "Caracterização da pesquisa"),
            ("p", "A pesquisa é classificada segundo os eixos de {cite:gil2002}, a tipologia de pesquisa em Computação de {cite:wazlawick2017} e a lógica de argumentação de {cite:volpato2017}. O quadro a seguir resume a classificação."),
            ("tab", "Caracterização da pesquisa", ["Eixo", "Classificação", "Justificativa"], CLASSIFICACAO,
             "Elaborado pelo autor (2026), com base em Gil (2002), Wazlawick (2017) e Volpato (2017)."),
            ("p", "O universo da pesquisa é a frota do Poder Executivo estadual atendida pela rede credenciada de manutenção gerida pela Secretaria de Estado da Administração. "
                  "Como a pesquisa usa todas as ordens de serviço registradas de outubro de 2020 a agosto de 2026, não há amostragem: o estudo é censitário, com 77.867 ordens de serviço. "
                  "O painel mensal usado na previsão acompanha 5.914 veículos. A otimização trabalha com um recorte, uma instância de 2.000 veículos sorteados da base em um horizonte de 36 meses."),
            ("p", "Os dados foram obtidos por acesso autorizado aos sistemas da Secretaria, exportados e preservados em arquivo somente leitura, com resumo criptográfico SHA-256 para verificar a integridade. "
                  "Não houve questionários, entrevistas nem coleta de dados com pessoas. Os dados pessoais foram pseudonimizados antes da análise, conforme o protocolo descrito neste capítulo."),
            ("p", "A análise segue as fases do CRISP-DM. Cada hipótese tem um teste definido antes da execução: comparação pareada com intervalo de confiança por *bootstrap* e teste de Wilcoxon para os modelos, "
                  "medidas de fidelidade e de estabilidade para as explicações e solução exata pelo *solver* HiGHS para a otimização. As seções seguintes descrevem a base, o saneamento e os protocolos de validação.")]


def conclusao_objetivos() -> list:
    return [("h2", "13.1", "Retomada dos objetivos e resposta à pergunta"),
            ("p", "O objetivo geral foi atendido. A arquitetura foi construída, calibrada e avaliada com os dados de Santa Catarina, e o código e os resultados estão documentados no repositório público do projeto. "
                  "O quadro a seguir indica onde cada objetivo específico foi tratado e o que o trabalho entregou."),
            ("tab", "Objetivos específicos e entregas", ["Objetivo específico", "Capítulo", "Entrega"],
             [[f"{l}) {t}", cap, ENTREGAS[l]] for l, t, cap in OBJETIVOS], "Elaborado pelo autor (2026)."),
            ("p", "Em resposta à pergunta de pesquisa, a arquitetura mostrou-se viável e auditável. No cenário simulado, a otimização reduziu o custo esperado frente à prática reconstruída. "
                  "A integração de fontes trouxe ganho preditivo pequeno, e as explicações de SHAP e LIME divergiram mais do que o critério da hipótese admitia. "
                  "Por isso, o trabalho recomenda usar as explicações como apoio à revisão humana, e não como justificativa única de uma decisão administrativa.")]


def conclusao_futuros(numero: str) -> list:
    return [("h2", numero, "Limitações e trabalhos futuros"),
            ("p", "O trabalho tem quatro limitações principais. A economia estimada vem de uma simulação contrafactual e só pode ser confirmada em uma implantação real. "
                  "Os dados vêm de um único ente federativo e de registros administrativos digitados nas oficinas, sem telemetria dos veículos. "
                  "A avaliação das explicações usou medidas computacionais, sem teste com gestores ou auditores. "
                  "Na pesquisa bibliográfica sistemática, a triagem foi feita por regras automáticas e ainda não passou por dupla avaliação humana."),
            ("p", "Essas limitações orientam os trabalhos futuros:"),
            ("ul", ["Testar as hipóteses exploratórias E1 a E3, já pré-registradas, com os dados de 2026.",
                    "Implantar a política prescritiva de forma piloto em um órgão e medir a economia efetiva.",
                    "Avaliar as explicações com gestores e auditores, em um estudo com usuários.",
                    "Incorporar dados de telemetria e verificar se o ganho de integrar fontes aumenta.",
                    "Integrar a mineração de processos ao modelo de decisão, lacuna apontada pela revisão sistemática.",
                    "Replicar a arquitetura em outros entes federativos com bases administrativas compatíveis.",
                    "Concluir a dupla avaliação humana da revisão sistemática e calcular a concordância entre os avaliadores."])]


# ───────────────────────── HTML ─────────────────────────
def _md_html(t: str) -> str:
    t = _html.escape(t, quote=False)
    t = re.sub(r"\{cite:(\w+)\}", lambda m: REF[m.group(1)][0], t)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def html(blocos: list, quadro: str | None = None) -> str:
    """quadro: numeração ABNT do quadro do bloco (por exemplo "3.1")."""
    h = []
    for b in blocos:
        if b[0] in ("h2", "h3"):
            h.append(f"<{b[0]}>{b[1]} {_html.escape(b[2])}</{b[0]}>")
        elif b[0] == "p":
            h.append(f"<p>{_md_html(b[1])}</p>")
        elif b[0] == "pergunta":
            h.append(f'<p style="margin-left: 1.25cm; text-indent: 0;">“{_md_html(b[1])}”</p>')
        elif b[0] == "ol":
            h.append('<ul style="list-style: none;">' + "".join(f"<li>{l}) {_md_html(t)}</li>" for l, t in b[1]) + "</ul>")
        elif b[0] == "ul":
            h.append("<ul>" + "".join(f"<li>{_md_html(t)}</li>" for t in b[1]) + "</ul>")
        elif b[0] == "tab":
            _, leg, cab, linhas, fonte = b
            h.append(f'<p class="sem-recuo" style="font-size: 10pt; margin: 10px 0 3px; text-align: center;">Quadro{" " + quadro if quadro else ""} – {_html.escape(leg)}</p>')
            h.append('<table style="font-size: 9pt;"><tr>' + "".join(f"<th>{_html.escape(c)}</th>" for c in cab) + "</tr>"
                     + "".join("<tr>" + "".join(f'<td style="text-align: left;">{_md_html(c)}</td>' for c in l) + "</tr>" for l in linhas) + "</table>")
            h.append(f'<p class="sem-recuo" style="font-size: 10pt; margin-bottom: 8px;">Fonte: {_md_html(fonte)}</p>')
    return "\n".join(h)


def inserir_referencias(doc: str) -> str:
    import pbs_secao
    return pbs_secao.inserir_referencias(doc, refs=[(BUSCA_REF[k], v[1]) for k, v in REF.items()])


# ───────────────────────── LaTeX ─────────────────────────
_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def _md_tex(t: str) -> str:
    cites = []
    t = re.sub(r"\{cite:(\w+)\}", lambda m: cites.append(m.group(1)) or f"\x00{len(cites) - 1}\x00", t)
    t = "".join(_ESC.get(c, c) for c in t).replace("–", "--").replace("“", "``").replace("”", "''")
    t = re.sub(r"\*(.+?)\*", r"\\textit{\1}", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"\\citeonline{{{cites[int(m.group(1))]}}}", t)


def latex(blocos: list, origem: str) -> str:
    L = [f"% Gerado por scripts/tcc_estrutura.py ({origem}). Não editar à mão: altere o script e rode-o de novo.", ""]
    for b in blocos:
        if b[0] == "h2":
            L += [f"\\section{{{_md_tex(b[2])}}}", ""]
        elif b[0] == "h3":
            L += [f"\\subsection{{{_md_tex(b[2])}}}", ""]
        elif b[0] == "p":
            L += [_md_tex(b[1]), ""]
        elif b[0] == "pergunta":
            L += ["\\begin{quote}", f"``{_md_tex(b[1])}''", "\\end{quote}", ""]
        elif b[0] == "ol":
            L += ["\\begin{itemize}"] + [f"  \\item[{l})] {_md_tex(t)}" for l, t in b[1]] + ["\\end{itemize}", ""]
        elif b[0] == "ul":
            L += ["\\begin{itemize}"] + [f"  \\item {_md_tex(t)}" for t in b[1]] + ["\\end{itemize}", ""]
        elif b[0] == "tab":
            _, leg, cab, linhas, fonte = b
            larg = {3: ["0.18", "0.27", "0.47"]}.get(len(cab), ["%.2f" % (0.92 / len(cab))] * len(cab))
            L += ["\\begin{table}[H]", "\\centering", f"\\caption{{{_md_tex(leg)}}}", "\\footnotesize",
                  "\\begin{tabular}{" + "".join(f"|p{{{w}\\textwidth}}" for w in larg) + "|}", "\\hline",
                  " & ".join(f"\\textbf{{{_md_tex(c)}}}" for c in cab) + " \\\\ \\hline"]
            L += [" & ".join(_md_tex(c) for c in l) + " \\\\ \\hline" for l in linhas]
            L += ["\\end{tabular}", f"\\fonte{{{_md_tex(fonte)}}}", "\\end{table}", ""]
    return "\n".join(L) + "\n"


ARQS = {
    "Secao01_ProblemaObjetivos.tex": (lambda: intro(), "introdução: problema, justificativa e objetivos"),
    "Secao01_EstruturaTrabalho.tex": (lambda: estrutura_trabalho(""), "introdução: estrutura do trabalho"),
    "Secao03_Caracterizacao.tex": (lambda: metodo(), "metodologia: caracterização da pesquisa"),
    "Secao13_Objetivos.tex": (lambda: conclusao_objetivos(), "conclusão: retomada dos objetivos"),
    "Secao13_TrabalhosFuturos.tex": (lambda: conclusao_futuros(""), "conclusão: limitações e trabalhos futuros"),
}


def gravar_latex() -> list[str]:
    for nome, (f, origem) in ARQS.items():
        texto = latex(f(), origem)
        assert texto.count("{") == texto.count("}"), nome
        (OV / "Textuais" / nome).write_text(texto, encoding="utf-8")
    return list(ARQS)


if __name__ == "__main__":
    print("Overleaf:", ", ".join(gravar_latex()))
