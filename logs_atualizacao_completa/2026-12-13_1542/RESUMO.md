# Atualização completa — 13/12/2026 15:42

Backup de comparação: `backup_arquivos_desatualizados/arquivados_20261213/antes_atualizacao_completa`

| Etapa | Comando | Resultado | Duração |
|---|---|---|---|
| 1 | `bash scripts/executar_tudo.sh` | ok | 661s |
| 2 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/rsl_prisma.py --sem-rede` | ok | 45s |
| 3 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_picoc.py` | ok | 8s |
| 4 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_modelo_qualidade.py analisar` | ok | 5s |
| 5 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_secao.py` | ok | 0s |
| 6 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/atualizar_artigo_pbs_dados.py` | ok | 3s |
| 7 | `bash scripts/atualizacao_noturna.sh  /home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/backup_arquivos_desatualizados/arquivados_20261213/antes_atualizacao_completa 2026-12-13 20:54` | ok | 134s |
| 8 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_relatorio_vieses.py` | ok | 25s |
| 9 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_bib_por_eixo.py` | ok | 1s |
| 10 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_livro_gestao_frotas.py` | ok | 11s |
| 11 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_relatorio_artigos.py` | ok | 37s |
| 12 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/compilar_dissertacao_mestrado_completa.py` | ok | 35s |
| 13 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/auditar_estilo.py` | ok | 4s |
| 14 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_epubs.py` | ok | 881s |
| 15 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python scripts/arquivar_versoes_antigas.py --desde 1797187366 --aplicar` | ok | 0s |

Resumo da etapa de relatórios: `logs_atualizacao_noturna/2026-12-13_1554/RESUMO.md`

Fim: 13/12/2026 16:13. Nada foi enviado ao GitHub.
