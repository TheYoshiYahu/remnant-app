#!/usr/bin/env bash
# S529 deploy — "Jehovah" removed from the scripture text in the app (7 verses per edition) and from the cards that quote them.
# Live database only; no app rebuild. Safe to re-run (second run changes 0 rows).
# Run from Terminal on the Mac:  bash ~/Desktop/App/_session529_jehovah_deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
{
  echo "=== S529 Jehovah removal deploy $(date)"
  python3 -c "import asyncpg" 2>/dev/null || pip3 install asyncpg --break-system-packages -q || pip3 install asyncpg -q
  python3 api/apply_migration.py data-schema/migrations/session529_jehovah_removed.sql
  echo "=== done $(date)"
} 2>&1 | tee -a _session529_jehovah_deploy.log
echo
echo "Expected: a NOTICE line 'S529 Jehovah removed — verses changed: 7 or more ...', then 'Migration committed'."
echo "If 'verses still holding the word' is not 0, paste the output to Claude."
