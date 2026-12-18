#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monta relatorio_orientadores/: a pasta de referência dos orientadores sobre o andamento da pesquisa.

  00_GUIA_ORIENTADORES.pdf  ponto de partida: situação atual, ordem de leitura, o que cada documento traz,
                            pendências e decisões que dependem da orientação
  01_... a 0N_...           cópias das versões atuais dos relatórios, numeradas na ordem de leitura

Todos os números do guia são lidos dos arquivos de resultado do projeto (certificado da etapa 09, revisão sistemática,
estudo de robustez, relatório de vieses e registro de comunicação). Os relatórios são copiados, não movidos: cada
gerador continua gravando no lugar de sempre, e este script é rodado de novo depois de cada atualização
(última etapa de scripts/atualizar_tudo.sh). Uso: .venv/bin/python scripts/montar_pasta_orientadores.py
"""
from __future__ import annotations

import html as H
import json
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
DEST = ROOT / "relatorio_orientadores"

# (grupo, arquivo de origem, nome na pasta, para que serve)
DOCS = [
    ("Visão geral", "relatorios/principais/qualificacao_de_pesquisa.pdf", "Relatório de qualificação",
     "Problema, pergunta, hipóteses com critérios pré-registrados, método, referencial e cronograma."),
    ("Visão geral", "relatorios/principais/dissertacao_versao_revisada.pdf", "Dissertação (versão atual)",
     "Texto completo do TCC, com as tabelas de resultado geradas dos arquivos do pipeline."),
    ("Visão geral", "relatorios/principais/mapeamento_de_pesquisa.pdf", "Mapeamento da pesquisa",
     "Mapa da pesquisa: objeto, etapas, artefatos e ligação entre eles."),
    ("Literatura", "Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.pdf", "Artigo da PBS",
     "Pesquisa bibliográfica sistemática: protocolo, PRISMA 2020, PICOC, qualidade e lacunas."),
    ("Literatura", "revisao_sistematica/relatorio_revisao_sistematica.pdf", "Relatório da revisão sistemática",
     "Fluxo PRISMA etapa por etapa, gerado por scripts/rsl_prisma.py."),
    ("Literatura", "revisao_sistematica/protocolo_sigma.pdf", "Protocolo da PBS",
     "Protocolo executado e registro de incorporações."),
    ("Literatura", "relatorios/principais/relatorioartigos.pdf", "Relatório dos artigos por eixo",
     "Acervo de artigos classificado por eixo temático, com leituras críticas."),
    ("Rigor e integridade", "relatorios/principais/vieses.pdf", "Relatório de vieses",
     "Vieses no acervo (taxonomia NIST) e autoavaliação dos vieses da própria pesquisa, com prova e situação."),
    ("Rigor e integridade", "relatorios/principais/auditoria.pdf", "Laudo de auditoria científica",
     "Integridade dos dados, rastreabilidade e reprodutibilidade."),
    ("Rigor e integridade", "relatorios/principais/conciliacao_teorico_pratica.pdf", "Conciliação teórico-prática",
     "Ligação entre o referencial teórico e o que foi implementado."),
    ("Rigor e integridade", "relatorios/principais/declaracao_de_uso_de_ia.pdf", "Declaração de uso de IA",
     "Como a IA foi usada como objeto e como ferramenta, com registro e responsabilidade do autor."),
    ("Projeto e execução", "relatorios/principais/PBS.pdf", "Inventário do projeto",
     "Scripts, bases, sistemas próprios com API, artefatos gerados e limitações verificadas."),
    ("Projeto e execução", "relatorios/principais/mapeamento_bpm_projeto.pdf", "Processos do projeto (BPM)",
     "Cadeia de valor e diagramas dos processos de pesquisa."),
    ("Projeto e execução", "relatorios/principais/mep.pdf", "MEP", "Documento MEP do projeto."),
    ("Aplicação", "relatorios/principais/relatorio_loa_pca_2026.pdf", "LOA e PCA 2026",
     "Execução orçamentária da frota e planejamento de contratações de 2026."),
    ("Aplicação", "relatorios/principais/livro de frotas.pdf", "Livro: Gestão de Frotas em Tempos de IA",
     "Texto didático derivado da pesquisa, para leitor não especialista."),
    ("Comunicação", "registros/registro_comunicacao.pdf", "Registro de comunicação com a orientação",
     "Histórico de comunicações com os orientadores."),
]
ANEXOS_MD = [("docs/hipoteses/desvios_do_protocolo.md", "Desvios do protocolo"),
             ("docs/hipoteses/resumo_hipoteses.md", "Resumo das hipóteses"),
             ("revisao_sistematica/modelo_qualidade/RELATORIO.md", "Modelo de qualidade da PBS"),
             ("dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.md", "Tabela única de resultados oficiais")]


def ler(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def br(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def esc(t):
    return H.escape(str(t), quote=False)


def nome_seguro(t):
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")


def main():
    if DEST.exists():
        for f in DEST.iterdir():
            if f.is_file():
                f.unlink()
    DEST.mkdir(exist_ok=True)
    copiados, faltam = [], []
    for i, (grupo, origem, titulo, uso) in enumerate(DOCS, 1):
        src = ROOT / origem
        if not src.exists():
            faltam.append(origem); continue
        alvo = DEST / f"{i:02d}_{nome_seguro(titulo)}{src.suffix}"
        shutil.copy2(src.resolve(), alvo)
        copiados.append((i, grupo, titulo, uso, origem, alvo.name, datetime.fromtimestamp(src.resolve().stat().st_mtime)))
    anexos = DEST / "anexos"
    anexos.mkdir(exist_ok=True)
    for f in anexos.iterdir():
        f.unlink()
    for origem, titulo in ANEXOS_MD:
        if (ROOT / origem).exists():
            shutil.copy2(ROOT / origem, anexos / Path(origem).name)

    cert = ler("dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json") or {}
    P = ler("revisao_sistematica/resultados_prisma.json") or {}
    rob = ler("resultados_robustez_100/resultado_robustez.json") or {}
    vie = ler("relatorios/vieses_resumo.json") or {}
    val = (ROOT / "revisao_sistematica/dados/09_validacao_avaliador.csv")
    n_val = 0
    if val.exists():
        import csv
        n_val = sum(1 for r in csv.DictReader(open(val, encoding="utf-8-sig"), delimiter=";") if (r.get("decisao_avaliador") or "").strip())
    com = ler("registros/historico_comunicacao_orientadores.json")

    h = ["<h1>Guia para a orientação</h1>",
         f"<p class='sub'>Eduardo Lopes Jonker · PPGCAP/UDESC · Orientadora: Profa. Dra. Vivian Kremer Kalempa · Coorientador: Prof. Dr. Yuri Kaszubowski Lopes · "
         f"atualizado em {date.today():%d/%m/%Y} por <code>scripts/montar_pasta_orientadores.py</code></p>",
         "<p>Organizei esta pasta para servir de ponto de partida nas nossas reuniões. Ela reúne as versões mais recentes de todos os relatórios "
         "sobre o andamento da pesquisa, numerados na ordem em que sugiro a leitura. Os números desta página são lidos dos arquivos de resultado do projeto, "
         "e a pasta é refeita a cada atualização completa, então o que está aqui é sempre a versão atual.</p>"]
    # situação das hipóteses
    hip = cert.get("hipoteses", {})
    if hip:
        h.append("<h2>1. Onde a pesquisa está</h2>")
        h.append("<p>Cada hipótese é decidida por dois critérios fixados antes da execução: o texto do anteprojeto e o limiar numérico da qualificação. "
                 "Hoje a situação é esta:</p>")
        h.append("<table><tr><th>Hipótese</th><th>Decisão</th><th>Evidência</th><th>Ressalva</th></tr>" + "".join(
            f"<tr><td>{esc(k)}</td><td><b>{esc(v['decisao'])}</b></td><td>{esc(v['evidencia'])}</td><td>{esc(v.get('ressalva') or '–')}</td></tr>" for k, v in hip.items()) + "</table>")
        nv = (rob.get("niveis") or {}).get(rob.get("nivel_principal", ""), {}).get("hipoteses", {})
        c0 = rob.get("controle_r0", {})
        if nv:
            robustas = [k for k, v in nv.items() if v.get("decisao_oficial_robusta")]
            h.append(f"<p>No estudo de robustez com {br(rob.get('repeticoes_disponiveis', 0))} repetições, a decisão se manteve em {len(robustas)} de {len(nv)} hipóteses "
                     f"({', '.join(robustas)}), e a repetição de controle reproduziu os números oficiais em {c0.get('aprovadas', 0)} de {c0.get('verificacoes', 0)} verificações.</p>")
    if P:
        h.append("<h2>2. Revisão sistemática</h2>")
        inc = P.get("incluidos", {})
        h.append(f"<p>A PBS identificou {br(sum(P.get('identificados', {}).values()))} registros e incluiu {P.get('n_incluidos')} estudos "
                 f"({inc.get('bases', 0)} das bases, {inc.get('outros', 0)} de outros métodos e {inc.get('snowballing', 0)} do snowballing), "
                 f"com execução em {esc(P.get('data_execucao', ''))} e data-limite do protocolo em {esc(P.get('data_limite_protocolo', ''))}. "
                 f"Das {P.get('n_incluidos')} inclusões, {n_val} foram conferidas por avaliador humano até agora.</p>")
    # ordem de leitura
    h.append("<h2>3. Ordem de leitura</h2>")
    grupo_atual = None
    linhas = []
    for i, grupo, titulo, uso, origem, nome, mt in copiados:
        if grupo != grupo_atual:
            linhas.append(f"<tr class='g'><td colspan='4'>{esc(grupo)}</td></tr>")
            grupo_atual = grupo
        linhas.append(f"<tr><td>{i:02d}</td><td><b>{esc(titulo)}</b><br><code>{esc(nome)}</code></td><td>{esc(uso)}</td><td>{mt:%d/%m/%Y}</td></tr>")
    h.append("<table><tr><th>Nº</th><th>Documento</th><th>O que traz</th><th>Gerado em</th></tr>" + "".join(linhas) + "</table>")
    h.append("<p>A subpasta <code>anexos/</code> traz o registro de desvios do protocolo, o resumo das hipóteses, o modelo de qualidade da PBS e a tabela única de resultados oficiais.</p>")
    # pendências
    pend = [b for b in vie.get("pesquisa", []) if b.get("situacao") == "pendente"]
    conh = cert.get("pendencias_conhecidas", [])
    if pend or conh:
        h.append("<h2>4. O que ainda falta e onde preciso da orientação</h2>")
        if pend:
            h.append("<p>O relatório de vieses aponta estes pontos ainda pendentes:</p><ul>" +
                     "".join(f"<li><b>{esc(b['tipo'])}</b> ({esc(b['obj'])}): {esc(b['mitigacao'])}</li>" for b in pend) + "</ul>")
        if conh:
            h.append("<p>O certificado da etapa 09 registra estas pendências do método:</p><ul>" + "".join(f"<li>{esc(x)}</li>" for x in conh) + "</ul>")
        if n_val == 0:
            h.append("<p>A dupla avaliação humana da PBS depende de um segundo avaliador. A amostra já está preparada em "
                     "<code>revisao_sistematica/validacao_humana/</code>; preciso decidir com vocês quem fará a segunda avaliação.</p>")
    if com:
        itens = com if isinstance(com, list) else com.get("registros") or com.get("comunicacoes") or []
        if itens:
            h.append(f"<h2>5. Comunicação</h2><p>O registro de comunicação com a orientação tem {len(itens)} entradas; o histórico completo está no documento "
                     f"{next((f'{i:02d}' for i, *_r in copiados if _r[1].startswith('Registro de comunicação')), '')}.</p>")
    if faltam:
        h.append("<p class='nota'>Não encontrados nesta atualização: " + ", ".join(f"<code>{esc(f)}</code>" for f in faltam) + ".</p>")

    css = """@page{size:A4;margin:22mm 20mm 20mm 22mm;@bottom-right{content:counter(page);font-size:9pt}}
body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:10.5pt;line-height:1.45;color:#111;text-align:justify}
h1{font-size:17pt;color:#12355b;margin:0 0 4pt}h2{font-size:12.5pt;color:#12355b;margin:15pt 0 5pt}.sub{color:#444;font-size:9.5pt;text-align:left}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:4pt 0}th{background:#e6edf5;text-align:left;padding:3pt 4pt}
td{padding:3pt 4pt;border-bottom:1px solid #dde;vertical-align:top;text-align:left}tr.g td{background:#f3f6fa;font-weight:bold;color:#12355b}
code{font-family:'DejaVu Sans Mono',monospace;font-size:8pt}.nota{background:#fff6e5;padding:5pt;font-size:9pt}li{margin-bottom:3pt}"""
    import weasyprint
    weasyprint.HTML(string=f"<html lang='pt-BR'><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(h)}</body></html>",
                    base_url=str(ROOT)).write_pdf(str(DEST / "00_GUIA_ORIENTADORES.pdf"))
    leia = ["# Pasta dos orientadores", "", f"Atualizada em {date.today():%d/%m/%Y}. Comece por `00_GUIA_ORIENTADORES.pdf`.", "",
            "| Nº | Documento | Arquivo | Gerado em |", "|---|---|---|---|"] + \
           [f"| {i:02d} | {t} | `{n}` | {m:%d/%m/%Y} |" for i, _g, t, _u, _o, n, m in copiados]
    (DEST / "LEIA-ME.md").write_text("\n".join(leia) + "\n", encoding="utf-8")
    print(f"OK: {DEST.relative_to(ROOT)}/ com o guia, {len(copiados)} relatórios e {len(list(anexos.iterdir()))} anexos" + (f"; faltam {faltam}" if faltam else ""))
    try:
        from sincronizar_mestrado_2026_2028 import sincronizar as _sincronizar_mestrado
        _sincronizar_mestrado()
    except Exception as exc:
        print(f"AVISO: falha ao sincronizar Mestrado_2026_2028: {exc}")


if __name__ == "__main__":
    main()
