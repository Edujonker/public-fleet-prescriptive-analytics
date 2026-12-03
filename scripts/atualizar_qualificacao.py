#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atualiza relatorios/qualificacao_pesquisa.html (texto-fonte do Relatório de Qualificação).

Mudanças (02/12/2026):
  Resumo e quadro-síntese; escopo (atende/não atende) e limitações; pesquisa × consultoria; hipóteses com critérios
  pré-registrados; mapa de rastreabilidade; análise crítica (viabilidade, similares, contribuições); caracterização
  metodológica e fluxo; uso ético da IA; tecnologias com versões reais; resultados selecionados e reservados;
  considerações finais; limitações no Apêndice B; referências citadas e ausentes.

Faz backup do HTML antes de gravar e é idempotente (marca <!-- QUALIF-2026-12-02 -->).
Uso: .venv/bin/python scripts/atualizar_qualificacao.py && .venv/bin/python scripts/gerar_relatorio_qualificacao_pdf.py
"""
from __future__ import annotations
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import qualif_conteudo as Q

HTML = ROOT / "relatorios" / "qualificacao_pesquisa.html"
MARCA = "<!-- QUALIF-2026-12-02 -->"
DIV = '<div class="page-break">'

REFS_NOVAS = [
    "ARRIETA, A. B. et al. Explainable Artificial Intelligence (XAI): concepts, taxonomies, opportunities and challenges toward responsible AI. <strong>Information Fusion</strong>, v. 58, p. 82–115, 2020. DOI: 10.1016/j.inffus.2019.12.012.",
    "FERENHOF, H. A.; FERNANDES, R. F. Desmistificando a revisão de literatura como base para redação científica: método Systematic Search Flow (SSF). <strong>Revista ACB: Biblioteconomia em Santa Catarina</strong>, Florianópolis, v. 21, n. 3, p. 550–563, 2016.",
    "FERENHOF, H. A.; FERNANDES, R. F. Demystifying literature review in the AI era: updating the SSF method with Generative Artificial Intelligence support. <strong>Biblios: Journal of Librarianship and Information Science</strong>, n. 88, e003, p. 1–31, 2025. DOI: 10.5195/biblios.2025.1317.",
    "GIL, A. C. <strong>Como elaborar projetos de pesquisa</strong>. 4. ed. São Paulo: Atlas, 2002.",
    "LEPENIOTI, K.; BOUSDEKIS, A.; APOSTOLOU, D.; MENTZAS, G. Prescriptive analytics: literature review and research challenges. <strong>International Journal of Information Management</strong>, v. 50, p. 57–70, 2020. DOI: 10.1016/j.ijinfomgt.2019.04.003.",
    "LIU, F. T.; TING, K. M.; ZHOU, Z.-H. Isolation forest. In: IEEE INTERNATIONAL CONFERENCE ON DATA MINING (ICDM), 2008. <strong>Proceedings</strong> […]. p. 413–422. DOI: 10.1109/ICDM.2008.17.",
    "PAGE, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. <strong>BMJ</strong>, v. 372, n. 71, 2021. DOI: 10.1136/bmj.n71.",
    "UNIVERSIDADE DO ESTADO DE SANTA CATARINA. Biblioteca Universitária. <strong>Guia para uso ético da inteligência artificial generativa</strong>. Florianópolis: UDESC, 2025.",
    "WAZLAWICK, R. S. <strong>Metodologia de pesquisa em ciência da computação</strong>. Rio de Janeiro: Campus/Elsevier, 2017.",
]


class Html:
    def __init__(self, texto):
        self.t = texto

    # --- localização -------------------------------------------------
    def h1(self, inicio):
        m = re.search(r"<h1[^>]*>\s*" + re.escape(inicio), self.t)
        if not m:
            raise SystemExit(f"h1 não encontrado: {inicio}")
        return m

    def secao(self, inicio):
        """(início do div da seção, fim do h1, fim da seção)."""
        m = self.h1(inicio)
        ini = self.t.rfind(DIV, 0, m.start())
        fim_h1 = self.t.index("</h1>", m.start()) + 5
        prox = self.t.find(DIV, fim_h1)
        # a próxima seção só conta se tiver um <h1> (div de quebra de página pode aparecer dentro da seção)
        while prox != -1:
            nxt = re.search(r"<h1[^>]*>", self.t[prox:prox + 400])
            if nxt:
                break
            prox = self.t.find(DIV, prox + 5)
        fim = prox if prox != -1 else self.t.rfind("</body>")
        return ini, fim_h1, fim

    def fim_conteudo(self, inicio):
        ini, fim_h1, fim = self.secao(inicio)
        return self.t.rfind("</div>", ini, fim)

    # --- edição --------------------------------------------------------
    def inserir(self, pos, bloco):
        self.t = self.t[:pos] + "\n" + bloco + "\n" + self.t[pos:]

    def substituir_intervalo(self, a, b, bloco):
        self.t = self.t[:a] + "\n" + bloco + "\n    " + self.t[b:]

    def trocar(self, antigo, novo, obrigatorio=True):
        n = self.t.count(antigo)
        if n == 0:
            if obrigatorio:
                raise SystemExit(f"trecho não encontrado: {antigo[:70]}")
            return 0
        self.t = self.t.replace(antigo, novo)
        return n


CHAVES = ["explainable artificial intelligence (xai)", "desmistificando a revisão", "demystifying literature review", "como elaborar projetos",
          "prescriptive analytics: literature review", "isolation forest", "prisma 2020 statement", "guia para uso ético", "metodologia de pesquisa em ciência"]


def inserir_referencias(H):
    """Insere em ordem alfabética as referências citadas no texto e ausentes da lista."""
    ini, fim_h1, fim = H.secao("REFERÊNCIAS BIBLIOGRÁFICAS")
    corpo = H.t[fim_h1:fim]
    existentes = re.sub(r"<[^>]+>", "", corpo).lower()
    novo = corpo
    adicionadas = 0
    for chave, ref in sorted(zip(CHAVES, REFS_NOVAS), key=lambda x: re.sub(r"<[^>]+>", "", x[1]).upper(), reverse=True):
        if chave in existentes:
            continue
        entradas = [(re.sub(r"<[^>]+>", "", m.group(1)).strip().upper(), m.start()) for m in re.finditer(r'<p class="no-indent"[^>]*>(.*?)</p>', novo, re.S)]
        k = re.sub(r"<[^>]+>", "", ref).upper()
        alvo = next((pos for kk, pos in entradas if kk > k), None)
        item = f'<p class="no-indent" style="margin-bottom: 0.8em;">\n            {ref}\n        </p>\n\n        '
        if alvo is None:
            fd = novo.rfind("</div>")
            novo = novo[:fd] + item + novo[fd:]
        else:
            novo = novo[:alvo] + item + novo[alvo:]
        adicionadas += 1
    H.t = H.t[:fim_h1] + novo + H.t[fim:]
    print("Referências acrescentadas:", adicionadas)


def main():
    texto = HTML.read_text(encoding="utf-8")
    if "--referencias" in sys.argv:
        H = Html(texto)
        inserir_referencias(H)
        HTML.write_text(H.t, encoding="utf-8")
        return
    if MARCA in texto:
        print("Qualificação já atualizada (marca presente); nada a fazer.")
        return
    bak = HTML.with_name(f"qualificacao_pesquisa_backup_{datetime.now():%Y%m%d_%H%M}.html")
    shutil.copy2(HTML, bak)
    print("Backup:", bak.name)
    H = Html(texto)

    # 1. Resumo executivo
    a = H.t.index("<h1>RESUMO EXECUTIVO DA QUALIFICAÇÃO</h1>") + len("<h1>RESUMO EXECUTIVO DA QUALIFICAÇÃO</h1>")
    b = H.t.index('<h2 style="margin-top: 1.5em;">LISTA DE SIGLAS')
    H.substituir_intervalo(a, b, Q.resumo())

    # 2. Correções pontuais de afirmações que o código não sustenta
    H.trocar("com comprovação de ótimo global (MIP Gap = 0,0000%)", "com verificação do gap de integralidade entre a solução inteira e a relaxação linear")
    trocou = H.trocar("A introdução de modelos de analítica prescritiva capazes de economizar entre 10% e 17% dos recursos correntes viabiliza a economia direta de dezenas de milhões de reais, permitindo o reaportamento em áreas sociais prioritárias como saúde, educação e segurança pública.",
                      "A pesquisa estima, de forma contrafactual, quanto uma política prescritiva poderia reduzir o custo esperado sob as mesmas restrições. Qualquer economia efetiva só poderia ser confirmada em uma implantação futura, fora do escopo deste trabalho.", obrigatorio=False)
    if not trocou:
        print("Aviso: frase do pilar econômico não encontrada com texto exato; revisar manualmente.")
    H.trocar("resolvendo a inconsistência de 6.841 regressões de hodômetro via validação monotônica temporal",
             "tratando as regressões de hodômetro (6.059 saltos negativos entre ordens consecutivas do mesmo veículo, em 2.904 veículos, pelo critério de data de entrada na oficina) via validação monotônica temporal", obrigatorio=False)
    H.t = re.sub(r"Este trabalho revelou a falha de fidelidade do LIME \(.{0,40}?0,243.{0,20}?\) em dados de frotas públicas\.",
                 "Este trabalho mede a fidelidade e a estabilidade de SHAP e LIME em dados reais de despesa pública.", H.t)
    # numeração: a subseção "Técnicas" é 4.6 e a de ética passa a 4.7
    for i, j in (("4.5.1", "4.6.1"), ("4.5.2", "4.6.2"), ("4.5.3", "4.6.3"), ("4.5.4", "4.6.4"), ("4.5.5", "4.6.5")):
        H.trocar(i + " ", j + " ", obrigatorio=False)

    # 3. Escopo (1.3.3 e 1.3.4)
    pos = H.t.index("<h2>1.4 Delineamento")
    H.inserir(pos, Q.escopo_sintese())
    # 4. Consultoria × pesquisa (1.6), ao fim da seção 1
    H.inserir(H.fim_conteudo("1. INTRODUÇÃO"), Q.consultoria())

    # 5. Hipóteses (2.2) e mapa (2.5)
    a = H.t.index("</h2>", H.t.index("<h2>2.2 As Quatro Hipóteses")) + 5
    b = H.t.index("<h2>2.3 Objetivo Geral</h2>")
    H.substituir_intervalo(a, b, Q.hipoteses())
    H.inserir(H.fim_conteudo("2. PERGUNTA"), Q.mapa_questao())

    # 6. Análise crítica (3.6), ao fim da seção 3
    H.inserir(H.fim_conteudo("3. REFERENCIAL"), Q.analise_critica())

    # 7. Metodologia: caracterização (4.0) e ética (4.7)
    pos = H.t.index("<h2>4.1 Delineamento Epistemológico")
    H.inserir(pos, Q.caracterizacao())
    a = H.t.index("<h2>4.6 Conformidade com a LGPD")
    b = H.fim_conteudo("4. METODOLOGIA")
    H.substituir_intervalo(a, b, Q.uso_etico())

    # 8. Tecnologias (5)
    ini, fim_h1, fim = H.secao("5. LINGUAGENS")
    H.substituir_intervalo(fim_h1, H.fim_conteudo("5. LINGUAGENS"), Q.tecnologias())

    # 9. Resultados (6)
    m = H.h1("6. RESULTADOS")
    H.t = H.t[:m.start()] + "<h1>6. RESULTADOS PRELIMINARES SELECIONADOS E RESULTADOS RESERVADOS</h1>" + H.t[H.t.index("</h1>", m.start()) + 5:]
    ini, fim_h1, fim = H.secao("6. RESULTADOS")
    H.substituir_intervalo(fim_h1, H.fim_conteudo("6. RESULTADOS"), Q.resultados())

    # 10. Considerações finais (8), preservando o bloco de assinatura
    ini, fim_h1, fim = H.secao("8. CONSIDERAÇÕES")
    sig = H.t.find("UNIVERSIDADE DO ESTADO DE SANTA CATARINA — CENTRO", fim_h1, fim)
    fim_novo = H.t.rfind("<div", fim_h1, sig) if sig != -1 else H.fim_conteudo("8. CONSIDERAÇÕES")
    H.substituir_intervalo(fim_h1, fim_novo, Q.consideracoes())

    # 11. Apêndice B
    H.inserir(H.fim_conteudo("APÊNDICE B"), Q.apendice_b_extra())

    inserir_referencias(H)

    H.t = H.t.replace("</body>", MARCA + "\n</body>", 1)
    HTML.write_text(H.t, encoding="utf-8")
    print("HTML atualizado:", HTML.name, f"({len(H.t):,} caracteres)")


if __name__ == "__main__":
    main()
