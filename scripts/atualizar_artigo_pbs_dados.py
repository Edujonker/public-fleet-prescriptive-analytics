#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atualiza o artigo da PBS (Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.docx) com os dados atuais
da revisão e com as análises novas:

  - números de resultados e tabelas recalculados de revisao_sistematica/ (a versão anterior usava uma execução com 274
    inclusões, e várias proporções tinham 274 como base);
  - pergunta primária e cinco perguntas secundárias do protocolo executado;
  - estrutura PICOC da pergunta (Santos, Pimenta e Nobre, 2007; Kitchenham e Charters, 2007) e campos de comparação e
    desfecho (revisao_sistematica/dados/09b_picoc.csv, scripts/pbs_picoc.py);
  - modelo de qualidade: índice normalizado, faixas, alfa de Cronbach, viés de tamanho do texto, sensibilidade e viés de
    disponibilidade (revisao_sistematica/modelo_qualidade/resultados.json, scripts/pbs_modelo_qualidade.py);
  - plano de dupla avaliação humana com kappa de Cohen;
  - rótulos de Q1–Q4 alinhados ao código que os pontua, numeração das tabelas em ordem e resumo sem negrito no corpo.

Os parágrafos são localizados pelo início do texto (versão antiga ou nova), e as inserções só ocorrem uma vez.
Faz cópia de segurança do .docx e gera o PDF pelo LibreOffice. Uso: .venv/bin/python scripts/atualizar_artigo_pbs_dados.py
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
ART = ROOT / "Metodologia de Pesquisa" / "artigo_pbs_prescritiva_xai_governanca.docx"
RS = ROOT / "revisao_sistematica"


def br(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(a, b, d=1):
    return br(100 * a / b, d) + "%"


EXTENSO = {1: "um", 2: "dois", 3: "três", 4: "quatro", 5: "cinco", 6: "seis", 7: "sete", 8: "oito", 9: "nove"}


def num(k):
    return EXTENSO.get(k, br(k))


# ───────────────────────── utilitários de docx ─────────────────────────
def set_text(p: Paragraph, texto: str):
    if not p.runs:
        p.add_run(texto)
        return
    p.runs[0].text = texto
    for r in p.runs[1:]:
        r.text = ""


def achar(doc, padrao: str) -> Paragraph | None:
    rx = re.compile(padrao)
    return next((p for p in doc.paragraphs if rx.match(p.text.strip())), None)


def depois(ancora, modelo: Paragraph, texto: str, negrito=None) -> Paragraph:
    """Insere um parágrafo com a formatação de `modelo` logo após `ancora` (parágrafo ou tabela)."""
    el = copy.deepcopy(modelo._p)
    for r in el.findall("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r")[1:]:
        el.remove(r)
    alvo = ancora._p if isinstance(ancora, Paragraph) else ancora._tbl
    alvo.addnext(el)
    p = Paragraph(el, modelo._parent)
    set_text(p, texto)
    if negrito is not None and p.runs:
        p.runs[0].bold = negrito
    return p


def tabela_depois(ancora: Paragraph, modelo: Table, linhas: list[list[str]]) -> Table:
    el = copy.deepcopy(modelo._tbl)
    ancora._p.addnext(el)
    t = Table(el, ancora._parent)
    preencher(t, linhas)
    return t


def set_cell(c, texto):
    ps = c.paragraphs
    set_text(ps[0], texto)
    for p in ps[1:]:
        p._p.getparent().remove(p._p)


def preencher(t: Table, linhas: list[list[str]]):
    """linhas[0] é o cabeçalho; as demais substituem as linhas de dados, copiando a formatação da última linha."""
    for c, v in zip(t.rows[0].cells, linhas[0]):
        set_cell(c, v)
    modelo = copy.deepcopy(t.rows[-1]._tr)
    for r in list(t.rows[1:]):
        t._tbl.remove(r._tr)
    for lin in linhas[1:]:
        tr = copy.deepcopy(modelo)
        t._tbl.append(tr)
        for c, v in zip(t.rows[-1].cells, lin):
            set_cell(c, v)


def tabela_apos_legenda(doc, legenda_rx: str) -> Table:
    """Tabela que vem logo após o parágrafo de legenda."""
    p = achar(doc, legenda_rx)
    el = p._p.getnext()
    while el is not None and not el.tag.endswith("}tbl"):
        el = el.getnext()
    return Table(el, p._parent)


# ───────────────────────── dados ─────────────────────────
def carregar():
    import pbs_secao
    D = pbs_secao.dados()
    M = json.loads((RS / "modelo_qualidade" / "resultados.json").read_text(encoding="utf-8"))
    K = json.loads((RS / "picoc_resumo.json").read_text(encoding="utf-8"))
    P = json.loads((RS / "resultados_prisma.json").read_text(encoding="utf-8"))
    return D, M, K, P


def main():
    D, M, K, P = carregar()
    n = D["n"]
    ml, xai, gov, pub, dom, ano = D["ml"], D["xai"], D["gov"], D["publico"], D["dominio"], D["anos"]
    rec = D["rec_bases"] + D["rec_outros"] + D["sb_rec"]
    nrec = D["nrec_bases"] + D["nrec_outros"] + D["sb_nrec"]
    Q, q2 = M["qualidade"], D["q"]
    vd = M["funil"]["vies_disponibilidade"]
    sens = Q["sensibilidade"]
    C, O, X = K["comparacao"], K["desfecho"], K["cruzamentos"]
    ev = {k: D[k] for k in ("conceitual", "caso_real", "prototipo")}
    import csv
    from collections import Counter
    ext = list(csv.DictReader(open(RS / "dados" / "09_extracao_qualidade.csv", encoding="utf-8-sig"), delimiter=";"))
    evid = Counter(x.strip() for r in ext for x in r["evidencia"].split(";") if x.strip())
    qtot = Counter(int(r["Q_total"]) for r in ext)

    bak = ROOT / "backup_arquivos_desatualizados" / f"arquivados_{date.today():%Y%m%d}" / "Metodologia de Pesquisa"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ART, bak / f"artigo_pbs_prescritiva_xai_governanca_backup_{datetime.now():%Y%m%d_%H%M}.docx")
    doc = docx.Document(str(ART))
    corpo = achar(doc, r"^A busca identificou")            # modelo de parágrafo de texto
    ja_tem_picoc = any("estrutura PICOC" in p.text for p in doc.paragraphs)

    # ── resumo: só "Resumo." e "Palavras-chave:" em negrito
    pr = achar(doc, r"^Resumo\.")
    kw = pr.text.split("Palavras-chave:", 1)[1].strip() if "Palavras-chave:" in pr.text else \
        "analítica prescritiva; inteligência artificial explicável; governança de dados; setor público; revisão sistemática."
    resumo = (f"Este artigo apresenta os resultados preliminares de uma Pesquisa Bibliográfica Sistemática (PBS) sobre a integração de analítica prescritiva, Inteligência Artificial Explicável (XAI) e governança de dados no setor público. "
              f"A revisão seguiu um protocolo predefinido, a estrutura PICOC para a pergunta e as diretrizes PRISMA 2020. "
              f"Foram identificados {D['id_bases'] + D['id_outros']} registros e, após deduplicação, critérios objetivos, triagem, leitura do texto completo e snowballing, foram incluídos {n} estudos, dos quais {D['publico_ctx']} tratam do contexto público. "
              f"A literatura concentra-se em redes neurais e ensembles de árvores, com SHAP e LIME como técnicas dominantes de explicabilidade, mas {pct(D['v_nenhuma'], n)} dos estudos não validam a explicação e só {num(D['problema'].get('Otimização e prescrição', 0))} tratam de otimização ou prescrição. "
              f"Apenas {num(D['pm'])} estudo integra Mineração de Processos a um modelo de decisão, e apenas {num(X['picoc completo no setor público'])} reúne, no setor público, comparação com outra abordagem, avaliação da explicação e medida do resultado da decisão. "
              "Conclui-se que há base técnica para soluções híbridas, mas faltam evidências de prescrição, de validação da explicação com quem decide e de implantação em órgãos públicos. "
              "A triagem foi automatizada e ainda depende de validação humana independente.")
    for r in pr.runs[1:]:
        r.text = ""
    pr.runs[0].text, pr.runs[0].bold = "Resumo.", True
    pr.add_run(" " + resumo + "\n").bold = False
    pr.add_run("Palavras-chave:").bold = True
    pr.add_run(" " + kw).bold = False

    # ── pergunta de pesquisa (protocolo executado)
    set_text(achar(doc, r"^Diante disso, este artigo responde"),
             "Diante disso, este artigo responde à seguinte pergunta primária: que abordagens, técnicas ou arquiteturas de suporte à decisão integram analítica preditiva ou prescritiva, "
             "ou Mineração de Processos, com XAI, e como tratam governança de dados, privacidade e transparência em contextos do setor público? "
             "Cinco questões secundárias detalham a análise. A SQ1 trata dos problemas e das técnicas abordados; a SQ2, da combinação da Mineração de Processos com previsão, prescrição ou otimização; "
             "a SQ3, das técnicas de XAI, de seus públicos e das formas de validação; a SQ4, dos mecanismos de governança, privacidade e auditabilidade; "
             "e a SQ5, das evidências e dos requisitos para transferir essas abordagens a órgãos públicos, inclusive na gestão de frotas.")

    # ── resultados
    set_text(achar(doc, r"^A busca identificou"),
             f"A busca identificou {D['id_bases'] + D['id_outros']} registros. Desse total, {D['id_bases']} vieram de bases de dados e {D['id_outros']} de outros métodos. "
             f"Após remoção de duplicidades dentro e entre grupos, restaram {D['uni_bases'] + D['uni_outros']} registros únicos. "
             f"A triagem de critérios objetivos e a triagem por título e resumo reduziram o conjunto, e foram buscados {D['buscados']} textos completos. "
             f"O snowballing identificou {D['sb_id']} novos registros ({D['sb_reg']} regressivos e {D['sb_prog']} progressivos). "
             f"Ao final, {n} estudos compunham a revisão: {D['inc_bases']} de bases, {D['inc_outros']} de outros métodos e {D['sb_inc']} de snowballing.")
    # Figura 3: funil gerado dos dados atuais (a figura anterior era de uma execução com 5.198 registros e 274 inclusões)
    fig3 = achar(doc, r"^Figura 3 –")
    if fig3 is not None:
        set_text(fig3, f"Figura 3 – Funil PRISMA da busca principal, das {D['id_bases'] + D['id_outros']} identificações às inclusões; o snowballing completa os {n} estudos.")
        el, img = fig3._p.getprevious(), ROOT / "revisao_sistematica/modelo_qualidade/fig_funil.png"
        for _ in range(3):
            if el is None:
                break
            blips = el.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
            if blips and img.exists():
                rid = blips[0].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                doc.part.related_parts[rid]._blob = img.read_bytes()
                break
            el = el.getprevious()
    lim = D["limite"]
    set_text(achar(doc, r"^(O corpus inicial revela|Os estudos incluídos são recentes)"),
             f"Os estudos incluídos são recentes: {ano.get('2026', 0)} foram publicados em 2026, {ano.get('2025', 0)} em 2025 e {ano.get('2024', 0)} em 2024. "
             f"Os anos de 2020 a 2023 somam {sum(ano.get(str(a), 0) for a in range(2020, 2024))} estudos"
             + (f", e {num(ano['2027'])} estudo traz volume datado de 2027, já publicado online" if ano.get("2027") else "") + ". "
             f"O pico de 2026 deve ser lido com cautela, porque a execução usada neste artigo tem data-limite em {lim[8:10]}/{lim[5:7]}/{lim[:4]} e a revisão continua em expansão.")
    set_text(achar(doc, r"^Do total, \d+ estudos \("),
             f"Do total, {D['publico_ctx']} estudos ({pct(D['publico_ctx'], n)}) apresentaram contexto governamental ou público. A maioria permaneceu em setores privados ou em problemas transversais de crédito, saúde, segurança, educação e indústria. "
             "Essa distribuição indica que a integração técnica já é estudada em diversos domínios, mas a aplicação direta ao setor público ainda é menor.")
    set_text(achar(doc, r"^Redes neurais e Aprendizado Profundo apareceram"),
             f"Redes neurais e Aprendizado Profundo apareceram em {ml['Redes neurais / deep learning']} estudos ({pct(ml['Redes neurais / deep learning'], n)}), seguidos por ensembles de árvores, em {ml['Ensembles de árvores']} ({pct(ml['Ensembles de árvores'], n)}), "
             f"e árvores de decisão, em {ml['Árvore de decisão']} ({pct(ml['Árvore de decisão'], n)}). Modelos lineares estavam presentes em {ml['Modelos lineares']} estudos ({pct(ml['Modelos lineares'], n)}) e LLM ou IA generativa em {ml['LLM / IA generativa']} ({pct(ml['LLM / IA generativa'], n)}). "
             "A diversidade não representa uma comparação direta de desempenho: muitos estudos combinam mais de uma técnica.")
    set_text(achar(doc, r"^SHAP foi identificado em"),
             f"SHAP foi identificado em {xai['SHAP']} estudos ({pct(xai['SHAP'], n)}) e LIME em {xai['LIME']} ({pct(xai['LIME'], n)}). Esses métodos são seguidos por importância de atributos ou permutação, em {xai['Importância de atributos / permutação']} estudos, "
             f"atenção ou saliência, em {xai['Atenção / saliência / gradientes']}, contrafactuais, em {xai['Contrafactuais']}, e regras ou árvores substitutas, em {xai['Regras / árvores substitutas']}. "
             f"Apenas {xai['Modelos interpretáveis por construção']} estudos usaram modelos interpretáveis por construção como enfoque predominante. O resultado sugere preferência por explicações pós-treinamento em modelos complexos, em vez de modelos naturalmente interpretáveis.")
    set_text(achar(doc, r"^Especialistas do domínio foram identificados"),
             f"Especialistas do domínio foram identificados como público da explicação em {pub['Especialistas do domínio']} estudos ({pct(pub['Especialistas do domínio'], n)}), seguidos por gestores e tomadores de decisão em {pub['Gestores e tomadores de decisão']} ({pct(pub['Gestores e tomadores de decisão'], n)}) "
             f"e reguladores em {pub['Reguladores']} ({pct(pub['Reguladores'], n)}). Cidadãos e usuários finais aparecem em {pub['Cidadãos e usuários finais']} trabalhos ({pct(pub['Cidadãos e usuários finais'], n)}), e auditores ou órgãos de controle em {pub['Auditores e órgãos de controle']} ({pct(pub['Auditores e órgãos de controle'], n)}). "
             "Essa distribuição revela um desequilíbrio: as explicações são projetadas sobretudo para profissionais técnicos e especialistas, e menos para os públicos legitimados a fiscalizar decisões públicas.")
    set_text(achar(doc, r"^A validação da explicação apresentou"),
             f"A validação da explicação apresentou {D['v_usuarios']} estudos com usuários ({pct(D['v_usuarios'], n)}), {D['v_metricas']} com métricas de fidelidade ou estabilidade ({pct(D['v_metricas'], n)}) e apenas {num(D['v_especialistas'])} com avaliação por especialistas ({pct(D['v_especialistas'], n)}). "
             f"Em {D['v_nenhuma']} estudos ({pct(D['v_nenhuma'], n)}) não houve forma alguma de validação. Portanto, a maioria dos estudos não demonstra que a explicação seja compreendida, útil ou capaz de apoiar uma decisão real. "
             "SHAP ou LIME podem ser tecnicamente consistentes sem, por isso, serem adequados à linguagem ou às responsabilidades de gestores e auditores.")
    set_text(achar(doc, r"^A dimensão de responsabilização foi registrada"),
             f"A dimensão de responsabilização foi registrada em {gov['Responsabilização (accountability)']} estudos ({pct(gov['Responsabilização (accountability)'], n)}), equidade e viés em {gov['Equidade e viés']} ({pct(gov['Equidade e viés'], n)}), "
             f"GDPR, LGPD ou AI Act em {gov['GDPR / LGPD / AI Act']} ({pct(gov['GDPR / LGPD / AI Act'], n)}) e técnicas de preservação de privacidade em {gov['Técnicas de preservação de privacidade']} ({pct(gov['Técnicas de preservação de privacidade'], n)}). "
             f"Supervisão humana e trilha de auditoria apareceram em {gov['Supervisão humana']} e {gov['Trilha de auditoria e registro']} estudos, respectivamente. A presença desses temas indica convergência entre explicabilidade e governança, mas não demonstra implementação integrada ou conformidade efetiva.")
    e_exp = evid["Experimento com conjunto de dados"]
    set_text(achar(doc, r"^Experimentos com conjuntos de dados representam"),
             f"Experimentos com conjuntos de dados representam a maior parte da evidência: {e_exp} estudos ({pct(e_exp, n)}). Simulações apareceram em {evid['Simulação']} ({pct(evid['Simulação'], n)}), "
             f"propostas conceituais sem avaliação em {ev['conceitual']} ({pct(ev['conceitual'], n)}), protótipos ou sistemas implantados em {ev['prototipo']} ({pct(ev['prototipo'], n)}) e estudos de caso com dados reais em {ev['caso_real']} ({pct(ev['caso_real'], n)}). "
             "Esses valores somam mais de 100% porque um estudo pode conter mais de uma modalidade de evidência.")
    g = lambda k, v: q2[k].get(v, 0)
    set_text(achar(doc, r"^Na avaliação de qualidade, \d+ estudos"),
             f"Na avaliação de qualidade, {g('Q1', '2')} estudos alcançaram o nível máximo em contexto e dados (Q1), {g('Q2', '2')} em procedimento (Q2), {g('Q3', '2')} em evidência e validação (Q3) e {g('Q4', '2')} em XAI e governança (Q4). "
             f"A dimensão mais frágil foi a de contexto e dados: {g('Q1', '0')} estudos não descreveram a origem e o tamanho dos dados de forma suficiente. "
             f"A pontuação total distribuiu-se em {qtot[8]} estudos com 8 pontos, {qtot[7]} com 7, {qtot[6]} com 6, {qtot[5]} com 5, {qtot[4]} com 4 e {num(qtot[3])} com 3, com média de {br(D['q_media'], 1)}.")
    set_text(achar(doc, r"^Os resultados são preliminares\."),
             f"Os resultados são preliminares. Nenhuma das {n} inclusões foi validada por avaliador independente até a geração deste artigo, e a dupla avaliação descrita na seção 3.3 está em andamento. "
             "Também não foi consultada a ACM Digital Library, e algumas exportações não registram a consulta exata submetida às bases. "
             f"Lida pela estrutura PICOC, a frase de busca revelou ainda um desvio: ela une governança e setor público no mesmo bloco, com OR, e o critério de inclusão repete essa escolha. Por isso o contexto público se tornou opcional e aparece em {pct(D['publico_ctx'], n)} dos incluídos.")
    set_text(achar(doc, r"^Foram buscados [\d.]+ textos completos"),
             f"Foram buscados {br(D['buscados'])} textos completos e {rec} foram recuperados ({pct(rec, D['buscados'])}); os outros {nrec} não foram recuperados, sobretudo por acesso fechado. "
             "A restrição a inglês e português pode excluir literatura relevante, sobretudo relatórios técnicos e estudos locais. O uso de bibliotecas pessoais e bases complementares pode introduzir viés de seleção. "
             "Por fim, a classificação por palavras-chave e metadados não elimina ambiguidades em veículos de baixa qualidade ou em registros incompletos.")
    s, f_ = dom["Saúde"], dom["Finanças e bancos"]
    set_text(achar(doc, r"^Os domínios mais frequentes são"),
             f"Os domínios mais frequentes são saúde ({s} estudos; {pct(s, n)}) e finanças e bancos ({f_}; {pct(f_, n)}). Cibersegurança aparece em {dom['Cibersegurança']} trabalhos, educação em {dom['Educação']}, "
             f"transporte e frotas em {dom['Transporte e frotas']}, indústria e manutenção em {dom['Indústria e manutenção']} e governo e serviços públicos em {dom['Governo e serviços públicos']}. "
             "Justiça e segurança, energia e recursos humanos e folha de pagamentos têm menor representatividade. Como as categorias não são mutuamente exclusivas, a soma dos percentuais não representa a composição de um conjunto disjunto.")
    set_text(achar(doc, r"^A presença de \d+ estudos em transporte e frotas"),
             achar(doc, r"^A presença de \d+ estudos em transporte e frotas").text.replace(re.search(r"\d+", achar(doc, r"^A presença de \d+ estudos").text).group(0), str(dom["Transporte e frotas"]), 1))
    set_text(achar(doc, r"^Os \d+ estudos que envolveram estudos com usuários|^Os \d+ estudos com usuários"),
             f"Os {D['v_usuarios']} estudos com usuários representam uma parcela importante, mas ainda minoritária [18]. O público de {pub['Especialistas do domínio']} estudos inclui especialistas do domínio, e o de {pub['Gestores e tomadores de decisão']} inclui gestores. "
             "A participação de auditores e órgãos de controle aparece com menor frequência. Em sistemas públicos de alto impacto, essa ausência é mais relevante do que em ferramentas internas. "
             "A compreensão não precisa ser idêntica para todos os públicos, mas a arquitetura deve permitir níveis de explicação proporcionais ao papel e à autoridade de cada público.")
    p101 = achar(doc, r"^Quanto à validade externa")
    set_text(p101, re.sub(r"\b\d{3,}\b textos completos não recuperados", f"{nrec} textos completos não recuperados", p101.text))
    p122 = achar(doc, r"^Esta revisão sistemática identificou")
    set_text(p122, re.sub(r"O contexto público aparece em \d+ estudos", f"O contexto público aparece em {D['publico_ctx']} estudos", p122.text))
    for p in doc.paragraphs:                                  # menções antigas ao total de inclusões
        for r in p.runs:
            r.text = re.sub(r"\bdas \d+ inclusões\b", f"das {n} inclusões", r.text)
    p123 = achar(doc, r"^A principal lacuna encontrada")
    if "resultado da decisão" not in p123.text:
        set_text(p123, p123.text + f" A análise PICOC acrescenta uma terceira lacuna: só {pct(O.get('Resultado da decisão (custo, tempo, eficiência)', 0), n)} dos estudos medem o resultado da decisão, e {num(X['picoc completo no setor público'])} estudo reúne, no setor público, comparação, avaliação da explicação e resultado da decisão.")

    # ── tabelas existentes
    dup = D["dup_bases"] + D["dup_outros"]
    preencher(tabela_apos_legenda(doc, r"^Tabela \d+ – Síntese do fluxo PRISMA"),
              [["Etapa", "N"], ["Registros identificados", br(D["id_bases"] + D["id_outros"])],
               ["Duplicatas removidas", f"{br(dup)} dentro dos grupos + {br(D['dup_entre'])} entre grupos"],
               ["Registros únicos", br(D["uni_bases"] + D["uni_outros"])],
               ["Excluídos por critérios objetivos", br(D["uni_bases"] + D["uni_outros"] - D["co_ap_bases"] - D["co_ap_outros"])],
               ["Aprovados para título e resumo", f"{br(D['co_ap_bases'])} bases + {br(D['co_ap_outros'])} outros"],
               ["Excluídos na triagem", f"{br(D['tri_exc_bases'])} bases + {br(D['tri_exc_outros'])} outros"],
               ["Textos completos buscados", br(D["buscados"])], ["Textos completos recuperados", br(rec)],
               ["Incluídos da busca principal", br(D["inc_bases"] + D["inc_outros"])], ["Incluídos por snowballing", br(D["sb_inc"])],
               ["Total incluído", br(n)]])
    preencher(tabela_apos_legenda(doc, r"^Tabela \d+ – Técnicas mais frequentes"),
              [["Eixo", "Técnica", "Estudos", "Percentual"]]
              + [["ML", a, str(ml[k]), pct(ml[k], n)] for a, k in (("Redes neurais e deep learning", "Redes neurais / deep learning"), ("Ensembles de árvores", "Ensembles de árvores"), ("Árvore de decisão", "Árvore de decisão"))]
              + [["XAI", a, str(xai[k]), pct(xai[k], n)] for a, k in (("SHAP", "SHAP"), ("LIME", "LIME"), ("Contrafactuais", "Contrafactuais"), ("Modelos interpretáveis", "Modelos interpretáveis por construção"))])
    preencher(tabela_apos_legenda(doc, r"^Tabela \d+ – Dimensões de governança"),
              [["Dimensão", "Estudos", "Percentual"]]
              + [[a, str(gov[k]), pct(gov[k], n)] for a, k in (("Responsabilização", "Responsabilização (accountability)"), ("Equidade e viés", "Equidade e viés"), ("GDPR, LGPD ou AI Act", "GDPR / LGPD / AI Act"),
                                                                ("Supervisão humana", "Supervisão humana"), ("Preservação de privacidade", "Técnicas de preservação de privacidade"),
                                                                ("Trilha de auditoria", "Trilha de auditoria e registro"), ("Blockchain", "Blockchain"), ("Documentação de modelos", "Documentação de modelos"))])
    preencher(tabela_apos_legenda(doc, r"^Tabela \d+ – Qualidade metodológica"),
              [["Dimensão", "0", "1", "2"]] + [[rot, str(g(k, "0")), str(g(k, "1")), str(g(k, "2"))] for k, rot in
                                               (("Q1", "Q1 – Contexto e dados"), ("Q2", "Q2 – Procedimento"), ("Q3", "Q3 – Evidência e validação"), ("Q4", "Q4 – XAI e governança"))])

    # ── inserções (uma vez)
    if not ja_tem_picoc:
        leg_mod, fonte_mod = achar(doc, r"^Tabela \d+ – Síntese do fluxo PRISMA"), None
        fonte_mod = next(p for p in doc.paragraphs if p.style.name == "Caption" and p.text.startswith("Fonte"))
        t4 = tabela_apos_legenda(doc, r"^Tabela \d+ – Técnicas mais frequentes")
        # 3.1: PICOC
        string = achar(doc, r'^\("prescriptive analytics"')
        a = depois(string, corpo, "Para tornar explícita a relação entre a pergunta e a busca, a pergunta primária foi escrita na estrutura PICO, que a decompõe em população, intervenção, comparação e desfecho [29]. "
                                  "Em Engenharia de Software e Computação, as diretrizes de revisão sistemática acrescentam o contexto, formando o PICOC, e admitem que a comparação seja opcional [30]. "
                                  "A Tabela 2 mostra onde cada componente entra na busca, nos critérios de inclusão e na ficha de extração.")
        leg = depois(a, leg_mod, "Tabela 2 – Pergunta primária na estrutura PICOC.")
        tp = tabela_depois(leg, t4, [["Componente", "Definição nesta PBS", "Bloco da busca", "Critério e campo da extração"],
                                     ["P: população e problema", "Decisões de gestão apoiadas por dados organizacionais, como manutenção, auditoria e compras", "Bloco 1", "CI1; domínio e problema"],
                                     ["I: intervenção", "Analítica preditiva ou prescritiva, ou Mineração de Processos, combinada com XAI", "Blocos 1 e 2", "CI1 e CI2; técnicas de ML e de XAI"],
                                     ["C: comparação", "Modelo de referência, modelo opaco, decisão humana ou prática atual", "Não entra na busca", "Campo novo: comparação"],
                                     ["O: desfecho", "Desempenho, qualidade da explicação, estudo com pessoas, resultado da decisão e auditabilidade", "Bloco 3, em parte", "CI3; validação, evidência e campo novo de desfecho"],
                                     ["C: contexto", "Setor público e governo", "Bloco 3, unido por OR à governança", "CI4; contexto público"]])
        depois(tp, fonte_mod, "Fonte: elaboração própria com base em [29] e [30], 2026.")
        # 3.3: campos novos, índice de qualidade e dupla avaliação
        p34 = achar(doc, r"^Cada estudo incluído foi classificado")
        b = depois(p34, corpo, "Dois campos foram acrescentados à ficha para completar a estrutura PICOC: a comparação, isto é, a alternativa com que o estudo compara a proposta, e o desfecho medido. Ambos foram codificados por regras explícitas sobre o texto completo. "
                               "A qualidade passou a ser resumida também por um índice normalizado, I = Σ wᵢQᵢ / (2 Σ wᵢ), que varia de 0 a 1 e separa os estudos em qualidade alta, com I ≥ 0,75, média, com 0,50 ≤ I < 0,75, e baixa, com I < 0,50. "
                               "O índice foi calculado com pesos iguais e com peso dobrado em evidência e validação, e as proporções principais foram recalculadas só com os estudos de qualidade alta, como análise de sensibilidade. "
                               "A consistência interna das quatro dimensões foi medida pelo alfa de Cronbach [32].")
        nk = M["confiabilidade"]["tamanho_amostra"]
        depois(b, corpo, "Para estimar a confiabilidade da triagem automática, foi preparada uma amostra estratificada, com semente fixa, para dupla avaliação humana e independente: 100 registros da triagem por título e resumo, metade mantidos e metade excluídos, "
                         "40 textos completos e 30 estudos para a pontuação de qualidade. A concordância será medida pelo kappa de Cohen, ponderado nas notas de qualidade [31], e o desempenho da triagem, por sensibilidade e especificidade corrigidas pela estratificação. "
                         f"Para estimar o kappa com margem de 0,15 são necessários cerca de {nk['d=0.15']} registros, e para margem de 0,10, cerca de {nk['d=0.1']}.")
        # 4.1: viés de disponibilidade
        fig3 = achar(doc, r"^Figura 3 –")
        tg = vd["grupo"]["taxa_recuperacao"]
        depois(fig3, corpo, f"A etapa que mais reduziu o conjunto foi a recuperação do texto completo: {pct(rec, D['buscados'])} dos textos buscados foram obtidos. "
                            f"A taxa de recuperação variou com a fonte, de {pct(tg['bases'], 1)} nas bases de dados a {pct(tg['outros'], 1)} nas outras fontes e {pct(tg['snowballing'], 1)} no snowballing "
                            f"(χ² = {br(vd['grupo']['chi2'], 2)}; p < 0,001; V de Cramér = {br(vd['grupo']['v_cramer'], 2)}), e não variou de forma significativa com o ano de publicação (p = {br(vd['periodo']['p'], 2)}). "
                            "O efeito é pequeno, mas indica um viés de disponibilidade a favor de textos de acesso aberto.")
        # 4.5: resultados do modelo de qualidade
        fq = tabela_apos_legenda(doc, r"^Tabela \d+ – Qualidade metodológica")
        fonte_q = Paragraph(fq._tbl.getnext(), fq._parent)
        fi, fd = Q["faixas_iguais"], Q["faixas_Q3_dobro"]
        sc = sens["proposta conceitual (sem avaliação)"]
        outras = max(abs(v["diferenca_pp"]) for k, v in sens.items() if k != "proposta conceitual (sem avaliação)")
        e = depois(fonte_q, corpo, f"O índice de qualidade classificou {fi['alta']} estudos como de qualidade alta, {fi['média']} como média e {num(fi['baixa'])} como baixa; com peso dobrado em evidência e validação, {Q['reclassificados_entre_pesos']} estudos mudam de faixa. "
                                   f"Dois resultados limitam a leitura dessas notas. O alfa de Cronbach das quatro dimensões foi de {br(Q['alfa_cronbach'], 2)}, abaixo do valor de 0,7 usualmente aceito, "
                                   f"e a nota total correlaciona-se com o tamanho do texto (ρ de Spearman = {br(Q['spearman_Q_palavras']['rho'], 2)}; p < 0,001), porque as dimensões são pontuadas por contagem de termos. "
                                   f"A análise de sensibilidade mostrou que as conclusões não dependem dos estudos mais fracos: restritas aos estudos de qualidade alta, as proporções variam no máximo {br(outras, 1)} pontos percentuais, "
                                   f"exceto as propostas conceituais, que caem de {pct(sc['todos']['p'], 1)} para {pct(sc['alta']['p'], 1)}.")
        # 4.6: comparação e desfecho
        h45 = achar(doc, r"^4\.5 ")
        h46 = depois(e, h45, "4.6 Comparação e desfecho (PICOC)")
        cmp = lambda k: C.get(k, 0)
        out = lambda k: O.get(k, 0)
        f46 = depois(h46, corpo, f"A codificação dos componentes C e O mostra que {cmp('Sem comparação identificada')} estudos ({pct(cmp('Sem comparação identificada'), n)}) não comparam a proposta com nenhuma alternativa, "
                                 f"{cmp('Modelo de referência (baseline)')} ({pct(cmp('Modelo de referência (baseline)'), n)}) comparam com um modelo de referência, {cmp('Modelo opaco x interpretável')} ({pct(cmp('Modelo opaco x interpretável'), n)}) confrontam modelos opacos e interpretáveis "
                                 f"e {cmp('Decisão humana ou prática atual')} ({pct(cmp('Decisão humana ou prática atual'), n)}) comparam com a decisão humana ou a prática atual. "
                                 f"Quanto ao desfecho, {pct(out('Desempenho preditivo'), n)} medem desempenho preditivo, {pct(out('Qualidade da explicação'), n)} medem a qualidade da explicação, {pct(out('Estudo com pessoas'), n)} envolvem pessoas por entrevistas, questionários ou estudos com usuários "
                                 f"e apenas {pct(out('Resultado da decisão (custo, tempo, eficiência)'), n)} medem o resultado da decisão, como custo, tempo ou eficiência. "
                                 f"Só {num(X['picoc completo (C, O de explicação e O de decisão)'])} estudos reúnem comparação, avaliação da explicação e resultado da decisão, e {num(X['picoc completo no setor público'])} deles no setor público. "
                                 "A codificação é automática e entra na dupla avaliação humana.")
        leg9 = depois(f46, leg_mod, "Tabela 9 – Comparação e desfecho nos estudos incluídos.")
        linhas = [["Componente", "Categoria", "Estudos", "Percentual"]]
        linhas += [["C: comparação", k, str(v), pct(v, n)] for k, v in C.items()]
        linhas += [["O: desfecho", k, str(v), pct(v, n)] for k, v in O.items()]
        t9 = tabela_depois(leg9, t4, linhas)
        depois(t9, fonte_mod, "Fonte: elaboração própria a partir dos textos completos dos estudos incluídos, 2026.")
        # referências
        ult = max((p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())), key=lambda p: int(re.match(r"^\[(\d+)\]", p.text.strip()).group(1)))
        pos = [p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())][-1]
        refs = ["[29] Santos, C.M.C.; Pimenta, C.A.M.; Nobre, M.R.C. A estratégia PICO para a construção da pergunta de pesquisa e busca de evidências. Revista Latino-Americana de Enfermagem, v.15, n.3, p.508–511, 2007. DOI: https://doi.org/10.1590/S0104-11692007000300023.",
                "[30] Kitchenham, B.; Charters, S. Guidelines for performing systematic literature reviews in software engineering. Keele; Durham: Keele University; Durham University, 2007. EBSE Technical Report EBSE-2007-01.",
                "[31] Cohen, J. A coefficient of agreement for nominal scales. Educational and Psychological Measurement, v.20, n.1, p.37–46, 1960. DOI: https://doi.org/10.1177/001316446002000104.",
                "[32] Cronbach, L.J. Coefficient alpha and the internal structure of tests. Psychometrika, v.16, n.3, p.297–334, 1951. DOI: https://doi.org/10.1007/BF02310555."]
        for r in refs:
            pos = depois(pos, ult, r)
    # referências [27] e [28] em ordem
    r27, r28 = achar(doc, r"^\[27\]"), achar(doc, r"^\[28\]")
    if r27 is not None and r28 is not None and r28._p.getnext() is r27._p:
        r28._p.addprevious(r27._p)

    # ── numeração das tabelas em ordem de aparição
    k = 0
    for p in doc.paragraphs:
        m = re.match(r"^Tabela \d+ – ", p.text)
        if m:
            k += 1
            set_text(p, re.sub(r"^Tabela \d+", f"Tabela {k}", p.text))
    doc.save(str(ART))
    print(f"artigo atualizado: {ART.relative_to(ROOT)} ({k} tabelas)")
    r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(ART.parent), str(ART)], capture_output=True, text=True, timeout=300)
    print("PDF:", "ok" if r.returncode == 0 else r.stderr[-300:])


if __name__ == "__main__":
    main()
