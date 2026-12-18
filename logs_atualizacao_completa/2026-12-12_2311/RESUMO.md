# Atualização completa — 12/12/2026 23:11

Backup de comparação: `backup_arquivos_desatualizados/arquivados_20261212/antes_atualizacao_completa`

| Etapa | Comando | Resultado | Duração |
|---|---|---|---|
| 1 | `bash executar_tudo.sh` | ok | 544s |
| 2 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/rsl_prisma.py --sem-rede` | ok | 38s |
| 3 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_picoc.py` | ok | 7s |
| 4 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_modelo_qualidade.py analisar` | ok | 6s |
| 5 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/pbs_secao.py` | ok | 0s |
| 6 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/atualizar_artigo_pbs_dados.py` | ok | 1s |
| 7 | `bash scripts/atualizacao_noturna.sh  /home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/backup_arquivos_desatualizados/arquivados_20261212/antes_atualizacao_completa 2026-12-13 04:21` | ok | 103s |
| 8 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_relatorio_vieses.py` | ok | 17s |
| 9 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_bib_por_eixo.py` | ok | 1s |
| 10 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_livro_gestao_frotas.py` | ok | 7s |
| 11 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_relatorio_artigos.py` | ok | 26s |
| 12 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/compilar_dissertacao_mestrado_completa.py` | ok | 28s |
| 13 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/auditar_estilo.py` | ok | 3s |
| 14 | `/home/eduardo-note/Documentos/Dissertação/Geral_de_OS_23439885_202609110934 (1)/.venv/bin/python -W ignore scripts/gerar_epubs.py` | ok | 616s |

Resumo da etapa de relatórios: `logs_atualizacao_noturna/2026-12-12_2321/RESUMO.md`

Fim: 12/12/2026 23:34. Nada foi enviado ao GitHub.
