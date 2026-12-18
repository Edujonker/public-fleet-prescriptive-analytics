#!/usr/bin/env bash
# Atualização completa do projeto, na ordem de dependência:
#   1. pipeline científico 01–22 (executar_tudo.sh), que reproduz todos os resultados;
#   2. revisão sistemática (PRISMA/PBS): rsl_prisma, PICOC, modelo de qualidade, seção da PBS (qualificação, TCC e Overleaf)
#      e artigo da PBS;
#   3. geradores de relatórios (atualizacao_noturna.sh, com comparação das métricas contra o backup);
#   4. relatórios e produtos que não estão na rotina noturna (vieses, livro, relatório de artigos, .bib por eixo,
#      auditoria de estilo, EPUBs) e a recompilação final do TCC, que lê a seção da PBS;
#   5. arquivamento das versões antigas (scripts/arquivar_versoes_antigas.py): ficam no lugar só os arquivos gravados
#      nesta execução; cópias e variantes antigas vão para backup_arquivos_desatualizados/arquivados_AAAAMMDD/versoes_antigas/.
#      Nada é apagado. Para não arquivar: ARQUIVAR=0 bash scripts/atualizar_tudo.sh
# Uso: bash scripts/atualizar_tudo.sh            Log: logs_atualizacao_completa/AAAA-MM-DD_HHMM/
# Não faz commit nem push: o resultado fica para revisão.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
INICIO=$(date +%s)                      # marca de "versão atual" usada no arquivamento
DIR="logs_atualizacao_completa/$(date +%Y-%m-%d_%H%M)"
mkdir -p "$DIR"
LOG="$DIR/execucao.log"; RES="$DIR/RESUMO.md"
exec 9>"$ROOT/logs_atualizacao_completa/.lock"
flock -n 9 || { echo "Outra atualização completa já está rodando." >&2; exit 1; }

BACKUP="backup_arquivos_desatualizados/arquivados_$(date +%Y%m%d)/antes_atualizacao_completa"
mkdir -p "$BACKUP/resultados" "$BACKUP/relatorios"
cp -a dissertacao_frotas/resultados/logs "$BACKUP/resultados/logs"
cp -a resultados_loa_pca_2026 "$BACKUP/resultados_loa_pca_2026" 2>/dev/null
find relatorios -maxdepth 1 -type f -name "*.json" -exec cp -a {} "$BACKUP/relatorios/" \;

{ echo "# Atualização completa — $(date '+%d/%m/%Y %H:%M')"; echo; echo "Backup de comparação: \`$BACKUP\`"; echo
  echo "| Etapa | Comando | Resultado | Duração |"; echo "|---|---|---|---|"; } > "$RES"
n=0
etapa() {
  n=$((n + 1)); local t0 rc st dt
  t0=$(date +%s)
  echo "[$(date '+%F %T')] >>> $*" >> "$LOG"
  timeout --kill-after=30 3600 "$@" </dev/null >>"$LOG" 2>&1; rc=$?
  dt=$(( $(date +%s) - t0 ))
  case $rc in 0) st="ok" ;; 124|137) st="**tempo esgotado**" ;; *) st="**falhou (código $rc)**" ;; esac
  echo "[$(date '+%F %T')] <<< $st em ${dt}s" >> "$LOG"
  echo "| $n | \`$*\` | $st | ${dt}s |" >> "$RES"
}

# 1. pipeline científico
etapa bash scripts/executar_tudo.sh
# 2. revisão sistemática
etapa "$PY" -W ignore scripts/rsl_prisma.py --sem-rede
etapa "$PY" -W ignore scripts/pbs_picoc.py
etapa "$PY" -W ignore scripts/pbs_modelo_qualidade.py analisar
etapa "$PY" -W ignore scripts/pbs_secao.py
etapa "$PY" -W ignore scripts/atualizar_artigo_pbs_dados.py
# 3. relatórios da rotina noturna (inclui qualificação, PBS.pdf e tabela única) com comparação de métricas
etapa bash scripts/atualizacao_noturna.sh "" "$ROOT/$BACKUP" "$(date -d '+5 hours' '+%Y-%m-%d %H:%M')"
# 4. demais produtos
etapa "$PY" -W ignore scripts/gerar_relatorio_vieses.py
etapa "$PY" -W ignore scripts/gerar_bib_por_eixo.py
etapa "$PY" -W ignore scripts/gerar_livro_gestao_frotas.py
etapa "$PY" -W ignore scripts/gerar_relatorio_artigos.py
etapa "$PY" -W ignore scripts/compilar_dissertacao_mestrado_completa.py
etapa "$PY" -W ignore scripts/auditar_estilo.py
etapa "$PY" -W ignore scripts/gerar_epubs.py
etapa "$PY" -W ignore scripts/montar_pasta_orientadores.py
etapa "$PY" -W ignore scripts/sincronizar_mestrado_2026_2028.py
# 5. arquivamento das versões antigas, só se nenhuma etapa falhou (senão uma versão antiga ainda válida seria arquivada)
if [ "${ARQUIVAR:-1}" = "1" ]; then
  if grep -q "falhou\|tempo esgotado" "$RES"; then
    echo "| — | arquivamento | **não executado: houve etapa com falha** | — |" >> "$RES"
  else
    etapa "$PY" scripts/arquivar_versoes_antigas.py --desde "$INICIO" --aplicar
  fi
fi

NOT=$(ls -d logs_atualizacao_noturna/*/ 2>/dev/null | tail -1)
{ echo; echo "Resumo da etapa de relatórios: \`${NOT}RESUMO.md\`"; echo; echo "Fim: $(date '+%d/%m/%Y %H:%M'). Nada foi enviado ao GitHub."; } >> "$RES"
echo "Fim. Resumo em $RES"
