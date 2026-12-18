#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a Edição Nº 05 da Coleção de Revistas em Quadrinhos:
  revista_hq_vieses_pbs.pptx (7 páginas, 16:9, + espelhos em relatorios_pdf/ e Documentos/)
  "CAÇADORES DE VIESES: A AUDITORIA NIST SP 1270 NAS PESQUISAS BIBLIOGRÁFICAS SISTEMÁTICAS!"

100% baseada nos dados reais auditados em 13/12/2026:
  - relatorios/vieses_resumo.json
  - relatorios/principais/vieses.pdf
  - relatorios/figuras_vieses/tipos.png e coocorrencia.png

Autor: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)
"""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from gerar_colecao_hqs_pptx import (
    ComicIssueBuilder,
    ROOT,
    HQ_DIR,
    C_PURPLE,
    C_SOFT_PURPLE,
    C_RED,
    C_SOFT_RED,
    C_BLUE,
    C_SOFT_BLUE,
    C_GREEN,
    C_SOFT_GREEN,
    C_NAVY,
    C_ORANGE,
    C_YELLOW,
    C_WHITE,
    C_TEAL,
)

VIESES_FIGS = ROOT / "relatorios/figuras_vieses"


def build_vieses_pbs():
    b = ComicIssueBuilder("EDIÇÃO Nº 05 · CAÇADORES DE VIESES (PBS & NIST SP 1270)", total_pages=7)

    # PÁGINA 1 — CAPA
    b.add_cover(
        HQ_DIR / "hq_05_floresta_anomalias.jpg",
        "EDIÇÃO ESPECIAL Nº 05  ★  AUDITORIA DE VIESES NA PBS  ★  NIST SP 1270  ★  1.304 ARTIGOS",
        C_PURPLE,
        ["CAÇADORES DE", "VIESES NA PBS!"],
        "O que descobrimos ao auditar 1.304 artigos da literatura — e ao olhar no espelho os 5 vieses da nossa própria PBS!",
        "96,9% NÃO\nCORRIGEM!",
        C_RED,
        C_PURPLE,
        "Apresente a Edição Nº 05: a história da auditoria forense de vieses em 1.304 artigos científicos pela taxonomia NIST SP 1270 e a autoavaliação radicalmente honesta dos 5 vieses encontrados na nossa própria Pesquisa Bibliográfica Sistemática.",
    )

    # PÁGINA 2 — CAP. 1: AS 3 FAMÍLIAS DE VILÕES (NIST SP 1270)
    b.add_story_page(
        HQ_DIR / "hq_vies_02_nist3.png",
        "CAPÍTULO 1:",
        "TODO ARTIGO CIENTÍFICO PODE ESCONDER INIMIGOS INVISÍVEIS — CHAMAMOS A TAXONOMIA NIST SP 1270!",
        [
            ("Eduardo", "Lemos o texto completo de 1.304 artigos do acervo (sem contar referências)! Quase METADE — 645 artigos (49,5%) — cita pelo menos um tipo de viés!", C_PURPLE, C_SOFT_PURPLE),
            ("Robô FDPA", "Separei os vilões nas 3 grandes famílias do NIST SP 1270: Estatísticos (571 artigos), Humanos (226) e Sistêmicos (150)! Cada um com arquivo, página e trecho de prova!", C_NAVY, C_WHITE),
        ],
        ("49,5% TÊM\nVIESES!", C_PURPLE, C_YELLOW),
        "RAIO-X DO ACERVO (1.304)",
        "• 1.304 de 1.304 PDFs lidos\n• 645 (49,5%) citam ≥ 1 viés\n• Estatísticos: 571 artigos\n• Humanos: 226 | Sistêmicos: 150",
        "A classificação segue NIST SP 1270 (Schwartz et al., 2022), Suresh & Guttag (2021) e Mehrabi et al. (2021), mapeando cada viés por etapa: Dados, Modelo, Avaliação ou Uso!",
        "Próxima página: o ranking real dos 17 tipos de viés!",
        "Explique de forma leve as 3 categorias do NIST SP 1270 (Estatístico, Humano e Sistêmico) e reforce que cada identificação tem prova auditável (arquivo + página + trecho).",
        fact_accent=C_PURPLE, fact_bg=C_SOFT_PURPLE,
    )

    # PÁGINA 3 — CAP. 2: RANKING DOS 17 VIESES NO ACERVO
    b.add_story_page(
        VIESES_FIGS / "tipos.png",
        "CAPÍTULO 2:",
        "ABRIMOS O RANKING DOS 17 TIPOS DE VIÉS ENCONTRADOS NOS 1.304 ARTIGOS DA LITERATURA!",
        [
            ("Robô FDPA", "No topo absoluto está 'Algorítmico e equidade' com 528 artigos (10.439 menções)! Mas olha o 2º lugar: 'Automação e excesso de confiança' em 134 artigos!", C_BLUE, C_SOFT_BLUE),
            ("Eduardo", "E logo atrás vêm os vieses Sistêmicos e de Dados: Institucional/social (104), Histórico (71), Seleção/amostragem (71) e Representação (66)!", C_NAVY, C_WHITE),
        ],
        ("TOP 17\nVIESES!", C_BLUE, C_YELLOW),
        "TOP 5 VILÕES NA LITERATURA",
        "1º Algorítmico / equidade: 528\n2º Automação / confiança: 134\n3º Institucional / social: 104\n4º Histórico (71) & Seleção (71)",
        "O 2º lugar (excesso de confiança humana na IA) conecta-se direto à nossa tese: se o servidor confia cegamente numa caixa-preta, um erro algorítmico vira ato administrativo injusto!",
        "Próxima página: a grande revelação — quantos realmente corrigem?",
        "Use a figura oficial tipos.png (gerada em 13/12/2026) mostrando as 3 cores da taxonomia NIST SP 1270.",
        fact_accent=C_BLUE, fact_bg=C_SOFT_BLUE,
    )

    # PÁGINA 4 — CAP. 3: FALAM MUITO, CORRIGEM QUASE NADA!
    b.add_story_page(
        HQ_DIR / "hq_vies_04_tratamento.png",
        "CAPÍTULO 3:",
        "A REVELAÇÃO MAIS CHOCANTE DA AUDITORIA: QUASE TODOS FALAM DE VIÉS, MAS QUASE NINGUÉM CORRIGE!",
        [
            ("Eduardo", "Dos 645 artigos que citam algum viés, 320 (49,6%) SÓ MENCIONAM e 305 (47,3%) só discutem na teoria! Somando os dois, 96,9% NÃO AGEM!", C_RED, C_SOFT_RED),
            ("Robô FDPA", "Apenas 3 artigos (0,5%) MEDEM o viés com métricas e apenas 17 (2,6%) APLICAM CORREÇÃO de verdade — só 3,1% da literatura sai do discurso!", C_GREEN, C_SOFT_GREEN),
        ],
        ("SÓ 3,1%\nAGIRAM!", C_RED, C_YELLOW),
        "NÍVEL DE TRATAMENTO (N=645)",
        "• Só menciona: 320 (49,6%)\n• Discute sem aplicar: 305 (47,3%)\n• Aplica correção: 17 (2,6%)\n• Mede o viés: 3 (0,5%)",
        "Esse contraste explica por que tanta pesquisa em IA falha na vida real: apontar o problema no parágrafo de limitações é fácil; medir e mitigar de verdade exige engenharia rigorosa!",
        "Próxima página: os 5 vieses encontrados na NOSSA PBS!",
        "Deixe a plateia absorver o dado 96,9% vs. 3,1% — é uma das evidências mais fortes da sua revisão de literatura!",
        fact_accent=C_RED, fact_bg=C_SOFT_RED,
    )

    # PÁGINA 5 — CAP. 4: OS 5 VIESES ENCONTRADOS NA NOSSA PRÓPRIA PBS!
    b.add_story_page(
        HQ_DIR / "hq_vies_05_pbs5.png",
        "CAPÍTULO 4:",
        "SEM TAPAR O SOL COM A PENEIRA: APLICAMOS A MESMA LUPA IMPLACÁVEL NA NOSSA PRÓPRIA PBS!",
        [
            ("Eduardo", "Achamos 5 vieses reais na nossa própria revisão: Acesso Aberto (18,7% bases vs. 32,5% outros, p < 0,001), operador OR que deixou só 17,1% no setor público, e 90,7% em inglês!", C_ORANGE, C_YELLOW),
            ("Robô FDPA", "E mais 2 pendentes que já têm solução pronta: a nota Q1–Q4 correlaciona com tamanho do texto (ρ = 0,48) e falta a dupla conferência humana (Kappa de Cohen)!", C_RED, C_SOFT_RED),
        ],
        ("ESPELHO\nHONESTO!", C_ORANGE, C_YELLOW),
        "OS 5 VIESES DA NOSSA PBS",
        "1. Disponibilidade (χ²=20,4; p<0,001)\n2. Cobertura OR (só 17,1% público)\n3. Idioma (90,7% inglês)\n4. Nota Q1–Q4 (ρ=0,48) · 5. Kappa (0/245)",
        "Declarar esses 5 vieses antes da banca — com estatística exata e plano pronto (lista CAFe, string revisada e amostra de 30 estudos para Kappa) — blinda totalmente o trabalho!",
        "Próxima página: o placar geral dos 14 vieses da dissertação!",
        "Mostre maturidade científica exemplar: a banca adora quando o próprio pesquisador já diagnosticou e quantificou os vieses da sua PBS.",
        fact_accent=C_ORANGE, fact_bg=C_YELLOW,
    )

    # PÁGINA 6 — CAP. 5: O PLACAR DOS 14 VIESES DA PESQUISA COMPLETA
    b.add_story_page(
        HQ_DIR / "hq_vies_06_14vieses.png",
        "CAPÍTULO 5:",
        "ALÉM DA PBS, AUDITAMOS TODA A DISSERTAÇÃO: 14 VIESES MAPEADOS COM PROVA, ARQUIVO E PLANO!",
        [
            ("Robô FDPA", "4 vieses críticos já estão MITIGADOS no código: desbalanceamento, vazamento temporal (embargo 30d), viés de confirmação (zero HARKing) e excesso de confiança em XAI!", C_GREEN, C_SOFT_GREEN),
            ("Eduardo", "Outros 7 estão formalmente DECLARADOS nas limitações (como Santa Catarina único ente e S0 contrafactual) e os 3 PENDENTES já têm roteiro de fechamento!", C_BLUE, C_SOFT_BLUE),
        ],
        ("14 VIESES\nAUDITADOS!", C_GREEN, C_YELLOW),
        "PLACAR DOS 14 VIESES",
        "• 4 MITIGADOS no método\n• 7 DECLARADOS com transparência\n• 3 PENDENTES com plano pronto:\n  Q1–Q4, Kappa humano e FIPE real",
        "Cada linha da tabela de vieses aponta o arquivo exato do projeto, o impacto metodológico e a ação corretiva — transformando fragilidades ocultas em mapa transparente de governança!",
        "Última página: por que a ciência honesta vence sempre!",
        "Relacione diretamente os 3 itens pendentes com a pauta de decisões dos orientadores (dupla revisão Kappa e enriquecimento FIPE).",
        fact_accent=C_GREEN, fact_bg=C_SOFT_GREEN,
    )

    # PÁGINA 7 — EPÍLOGO
    b.add_epilogue(
        VIESES_FIGS / "coocorrencia.png",
        "AUDITAR OS PRÓPRIOS VIESES NÃO ENFRAQUECE A PESQUISA — TORNA A DEFESA IMBATÍVEL!",
        "CIÊNCIA\nHONESTA!",
        [
            ("1. ACERVO AUDITADO", "1.304 artigos lidos na íntegra sob NIST SP 1270; 645 (49,5%) citam vieses.", C_PURPLE, C_SOFT_PURPLE),
            ("2. ABISMO DA AÇÃO", "96,9% da literatura só menciona ou discute; apenas 3,1% medem ou corrigem.", C_RED, C_SOFT_RED),
            ("3. ESPELHO NA PBS", "5 vieses da própria PBS quantificados (χ²=20,4; 17,1%; 90,7%; ρ=0,48; Kappa).", C_ORANGE, C_YELLOW),
            ("4. TRILHA COMPLETA", "14 vieses totais rastreados por arquivo-fonte em relatorios/principais/vieses.pdf.", C_GREEN, C_SOFT_GREEN),
        ],
        "FIM DA EDIÇÃO Nº 05!",
        "Caçadores de Vieses na PBS — Eduardo Lopes Jonker (PPGCAP / CCT / UDESC). Relatório forense completo em relatorios/principais/vieses.pdf e relatorio_orientadores/08_Relatorio_de_vieses.pdf!",
        "Mostre o mapa de coocorrência real ao lado (coocorrencia.png) explicando como vieses estatísticos, humanos e sistêmicos aparecem juntos — e agradeça pela leitura da 5ª edição da coleção!",
    )

    b.save_and_mirror(ROOT / "revista_hq_vieses_pbs.pptx")


def main():
    build_vieses_pbs()


if __name__ == "__main__":
    main()
