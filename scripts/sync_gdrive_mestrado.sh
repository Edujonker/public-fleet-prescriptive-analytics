#!/usr/bin/env bash
# Sincroniza a pasta compartilhada Mestrado_2026_2028/ com o Google Drive via rclone.
#
# Comportamento padrão (seguro para pasta compartilhada com orientadores):
#   - Usa `rclone copy --create-empty-src-dirs`: envia todos os arquivos novos ou
#     modificados localmente e cria todas as subpastas vazias no Google Drive,
#     NUNCA apagando arquivos enviados pelos orientadores diretamente no Drive.
#   - Passando `--espelhar`, usa `rclone sync` (remove do Drive o que não existir localmente).
#
# Uso:
#   bash scripts/sync_gdrive_mestrado.sh
#   bash scripts/sync_gdrive_mestrado.sh --espelhar
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/Mestrado_2026_2028"
REMOTE="${GDRIVE_REMOTE:-gdrive:Mestrado_2026_2028}"
LOG_DIR="$ROOT/logs"
LOG_FILE="$LOG_DIR/sync_gdrive_mestrado.log"
LOCK_FILE="$LOG_DIR/.sync_gdrive_mestrado.lock"

mkdir -p "$LOG_DIR"

RCLONE_BIN="${RCLONE_BIN:-$HOME/.local/bin/rclone}"
if [ ! -x "$RCLONE_BIN" ]; then
  RCLONE_BIN="$(command -v rclone || true)"
fi
if [ -z "$RCLONE_BIN" ] || [ ! -x "$RCLONE_BIN" ]; then
  echo "[$(date '+%F %T')] ERRO: rclone não encontrado." | tee -a "$LOG_FILE" >&2
  exit 1
fi

REMOTE_NAME="${REMOTE%%:*}:"
if ! "$RCLONE_BIN" listremotes 2>/dev/null | grep -Fxq "$REMOTE_NAME"; then
  echo "[$(date '+%F %T')] ERRO: remoto '$REMOTE_NAME' não configurado no rclone. Execute: $RCLONE_BIN config" | tee -a "$LOG_FILE" >&2
  exit 2
fi

if [ ! -d "$SRC" ]; then
  echo "[$(date '+%F %T')] ERRO: pasta de origem não encontrada: $SRC" | tee -a "$LOG_FILE" >&2
  exit 3
fi

MODE="copy"
if [ "${1:-}" = "--espelhar" ]; then
  MODE="sync"
fi

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  echo "[$(date '+%F %T')] Sincronização já em andamento; pulando execução concorrente." >> "$LOG_FILE"
  exit 0
fi

echo "[$(date '+%F %T')] Iniciando rclone $MODE: $SRC -> $REMOTE" | tee -a "$LOG_FILE"

"$RCLONE_BIN" "$MODE" "$SRC" "$REMOTE" \
  --transfers 2 \
  --checkers 2 \
  --tpslimit 2 \
  --tpslimit-burst 2 \
  --drive-pacer-min-sleep 200ms \
  --drive-pacer-burst 50 \
  --retries 6 \
  --retries-sleep 15s \
  --low-level-retries 12 \
  --exclude '.~lock.*' \
  --exclude '~$*' \
  --exclude '*.tmp' \
  --exclude '*.part' \
  --log-file="$LOG_FILE" \
  --log-level INFO

echo "[$(date '+%F %T')] Sincronização concluída com sucesso ($MODE -> $REMOTE)." | tee -a "$LOG_FILE"
