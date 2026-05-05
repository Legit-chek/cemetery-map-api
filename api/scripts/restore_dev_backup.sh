#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_BACKUP_FILE="${SCRIPT_DIR}/../backups/cemetery_dev.sql"
BACKUP_FILE="${1:-$DEFAULT_BACKUP_FILE}"
DB_HOST="${DB_HOST:-127.0.0.1}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-cemetery}"
DB_USER="${DB_USER:-cemetery_app}"

if [[ ! -f "$BACKUP_FILE" ]]; then
  echo "Backup file not found: $BACKUP_FILE" >&2
  exit 1
fi

if [[ -z "${PGPASSWORD:-}" ]]; then
  echo "PGPASSWORD is not set. Export the database password first." >&2
  exit 1
fi

psql \
  -h "$DB_HOST" \
  -p "$DB_PORT" \
  -U "$DB_USER" \
  -d "$DB_NAME" \
  -f "$BACKUP_FILE"

echo "Restore completed into ${DB_USER}@${DB_HOST}:${DB_PORT}/${DB_NAME}"
