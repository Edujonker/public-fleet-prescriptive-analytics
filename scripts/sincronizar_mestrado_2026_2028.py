#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sincroniza a pasta compartilhada com os orientadores: Mestrado_2026_2028/

Regras:
  - Copia SOMENTE documentos reais existentes no projeto (nunca inventa arquivos nem cria placeholders).
  - Pastas sem documentos correspondentes no repositório permanecem completamente em branco.
  - Exclui bases brutas (dados/) e artefatos com placas veiculares não pseudonimizadas (conformidade LGPD).
  - Atualização não destrutiva: atualiza/substitui apenas os arquivos mapeados quando alterados,
    preservando integralmente qualquer arquivo adicionado manualmente pelo mestrando ou orientadores.

Uso:
  .venv/bin/python scripts/sincronizar_mestrado_2026_2028.py
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "Mestrado_2026_2028"

# Estrutura real e ativa de pastas e subpastas (sem pastas vazias)
ESTRUTURA_PASTAS = [
    "01_Processo_Seletivo/Documentos_Pessoais",
    "01_Processo_Seletivo/Projeto_de_Pesquisa",
    "02_Disciplinas/2026_2",
    "03_Pesquisa_e_Dissertacao/Revisao_Bibliografica",
    "03_Pesquisa_e_Dissertacao/Coleta_de_Dados",
    "03_Pesquisa_e_Dissertacao/Escrita_Dissertacao",
    "03_Pesquisa_e_Dissertacao/Qualificacao",
    "03_Pesquisa_e_Dissertacao/Defesa_Final",
    "04_Publicacoes_e_Eventos/Artigos_Submetidos",
    "04_Publicacoes_e_Eventos/Congressos_e_Seminarios",
    "04_Publicacoes_e_Eventos/Apresentacoes",
    "05_Administrativo_e_Bolsa/Comprovantes_Matricula",
    "06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico",
    "06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios",
    "06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao",
]

# Pastas antigas sem documentos reais, removidas para manter o Google Drive limpo
PASTAS_OBSOLETAS = [
    "01_Processo_Seletivo/Edital_e_Anexos",
    "01_Processo_Seletivo/Comprovantes_Inscricao",
    "02_Disciplinas/2026_1",
    "02_Disciplinas/2027_1",
    "02_Disciplinas/2027_2",
    "05_Administrativo_e_Bolsa/Relatorios_de_Bolsa",
    "05_Administrativo_e_Bolsa/Atividades_Complementares",
]

# Mapeamento (subpasta_destino, caminho_origem_relativo_ao_ROOT)
# Pastas sem entradas abaixo permanecem intencionalmente vazias.
MAPEAMENTO: list[tuple[str, str]] = [
    # 01_Processo_Seletivo
    ("01_Processo_Seletivo/Documentos_Pessoais", "Documentos/DiplomaDigital.pdf"),
    ("01_Processo_Seletivo/Projeto_de_Pesquisa", "Documentos/computação aplicada.pdf"),
    ("01_Processo_Seletivo/Projeto_de_Pesquisa", "Documentos/Anteprojeto_Analitica_Prescritiva_Frota_Veicular.docx.pdf"),

    # 02_Disciplinas / 2026_2 (MEP - Metodologia da Pesquisa)
    ("02_Disciplinas/2026_2", "relatorios/principais/mep.pdf"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/03466096_trabalhoultimaaulasuapbsv7.docx"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/08078676_checklistpbsautomaticov10.xlsx"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/protocolo_pesquisa_bibliografica_sistematica.pdf"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/Definição do Protocolo de Pesquisa Bibliográfica Sistemática.pdf"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.pdf"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.docx"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/apresentacao_pbs_prescritiva_xai_governanca.pptx"),
    ("02_Disciplinas/2026_2", "Metodologia de Pesquisa/apresentacao_pbs_prescritiva_xai_governanca.pdf"),

    # 03_Pesquisa_e_Dissertacao / Revisao_Bibliografica
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/relatorio_revisao_sistematica.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/protocolo_sigma.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "relatorios_pdf/protocolo_sigma_base_artigos.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "relatorios/principais/relatorioartigos.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "relatorios/principais/vieses.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "relatorios/principais/conciliacao_teorico_pratica.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "relatorios/principais/relatorio.biblionow.pdf"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/resultados_prisma.json"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/picoc_resumo.json"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/registro_fontes_consultadas.md"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "revisao_sistematica/modelo_qualidade/RELATORIO.md"),
    ("03_Pesquisa_e_Dissertacao/Revisao_Bibliografica", "overleaf_dissertacao_udesc/referencias.bib"),

    # 03_Pesquisa_e_Dissertacao / Coleta_de_Dados (somente relatórios/logs agregados e livres de placas)
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios_pdf/relatorio_tecnico_processamento_e_cruzamento_dados.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios_pdf/relatorio_gestao_completa_abastecimentos.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/auditoria.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/PBS.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/mapeamento_de_pesquisa.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/mapeamento_bpm_projeto.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/relatorio_loa_pca_2026.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/dicionario_dados_pipeline.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/dicionario_dados_pipeline.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios/principais/declaracao_de_uso_de_ia.pdf"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios_pdf/planilha_38_indicadores_gfi.csv"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "relatorios_pdf/planilha_modelos_ml_metricas.csv"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "dissertacao_frotas/resultados/logs/rastreabilidade_saneamento.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "dissertacao_frotas/resultados/logs/relatorio_auditoria_dados_brutos.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/preregistro_hipoteses_exploratorias_2026.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/preregistro_hipoteses_exploratorias_2026.sha256"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/preregistro_estudo_100_repeticoes.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/preregistro_estudo_100_repeticoes.sha256"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/aditivo_01_estudo_robustez.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/aditivo_01_estudo_robustez.sha256"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/resumo_hipoteses.md"),
    ("03_Pesquisa_e_Dissertacao/Coleta_de_Dados", "docs/hipoteses/desvios_do_protocolo.md"),

    # 03_Pesquisa_e_Dissertacao / Escrita_Dissertacao
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorios/principais/dissertacao_versao_revisada.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorios/principais/tcc_eduardo.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "Documentos/tcc_eduardo.docx"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "versao_epub/tcc/tcc_eduardo.epub"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "Documentos/overleaf_dissertacao_udesc.zip"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorio_orientadores/00_GUIA_ORIENTADORES.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "orientadores.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorio_orientadores_final.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "README.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "README.md"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorios/principais/livro de frotas.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "relatorios/principais/documentacao_gestao_de_frotas.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "registros/registro_comunicacao.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "Documentos/Manual_atualizado_junho_2025_17507115200783_12510.pdf"),
    ("03_Pesquisa_e_Dissertacao/Escrita_Dissertacao", "leis_e_normativas/Guia_IA_17607147749128_4769.pdf"),

    # 03_Pesquisa_e_Dissertacao / Qualificacao
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "relatorios/principais/qualificacao_de_pesquisa.pdf"),
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "relatorios/principais/relatorio_acompanhamento_defesa.pdf"),
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "relatorios/guia_defesa_banca.pdf"),
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "apresentacao_qualificacao/Qualificacao_Mestrado_UDESC_Eduardo_Jonker.pptx"),
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "apresentacao_qualificacao/fontes_apresentacao.md"),
    ("03_Pesquisa_e_Dissertacao/Qualificacao", "documentos_recebidos/qualificacao_orientacoes_mestrado_doutorado_16228464900152_4226.docx"),

    # 03_Pesquisa_e_Dissertacao / Defesa_Final (pacote v6.1 consolidado para encaminhamento à banca)
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "relatorios/principais/tcc_eduardo.pdf"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "Documentos/tcc_eduardo.docx"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "versao_epub/tcc/tcc_eduardo.epub"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "Documentos/overleaf_dissertacao_udesc.zip"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "relatorios/principais/relatorio_acompanhamento_defesa.pdf"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "apresentacao_orientadores_14_slides_v6.pptx"),
    ("03_Pesquisa_e_Dissertacao/Defesa_Final", "README.pdf"),

    # 04_Publicacoes_e_Eventos / Artigos_Submetidos (manuscritos livres de placas)
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/01_artigo1_analitica_prescritiva_milp_pt/artigo1_analitica_prescritiva_milp_gestao_frotas_pt.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/02_paper1_prescriptive_analytics_milp_en/paper1_prescriptive_analytics_milp_fleet_management.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/03_artigo2_auditoria_xai_redes_complexas_pt/artigo2_auditoria_ia_xai_shap_lime_redes_complexas_pt.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/04_paper2_xai_audit_network_graphs_en/paper2_xai_audit_shap_lime_network_graphs.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/05_artigo3_regressoes_lineares_comparativo_pt/artigo3_regressoes_lineares_frotas_comparativo_pt.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "artigos_internacionais/06_artigo_consad_gestao_publica_iot_prescritiva/artigo_consad_gestao_publica_prescritiva_iot_dados.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "SBC/artigo1_milp_prescritivo_completo_sbc.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "SBC/artigo2_xai_redes_complexas_completo_sbc.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "SBC/artigo3_regressoes_robustas_completo_sbc.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "SBC/artigo4_consad_iot_frotas_completo_sbc.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "SBC/artigo5_grafos_gestao_frotas_sbc.pdf"),
    ("04_Publicacoes_e_Eventos/Artigos_Submetidos", "Metodologia de Pesquisa/artigo_pbs_prescritiva_xai_governanca.pdf"),

    # 04_Publicacoes_e_Eventos / Congressos_e_Seminarios (SIC UDESC)
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Resumo_Expandido_34_SIC_UDESC.pdf"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Resumo_Expandido_34_SIC_UDESC.docx"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Resumo_Expandido_36_SIC_2026_SIGAA.pdf"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Resumo_Expandido_36_SIC_2026_SIGAA.docx"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/SIC_final.pptx"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Campos_Submissao_SIGAA_36_SIC_2026.json"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Guia_teorico_e_preparacao_banca_SIC.md"),
    ("04_Publicacoes_e_Eventos/Congressos_e_Seminarios", "SIC/Roteiro_de_fala_Seminario_Inovacao_UDESC.md"),

    # 04_Publicacoes_e_Eventos / Apresentacoes
    ("04_Publicacoes_e_Eventos/Apresentacoes", "apresentacao_orientadores_14_slides_v6.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "relatorio_orientadores_final.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "orientadores.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "manual_apresentacao_orientadores.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "apresentacao_anomalias_didatica.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "manual_apresentacao_anomalias.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_em_quadrinhos_frota_sc.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_em_quadrinhos_frota_sc.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_biblio_now.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_biblio_now.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_pbs.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_pbs.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_sistema_frotas.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_sistema_frotas.pdf"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_vieses_pbs.pptx"),
    ("04_Publicacoes_e_Eventos/Apresentacoes", "revista_hq_vieses_pbs.pdf"),

    # 05_Administrativo_e_Bolsa / Comprovantes_Matricula
    ("05_Administrativo_e_Bolsa/Comprovantes_Matricula", "documentos_recebidos/R-C954-1576646527668099473.pdf"),

    # 06_Codigo_e_Reprodutibilidade / Pipeline_Cientifico (scripts 01–11 auditados, sem dados brutos LGPD)
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/01_auditoria_dados.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/02_preprocessamento.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/03_analise_descritiva.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/04_modelos_preditivos.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/04b_ablacao_h1.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/04c_comparacao_svr_h2.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/05_deteccao_anomalias.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/06_teoria_grafos.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/07_explicabilidade_xai.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/07b_fidelidade_estabilidade_xai.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/08_otimizacao_milp.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "dissertacao_frotas/src/09_validacao_estatistica.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "public-fleet-prescriptive-analytics/scripts/10_validacao_externa_institucional.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "public-fleet-prescriptive-analytics/scripts/11_consolidar_auditoria_portabilidade.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "public-fleet-prescriptive-analytics/scripts/executar_todos.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "scripts/hipoteses_oficiais.py"),
    ("06_Codigo_e_Reprodutibilidade/Pipeline_Cientifico", "scripts/rsl_prisma.py"),

    # 06_Codigo_e_Reprodutibilidade / Scripts_Dissertacao_e_Relatorios
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/compilar_dissertacao_mestrado_completa.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/pbs_secao.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/tcc_estrutura.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/tcc_resultados.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/catalogo_explicacoes_detalhadas_97.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/gerar_tabela_unica_resultados_oficiais.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/regenerar_figuras_auditadas_v6.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/gerar_figuras_oficiais.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/montar_pasta_orientadores.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/gerar_dicionario_dados_pipeline.py"),
    ("06_Codigo_e_Reprodutibilidade/Scripts_Dissertacao_e_Relatorios", "scripts/sincronizar_mestrado_2026_2028.py"),

    # 06_Codigo_e_Reprodutibilidade / Testes_e_Certificacao
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "public-fleet-prescriptive-analytics/tests/test_reproducibility.py"),
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "tests/test_enterprise_platform.py"),
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "tests/test_neo4j_graph_loader.py"),
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "dissertacao_frotas/resultados/logs/certificado_reprodutibilidade_cientifica.json"),
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "dissertacao_frotas/resultados/logs/tabela_unica_resultados_oficiais.json"),
    ("06_Codigo_e_Reprodutibilidade/Testes_e_Certificacao", "logs_atualizacao_completa/tabela_canonica_reconciliacao_dissertacao.xlsx"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def precisa_atualizar(src: Path, dst: Path) -> bool:
    if not dst.exists():
        return True
    if src.stat().st_size != dst.stat().st_size:
        return True
    return sha256_file(src) != sha256_file(dst)


def sincronizar() -> dict[str, int]:
    # Remover pastas vazias obsoletas que não se adequam à realidade atual do projeto
    removidas = []
    for obs in PASTAS_OBSOLETAS:
        p = DEST / obs
        if p.exists() and p.is_dir() and not any(p.iterdir()):
            p.rmdir()
            removidas.append(obs)

    for sub in ESTRUTURA_PASTAS:
        (DEST / sub).mkdir(parents=True, exist_ok=True)

    copiados = 0
    inalterados = 0
    ausentes: list[str] = []

    for subpasta, origem_rel in MAPEAMENTO:
        src = (ROOT / origem_rel).resolve()
        if not src.exists() or not src.is_file():
            ausentes.append(origem_rel)
            continue
        dst = DEST / subpasta / Path(origem_rel).name
        if precisa_atualizar(src, dst):
            shutil.copy2(src, dst)
            copiados += 1
        else:
            inalterados += 1

    vazias = [sub for sub in ESTRUTURA_PASTAS if not any((DEST / sub).iterdir())]
    print(f"OK: Mestrado_2026_2028 sincronizada — {copiados} copiados/atualizados, {inalterados} já atualizados, {len(ausentes)} ausentes.")
    if ausentes:
        print("Origens não encontradas:", ausentes)
    print(f"Pastas mantidas em branco ({len(vazias)}): {', '.join(vazias)}")
    return {"copiados": copiados, "inalterados": inalterados, "ausentes": len(ausentes), "vazias": len(vazias)}


if __name__ == "__main__":
    sincronizar()
