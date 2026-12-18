#!/usr/bin/env bash
# Sincronização automática e segura do repositório com o GitHub (origin/main).
# Travas de segurança:
#   - Usa flock para evitar commits/pushes concorrentes.
#   - Respeita .gitignore (LGPD: dados brutos, .env, *.db, *.parquet e Mestrado_2026_2028/ excluídos).
#   - Ignora automaticamente qualquer arquivo >= 90 MB (limite do GitHub é 100 MB).
#   - Só cria commit se houver alterações reais em arquivos rastreados ou novos válidos.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/logs"
LOG_FILE="$LOG_DIR/sync_github_projeto.log"
LOCK_FILE="$LOG_DIR/.sync_github_projeto.lock"

mkdir -p "$LOG_DIR"

exec 8>"$LOCK_FILE"
if ! flock -n 8; then
  echo "[$(date '+%F %T')] [github] Sync já em andamento; pulando." >> "$LOG_FILE"
  exit 0
fi

cd "$ROOT"

# Garante que arquivos gigantes (>= 90 MB) não entrem no staging
mapfile -t BIG_FILES < <(find . -maxdepth 4 -type f -size +90M -not -path './.git/*' -not -path './.venv/*' -not -path './dados/*' -not -path './Mestrado_2026_2028/*' 2>/dev/null || true)

# Verifica se há alterações
if [ -z "$(git status --porcelain)" ]; then
  exit 0
fi

echo "[$(date '+%F %T')] [github] Alterações detectadas — preparando commit automático..." >> "$LOG_FILE"

git add -A

# Remove do staging qualquer arquivo >= 90 MB ou CSV bruto LGPD por segurança adicional
for bf in "${BIG_FILES[@]:-}"; do
  [ -n "$bf" ] && git reset -q HEAD -- "$bf" 2>/dev/null || true
done
git reset -q HEAD -- 'Geral_de_OS_*.csv' 'RelatorioVeiculos*.csv' 'abastecimento*.csv' 'Mestrado_2026_2028' 2>/dev/null || true

if git diff --cached --quiet; then
  echo "[$(date '+%F %T')] [github] Nenhuma alteração elegível após filtros de segurança." >> "$LOG_FILE"
  exit 0
fi

N_FILES="$(git diff --cached --name-only | wc -l | tr -d ' ')"
MSG="auto-sync: atualização automática do projeto ($N_FILES arquivos, $(date '+%Y-%m-%d %H:%M:%S'))"

git commit -m "$MSG" >> "$LOG_FILE" 2>&1
BRANCH="$(git branch --show-current || echo main)"

if git push origin "$BRANCH" >> "$LOG_FILE" 2>&1; then
  echo "[$(date '+%F %T')] [github] Push concluído com sucesso (origin/$BRANCH, $N_FILES arquivos)." >> "$LOG_FILE"
else
  echo "[$(date '+%F %T')] [github] AVISO: falha no push para origin/$BRANCH (commit local preservado; tentará novamente no próximo ciclo)." >> "$LOG_FILE"
  exit 1
fi
