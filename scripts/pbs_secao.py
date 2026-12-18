#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fonte única da seção "Pesquisa Bibliográfica Sistemática (PBS)" para a qualificação, o PDF do TCC e o LaTeX do Overleaf.

Todos os números vêm dos arquivos da revisão no momento da geração:
  revisao_sistematica/resultados_prisma.json           fluxo PRISMA (identificação, seleção, snowballing, inclusão)
  revisao_sistematica/dados/09_extracao_qualidade.csv  extração e avaliação de qualidade dos estudos incluídos
  revisao_sistematica/dados/09_validacao_avaliador.csv validação humana das inclusões

Uso nos geradores:
  import pbs_secao
  pbs_secao.html("3.6", estilo="qualif")   # ou estilo="tcc"
  pbs_secao.inserir_referencias(html_doc)  # acrescenta as referências da seção que faltarem
  pbs_secao.gravar_latex()                 # overleaf_dissertacao_udesc/Textuais/Secao02_PBS.tex e entradas no referencias.bib
Linha de comando: .venv/bin/python scripts/pbs_secao.py   (grava o .tex e mostra o resumo dos números)
"""
from __future__ import annotations

import csv
import html as _html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RS = ROOT / "revisao_sistematica"
TEX = ROOT / "overleaf_dissertacao_udesc" / "Textuais" / "Secao02_PBS.tex"
BIB = ROOT / "overleaf_dissertacao_udesc" / "referencias.bib"
MARCA = "<!-- secao-pbs -->"
MARCA_FIM = "<!-- /secao-pbs -->"

# ───────────────────────── referências usadas na seção ─────────────────────────
CIT = {  # chave BibTeX: (citação autor-data ABNT, referência ABNT em HTML, entrada BibTeX)
    "page2021prisma": ("PAGE et al., 2021",
        "PAGE, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. <strong>BMJ</strong>, v. 372, p. n71, 2021. DOI: 10.1136/bmj.n71.",
        "@article{page2021prisma,\n  author  = {Page, Matthew J. and McKenzie, Joanne E. and Bossuyt, Patrick M. and Boutron, Isabelle and Hoffmann, Tammy C. and others},\n  title   = {The {PRISMA} 2020 statement: an updated guideline for reporting systematic reviews},\n  journal = {BMJ},\n  volume  = {372},\n  pages   = {n71},\n  year    = {2021},\n  doi     = {10.1136/bmj.n71}\n}"),
    "kitchenham2004": ("KITCHENHAM, 2004",
        "KITCHENHAM, B. <strong>Procedures for performing systematic reviews</strong>. Keele: Keele University, 2004. (Technical Report TR/SE-0401).",
        "@techreport{kitchenham2004,\n  author      = {Kitchenham, Barbara},\n  title       = {Procedures for Performing Systematic Reviews},\n  institution = {Keele University},\n  address     = {Keele},\n  number      = {TR/SE-0401},\n  year        = {2004}\n}"),
    "petersen2008": ("PETERSEN et al., 2008",
        "PETERSEN, K.; FELDT, R.; MUJTABA, S.; MATTSSON, M. Systematic mapping studies in software engineering. In: INTERNATIONAL CONFERENCE ON EVALUATION AND ASSESSMENT IN SOFTWARE ENGINEERING (EASE), 12., 2008, Bari. <strong>Proceedings</strong> [...]. Swindon: BCS, 2008. p. 68–77.",
        "@inproceedings{petersen2008,\n  author    = {Petersen, Kai and Feldt, Robert and Mujtaba, Shahid and Mattsson, Michael},\n  title     = {Systematic Mapping Studies in Software Engineering},\n  booktitle = {Proceedings of the 12th International Conference on Evaluation and Assessment in Software Engineering (EASE)},\n  address   = {Bari},\n  pages     = {68--77},\n  year      = {2008}\n}"),
    "wohlin2014": ("WOHLIN, 2014",
        "WOHLIN, C. Guidelines for snowballing in systematic literature studies and a replication in software engineering. In: INTERNATIONAL CONFERENCE ON EVALUATION AND ASSESSMENT IN SOFTWARE ENGINEERING (EASE), 18., 2014, London. <strong>Proceedings</strong> [...]. New York: ACM, 2014. DOI: 10.1145/2601248.2601268.",
        "@inproceedings{wohlin2014,\n  author    = {Wohlin, Claes},\n  title     = {Guidelines for Snowballing in Systematic Literature Studies and a Replication in Software Engineering},\n  booktitle = {Proceedings of the 18th International Conference on Evaluation and Assessment in Software Engineering (EASE)},\n  address   = {London},\n  publisher = {ACM},\n  year      = {2014},\n  doi       = {10.1145/2601248.2601268}\n}"),
    "santos2007pico": ("SANTOS; PIMENTA; NOBRE, 2007",
        "SANTOS, C. M. C.; PIMENTA, C. A. M.; NOBRE, M. R. C. A estratégia PICO para a construção da pergunta de pesquisa e busca de evidências. <strong>Revista Latino-Americana de Enfermagem</strong>, Ribeirão Preto, v. 15, n. 3, p. 508–511, 2007. DOI: 10.1590/S0104-11692007000300023.",
        "@article{santos2007pico,\n  author  = {Santos, Cristina Mamédio da Costa and Pimenta, Cibele Andrucioli de Mattos and Nobre, Moacyr Roberto Cuce},\n  title   = {A estratégia {PICO} para a construção da pergunta de pesquisa e busca de evidências},\n  journal = {Revista Latino-Americana de Enfermagem},\n  volume  = {15},\n  number  = {3},\n  pages   = {508--511},\n  year    = {2007},\n  doi     = {10.1590/S0104-11692007000300023}\n}"),
    "kitchenham2007guidelines": ("KITCHENHAM; CHARTERS, 2007",
        "KITCHENHAM, B.; CHARTERS, S. <strong>Guidelines for performing systematic literature reviews in software engineering</strong>. Keele; Durham: Keele University; Durham University, 2007. (EBSE Technical Report EBSE-2007-01).",
        "@techreport{kitchenham2007guidelines,\n  author      = {Kitchenham, Barbara and Charters, Stuart},\n  title       = {Guidelines for Performing Systematic Literature Reviews in Software Engineering},\n  institution = {Keele University and Durham University},\n  number      = {EBSE-2007-01},\n  year        = {2007}\n}"),
    "ferenhof2016demystifying": ("FERENHOF; FERNANDES, 2016",
        "FERENHOF, H. A.; FERNANDES, R. F. Desmistificando a revisão de literatura como base para redação científica: método Systematic Search Flow (SSF). <strong>Revista ACB: Biblioteconomia em Santa Catarina</strong>, Florianópolis, v. 21, n. 3, p. 550–563, 2016.", None),
    "ferenhof2025demystifying": ("FERENHOF; FERNANDES, 2025",
        "FERENHOF, H. A.; FERNANDES, R. F. Demystifying literature review in the AI era: updating the SSF method with Generative Artificial Intelligence support. <strong>Biblios: Journal of Librarianship and Information Science</strong>, n. 88, e003, p. 1–31, 2025. DOI: 10.5195/biblios.2025.1317.", None),
}


# ───────────────────────── dados ─────────────────────────
def _br(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _pct(a, b, d=1):
    return _br(100 * a / b, d) + "%" if b else "—"


def dados() -> dict:
    P = json.loads((RS / "resultados_prisma.json").read_text(encoding="utf-8"))
    ext = list(csv.DictReader(open(RS / "dados/09_extracao_qualidade.csv", encoding="utf-8-sig"), delimiter=";"))
    val = list(csv.DictReader(open(RS / "dados/09_validacao_avaliador.csv", encoding="utf-8-sig"), delimiter=";"))
    I = P["identificados"]
    soma = lambda pref: sum(v for k, v in I.items() if k.startswith(pref))

    def multi(col):
        c = Counter()
        for r in ext:
            for p in re.split(r"\s*;\s*", r.get(col) or ""):
                if p.strip():
                    c[p.strip()] += 1
        return c

    def tem(col, termo):
        return sum(1 for r in ext if termo in (r.get(col) or ""))
    tr, rec, ele, co = P["triagem"], P["recuperacao"], P["elegibilidade"], P["co"]
    seg = lambda g: sum(v for k, v in tr[g].items() if k.startswith("segue"))
    exc = lambda g: sum(v for k, v in tr[g].items() if k.startswith("excluído"))
    st, sel, sco = P["snowball_triagem"], P["snowball_elegibilidade"], P["snowball_co"]
    n = len(ext)
    q = [int(r["Q_total"]) for r in ext if (r.get("Q_total") or "").strip().isdigit()]
    return dict(
        data=P["data_execucao"], limite=P["data_limite_protocolo"],
        bases={k.split("|", 1)[1]: v for k, v in I.items() if k.startswith("bases|")},
        outros={k.split("|", 1)[1]: v for k, v in I.items() if k.startswith("outros|")},
        id_bases=soma("bases|"), id_outros=soma("outros|"),
        dup_bases=P["duplicatas"]["bases"], dup_outros=P["duplicatas"]["outros"], dup_entre=P["duplicatas_entre_grupos"],
        uni_bases=P["unicos"]["bases"], uni_outros=P["unicos"]["outros"],
        co_ap_bases=co["bases"].get("aprovado", 0), co_ap_outros=co["outros"].get("aprovado", 0),
        tri_seg_bases=seg("bases"), tri_exc_bases=exc("bases"), tri_seg_outros=seg("outros"), tri_exc_outros=exc("outros"),
        rec_bases=rec["bases"].get("recuperado", 0), nrec_bases=rec["bases"].get("nao_recuperado", 0),
        rec_outros=rec["outros"].get("recuperado", 0), nrec_outros=rec["outros"].get("nao_recuperado", 0),
        inc_bases=ele["bases"].get("incluído", 0), inc_outros=ele["outros"].get("incluído", 0),
        exc_el_bases=sum(v for k, v in ele["bases"].items() if k.startswith("excluído")),
        exc_el_outros=sum(v for k, v in ele["outros"].items() if k.startswith("excluído")),
        sb_id=sum(P["snowball_identificados"].values()), sb_reg=P["snowball_identificados"].get("Snowballing regressivo", 0),
        sb_prog=P["snowball_identificados"].get("Snowballing progressivo", 0), sb_co=sco.get("aprovado", 0),
        sb_seg=sum(v for k, v in st.items() if k.startswith("segue")), sb_exc=sum(v for k, v in st.items() if k.startswith("excluído")),
        sb_rec=P["snowball_recuperacao"].get("recuperado", 0), sb_nrec=P["snowball_recuperacao"].get("nao_recuperado", 0),
        sb_inc=sel.get("incluído", 0), sb_exc_el=sum(v for k, v in sel.items() if k.startswith("excluído")),
        buscados=P["textos_buscados"], incluidos=P["n_incluidos"],
        n=n, anos=Counter(r["ano"] for r in ext), tipo=Counter(r["tipo"] for r in ext),
        dominio=multi("dominio"), problema=multi("problema"), ml=multi("tecnica_ml"), xai=multi("tecnica_xai"), gov=multi("governanca"),
        publico=multi("publico_explicacao"),
        v_usuarios=tem("validacao_xai", "Estudo com usuários"), v_metricas=tem("validacao_xai", "Métricas de fidelidade"),
        v_especialistas=tem("validacao_xai", "Avaliação por especialistas"), v_nenhuma=sum(1 for r in ext if not (r.get("validacao_xai") or "").strip()),
        conceitual=tem("evidencia", "Proposta conceitual"), caso_real=tem("evidencia", "Estudo de caso com dados reais"),
        prototipo=tem("evidencia", "Protótipo"), pm=sum(1 for r in ext if r.get("pm_integrada_decisao") == "sim"),
        publico_ctx=sum(1 for r in ext if r.get("contexto_publico_CI4") == "sim"),
        q_media=sum(q) / len(q) if q else 0, q={k: Counter(r[k] for r in ext) for k in ("Q1", "Q2", "Q3", "Q4")},
        validados=sum(1 for r in val if (r.get("decisao_avaliador") or "").strip()),
        picoc=json.loads((RS / "picoc_resumo.json").read_text(encoding="utf-8")) if (RS / "picoc_resumo.json").exists() else None,
    )


# ───────────────────────── PICOC ─────────────────────────
def blocos_picoc(D: dict) -> list:
    """Quadro PICOC da pergunta primária e o que a codificação de C e O mostra nos estudos incluídos."""
    n, P = D["n"], D.get("picoc")
    B = [("h", "Estrutura PICOC da pergunta"),
         ("p", "A estratégia PICO decompõe a pergunta em população, intervenção, comparação e desfecho, e liga cada componente aos termos da busca {cite:santos2007pico}. "
               "Em Engenharia de Software e Computação, as diretrizes de revisão sistemática acrescentam o contexto, formando o PICOC, e admitem que a comparação seja opcional {cite:kitchenham2007guidelines}. "
               "O quadro a seguir escreve a pergunta primária nesse formato e mostra onde cada componente entra na busca, nos critérios e na ficha de extração."),
         ("tab", "Pergunta primária da PBS na estrutura PICOC", ["Componente", "Definição nesta PBS", "Bloco da busca", "Critério", "Campo da extração"],
          [["P: população e problema", "Decisões de gestão apoiadas por dados organizacionais, como manutenção, auditoria, alocação de recursos e compras", "Bloco 1, pelos termos de suporte à decisão e de processos", "CI1", "dominio; problema"],
           ["I: intervenção", "Analítica preditiva ou prescritiva, ou mineração de processos, combinada com IA explicável", "Blocos 1 e 2", "CI1 e CI2", "tecnica_ml; tecnica_xai; pm_integrada_decisao"],
           ["C: comparação", "Modelo de referência, modelo opaco, decisão humana ou prática atual", "Não entra na busca, por ser opcional", "Nenhum", "comparacao (novo)"],
           ["O: desfecho", "Desempenho preditivo, qualidade da explicação, estudo com pessoas, resultado da decisão e auditabilidade", "Bloco 3, em parte, pelos termos de responsabilização e auditabilidade", "CI3", "validacao_xai; evidencia; desfecho_medido (novo)"],
           ["C: contexto", "Setor público e governo", "Bloco 3, unido por OR à governança", "CI4", "contexto_publico_CI4"]],
          "Elaborado pelo autor (2026), com base em Santos, Pimenta e Nobre (2007) e em Kitchenham e Charters (2007).")]
    if P:
        c, o, x = P["comparacao"], P["desfecho"], P["cruzamentos"]
        sem_c = c.get("Sem comparação identificada", 0)
        B += [("p", f"Escrita assim, a pergunta mostra duas fragilidades do protocolo. A primeira é o contexto, que divide o terceiro bloco da busca com a governança e por isso se torna opcional: {_br(D['publico_ctx'])} dos {_br(n)} incluídos ({_pct(D['publico_ctx'], n)}) são do setor público. "
                     f"A segunda é que a comparação e o desfecho não aparecem na pergunta. Codificados a partir dos textos completos, {_br(sem_c)} estudos ({_pct(sem_c, n)}) não comparam a proposta com alternativa alguma, "
                     f"{_br(c.get('Modelo de referência (baseline)', 0))} ({_pct(c.get('Modelo de referência (baseline)', 0), n)}) comparam com um modelo de referência e {_br(c.get('Decisão humana ou prática atual', 0))} ({_pct(c.get('Decisão humana ou prática atual', 0), n)}) com a decisão humana ou a prática atual."),
              ("p", f"Quanto ao desfecho, {_pct(o.get('Desempenho preditivo', 0), n)} dos estudos medem desempenho preditivo, {_pct(o.get('Qualidade da explicação', 0), n)} medem a qualidade da explicação, {_pct(o.get('Estudo com pessoas', 0), n)} envolvem pessoas por entrevistas, questionários ou estudos com usuários "
                     f"e {_pct(o.get('Resultado da decisão (custo, tempo, eficiência)', 0), n)} medem o resultado da decisão, como custo, tempo ou eficiência. "
                     f"Só {_br(x.get('picoc completo (C, O de explicação e O de decisão)', 0))} estudos reúnem comparação, avaliação da explicação e resultado da decisão, e {_br(x.get('picoc completo no setor público', 0))} deles no setor público. "
                     f"A regra de estudo com pessoas é mais ampla que a da validação da explicação, que conta {_br(D['v_usuarios'])} estudos em que a própria explicação foi testada com usuários. "
                     "Esse é o tipo de evidência que a dissertação produz, ao comparar a política do MILP com a prática reconstruída, medir a fidelidade e a estabilidade das explicações e estimar o custo esperado. "
                     "A codificação de C e O é automática, por contagem de termos, e entra na validação humana da PBS.")]
    return B


# ───────────────────────── conteúdo (blocos) ─────────────────────────
def blocos(D: dict | None = None) -> list:
    D = D or dados()
    n = D["n"]
    rec_total = D["rec_bases"] + D["rec_outros"] + D["sb_rec"]
    nrec_total = D["nrec_bases"] + D["nrec_outros"] + D["sb_nrec"]
    top = lambda c, k: "; ".join(f"{a} ({b}; {_pct(b, n)})" for a, b in c.most_common(k))
    anos = "; ".join(f"{a}* (online 2026): {b}" if str(a) == "2027" else f"{a}: {b}" for a, b in sorted(D["anos"].items()))
    B = []
    B += [("intro", "Esta seção apresenta os resultados **preliminares** da Pesquisa Bibliográfica Sistemática (PBS) conduzida por triagem automatizada em código (ainda pendente de dupla conferência humana das inclusões, de consulta à ACM Digital Library e de recuperação integral dos textos sob acesso fechado — razões pelas quais não deve ser interpretada como revisão sistemática concluída). "
           "Diferentemente da revisão estruturada de 40 obras, escolhidas pela aderência ao problema, a PBS adotou um protocolo explícito e registra a decisão sobre cada registro para auditabilidade. "
           "Os números foram lidos dos arquivos da revisão em " + D["data"].split("-")[2] + "/" + D["data"].split("-")[1] + "/" + D["data"].split("-")[0] + ".")]
    B += [("h", "Método e protocolo"),
          ("p", "A condução seguiu os procedimentos de revisão sistemática de {cite:kitchenham2004}, as diretrizes de mapeamento sistemático de {cite:petersen2008} e, para a busca complementar por referências, o snowballing de {cite:wohlin2014}. "
                "O planejamento e a execução adotaram o método SystematicSearchFlow (SSF) {cite:ferenhof2016demystifying}, em sua atualização para o apoio de ferramentas computacionais {cite:ferenhof2025demystifying}, e o relato segue o PRISMA 2020 {cite:page2021prisma}. "
                "O SSF organiza o processo; o PRISMA padroniza o que deve ser relatado."),
          ("tab", "Fases do SSF e sua aplicação nesta PBS", ["Fase do SSF", "Atividades", "Aplicação nesta pesquisa", "Produto rastreável"],
           [["1. Protocolo", "Tema, perguntas, estratégia de busca, critérios", "Pergunta primária, cinco perguntas secundárias, frase de busca em três blocos, período 2020–2026, critérios objetivos e de inclusão", "Protocolo em PDF (Metodologia de Pesquisa)"],
            ["2. Busca", "Execução e registro das consultas e fontes", f"Scopus e IEEE Xplore; bibliotecas, Periódicos CAPES e busca por API (OpenAlex e Semantic Scholar) como outros métodos", "registro_fontes_consultadas.md; 01_registros_identificados.csv"],
            ["3. Seleção e análise", "Deduplicação, critérios, triagem, texto completo, snowballing, extração e qualidade", "Regras explícitas aplicadas por código; texto completo; snowballing regressivo e progressivo; ficha de extração e escala de qualidade Q1–Q4", "Arquivos 03 a 09 em revisao_sistematica/dados/"],
            ["4. Síntese e escrita", "Mapeamento, síntese temática e relato", "Tabelas de frequência, fluxograma PRISMA e síntese por pergunta", "resultados_prisma.json; relatorio_revisao_sistematica.pdf"]], "Elaborado pelo autor (2026), com base em Ferenhof e Fernandes (2016)."),
          ("h", "Perguntas de pesquisa"),
          ("p", "**Pergunta primária.** Que abordagens, técnicas ou arquiteturas de suporte à decisão integram analítica preditiva ou prescritiva e/ou mineração de processos com IA explicável (XAI), e como tratam governança de dados, privacidade e transparência em contextos do setor público?"),
          ("ul", ["**SQ1:** que problemas decisórios, processos e domínios são abordados, e com quais técnicas de analítica, otimização ou mineração de processos?",
                  "**SQ2:** como a mineração de processos é combinada a modelos de previsão, prescrição, otimização ou suporte à decisão?",
                  "**SQ3:** que técnicas de XAI são empregadas, para quais públicos e com que formas de validação?",
                  "**SQ4:** que mecanismos de governança, privacidade, responsabilização e auditabilidade são incorporados?",
                  "**SQ5:** que evidências, limitações e requisitos são relatados para transferir essas abordagens a órgãos públicos, inclusive na gestão de frotas?"]),
          *blocos_picoc(D),
          ("h", "Estratégia de busca e fontes"),
          ("p", "A frase de busca combina três blocos conceituais com o operador AND: analítica para decisão, explicabilidade, e governança ou setor público. Foi aplicada a título, resumo e palavras-chave:"),
          ("code", '("prescriptive analytics" OR "predictive analytics" OR "decision support" OR "decision support system*" OR "process mining" OR "process optimization" OR "business process*") AND '
                   '("explainable artificial intelligence" OR "explainable AI" OR XAI OR "interpretable machine learning" OR "algorithmic transparency") AND '
                   '("data governance" OR "privacy by design" OR "data protection" OR privacy OR accountability OR auditability OR "public sector" OR government OR "public administration")'),
          ("p", f"O período coberto é de 2020 a 2026, com data-limite de execução em {D['limite'][8:10]}/{D['limite'][5:7]}/{D['limite'][:4]} (incluindo 1 estudo aceito e publicado eletronicamente em 2026 com capa editorial de volume 2027 — DOI 10.1016/j.techsoc.2026.103593 — já disponível antes da data-limite da busca), e os idiomas aceitos são inglês e português. "
                f"As bases de dados foram a Scopus ({_br(D['bases'].get('Scopus', 0))} registros) e a IEEE Xplore ({_br(D['bases'].get('IEEE Xplore', 0))}). A ACM Digital Library estava no protocolo e não foi consultada. "
                f"Como outros métodos, entraram {_br(D['id_outros'])} registros de bibliotecas de referências do autor, exportações do Portal de Periódicos CAPES, da base do mestrado, das referências da dissertação e de uma busca por API no OpenAlex e no Semantic Scholar, feita com o sistema Biblio-now. "
                "A busca diária automática do Biblio-now não entra na revisão, cuja busca tem data fixa."),
          ("h", "Critérios de seleção"),
          ("ul", ["**CO1 – Duplicatas:** remoção por DOI normalizado e por título normalizado, preservando o registro de origem.",
                  "**CO2 – Idioma:** inglês ou português.",
                  "**CO3 – Período:** publicações disponibilizadas entre 2020 e a data-limite de novembro de 2026 (admitindo-se 1 artigo em acesso antecipado publicado online em 2026 cujo fascículo editorial carrega capa de 2027).",
                  "**CO4 – Tipo:** estudos primários completos em periódicos ou conferências com avaliação por pares; excluem-se estudos secundários, capítulos, livros, editoriais e preprints.",
                  "**CO5 – Acesso:** a falta de texto completo não é motivo de exclusão por conteúdo; o caso é registrado como “texto completo não recuperado”.",
                  "**Inclusão:** CI1 (analítica para decisão, previsão, prescrição, otimização ou mineração de processos) **E** CI2 (explicabilidade ou transparência de modelos) **E** (CI3, governança, privacidade ou responsabilização, **OU** CI4, contexto público)."]),
          ("p", "Na leitura do texto completo, foram excluídos ainda os estudos em que a XAI é incidental (menos de cinco menções), os sem relação com decisão, governança ou contexto público e os textos curtos demais para extração."),
          ("h", "Fluxo de seleção (PRISMA 2020)"),
          ("p", f"A busca identificou **{_br(D['id_bases'] + D['id_outros'])} registros**: {_br(D['id_bases'])} de bases de dados e {_br(D['id_outros'])} de outros métodos. "
                f"Após remover **{_br(D['dup_bases'] + D['dup_outros'])} duplicatas no total** ({_br(D['dup_bases'])} nas bases de dados e {_br(D['dup_outros'])} em outros métodos — parcela que já inclui as {_br(D['dup_entre'])} sobreposições entre os dois grupos, correspondendo a {_br(D['dup_bases'] + D['dup_outros'] - D['dup_entre'])} duplicatas intragrupo e {_br(D['dup_entre'])} entre grupos), restaram exatamente **{_br(D['uni_bases'] + D['uni_outros'])} registros únicos** ({_br(D['id_bases'] + D['id_outros'])} − {_br(D['dup_bases'] + D['dup_outros'])} = {_br(D['uni_bases'] + D['uni_outros'])}, sendo {_br(D['uni_bases'])} das bases e {_br(D['uni_outros'])} de outros métodos). "
                f"O snowballing identificou mais {_br(D['sb_id'])} registros ({_br(D['sb_reg'])} pelas referências dos incluídos e {_br(D['sb_prog'])} pelos trabalhos que os citam). "
                f"Foram buscados {_br(D['buscados'])} textos completos e recuperados {_br(rec_total)} ({_pct(rec_total, D['buscados'])}). "
                f"Ao final, **{_br(D['incluidos'])} estudos** foram incluídos: {_br(D['inc_bases'])} das bases, {_br(D['inc_outros'])} de outros métodos e {_br(D['sb_inc'])} do snowballing."),
          ("tab", "Fluxo de seleção da PBS (PRISMA 2020)", ["Etapa", "Bases de dados", "Outros métodos", "Snowballing"],
           [["Registros identificados", _br(D["id_bases"]), _br(D["id_outros"]), _br(D["sb_id"])],
            ["Duplicatas removidas (total = 2.310)", _br(D["dup_bases"]), f"{_br(D['dup_outros'])} (inclui {_br(D['dup_entre'])} entre grupos)", "deduplicados contra o corpus"],
            ["Registros únicos", _br(D["uni_bases"]), _br(D["uni_outros"]), "—"],
            ["Aprovados nos critérios objetivos (CO2–CO4)", _br(D["co_ap_bases"]), _br(D["co_ap_outros"]), _br(D["sb_co"])],
            ["Excluídos na triagem por título e resumo", _br(D["tri_exc_bases"]), _br(D["tri_exc_outros"]), _br(D["sb_exc"])],
            ["Textos completos buscados", _br(D["tri_seg_bases"]), _br(D["tri_seg_outros"]), _br(D["sb_seg"])],
            ["Textos completos não recuperados (CO5)", _br(D["nrec_bases"]), _br(D["nrec_outros"]), _br(D["sb_nrec"])],
            ["Excluídos na elegibilidade", _br(D["exc_el_bases"]), _br(D["exc_el_outros"]), _br(D["sb_exc_el"])],
            ["**Incluídos**", f"**{_br(D['inc_bases'])}**", f"**{_br(D['inc_outros'])}**", f"**{_br(D['sb_inc'])}**"]],
           "revisao_sistematica/resultados_prisma.json, gerado por scripts/rsl_prisma.py."),
          ("h", "Extração e avaliação da qualidade"),
          ("p", "Para cada estudo incluído, uma ficha registra domínio, problema decisório, técnicas de aprendizado de máquina e de XAI, público da explicação, forma de validação da explicação, mecanismos de governança, tipo de evidência e integração com mineração de processos. "
                "Importante: os percentuais de domínios temáticos, problemas decisórios, técnicas e mecanismos de governança **não são mutuamente exclusivos**, pois um mesmo estudo pode pertencer simultaneamente a mais de um domínio ou combinar múltiplas técnicas. "
                "Na análise PICOC, a ficha ganhou dois campos, a comparação e o desfecho medido, codificados por regras sobre o texto completo em `revisao_sistematica/dados/09b_picoc.csv`. "
                f"A qualidade foi avaliada em quatro dimensões, de 0 a 2 pontos: contexto e dados (Q1), procedimento (Q2), evidência e validação (Q3), e XAI e governança (Q4). A pontuação caracteriza a força da evidência e não exclui estudos. A média foi de {_br(D['q_media'], 1)} em 8 pontos; "
                f"{_pct(D['q']['Q3'].get('2', 0), n)} dos estudos tiveram pontuação máxima em evidência e validação, e {_pct(D['q']['Q1'].get('0', 0), n)} não descreveram contexto e dados de forma suficiente."),
          ("h", "Resultados por pergunta de pesquisa"),
          ("p", f"Os {_br(n)} estudos concentram-se no recorte recente ({anos}; sendo o único registro rotulado como 2027 um artigo publicado antecipadamente online em 2026 — DOI 10.1016/j.techsoc.2026.103593 — antes do corte de coleta de 18/11/2026) e quase todos foram publicados em periódicos ({_br(D['tipo'].get('periodico', 0))}). Os domínios mais frequentes são: {top(D['dominio'], 6)}."),
          ("tab", "Síntese dos estudos incluídos por pergunta de pesquisa", ["Pergunta", "O que os estudos mostram", "Implicação para esta pesquisa"],
           [["SQ1 – problemas e técnicas", f"Problemas: {top(D['problema'], 5)}. Técnicas: {top(D['ml'], 4)}.", "Prescrição e otimização são raras na literatura com XAI; o MILP da pesquisa ocupa esse espaço."],
            ["SQ2 – mineração de processos", f"Só {D['pm']} estudo integra mineração de processos a um modelo de decisão.", "É a lacuna mais nítida da revisão; a pesquisa não a cobre e a registra como trabalho futuro."],
            ["SQ3 – XAI, públicos e validação", f"Técnicas: {top(D['xai'], 5)}. Validação da explicação: estudos com usuários em {_br(D['v_usuarios'])} ({_pct(D['v_usuarios'], n)}); métricas de fidelidade ou estabilidade em {_br(D['v_metricas'])} ({_pct(D['v_metricas'], n)}); nenhuma forma de validação em {_br(D['v_nenhuma'])} ({_pct(D['v_nenhuma'], n)}).",
             "Justifica a hipótese H4: medir fidelidade e estabilidade de SHAP e LIME, e não só exibir explicações."],
            ["SQ4 – governança", f"{top(D['gov'], 6)}.", "Responsabilização, supervisão humana e trilha de auditoria orientam as salvaguardas da pesquisa (pseudonimização, decisão humana, registro)."],
            ["SQ5 – setor público e transferência", f"Contexto público em {_br(D['publico_ctx'])} estudos ({_pct(D['publico_ctx'], n)}); transporte e frotas em {_br(D['dominio'].get('Transporte e frotas', 0))}; compras públicas em {_br(D['dominio'].get('Compras públicas', 0))}. Evidência: propostas conceituais sem avaliação em {_br(D['conceitual'])} ({_pct(D['conceitual'], n)}); estudo de caso com dados reais em {_br(D['caso_real'])} ({_pct(D['caso_real'], n)}).",
             "Estudos empíricos com dados reais de frotas públicas são escassos; o caso de Santa Catarina contribui com evidência desse tipo."]],
           "revisao_sistematica/dados/09_extracao_qualidade.csv."),
          ("box", "Síntese preliminar da PBS (triagem automatizada sem dupla conferência humana)",
           f"Em caráter preliminar — condicionado à futura dupla conferência humana das {_br(n)} inclusões e à limitação de recuperação de textos completos ({_pct(rec_total, D['buscados'])}) — os achados sugerem que a explicabilidade possui técnicas consolidadas (SHAP em {_pct(D['xai'].get('SHAP', 0), n)} e LIME em {_pct(D['xai'].get('LIME', 0), n)}), mas rara avaliação com usuários ({_pct(D['v_usuarios'], n)}). "
           f"Predominam estudos preditivos ({_pct(D['problema'].get('Previsão', 0), n)}) frente a prescritivos ({_pct(D['problema'].get('Otimização e prescrição', 0), n)}), e o setor público aparece em {_pct(D['publico_ctx'], n)} dos registros. "
           "Essas tendências preliminares orientam o posicionamento da pesquisa na interseção entre prescrição, avaliação de explicabilidade e contexto público, sem pretender conclusões definitivas sobre o estado da arte antes da conferência humana."),
          ("h", "Desvios do protocolo e limitações"),
          ("ul", ["A ACM Digital Library, prevista no protocolo, não foi consultada.",
                  "As consultas exatas submetidas à Scopus e à IEEE Xplore não foram arquivadas no momento da exportação; o registro das fontes marca essa pendência.",
                  "A busca por API (OpenAlex e Semantic Scholar) usou uma consulta própria, diferente da frase do protocolo, e por isso foi tratada como “outros métodos”.",
                  f"A triagem e a elegibilidade foram aplicadas por regras explícitas em código, sem dupla avaliação humana independente até o momento. Das {_br(D['incluidos'])} inclusões, {_br(D['validados'])} foram conferidas por avaliador humano nesta versão (a planilha-modelo de conferência em `revisao_sistematica/dados/09_validacao_avaliador.csv` está preparada, porém ainda não preenchida); portanto, os quantitativos da PBS são preliminares.",
                  f"Dos {_br(D['buscados'])} textos completos buscados, apenas {_br(rec_total)} ({_pct(rec_total, D['buscados'])}) foram recuperados e {_br(nrec_total)} ({_pct(nrec_total, D['buscados'])}) não puderam ser obtidos por barreiras de acesso fechado (paywalls). Essa taxa de recuperação constitui uma limitação relevante de completude e favorece estudos de acesso aberto.",
                  "A restrição a inglês e português e o uso de bibliotecas pessoais como fonte podem introduzir viés de seleção.",
                  f"A frase de busca une governança e setor público no mesmo bloco, com OR, e o critério de inclusão repete essa escolha (CI3 OU CI4). Lida pela estratégia PICOC, a escolha deixa o contexto opcional: só {_br(D['publico_ctx'])} dos {_br(n)} incluídos ({_pct(D['publico_ctx'], n)}) são do setor público. A escolha foi mantida para não perder estudos de governança de outros setores, e o efeito é declarado aqui.",
                  "Os números desta seção substituem os de versões anteriores do artigo da PBS, que vinham de uma execução anterior do protocolo, com 274 inclusões."]),
          ("h", "Uso de ferramentas computacionais e de IA na revisão"),
          ("p", "A triagem não foi feita por modelo de linguagem: os critérios foram traduzidos em regras explícitas (expressões regulares sobre título, resumo e palavras-chave) no script `scripts/rsl_prisma.py`, e cada decisão fica registrada com o motivo. "
                "O sistema Biblio-now automatizou a coleta por API, a deduplicação e o download de textos de acesso aberto. Ferramentas de IA generativa apoiaram a escrita e a correção desses scripts, sob revisão do autor, conforme a declaração de uso ético de IA do trabalho. "
                "A responsabilidade final sobre o protocolo é do autor; o instrumento estruturado preparado para registrar a futura validação humana independente das 245 inclusões encontra-se versionado em `revisao_sistematica/dados/09_validacao_avaliador.csv` (ainda com 0 registros conferidos nesta versão, conforme declarado nas limitações acima)."),
          ("h", "Artefatos e reprodutibilidade"),
          ("ul", ["Protocolo: `Metodologia de Pesquisa/protocolo_pesquisa_bibliografica_sistematica.pdf`.",
                  "Execução: `scripts/rsl_prisma.py` gera `revisao_sistematica/resultados_prisma.json` e as planilhas de 01 a 09 em `revisao_sistematica/dados/`.",
                  "Registro das fontes: `revisao_sistematica/registro_fontes_consultadas.md`; relatório: `revisao_sistematica/relatorio_revisao_sistematica.pdf`.",
                  "Artigo da PBS: `Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.docx`.",
                  "Repositório público do projeto: github.com/Edujonker/public-fleet-prescriptive-analytics."])]
    return B


# ───────────────────────── marcação inline ─────────────────────────
def _md_html(t: str) -> str:
    t = _html.escape(t, quote=False)
    t = re.sub(r"\{cite:([\w]+)\}", lambda m: f"({CIT[m.group(1)][0]})", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


_TEX_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def _tex_esc(t: str) -> str:
    return "".join(_TEX_ESC.get(c, c) for c in t).replace("–", "--").replace("“", "``").replace("”", "''")


def _md_tex(t: str) -> str:
    cites, codes = [], []

    def cite(m):
        cites.append(m.group(1)); return f"\x00C{len(cites) - 1}\x00"

    def code(m):
        codes.append(m.group(1)); return f"\x00K{len(codes) - 1}\x00"
    t = re.sub(r"\{cite:([\w]+)\}", cite, t)
    t = re.sub(r"`(.+?)`", code, t)
    t = _tex_esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t)
    t = re.sub(r"\x00C(\d+)\x00", lambda m: f"\\cite{{{cites[int(m.group(1))]}}}", t)
    t = re.sub(r"\x00K(\d+)\x00", lambda m: "\\texttt{" + _tex_esc(codes[int(m.group(1))]).replace("/", "/\\allowbreak{}") + "}", t)
    return t


# ───────────────────────── HTML ─────────────────────────
def html(numero: str, estilo: str = "qualif") -> str:
    """Seção em HTML. numero: indicativo da seção (por exemplo "3.6" na qualificação, "2.3" no TCC)."""
    box_cls = "box-info" if estilo == "qualif" else "box-destaque"
    tab_cls = ' class="academic"' if estilo == "qualif" else ""
    h, sub, ntab = [MARCA, f"<h2>{numero} Pesquisa Bibliográfica Sistemática (PBS) preliminar: protocolo, execução e resultados</h2>"], 0, 0
    for b in blocos():
        tipo = b[0]
        if tipo == "intro":
            h.append(f"<p>{_md_html(b[1])}</p>")
        elif tipo == "h":
            sub += 1
            h.append(f"<h3>{numero}.{sub} {_html.escape(b[1])}</h3>")
        elif tipo == "p":
            h.append(f"<p>{_md_html(b[1])}</p>")
        elif tipo == "ul":
            h.append("<ul>" + "".join(f"<li>{_md_html(x)}</li>" for x in b[1]) + "</ul>")
        elif tipo == "code":
            h.append(f'<p style="font-family: \'DejaVu Sans Mono\', monospace; font-size: 10pt; background: #f4f6fb; border: 1px solid #d0d7e2; padding: 6px 8px; line-height: 1.35; text-align: left; overflow-wrap: anywhere;">{_html.escape(b[1])}</p>')
        elif tipo == "tab":
            ntab += 1
            _, leg, cab, linhas, fonte = b
            h.append(f'<p style="font-weight: bold; font-size: 10pt; margin: 10px 0 3px; text-align: left;">Quadro {numero}.{ntab} – {_html.escape(leg)}</p>')
            h.append(f'<table{tab_cls} style="font-size: 10pt;"><tr>' + "".join(f"<th>{_html.escape(c)}</th>" for c in cab) + "</tr>"
                     + "".join("<tr>" + "".join(f"<td>{_md_html(c)}</td>" for c in l) + "</tr>" for l in linhas) + "</table>")
            h.append(f'<div class="fonte-tabela" style="font-size: 10pt; margin-bottom: 8px;">Fonte: {_md_html(fonte)}</div>')
        elif tipo == "box":
            h.append(f'<div class="{box_cls}"><strong>{_html.escape(b[1])}.</strong> {_md_html(b[2])}</div>')
    h.append(MARCA_FIM)
    return "\n".join(h)


QUALIF = ROOT / "relatorios" / "qualificacao_pesquisa.html"


def inserir_qualificacao(numero: str = "3.7") -> str:
    """Insere (ou substitui) a seção no fim do capítulo 3 da qualificação e acrescenta as referências que faltam."""
    doc = QUALIF.read_text(encoding="utf-8")
    secao = html(numero, estilo="qualif")
    if MARCA in doc and MARCA_FIM in doc:
        a, b = doc.index(MARCA), doc.index(MARCA_FIM) + len(MARCA_FIM)
        doc, acao = doc[:a] + secao + doc[b:], "substituída"
    else:
        m = re.search(r"(<!--[^>]*CAP[ÍI]TULO 4[^>]*-->\s*)?<div[^>]*>\s*<h1[^>]*>\s*4\.\s*METODOLOGIA", doc)
        if not m:
            raise SystemExit("capítulo 4 não encontrado na qualificação")
        doc, acao = doc[:m.start()] + secao + "\n\n" + doc[m.start():], "inserida"     # antes do bloco (e da quebra de página) do capítulo 4
    doc = inserir_referencias(doc, "REFERÊNCIAS BIBLIOGRÁFICAS")
    QUALIF.write_text(doc, encoding="utf-8")
    return acao


def referencias_html() -> list[tuple[str, str]]:
    """(chave de busca no texto existente, parágrafo ABNT) para as obras citadas na seção."""
    chaves = {"page2021prisma": "prisma 2020 statement", "kitchenham2004": "procedures for performing systematic reviews",
              "petersen2008": "systematic mapping studies in software engineering", "wohlin2014": "guidelines for snowballing",
              "ferenhof2016demystifying": "desmistificando a revisão", "ferenhof2025demystifying": "demystifying literature review",
              "santos2007pico": "estratégia pico", "kitchenham2007guidelines": "guidelines for performing systematic literature reviews"}
    return [(chaves[k], CIT[k][1]) for k in chaves]


def inserir_referencias(doc: str, titulo_h1: str = "REFERÊNCIAS", refs: list | None = None) -> str:
    """Insere, em ordem alfabética, as referências da seção que ainda não constam da lista de referências do documento."""
    m = re.search(r"<h1[^>]*>\s*" + titulo_h1 + r"[^<]*</h1>", doc)
    if not m:
        return doc
    fim = doc.find("<h1", m.end())
    fim = len(doc) if fim == -1 else fim
    corpo = doc[m.end():fim]
    existentes = re.sub(r"<[^>]+>", " ", corpo).lower()
    modelo = re.search(r"<p\b[^>]*>", corpo)
    abre = modelo.group(0) if modelo else "<p>"
    for chave, ref in sorted(refs if refs is not None else referencias_html(), key=lambda x: re.sub(r"<[^>]+>", "", x[1]).upper(), reverse=True):
        if chave in existentes:
            continue
        k = re.sub(r"<[^>]+>", "", ref).upper()
        pos = None
        for p in re.finditer(r"<p\b[^>]*>(.*?)</p>", corpo, re.S):
            if re.sub(r"<[^>]+>", "", p.group(1)).strip().upper() > k:
                pos = p.start(); break
        item = f"{abre}{ref}</p>\n"
        if pos is None:
            ult = list(re.finditer(r"</p>", corpo))
            pos = ult[-1].end() + 1 if ult else 0
        corpo = corpo[:pos] + item + corpo[pos:]
    return doc[:m.end()] + corpo + doc[fim:]


# ───────────────────────── LaTeX ─────────────────────────
def latex() -> str:
    L = ["% Gerado por scripts/pbs_secao.py a partir de revisao_sistematica/. Não editar à mão: regere o arquivo.",
         "\\section{Pesquisa Bibliográfica Sistemática (PBS): protocolo, execução e resultados}", "\\label{sec:pbs}", ""]
    for b in blocos():
        tipo = b[0]
        if tipo in ("intro", "p"):
            L += [_md_tex(b[1]), ""]
        elif tipo == "h":
            L += [f"\\subsection{{{_tex_esc(b[1])}}}", ""]
        elif tipo == "ul":
            L += ["\\begin{itemize}"] + [f"  \\item {_md_tex(x)}" for x in b[1]] + ["\\end{itemize}", ""]
        elif tipo == "code":
            L += ["\\begin{quote}\\footnotesize\\ttfamily\\raggedright", _tex_esc(b[1]).replace(" AND ", " AND\\\\\n"), "\\end{quote}", ""]
        elif tipo == "tab":
            _, leg, cab, linhas, fonte = b
            col = ">{\\raggedright\\arraybackslash}X"
            L += ["\\begin{table}[H]", "\\centering", f"\\caption{{{_tex_esc(leg)}}}", "\\footnotesize",
                  f"\\begin{{tabularx}}{{\\textwidth}}{{{col * len(cab)}}}", "\\toprule",
                  " & ".join(f"\\textbf{{{_tex_esc(c)}}}" for c in cab) + " \\\\", "\\midrule"]
            L += [" & ".join(_md_tex(c) for c in l) + " \\\\" for l in linhas]
            L += ["\\bottomrule", "\\end{tabularx}", f"\\fonte{{{_md_tex(fonte)}}}", "\\end{table}", ""]
        elif tipo == "box":
            L += ["\\begin{quote}", f"\\textbf{{{_tex_esc(b[1])}.}} {_md_tex(b[2])}", "\\end{quote}", ""]
    return "\n".join(L)


def gravar_latex() -> list[str]:
    TEX.write_text(latex(), encoding="utf-8")
    bib = BIB.read_text(encoding="utf-8")
    novas = [k for k, v in CIT.items() if v[2] and not re.search(r"@\w+\{" + re.escape(k) + r",", bib)]
    if novas:
        with open(BIB, "a", encoding="utf-8") as f:
            f.write("\n% Acrescentadas por scripts/pbs_secao.py (seção de PBS)\n" + "\n\n".join(CIT[k][2] for k in novas) + "\n")
    return novas


if __name__ == "__main__":
    D = dados()
    print(f"identificados {D['id_bases'] + D['id_outros']} (bases {D['id_bases']}, outros {D['id_outros']}); únicos {D['uni_bases'] + D['uni_outros']}; "
          f"snowballing {D['sb_id']}; textos buscados {D['buscados']}; incluídos {D['incluidos']}; validados {D['validados']}")
    print("bib acrescentadas:", gravar_latex() or "nenhuma", "|", TEX.relative_to(ROOT))
    print("qualificação: seção", inserir_qualificacao(), "|", QUALIF.relative_to(ROOT))
