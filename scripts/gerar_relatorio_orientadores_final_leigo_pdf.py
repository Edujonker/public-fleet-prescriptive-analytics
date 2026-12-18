#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera relatorio_orientadores_final.pdf:
Relatório completo de todo o projeto de mestrado, escrito em linguagem clara e
acessível para qualquer leigo (gestores, secretários, cidadãos ou banca
multidisciplinar), cobrindo TODAS AS FASES do andamento do projeto (Fase 1 a Fase 8),
os achados reais da frota estadual de Santa Catarina (SEA/SC 2020–2026), os casos
anonimizados (LGPD), os resultados positivos e negativos (sem HARKing) e os
4 pontos objetivos de decisão para fechamento com os orientadores.

Autor: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)
Orientadores: Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes

Saídas:
  - relatorio_orientadores_final.pdf (raiz)
  - relatorios_pdf/relatorio_orientadores_final.pdf
  - Documentos/relatorio_orientadores_final.pdf
  - relatorio_orientadores/relatorio_orientadores_final.pdf
  - relatorios/relatorio_orientadores_final.html
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

import weasyprint

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import uso_etico_ia
uso_etico_ia.ativar()

ROOT = SCRIPT_DIR.parent
FIG_DIR = ROOT / "dissertacao_frotas/resultados/figuras"
SAIDA_PDF = ROOT / "relatorio_orientadores_final.pdf"
SAIDA_HTML = ROOT / "relatorios/relatorio_orientadores_final.html"


def img_uri(path: Path) -> str:
    assert path.exists(), f"Figura não encontrada: {path}"
    return path.resolve().as_uri()


CSS = """
@page {
    size: A4 portrait;
    margin: 16mm 14mm 16mm 14mm;
    @top-left {
        content: "Relatório Final de Andamento (Linguagem Clara) · PPGCAP / UDESC";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @top-right {
        content: "Mestrando: Eduardo Lopes Jonker · v6.0";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @bottom-left {
        content: "Base Real SEA/SC (2020–2026) · Dados 100% Anonimizados (LGPD)";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.2pt;
        color: #64748b;
    }
    @bottom-right {
        content: "Página " counter(page) " de " counter(pages);
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.4pt;
        font-weight: bold;
        color: #0f3052;
    }
}
@page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
body {
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.8pt;
    line-height: 1.48;
    color: #1e293b;
    margin: 0;
}
.capa {
    page-break-after: always;
    background: linear-gradient(155deg, #004d2c 0%, #00693e 50%, #0f3052 100%);
    color: #ffffff;
    min-height: 297mm;
    padding: 24mm 18mm 18mm 18mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.capa-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1pt solid rgba(255,255,255,0.45);
    padding: 3.5pt 11pt;
    border-radius: 12pt;
    font-size: 7.7pt;
    font-weight: bold;
    letter-spacing: 0.6pt;
    text-transform: uppercase;
    color: #ffe082;
    margin-bottom: 6mm;
}
.capa h1 {
    font-size: 23.5pt;
    line-height: 1.24;
    margin: 0 0 5mm 0;
    color: #ffffff;
    border: none;
    padding: 0;
}
.capa h2 {
    font-size: 11.2pt;
    font-weight: normal;
    line-height: 1.5;
    color: #e6f4ee;
    margin: 0 0 7mm 0;
    border: none;
}
.capa-stats {
    display: flex;
    gap: 8pt;
    margin: 5mm 0;
}
.capa-stat {
    flex: 1;
    background: rgba(255,255,255,0.12);
    border: 0.8pt solid rgba(255,255,255,0.3);
    border-radius: 4pt;
    padding: 8pt 9pt;
}
.capa-stat b {
    display: block;
    font-size: 14pt;
    color: #ffe082;
}
.capa-stat span {
    font-size: 7.6pt;
    color: #f0fdf4;
}
.capa-resumo {
    background: rgba(255,255,255,0.10);
    border: 0.8pt solid rgba(255,255,255,0.28);
    border-radius: 4pt;
    padding: 9pt 12pt;
    font-size: 8.6pt;
    line-height: 1.55;
    color: #f8fafc;
}
.capa-resumo b { color: #ffe082; }
.capa-box {
    background: rgba(0,0,0,0.26);
    border-left: 3.5pt solid #ffe082;
    padding: 10pt 13pt;
    border-radius: 0 4pt 4pt 0;
    font-size: 8.9pt;
    line-height: 1.6;
}
h1 {
    font-size: 13.2pt;
    color: #004d2c;
    border-bottom: 1.8pt solid #00693e;
    padding-bottom: 3pt;
    margin: 12pt 0 6pt 0;
    page-break-after: avoid;
}
h2 {
    font-size: 10.4pt;
    color: #0f3052;
    margin: 9pt 0 4pt 0;
    page-break-after: avoid;
}
p {
    margin: 0 0 6pt 0;
    text-align: justify;
}
ul {
    margin: 3pt 0 7pt 0;
    padding-left: 16pt;
}
li { margin-bottom: 2.5pt; }
table {
    width: 100%;
    border-collapse: collapse;
    margin: 6pt 0 9pt 0;
    font-size: 7.9pt;
}
th {
    background: #0f3052;
    color: #ffffff;
    text-align: left;
    padding: 4.5pt 6pt;
    border: 0.5pt solid #0c2640;
}
td {
    border: 0.5pt solid #cbd5e1;
    padding: 4pt 6pt;
    vertical-align: top;
}
tr:nth-child(even) td { background: #f8fafc; }
.grid-2 {
    display: flex;
    gap: 8pt;
    margin: 6pt 0 8pt 0;
}
.grid-2 > div { flex: 1; }
.card {
    border: 0.9pt solid #cbd5e1;
    border-radius: 5pt;
    background: #ffffff;
    overflow: hidden;
    page-break-inside: avoid;
    margin-bottom: 7pt;
}
.card-hdr {
    background: #0f3052;
    color: #ffffff;
    padding: 4.5pt 8pt;
    font-size: 8.8pt;
    font-weight: bold;
}
.card-hdr.green  { background: #00693e; }
.card-hdr.red    { background: #b91c1c; }
.card-hdr.amber  { background: #b45309; }
.card-hdr.purple { background: #6d28d9; }
.card-hdr.teal   { background: #0f766e; }
.card-body {
    padding: 6pt 8.5pt;
    font-size: 7.7pt;
}
.callout {
    background: #f0fdf4;
    border-left: 3.5pt solid #00693e;
    padding: 7pt 10pt;
    margin: 7pt 0;
    border-radius: 0 4pt 4pt 0;
    font-size: 8.4pt;
    page-break-inside: avoid;
}
.callout.amber { background: #fffbeb; border-left-color: #b45309; }
.callout.blue  { background: #eff6ff; border-left-color: #1d4ed8; }
.callout.red   { background: #fef2f2; border-left-color: #b91c1c; }
.bar-wrap {
    width: 100%;
    height: 22pt;
    display: flex;
    border-radius: 4pt;
    overflow: hidden;
    border: 0.8pt solid #0f3052;
    margin: 5pt 0 7pt 0;
    font-size: 8pt;
    font-weight: bold;
    color: #ffffff;
}
.bar-pago {
    width: 69.8%;
    background: #0f3052;
    display: flex;
    align-items: center;
    justify-content: center;
}
.bar-glosa {
    width: 30.2%;
    background: #00693e;
    display: flex;
    align-items: center;
    justify-content: center;
}
.pbar-bg {
    width: 100%;
    height: 7pt;
    background: #e2e8f0;
    border-radius: 4pt;
    overflow: hidden;
    margin-top: 2pt;
}
.pbar-fill {
    height: 100%;
    background: #00693e;
}
.pbar-fill.amber { background: #d97706; }
.badge {
    display: inline-block;
    padding: 1.2pt 5pt;
    border-radius: 3pt;
    font-size: 7.1pt;
    font-weight: bold;
    text-transform: uppercase;
}
.b-ok  { background: #dcfce7; color: #166534; }
.b-par { background: #fef3c7; color: #92400e; }
.b-no  { background: #fee2e2; color: #991b1b; }
.b-inf { background: #dbeafe; color: #1e40af; }
.fig-box {
    border: 0.8pt solid #cbd5e1;
    border-radius: 4pt;
    background: #ffffff;
    padding: 5pt;
    margin: 7pt 0 9pt 0;
    text-align: center;
    page-break-inside: avoid;
}
.fig-box img {
    max-width: 100%;
    max-height: 78mm;
    display: block;
    margin: 0 auto;
}
.fig-cap {
    font-size: 7.7pt;
    color: #475569;
    margin-top: 4pt;
    font-style: italic;
}
.pb { page-break-before: always; }
code {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 7.5pt;
    background: #eef3f0;
    padding: 0.4pt 2.5pt;
    border-radius: 2pt;
    color: #0f3d29;
}
"""


def montar_html() -> str:
    hoje = datetime.now().strftime("%d/%m/%Y")

    f_norm_anom = img_uri(FIG_DIR / "fig_didatica_normal_vs_anomala.png")
    f_tipos = img_uri(FIG_DIR / "fig_didatica_tipos_anomalias.png")
    f_shap = img_uri(FIG_DIR / "fig_didatica_shap_explicacao.png")
    f_leilao = img_uri(FIG_DIR / "fig92_antieconomicidade_lgpd.png")
    f_grafos = img_uri(FIG_DIR / "grafos_modelo_nulo_e_concentracao.png")

    fases = [
        ("Fase 1", "Coleta, Auditoria e Limpeza dos Dados", "100%", "ok",
         "Concluída", "350.737 itens (77.867 OSs), 34.280 bens e 1 milhão de abastecimentos auditados; 8.816 saltos negativos de hodômetro corrigidos; placas e nomes protegidos pela LGPD."),
        ("Fase 2", "Revisão da Literatura (PBS PRISMA + Biblio-Now)", "90%", "par",
         "Quase Fechada", "Sistema Biblio-Now + API Scopus + Protocolo SIGMA (SHA-256); 5.330 artigos filtrados até 245 estudos finais; análise PICOC provou lacuna (só 1 estudo no setor público). Falta apenas dupla revisão humana (Kappa)."),
        ("Fase 3", "Auditoria de Vieses (NIST SP 1270)", "95%", "ok",
         "Concluída", "1.304 artigos lidos na íntegra: 49,5% citam vieses, mas 96,9% não medem nem corrigem! Autoavaliação transparente dos 14 vieses da nossa pesquisa em vieses.pdf."),
        ("Fase 4", "Detecção de Anomalias (A Lanterna da IA)", "100%", "ok",
         "Concluída", "662 OSs fora da curva (~30× mais caras na mediana; estabilidade 80,6% em 50 testes); 84,3% (R$ 14,13M) passaram sem glosa fiscal + 13.936 anomalias em combustíveis."),
        ("Fase 5", "Previsão de Riscos & IA Explicável (SHAP vs. LIME)", "100%", "ok",
         "Concluída", "Modelo HistGradientBoosting atingiu 87,4% de discriminação. SHAP aprovado com erro quase zero; LIME reprovado honestamente por baixa fidelidade (24,3%)."),
        ("Fase 6", "Agenda Preventiva (MILP), Rede de Oficinas & Governança", "100%", "ok",
         "Concluída", "Otimizador simulou 13,66% de economia (R$ 6,99M em S0) cumprindo 100% das obrigatórias; Neo4j mostrou 10% das oficinas = 69,7% do gasto; 38 indicadores GFI e 242 veículos no radar de leilão."),
        ("Fase 7", "Engenharia de Software, Robustez e Homologação", "100%", "ok",
         "Concluída", "216 scripts (81.573 linhas), API FastAPI (112 rotas), App Desktop PyQt6, segurança OWASP/LGPD, 1.000 repetições bootstrap e homologação Linux × Windows 11 com diferença de R$ 0,00 (Pytest 20/20)."),
        ("Fase 8", "Redação Final, Comunicação Didática e Defesa", "75%", "par",
         "Em Andamento", "Relatórios, apresentações (executiva, didática e 5 HQs), manuais, livro e artigos produzidos. Faltam ajustes finais de texto no Overleaf, Kappa da PBS e pactuação das datas de Qualificação/Defesa."),
    ]

    fases_rows = ""
    for fnum, fnome, fpct, fcls, fst, fdesc in fases:
        bcls = "b-ok" if fcls == "ok" else "b-par"
        pcls = "" if fcls == "ok" else "amber"
        fases_rows += f"""
        <tr>
          <td style="width:9%"><b>{fnum}</b></td>
          <td style="width:23%"><b>{fnome}</b></td>
          <td style="width:13%">
            <b>{fpct}</b>
            <div class="pbar-bg"><div class="pbar-fill {pcls}" style="width:{fpct}"></div></div>
          </td>
          <td style="width:13%"><span class="badge {bcls}">{fst}</span></td>
          <td style="width:42%">{fdesc}</td>
        </tr>
        """

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Relatório Final de Andamento (Linguagem Clara) — Eduardo Lopes Jonker</title>
<style>{CSS}</style>
</head>
<body>

<!-- ==================== CAPA ==================== -->
<section class="capa">
  <div>
    <div class="capa-tag">Relatório Final Consolidado · Linguagem Clara para Leigos e Orientadores · v6.0</div>
    <h1>Gestão Inteligente e Transparente da Frota Pública de Santa Catarina</h1>
    <h2>Toda a história da pesquisa de mestrado explicada em português simples — cobrindo todas as 8 fases do andamento, os casos reais encontrados (100% anonimizados), o que funcionou, o que não funcionou e os próximos passos para a defesa.</h2>

    <div class="capa-stats">
      <div class="capa-stat"><b>8 Fases</b><span>6 concluídas (100%) e 2 em fechamento final</span></div>
      <div class="capa-stat"><b>77.867 OSs</b><span>R$ 198,81 milhões auditados na SEA/SC (2020–2026)</span></div>
      <div class="capa-stat"><b>662 Alertas</b><span>~30× mais caros na mediana · 84,3% sem glosa</span></div>
      <div class="capa-stat"><b>100% LGPD</b><span>Zero placas expostas · Decisão sempre humana</span></div>
    </div>

    <div class="capa-resumo">
      <b>Por que ler este relatório?</b><br>
      Ele foi escrito para unir dois mundos: <b>qualquer pessoa leiga</b> (gestor público, cidadão, secretário ou membro externo) consegue entender em 10 minutos o problema, a solução e os ganhos reais para Santa Catarina; e os <b>orientadores</b> têm uma visão cristalina e auditada de <b>todas as fases do projeto</b>, com transparência total sobre o que está pronto e as 4 decisões necessárias para fechar o mestrado.
    </div>
  </div>

  <div class="capa-box">
    <b>Mestrando / Autor:</b> Eduardo Lopes Jonker<br>
    <b>Orientadora:</b> Profa. Dra. Vivian Kremer Kalempa · <b>Coorientador:</b> Prof. Dr. Yuri Kaszubowski Lopes<br>
    <b>Programa:</b> Mestrado em Computação Aplicada (PPGCAP / CCT / UDESC) · Linha MTC<br>
    <b>Base Real Auditada:</b> Secretaria de Estado da Administração de Santa Catarina (SEA/SC · 2020–2026)<br>
    <b>Versão do Projeto:</b> <code>v6.0</code> (Auditada em 13–14/12/2026) · <b>Data de Emissão:</b> {hoje}
  </div>
</section>

<!-- ==================== SEÇÃO 1: RESUMO EM 1 MINUTO ==================== -->
<h1>1. A História Toda em 1 Minuto (Sem Jargão Técnico)</h1>

<p>Cuidar de um único carro na garagem de casa é fácil: você lembra quando trocou o óleo e percebe na hora se a conta do mecânico veio salgada demais. Agora imagine cuidar de <b>7.291 veículos públicos</b> — ambulâncias, viaturas, vans escolares, picapes, caminhões e tratores — espalhados por toda Santa Catarina e atendidos por <b>1.039 oficinas credenciadas</b>.</p>

<p>Entre outubro de 2020 e agosto de 2026, essa frota gerou <b>77.867 Ordens de Serviço (OSs)</b> e <b>350.737 itens</b> de peças e mão de obra — uma média de <b>35 notas de oficina por dia útil durante seis anos</b>. Nenhum ser humano consegue cruzar de cabeça todo esse volume ao mesmo tempo. E hoje, <b>77,1% das idas à oficina acontecem de forma reativa</b> — ou seja, só depois que o carro já quebrou na rua.</p>

<p><b>Para onde foi o dinheiro orçado pelas oficinas (Fechamento Contábil Real SEA/SC):</b></p>
<div class="bar-wrap">
  <div class="bar-pago">R$ 138,76 milhões pagos às oficinas (69,8%)</div>
  <div class="bar-glosa">R$ 60,05 mi em glosas (30,2%)</div>
</div>

<div class="callout">
  <b>Honestidade em primeiro lugar:</b> Os <b>R$ 60,05 milhões cortados em glosas fiscais</b> já são mérito exclusivo dos servidores e controles atuais da SEA/SC — <i>eles não foram economizados pela nossa Inteligência Artificial</i>. A nossa pesquisa entra exatamente como um <b>copiloto inteligente</b> para ajudar o gestor em três frentes: <b>(1)</b> encontrar ordens muito fora do normal que passaram sem glosa, <b>(2)</b> prever e explicar em português claro quais carros têm maior risco de quebrar no mês seguinte, e <b>(3)</b> planejar revisões preventivas e a troca de veículos velhos que viraram "poço sem fundo".
</div>

<div class="grid-2">
  <div class="card">
    <div class="card-hdr green">O que já construímos na prática</div>
    <div class="card-body">
      <ul>
        <li><b>Sistema completo de software:</b> 216 programas (81.573 linhas de código), API web (112 rotas), painel visual, aplicativo desktop e banco em grafos.</li>
        <li><b>Revisão científica rigorosa:</b> 5.330 artigos analisados (245 selecionados) + ferramenta própria <i>Biblio-Now</i> + auditoria de vieses em 1.304 artigos.</li>
        <li><b>Proteção total (LGPD):</b> nenhuma placa ou nome real é exposto nos relatórios; a decisão final pertence sempre ao servidor público.</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <div class="card-hdr">Os 4 grandes achados da pesquisa</div>
    <div class="card-body">
      <ul>
        <li><b>Ponto cego de R$ 14,13 milhões:</b> 84,3% das 662 ordens mais anômalas passaram sem nenhuma glosa fiscal tradicional.</li>
        <li><b>Sem caixa-preta:</b> aprovamos o explicador <b>SHAP</b> (precisão matemática quase exata) e reprovamos o <b>LIME</b> (só explicou 24,3%).</li>
        <li><b>Foco nas oficinas:</b> apenas 10% das 1.039 oficinas concentram 69,7% de todo o dinheiro pago.</li>
        <li><b>Planejamento e renovação:</b> agenda preventiva simulou <b>13,66% de economia</b> (R$ 6,99 mi) e radar apontou <b>242 carros</b> para avaliar leilão.</li>
      </ul>
    </div>
  </div>
</div>

<!-- ==================== SEÇÃO 2: TODAS AS 8 FASES ==================== -->
<h1 class="pb">2. Mapa Completo do Andamento: Todas as 8 Fases do Projeto</h1>

<p>Para que os orientadores e qualquer leitor acompanhem com clareza a evolução desde o início do mestrado (versão <code>v1.0</code> em 01/11/2026 até a versão auditada <code>v6.0</code> em 14/12/2026), organizamos todo o projeto em <b>8 fases encadeadas</b>. Hoje, <b>6 fases estão 100% concluídas e auditadas</b>, e as outras 2 estão em etapa final de validação e fechamento de texto:</p>

<table>
  <thead>
    <tr>
      <th>Fase</th>
      <th>Etapa do Projeto</th>
      <th>Avanço</th>
      <th>Situação</th>
      <th>O Que Já Foi Entregue e Auditado (e o que falta, se houver)</th>
    </tr>
  </thead>
  <tbody>
    {fases_rows}
  </tbody>
</table>

<h2>2.1 Linha do Tempo das Versões do Programa (v1.0 → v6.0)</h2>
<table>
  <thead>
    <tr>
      <th style="width:10%">Versão</th>
      <th style="width:16%">Período</th>
      <th>Principais Avanços Entregues em Cada Ciclo</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><b>v1.0</b></td><td>01/11/2026</td><td>Fundação do projeto: auditoria da base SEA/SC, pipeline científico inicial (01–09), 4 artigos formatados no padrão SBC, API FastAPI, sistema operacional e homologação Linux × Windows 11.</td></tr>
    <tr><td><b>v2.0</b></td><td>14–18/11/2026</td><td>Revisão Sistemática PRISMA 2020, grafo de oficinas em Neo4j, pré-registro formal de hipóteses, estudo de robustez com 1.000 repetições, criação do <b>Biblio-Now</b>, Protocolo SIGMA (SHA-256) e módulo de Uso Ético de IA (UDESC 2025).</td></tr>
    <tr><td><b>v3.0</b></td><td>23–25/11/2026</td><td>Relatórios consolidados do Biblio-Now, TCO quinquenal, análise orçamentária PCA 2025/2026, qualificação de pesquisa, mapeamento 100% BPM dos processos e integração da API oficial <b>Scopus/Elsevier</b>.</td></tr>
    <tr><td><b>v4.0</b></td><td>03–07/12/2026</td><td>Livro completo sobre gestão de frotas em tempos de IA (PDF + EPUB), tradução local PT-BR com isolamento de processo, modelo matemático da PBS + PICOC, auditoria de <b>vieses NIST SP 1270</b> (1.304 artigos) e arquivamento de figuras antigas.</td></tr>
    <tr><td><b>v5.0</b></td><td>12–13/12/2026</td><td>41 obras seminais conferidas no OpenAlex, correções estatísticas (DeLong exato), PRISMA atualizado (5.330 → 245), organização limpa da raiz (Pytest 20/20) e Pacote Executivo para Orientadores (relatório ABNT, 40 slides + manual).</td></tr>
    <tr><td><b>v6.0</b></td><td>13–14/12/2026</td><td>Apresentação técnica enxuta (14 slides), apresentação didática de anomalias para leigos (22 slides + 6 casos reais LGPD + manual), <b>Coleção de 5 Revistas em Quadrinhos</b>, revisão global de autoria, <code>README.pdf</code> e este <b>Relatório Final em Linguagem Clara</b>.</td></tr>
  </tbody>
</table>

<!-- ==================== SEÇÃO 3: RAIO-X DAS ANOMALIAS ==================== -->
<h1 class="pb">3. Como a IA Encontra a "Agulha no Palheiro" (Sem Complicar)</h1>

<p>Na Fase 1 (Limpeza), descobrimos duas verdades essenciais sobre os dados reais da frota estadual: primeiro, havia <b>8.816 casos de hodômetros "andando para trás"</b> (erros de digitação ou troca de painel), que foram corrigidos com rastreabilidade; segundo, os gastos de manutenção têm <b>"cauda pesada"</b> — a maioria das idas à oficina custa pouco (mediana de R$ 728), mas poucos reparos gigantes chegam a R$ 165 mil. Isso provou nossa primeira premissa (<b>P1</b>): estatísticas simples baseadas em "curva normal" enganam o gestor.</p>

<p>Na Fase 4 (Anomalias), usamos uma técnica chamada <b>Floresta de Isolamento (<i>Isolation Forest</i>)</b>. Pense nela assim: <i>imagine 1.000 notas de oficina espalhadas numa mesa. Se você fizer perguntas rápidas ("custou mais de R$ 50 mil?", "ficou 90 dias parado?"), as notas normais ficam misturadas no bolo, mas as notas muito estranhas ficam sozinhas logo na primeira pergunta!</i> Repetimos esse teste <b>50 vezes</b> para garantir que não era sorte (consistência de <b>80,6%</b>) e separamos uma fila enxuta de apenas <b>662 ordens fora da curva (0,85% do total)</b>.</p>

<div class="fig-box">
  <img src="{f_norm_anom}" alt="Normal vs Anômala">
  <div class="fig-cap">Figura 1 — Comparação direta entre as 77.205 ordens normais e as 662 ordens fora da curva separadas pela IA na frota SEA/SC.</div>
</div>

<div class="callout red">
  <b>O achado mais surpreendente (O Ponto Cego da Tabela de Preços):</b> Embora a glosa fiscal tradicional faça um ótimo trabalho conferindo o preço unitário de cada peça, <b>558 das 662 ordens anômalas (84,3%) passaram sem nenhum centavo de glosa</b>, somando <b>R$ 14,13 milhões aprovados</b>! Isso acontece porque cada peça podia estar dentro do preço de tabela, mas a <i>história completa</i> da ordem (tempo extremo parado, carro zero km com conta gigante, excesso de itens ou hodômetro travado) era completamente atípica.
</div>

<div class="fig-box">
  <img src="{f_tipos}" alt="Os 6 sinais de alerta">
  <div class="fig-cap">Figura 2 — Os 6 sinais concretos encontrados dentro das 662 ordens fora da curva (uma mesma ordem pode acender vários sinais juntos).</div>
</div>

<!-- ==================== SEÇÃO 4: 6 CASOS REAIS ==================== -->
<h1 class="pb">4. Na Prática: 6 Casos Reais Encontrados e Explicados (100% LGPD)</h1>

<div class="callout amber">
  <b>REGRA DE OURO ÉTICA — ANOMALIA NÃO É FRAUDE AUTOMÁTICA!</b><br>
  Quando a IA acende um alerta, existem três explicações possíveis: <b>(1) caso legítimo</b> (ex.: colisão grave com laudo autorizado), <b>(2) erro de cadastro</b> (ex.: hodômetro travado em 10 km), ou <b>(3) gasto antieconômico</b> que merece revisão. A IA funciona como uma <b>lanterna de prioridade</b>; quem confere e decide é sempre o servidor público. Todos os códigos abaixo (como <code>#b21ebf</code>) substituem as placas reais pela LGPD.
</div>

<table>
  <thead>
    <tr>
      <th style="width:17%">Caso Real (Anonimizado)</th>
      <th style="width:24%">O Que Aconteceu na Oficina</th>
      <th style="width:29%">Por Que a IA Acendeu o Alerta</th>
      <th style="width:30%">O Que o Gestor Público Deve Fazer</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Caso 1 · #b21ebf</b><br><i>"Megarreparo de 90 Dias"</i><br>(Caminhão, 13 anos)</td>
      <td><b>R$ 165.000</b> aprovados (glosa de apenas R$ 7,3 mil), <b>90 dias parado</b>, 63 itens e <b>350,6 h</b> de mão de obra (~44 dias de 1 mecânico).</td>
      <td>Custo <b>226× acima</b> da mediana normal! Quatro sinais extremos ao mesmo tempo num caminhão de 13 anos.</td>
      <td>Comparar R$ 165 mil com o valor de mercado do caminhão antes de aprovar: compensa reformar ou leiloar e renovar?</td>
    </tr>
    <tr>
      <td><b>Caso 2 · #7c5af2</b><br><i>"Carro Novo, Conta de Caminhão"</i><br>(Carro Leve, 1 ano / 4.090 km)</td>
      <td>Veículo praticamente zero km com conta de <b>R$ 54.328</b> aprovada <b>sem glosa</b>, <b>75,8 dias parado</b> e 114 h de MO.</td>
      <td>Contradição forte: carros de 1 ano fazem revisões de R$ 600–800, não reparos de R$ 54 mil!</td>
      <td>Checar imediatamente <b>garantia de fábrica</b>, acionamento de <b>seguro</b> ou ressarcimento se houve batida por terceiro.</td>
    </tr>
    <tr>
      <td><b>Caso 3 · #8e44e2</b><br><i>"A Trava Fiscal de R$ 78 Mil"</i><br>(Picape Leve, 919.004 km)</td>
      <td>Orçamento de <b>R$ 78.208</b> (33 itens) numa picape perto de 1 milhão de km — <b>100% BLOQUEADA (R$ 0 pago!)</b>.</td>
      <td>A IA acendeu o mesmo alarme sem saber que havia sido bloqueada — prova que o modelo pensa como um auditor experiente!</td>
      <td>Usar a IA para replicar automaticamente esse acerto humano em escala, evitando reformas caras em veículos esgotados.</td>
    </tr>
    <tr>
      <td><b>Caso 4 · #0c3e24</b><br><i>"Hodômetro de 10 km"</i><br>(Equipamento, 16 anos)</td>
      <td><b>R$ 129.999</b> aprovados <b>sem glosa</b>, marcando só <b>10 km</b> no painel e <b>201 h de MO</b> numa OS com duração registrada &lt; 1 hora!</td>
      <td>Dupla inconsistência cadastral que cega a auditoria (mais 29 outros casos com hodômetro ≤ 10 km em veículos antigos).</td>
      <td>Criar trava de software exigindo foto do horímetro/hodômetro e datas reais de entrada e saída para reparos de alto valor.</td>
    </tr>
    <tr>
      <td><b>Caso 5 · #605e3e</b><br><i>"Ônibus dos 86 Itens"</i><br>(Ônibus, 16 anos / 532 mil km)</td>
      <td>Recorde de <b>86 peças e serviços</b> numa única OS corretiva, custando <b>R$ 46.536</b> sem glosa (quase 20× a média normal de 4,4 itens).</td>
      <td>"Pacotão" de defeitos acumulados difícil de conferir linha a linha a olho nu e sinal de ausência de preventiva.</td>
      <td>Conferir duplicidades de peças e adotar revisões preventivas menores para evitar risco à segurança de passageiros.</td>
    </tr>
    <tr>
      <td><b>Caso 6 · #8d1f44 &amp; #58b691</b><br><i>"Presos 3 Meses na Oficina"</i><br>(Carros Leves, 3–4 anos)</td>
      <td>Dois carros seminovos presos <b>90 dias cada um</b>, custando R$ 29.079 e R$ 21.167 (um deles com 229,5 h de MO), 0% glosa.</td>
      <td>Custo invisível: serviço público (saúde, fiscalização) sem carro por um trimestre! 324 anomalias passaram de 30 dias.</td>
      <td>Disparar alerta automático no <b>Dia 15</b> cobrando prazo contratual (SLA) da oficina e identificar gargalos de peças.</td>
    </tr>
  </tbody>
</table>

<!-- ==================== SEÇÃO 5: XAI, GRAFOS E ECONOMIA ==================== -->
<h1 class="pb">5. Sem Caixa-Preta, Mapa de Oficinas e Economia Planejada</h1>

<p>Na <b>Fase 5</b>, ensinamos a IA a olhar para a frente: prever quais veículos têm maior risco de quebrar no mês seguinte. O modelo campeão (<i>HistGradientBoosting</i>) atingiu <b>87,4% de poder de discriminação</b> e probabilidades muito bem calibradas. E para o gestor não precisar "acreditar no computador", usamos o método <b>SHAP</b> — que funciona como um <b>recibo detalhado</b> mostrando o peso de cada motivo:</p>

<div class="fig-box">
  <img src="{f_shap}" alt="SHAP Didático">
  <div class="fig-cap">Figura 3 — O que mais pesa para a IA prever risco no mês seguinte (SHAP): 46,1% vem do histórico recente de quebras corretivas!</div>
</div>

<p>Também testamos outro explicador famoso chamado <b>LIME</b> — e o <b>reprovamos</b>! Enquanto o SHAP fechou a conta matemática com erro praticamente zero e 97,9% de estabilidade, o LIME só conseguiu explicar <b>24,3%</b> do comportamento real da IA (mínimo exigido: 50%). Em dinheiro público, descartar uma explicação pouco fiel protege o gestor e facilita a auditoria do Tribunal de Contas (TCE/SC).</p>

<h2>5.1 Mapa das Oficinas, Agenda Preventiva (MILP) e Radar de Leilão (Fase 6)</h2>

<div class="grid-2">
  <div class="fig-box">
    <img src="{f_grafos}" alt="Concentração de oficinas" style="max-height:54mm">
    <div class="fig-cap">Figura 4 — Mapa em grafos (Neo4j): 18 polos regionais; apenas 10% das 1.039 oficinas recebem 69,7% de todo o gasto!</div>
  </div>
  <div class="fig-box">
    <img src="{f_leilao}" alt="Radar de antieconomicidade LGPD" style="max-height:54mm">
    <div class="fig-cap">Figura 5 — Top 10 veículos antieconômicos (placas anonimizadas LGPD): fila objetiva para avaliar leilão/renovação.</div>
  </div>
</div>

<ul>
  <li><b>Auditoria focada por rede de oficinas (Neo4j):</b> em vez de sortear oficinas no escuro, o gestor sabe que cerca de 100 oficinas concentram quase 70% do orçamento. Isso não acusa ninguém — apenas mostra onde vistorias de qualidade e prazo dão maior retorno.</li>
  <li><b>Agenda preventiva otimizada (MILP):</b> acoplamos a previsão de risco a um planejador matemático (solver aberto <i>HiGHS</i>). Em simulação sobre 2.000 veículos reais ao longo de 36 meses (<i>Cenário S0</i>), a agenda preventiva reduziu o custo total de R$ 51,18 milhões para R$ 44,19 milhões — uma <b>economia contrafactual simulada de 13,66% (R$ 6,99 milhões)</b>, cumprindo <b>100% das revisões obrigatórias</b>. <i>(Nota transparente: é uma simulação de potencial econômico, não dinheiro já retirado do caixa.)</i></li>
  <li><b>Radar de 242 veículos antieconômicos:</b> aplicando o critério objetivo de manutenção acumulada acima de 40% do valor do veículo (referência do Decreto MG 47.539/2018), listamos <b>242 veículos</b> que já consumiram <b>R$ 11,69 milhões</b> históricos — entregando uma fila pronta e transparente para comissões de leilão.</li>
</ul>

<!-- ==================== SEÇÃO 6: O QUE FUNCIONOU E O QUE NÃO FUNCIONOU ==================== -->
<h1 class="pb">6. Honestidade Científica: O Que Confirmamos e o Que Refutamos</h1>

<p>Uma marca de pesquisa madura é definir as regras do jogo <b>antes</b> de rodar os experimentos e publicar tanto os sucessos quanto os resultados negativos — sem maquiar números. Veja em linguagem simples o veredito das nossas 5 hipóteses (todas validadas em <b>1.000 repetições</b> de robustez):</p>

<table>
  <thead>
    <tr>
      <th style="width:9%">Teste</th>
      <th style="width:27%">O Que Queríamos Saber</th>
      <th style="width:17%">Resultado</th>
      <th style="width:47%">O Que Isso Significa na Prática (Em Português Claro)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>P1</b></td>
      <td>Os custos da frota seguem uma "curva normal" simples?</td>
      <td><span class="badge b-ok">Confirmada</span></td>
      <td><b>Não seguem!</b> A cauda pesada é extrema (curtose 228,75). Por isso médias simples enganam e precisamos de métodos estatísticos robustos e árvores de decisão.</td>
    </tr>
    <tr>
      <td><b>H1</b></td>
      <td>Juntar dados de Patrimônio com Manutenção reduz o erro de previsão (MAE*) em 15%?</td>
      <td><span class="badge b-par">Parcial</span></td>
      <td>Ajudou um pouco a prever <i>se</i> o carro vai quebrar, mas reduziu o erro médio em reais (MAE) em apenas <b>0,62%</b> (R$ 13,97/mês). <b>Lição útil:</b> o histórico limpo de OSs já carrega quase toda a informação — ganhos maiores exigirão sensores/telemetria (IoT).</td>
    </tr>
    <tr>
      <td><b>H2</b></td>
      <td>O mesmo modelo (HistGB) vence todos os outros tanto em risco quanto em custo?</td>
      <td><span class="badge b-no">Não Confirmada</span></td>
      <td>Vence disparado para prever <b>risco de quebra</b> (87,4%) e orçamento total, mas para prever o custo em reais de uma nota individual sob cauda pesada, a mediana e o SVR erram menos no MAE. <b>Lição útil:</b> combinar o melhor modelo para cada tarefa!</td>
    </tr>
    <tr>
      <td><b>H3</b></td>
      <td>Otimizar a agenda preventiva economiza pelo menos 10% sem descumprir leis?</td>
      <td><span class="badge b-ok">Confirmada (S0)</span></td>
      <td>Na simulação S0 (2.000 veículos, 36 meses), economizou <b>13,66% (R$ 6,99 mi)</b> cumprindo <b>100% das preventivas obrigatórias</b> (regras simples sem trava legal violavam 34,5% das revisões!).</td>
    </tr>
    <tr>
      <td><b>H4</b></td>
      <td>Os explicadores SHAP e LIME são ambos fiéis e concordam entre si (&gt; 85%)?</td>
      <td><span class="badge b-no">Não Confirmada</span></td>
      <td><b>Grande descoberta da tese:</b> SHAP foi fiel (erro &lt; 10⁻¹⁴), mas LIME falhou feio (só explicou 24,3%) e os dois concordaram em só 42,9% do Top-5. <b>Lição útil:</b> nunca usar LIME sozinho em auditoria pública!</td>
    </tr>
  </tbody>
</table>

<p style="font-size:8pt;color:#475569"><i>*O que é <b>MAE</b> (Erro Médio Absoluto)? É simplesmente quanto o modelo erra, em reais, em média, ao estimar o gasto mensal de um veículo. Quanto menor o MAE, mais certeiro o palpite.</i></p>

<!-- ==================== SEÇÃO 7: LITERATURA, BIBLIO-NOW E VIESES ==================== -->
<h1>7. O Que Diz a Ciência Mundial (PBS, Biblio-Now e Auditoria de Vieses)</h1>

<p>Para garantir que não estávamos "reinventando a roda", construímos uma ferramenta própria chamada <b>Biblio-Now</b> (conectada à API da Scopus, OpenAlex, Crossref e arXiv) com selo criptográfico <b>SHA-256 (Protocolo SIGMA)</b> — uma espécie de cartório digital que prova a origem de cada artigo lido, com tradução local para português (PDF e EPUB).</p>

<div class="grid-2">
  <div class="card">
    <div class="card-hdr teal">A Lacuna Mundial Comprovada (PBS PRISMA)</div>
    <div class="card-body">
      <p>Filtramos <b>5.330 artigos científicos</b> até chegar aos <b>245 estudos finais</b> (2020–2026) unindo os métodos de Gil, Volpato e Ferenhof (2025):</p>
      <ul>
        <li><b>86,1%</b> dos estudos apenas <i>preveem</i> falhas;</li>
        <li>Apenas <b>3,3%</b> otimizam decisões de manutenção;</li>
        <li>Só <b>20,4%</b> avaliam se as explicações da IA funcionam;</li>
        <li>Apenas <b>1 único estudo no mundo</b> fechou previsão + explicação avaliada + decisão otimizada no setor público!</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <div class="card-hdr purple">Auditoria de Vieses (1.304 Artigos + Espelho Próprio)</div>
    <div class="card-body">
      <p>Usando a taxonomia internacional <b>NIST SP 1270</b>, auditamos o texto integral de <b>1.304 artigos</b>:</p>
      <ul>
        <li><b>49,5% (645 artigos)</b> citam algum tipo de viés (estatístico, humano ou sistêmico);</li>
        <li>Choque: <b>96,9% só mencionam ou discutem na teoria</b> — apenas <b>3,1% (20 artigos)</b> realmente medem ou corrigem!</li>
        <li>Olhamos no espelho e documentamos <b>14 vieses da nossa própria pesquisa</b> (4 já mitigados, 7 declarados e 3 pendentes com plano pronto — como a dupla revisão humana da PBS).</li>
      </ul>
    </div>
  </div>
</div>

<!-- ==================== SEÇÃO 8: SOFTWARE, SEGURANÇA E DECISÕES ==================== -->
<h1>8. O Software Entregue, Proteção LGPD e Pauta Final dos Orientadores</h1>

<p>A pesquisa não ficou só na teoria: entregou um <b>ecossistema completo de software público</b> (Fase 7), com <b>216 scripts</b> (81.573 linhas de código), <b>API FastAPI com 112 rotas</b>, painel visual com os <b>38 indicadores GFI da SEA/SC</b>, aplicativo desktop nativo (PyQt6) e segurança desenhada desde a origem (senhas Argon2id, controle de acesso RBAC, anonimização Microsoft Presidio + HMAC-SHA256 e trilha de auditoria imutável). Tudo foi testado em <b>Linux Ubuntu e Windows 11 Pro</b> com <b>diferença de R$ 0,00 exato ao centavo</b> e <b>20/20 testes automatizados (Pytest) aprovados</b>.</p>

<h2>8.1 Biblioteca Completa de Documentos Já Entregues</h2>
<table>
  <thead>
    <tr>
      <th style="width:26%">Público / Finalidade</th>
      <th>Principais Arquivos Prontos e Auditados (Versão v6.0)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Orientadores &amp; Banca Técnica</b></td>
      <td><code>orientadores.pdf</code> (ABNT 19 págs.) · <code>apresentacao_orientadores_14_slides_v6.pptx</code> (35 min) · <code>orientadores.pptx</code> (40 slides) + <code>manual_apresentacao_orientadores.pdf</code> · <code>relatorio_dissertacao_completo.pdf</code> · <code>auditoria.pdf</code></td>
    </tr>
    <tr>
      <td><b>Gestores Públicos &amp; Leigos</b></td>
      <td><code>relatorio_orientadores_final.pdf</code> (este documento) · <code>apresentacao_anomalias_didatica.pptx</code> (22 slides + 6 casos reais) + <code>manual_apresentacao_anomalias.pdf</code> · <code>livro de frotas.pdf</code> (+ EPUB)</td>
    </tr>
    <tr>
      <td><b>Coleção de 5 Revistas em Quadrinhos (PPTX + PDF)</b></td>
      <td>Ed. 01: Frota SC (<code>revista_em_quadrinhos_frota_sc</code>) · Ed. 02: Biblio-Now (<code>revista_hq_biblio_now</code>) · Ed. 03: PBS (<code>revista_hq_pbs</code>) · Ed. 04: Sistema FDPA (<code>revista_hq_sistema_frotas</code>) · Ed. 05: Vieses NIST (<code>revista_hq_vieses_pbs</code>)</td>
    </tr>
    <tr>
      <td><b>Literatura, Vieses &amp; Ética</b></td>
      <td><code>PBS.pdf</code> · <code>artigo_pbs_prescritiva_xai_governanca.pdf</code> (100% DOIs) · <code>vieses.pdf</code> · <code>protocolo_sigma_base_artigos.pdf</code> · <code>declaracao_de_uso_de_ia.pdf</code> · <code>README.pdf</code> (v1.0 → v6.0)</td>
    </tr>
  </tbody>
</table>

<h2>8.2 O Que Falta para Concluir 100% — 4 Decisões Objetivas para os Orientadores</h2>
<p>Com todo o núcleo experimental e de software já fechado e reproduzível, restam apenas <b>4 alinhamentos finais</b> para concluir a qualificação e a defesa de mestrado com excelência:</p>

<div class="grid-2">
  <div class="card">
    <div class="card-hdr">Decisão 1 — Dupla Conferência na PBS (Kappa)</div>
    <div class="card-body">
      <b>Pauta:</b> Realizar a dupla revisão humana em uma amostra estratificada (30 estudos) das 245 inclusões da PBS para calcular o <i>Kappa de Cohen</i> antes da qualificação?<br>
      <i>(Amostra e planilhas já estão prontas em <code>revisao_sistematica/validacao_humana/</code>.)</i>
    </div>
  </div>
  <div class="card">
    <div class="card-hdr green">Decisão 2 — Fechamento do Cenário MILP (S0)</div>
    <div class="card-body">
      <b>Pauta:</b> O enquadramento atual da instância semissintética S0 (2.000 veículos reais, 36 meses, 13,66% de economia simulada como prova de conceito) está fechado ou requer experimento adicional?
    </div>
  </div>
</div>

<div class="grid-2">
  <div class="card">
    <div class="card-hdr amber">Decisão 3 — Enxugamento da Dissertação (Overleaf)</div>
    <div class="card-body">
      <b>Pauta:</b> Mover parte das 97–101 figuras do Capítulo 12 para Apêndices e expandir os capítulos curtos no Overleaf, deixando o texto principal ainda mais fluido e objetivo para a banca?
    </div>
  </div>
  <div class="card">
    <div class="card-hdr red">Decisão 4 — Artigos e Calendário 2026</div>
    <div class="card-body">
      <b>Pauta:</b> Definir quais artigos priorizar para submissão (ex.: artigo da PBS com 100% DOIs + artigo técnico FDPA/XAI) e pactuar as datas-alvo de <b>Qualificação</b> e <b>Defesa Final</b>.
    </div>
  </div>
</div>

<div class="callout blue">
  <b>Mensagem Final:</b> Este projeto demonstra que é perfeitamente possível unir <b>rigor científico de fronteira</b> (PPGCAP/UDESC) com <b>linguagem clara, transparência absoluta e utilidade prática imediata</b> para o cidadão e a gestão pública de Santa Catarina.
</div>

</body>
</html>
"""


def main():
    print("=" * 76)
    print("GERANDO relatorio_orientadores_final.pdf (Linguagem Clara · Todas as Fases)")
    print("=" * 76)
    html_txt = montar_html()
    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(html_txt, encoding="utf-8")
    print(f"✓ HTML salvo em: {SAIDA_HTML}")

    weasyprint.HTML(string=html_txt, base_url=str(ROOT)).write_pdf(SAIDA_PDF)
    print(f"✓ PDF gerado: {SAIDA_PDF} ({SAIDA_PDF.stat().st_size / (1024*1024):.2f} MB)")

    destinos = [
        ROOT / "relatorios_pdf" / "relatorio_orientadores_final.pdf",
        ROOT / "Documentos" / "relatorio_orientadores_final.pdf",
        ROOT / "relatorio_orientadores" / "relatorio_orientadores_final.pdf",
    ]
    for dst in destinos:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PDF, dst)
        print(f"✓ Espelho: {dst}")

    print("=" * 76)
    print("RELATÓRIO FINAL EM LINGUAGEM CLARA CONCLUÍDO COM SUCESSO!")
    print("=" * 76)


if __name__ == "__main__":
    main()
