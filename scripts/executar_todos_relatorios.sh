#!/usr/bin/env bash
# Executa todos os scripts geradores de relatórios e registra PASS/FALHA.
# Uso: bash scripts/executar_todos_relatorios.sh
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
LOG="$ROOT/logs_relatorios_$(date +%Y%m%d_%H%M).log"
cd "$ROOT" || exit 1

SCRIPTS=(
  gerar_relatorio_pbs.py
  gerar_protocolo_sigma_artigos.py
  gerar_relatorio_biblionow_pdf.py
  gerar_relatorio_biblionow_docx.py
  gerar_relatorio_qualificacao_pdf.py
  gerar_protocolo_e_relatorio_rsl.py
  gerar_mep_pdf.py
  gerar_declaracao_uso_ia_pdf.py
  gerar_dicionario_dados.py
  gerar_mapeamento_pesquisa_pdf.py
  gerar_relatorio_abastecimentos_pdf.py
  gerar_relatorio_auditoria_pdf.py
  gerar_relatorio_anomalias_e_prescricao.py
  gerar_relatorio_conciliacao_teorico_pratica_pdf.py
  gerar_relatorio_figuras_memoria_calculo.py
  gerar_relatorio_gerencial_frotas.py
  gerar_relatorio_seguranca_normas_pdf.py
  gerar_relatorio_tecnico_processamento_pdf.py
  gerar_html_conciliacao_expandido.py
  gerar_artigo_grafos.py
  gerar_artigos_sbc.py
  gerar_artigos_sbc_completos.py
  gerar_apresentacao_sic.py
  gerar_apresentacao_qualificacao.py
  gerar_grafico_pca_2025.py
  gerar_grafico_pca_comparativo.py
  gerar_grafico_projecao_2028_2029.py
  gerar_lista_cafe.py
  gerar_mapeamento_bpm.py
  regerar_todos_graficos_formatados.py
  exportar_planilhas_resultados.py
  criar_banco_dados_resultados.py
  gerar_tabela_unica_resultados_oficiais.py
  gerar_figuras_oficiais.py
  compilar_relatorio_gerencial_frotas.py
  compilar_relatorio_anomalias_detalhado.py
  compilar_relatorio_seguranca_normas_pdf.py
  compilar_relatorio_tecnico_processamento_pdf.py
  compilar_documentacao_gestao_frotas_pdf.py
  compilar_mapa_mental_frotas_pdf.py
  compilar_catalogo_todas_figuras_pdf.py
  compilar_artigos_internacionais_pdf.py
  compilar_readme_sistema_frotas_pdf.py
)

: > "$LOG"
PASS=0; FAIL=0; SKIP=0
echo "=== Execução de relatórios em $(date) ===" | tee -a "$LOG"

for s in "${SCRIPTS[@]}"; do
  f="$ROOT/scripts/$s"
  if [ ! -f "$f" ]; then
    echo "SKIP  $s (não encontrado)" | tee -a "$LOG"
    SKIP=$((SKIP+1)); continue
  fi
  t0=$(date +%s)
  out=$(timeout 600 "$PY" "$f" 2>&1)
  rc=$?
  t1=$(date +%s); dt=$((t1-t0))
  if [ $rc -eq 0 ]; then
    echo "PASS  $s (${dt}s)" | tee -a "$LOG"
    PASS=$((PASS+1))
  elif [ $rc -eq 124 ]; then
    echo "TIMEOUT $s (${dt}s)" | tee -a "$LOG"
    FAIL=$((FAIL+1))
  else
    echo "FAIL  $s (rc=$rc, ${dt}s)" | tee -a "$LOG"
    echo "$out" | tail -3 | sed 's/^/      /' | tee -a "$LOG"
    FAIL=$((FAIL+1))
  fi
done

echo "=== RESUMO: PASS=$PASS FAIL=$FAIL SKIP=$SKIP ===" | tee -a "$LOG"
echo "Log completo: $LOG"