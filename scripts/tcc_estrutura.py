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
    "wazlawick2014": ("Wazlawick (2014)", "WAZLAWICK, R. S. <strong>Metodologia de pesquisa para ciência da computação</strong>. 2. ed. Rio de Janeiro: Elsevier, 2014. ISBN 978-85-352-7782-1."),
    "volpato2017": ("Volpato (2017)", "VOLPATO, G. L. <strong>Método lógico para redação científica</strong>. 2. ed. rev. e atual. Botucatu: Best Writing, 2017. ISBN 978-85-64201-12-5."),
}
BUSCA_REF = {"gil2002": "como elaborar projetos de pesquisa", "wazlawick2014": "metodologia de pesquisa para ciência da computação",
             "volpato2017": "método lógico para redação científica"}

PERGUNTA = ("Como conceber, validar e avaliar uma arquitetura computacional analítico-prescritiva orientada por dados administrativos disponibilizados "
            "que integre aprendizado de máquina probabilístico, inteligência artificial explicável, teoria dos grafos e otimização inteira mista, "
            "de modo a estimar condicionalmente a probabilidade de ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina "
            "(definição operacional única, distinta da previsão no próximo mês-calendário) e seu custo esperado, avaliar políticas contrafactuais em cenário simulado sob restrições fiscais "
            "e fornecer suporte computacional à priorização e à revisão humana na gestão de frotas no setor público?")

OBJETIVOS = [
    ("a", "Auditar e sanear a base de ordens de serviço, patrimônio e abastecimento, corrigindo hodômetros inconsistentes e classificações de manutenção divergentes.", "Cap. 3"),
    ("b", "Avaliar a estabilidade do detector de anomalias *Isolation Forest* entre sementes aleatórias e sua aderência às glosas da fiscalização.", "Cap. 4"),
    ("c", "Treinar, avaliar a calibração e comparar modelos de aprendizado de máquina que preveem condicionalmente a ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina (não equivalente ao próximo mês-calendário) e o custo esperado, sob validação temporal fora do tempo (Protocolo B), complementada por análise de estabilidade em nível de OS (Protocolo A).", "Caps. 5 e 6"),
    ("d", "Medir o ganho preditivo de integrar o cadastro patrimonial às ordens de serviço (M vs. M+P) e documentar a restrição temporal que impediu incluir o abastecimento no holdout 2025–2026.", "Cap. 6"),
    ("e", "Comparar as explicações de SHAP e LIME quanto à fidelidade, à estabilidade e à concordância entre os dois métodos.", "Cap. 8"),
    ("f", "Formular e resolver um modelo de programação linear inteira mista (MILP) em instância contrafactual simulada (S0) que planeje as intervenções sob limites de orçamento e de capacidade das oficinas.", "Cap. 9"),
    ("g", "Mapear a rede entre veículos e oficinas credenciadas e identificar comunidades e concentração de mercado.", "Cap. 10"),
]
ENTREGAS = {
    "a": "Base auditada e saneada (350.737 itens / 77.867 OSs sem descartes na carga): 6.791 regressões negativas de hodômetro identificadas em 70.183 transições consecutivas de OS (3.111 veículos únicos) e 1.791 transições veículo-mês (1.263 veículos) saneadas por truncamento monotônico no painel longitudinal.",
    "b": "Detector calibrado, com estabilidade medida entre sementes. A aderência às glosas ficou para o teste confirmatório com os dados de 2026.",
    "c": "Modelos de previsão condicional de manutenção corretiva na próxima visita mensal ativa (distinta do próximo mês-calendário) e de custo comparados sob validação temporal (Protocolo B, com Protocolo A como análise complementar de estabilidade em nível de OS), acompanhados de análise operacional por limiares, custo de falsos negativos e benefício líquido. O resultado de H2 está na síntese das hipóteses.",
    "d": "Estudo de ablação restrito a M versus M+P (abastecimento não testado por ausência de sobreposição temporal com o holdout 2025–2026; integração multimodal completa M+P+A permanece não avaliada). O resultado de H1 está na síntese das hipóteses.",
    "e": "Medidas computacionais de fidelidade local, estabilidade e concordância entre SHAP e LIME (sem avaliação com usuários humanos, listada como trabalho futuro). O resultado da hipótese H4 está na síntese das hipóteses, a seguir.",
    "f": "Instância semissintética S0 resolvida à otimalidade matemática pelo HiGHS (redução contrafactual simulada de 13,66% frente à prática reconstruída que executa apenas obrigatórias), separando-se ótimo matemático da instância, margem residual frente à heurística gulosa viável (R$ 848,32 / 0,002%) e ausência de validação de benefício operacional real para a SEA/SC. O resultado de H3 está na síntese das hipóteses.",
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
         ("p", "A justificativa tem três dimensões. A primeira é econômica. Entre outubro de 2020 e agosto de 2026, a base reúne 77.867 ordens de serviço e R$ 138,76 milhões aprovados em manutenção (dos quais R$ 131,51 milhões efetivamente liquidados/faturados em 60.114 OSs COBRADAS e R$ 7,25 milhões em 17.753 OSs substituídas, canceladas, reprovadas ou bloqueadas). "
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
          ("p", "Desenvolver, avaliar e documentar uma arquitetura computacional analítico-prescritiva de apoio à decisão para a manutenção da frota veicular do setor público, "
                "com base em dados longitudinais do Estado de Santa Catarina, integrando detecção de anomalias, previsão probabilística de ocorrência de manutenção corretiva no próximo mês ativo e de seu custo esperado, "
                "explicabilidade algorítmica, análise de redes e otimização inteira mista em cenário contrafactual sob restrições de orçamento e de capacidade."),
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
                  "O capítulo 12 retoma os objetivos, avalia as hipóteses e aponta limitações e trabalhos futuros, enquanto a galeria complementar de figuras é apresentada no Apêndice D.")]


def metodo() -> list:
    return [("h2", "3.1", "Caracterização da pesquisa"),
            ("p", "A pesquisa é classificada segundo os eixos de {cite:gil2002}, a tipologia de pesquisa em Computação de {cite:wazlawick2014} e a lógica de argumentação de {cite:volpato2017}. O quadro a seguir resume a classificação."),
            ("tab", "Caracterização da pesquisa", ["Eixo", "Classificação", "Justificativa"], CLASSIFICACAO,
             "Elaborado pelo autor (2026), com base em Gil (2002), Wazlawick (2014) e Volpato (2017)."),
            ("p", "O universo da pesquisa corresponde aos registros administrativos disponibilizados pela Secretaria de Estado da Administração (SEA/SC) para a frota do Poder Executivo estadual atendida pela rede credenciada entre outubro de 2020 e agosto de 2026 (77.867 ordens de serviço, 350.737 itens e 34.280 registros patrimoniais). "
                  "Essa base histórica é censitária exclusivamente em relação ao universo de registros disponibilizados para o estudo — não necessariamente a todos os eventos reais da frota —, e o termo censitário não se estende aos experimentos baseados em recortes ou instâncias simuladas, como o painel longitudinal (5.914 veículos) ou a instância semissintética de otimização S0 (2.000 veículos sorteados em horizonte de 36 meses)."),
            ("p", "Para eliminar qualquer ambiguidade entre os experimentos, o quadro seguinte consolida a unidade de análise de cada frente empírica, diferenciando ainda a validação temporal fora do tempo (divisão treino/teste em períodos distintos da mesma administração) da validação externa institucional (em outra administração ou população, não realizada neste trabalho):"),
            ("tab", "Unidades de análise por experimento", ["Experimento", "Unidade de análise", "Escopo e protocolo"],
             [["Detecção de anomalias (Cap. 4)", "Ordem de serviço (OS)", "77.867 OSs únicas (350.737 itens vinculados)"],
              ["Classificação preditiva (Cap. 5)", "Veículo-mês (visita ativa)", "42.278 obs. (4.754 no holdout fora do tempo — Protocolo B); estabilidade complementar em nível de OS (Protocolo A)"],
              ["Regressão de custos (Cap. 6)", "Observação de manutenção (veículo-mês)", "42.278 obs. (4.754 no holdout fora do tempo; subamostra de 12.000 no confronto SVR-RBF)"],
              ["Análise de redes (Cap. 10)", "Relação veículo-oficina e co-ocorrência de subsistemas", "7.291 veículos × 1.039 oficinas (rede bipartida) e co-ocorrência de subsistemas em OSs"],
              ["Otimização prescritiva (Cap. 9)", "Veículo-mês na instância S0", "Recorte semissintético de 2.000 veículos × 36 meses (72.000 variáveis binárias; eficácia nominal η = 1,0)"],
              ["Pesquisa bibliográfica preliminar (Seção 2.3)", "Estudo científico", "245 registros incluídos por triagem automatizada preliminar (pendente de dupla conferência humana)"]],
             "Elaborado pelo autor (2026)."),
            ("p", "Os dados foram obtidos por acesso autorizado aos sistemas da Secretaria, exportados e preservados em arquivo somente leitura, com resumo criptográfico SHA-256 para verificar a integridade. "
                  "Não houve questionários, entrevistas nem coleta de dados com pessoas. Os dados pessoais foram pseudonimizados antes da análise, conforme o protocolo descrito neste capítulo."),
            ("p", "A análise segue as fases do CRISP-DM. Cada hipótese tem um teste definido antes da execução: comparação pareada com intervalo de confiança por *bootstrap* e teste de Wilcoxon para os modelos, "
                  "medidas de fidelidade e de estabilidade para as explicações e solução exata pelo *solver* HiGHS para a otimização. As seções seguintes descrevem a base, o saneamento e os protocolos de validação.")]


def conclusao_objetivos() -> list:
    return [("h2", "12.1", "Retomada dos objetivos e resposta à pergunta"),
            ("p", "O objetivo geral foi atendido. A arquitetura foi construída, calibrada e avaliada com os dados de Santa Catarina, e o código e os resultados estão documentados no repositório público do projeto. "
                  "O quadro a seguir indica onde cada objetivo específico foi tratado e o que o trabalho entregou."),
            ("tab", "Objetivos específicos e entregas", ["Objetivo específico", "Capítulo", "Entrega"],
             [[f"{l}) {t}", cap, ENTREGAS[l]] for l, t, cap in OBJETIVOS], "Elaborado pelo autor (2026)."),
            ("p", "Em resposta à pergunta de pesquisa, os resultados demonstram a viabilidade computacional de integrar dados administrativos, modelos preditivos, explicabilidade, análise de redes e otimização na gestão de frotas. "
                  "A contribuição empírica, porém, é delimitada: a previsão estima a ocorrência de manutenção corretiva na próxima visita mensal ativa à oficina, e não no mês-calendário para toda a frota. "
                  "A integração do histórico de manutenção com o cadastro patrimonial (M vs. M+P; abastecimento não testado por ausência de sobreposição temporal) produziu ganho pequeno na classificação, enquanto a melhora na previsão de custo não foi robusta. "
                  "As explicações SHAP e LIME não atingiram os critérios de concordância e fidelidade definidos para a pesquisa; por isso, recomenda-se empregar as previsões e explicações estritamente como apoio à revisão humana e à priorização, e jamais como justificativa automática de decisão administrativa."),
            ("p", "Na instância semissintética S0, o MILP encontrou a solução ótima sob os parâmetros adotados e reduziu o custo esperado em 13,66% frente à política reconstruída que executa apenas as manutenções obrigatórias. "
                  "Essa redução é simulada, depende, entre outras premissas, de eficácia preventiva nominal η = 1,0 e não foi observada em operação. "
                  "Sob as mesmas restrições, a heurística gulosa apresentou custo praticamente igual ao do MILP, com diferença de R$ 848,32. "
                  "Portanto, os resultados sustentam a viabilidade matemática do modelo, mas não comprovam economia operacional nem vantagem prática relevante sobre a heurística."),
            ("p", "A revisão bibliográfica sistemática também deve ser interpretada como preliminar: a triagem humana independente ainda não foi realizada, parte dos textos completos não foi recuperada e uma das bases previstas não foi consultada. "
                  "As conclusões da dissertação ficam, assim, circunscritas aos dados administrativos de Santa Catarina e aos experimentos efetivamente reproduzíveis. "
                  "Estudos futuros devem completar a revisão, avaliar as explicações com usuários e testar os modelos e a política prescritiva em dados externos e em piloto prospectivo.")]


def conclusao_futuros(numero: str) -> list:
    return [("h2", numero, "Limitações e trabalhos futuros"),
            ("p", "O trabalho apresenta quatro limitações centrais que delimitam o alcance de suas conclusões. Primeiro, a economia estimada pelo MILP provém de uma simulação contrafactual em instância semissintética (S0), sem mensuração direta de disponibilidade operacional nem validação prospectiva em campo. "
                  "Segundo, os dados provêm de um único ente federativo e de registros administrativos digitados em oficinas (sem telemetria veicular e sem sobreposição temporal do abastecimento com o holdout 2025–2026). "
                  "Terceiro, a avaliação das explicações SHAP e LIME foi exclusivamente computacional, sem estudo empírico de utilidade com gestores ou auditores. "
                  "Quarto, na pesquisa bibliográfica sistemática, a triagem foi executada por protocolo automatizado auditável e ainda requer dupla avaliação humana independente com cálculo de concordância."),
            ("p", "Essas limitações estruturam uma agenda de trabalhos futuros organizada em quatro frentes, conectando cada lacuna a um desenho de estudo e a métricas objetivas de sucesso:"),
            ("ul", ["Validação prospectiva da política prescritiva (piloto controlado): implantar a política de agendamento em piloto controlado em órgão ou subfrota selecionada, com grupo de comparação sob prática vigente e medição pré-registrada de custo realizado por veículo-mês, proporção de manutenções corretivas, tempo real de indisponibilidade, cumprimento das revisões obrigatórias e adesão dos gestores.",
                    "Validação externa, telemetria e integração temporal completa (M+P+A): incorporar telemetria embarcada e extrair séries contemporâneas de abastecimento (2025–2026) para reavaliar H1 em configuração completa (M+P+A), além de replicar a arquitetura em outros órgãos ou entes federativos separando validação temporal de validação externa institucional (incluindo o teste confirmatório das hipóteses exploratórias E1 a E3 com os dados de 2026).",
                    "Calibração operacional e robustez do modelo MILP: substituir gradualmente os parâmetros semissintéticos de S0 por custos, tempos de indisponibilidade, capacidades regionais de oficina e eficácia preventiva (η) estimados da operação real, avaliando cenários de sensibilidade e confrontando o MILP com políticas vigentes e heurísticas viáveis em custo, risco residual e tempo de solução.",
                    "Avaliação de XAI com usuários, mineração de processos e dupla triagem da PBS: conduzir estudo controlado com gestores de frota e auditores sobre casos reais anonimizados — medindo acurácia na identificação de risco, tempo de análise, consistência interavaliadores e confiança calibrada —, integrar mineração de processos ao fluxo decisório e concluir a dupla triagem humana independente na revisão sistemática com cálculo do kappa de Cohen (COHEN, 1960) ou alfa de Krippendorff."])]


# ───────────────────────── HTML ─────────────────────────
def _md_html(t: str) -> str:
    t = _html.escape(t, quote=False)
    t = re.sub(r"\{cite:(\w+)\}", lambda m: REF[m.group(1)][0], t)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def html(blocos: list, quadro: str | None = None) -> str:
    """quadro: numeração ABNT inicial do quadro do bloco (por exemplo "3.1", incrementando para "3.2" se houver mais de um)."""
    h, q_idx = [], 0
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
            q_label = ""
            if quadro:
                if "." in quadro:
                    cap_q, num_q = quadro.rsplit(".", 1)
                    q_label = f" {cap_q}.{int(num_q) + q_idx}"
                else:
                    q_label = f" {quadro}"
            q_idx += 1
            h.append(f'<p class="sem-recuo" style="font-size: 10pt; margin: 10px 0 3px; text-align: center;">Quadro{q_label} – {_html.escape(leg)}</p>')
            h.append('<table style="font-size: 10pt;"><tr>' + "".join(f"<th>{_html.escape(c)}</th>" for c in cab) + "</tr>"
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
