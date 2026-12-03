#!/usr/bin/env bash
# S531 deploy — "the LORD’S" -> "Yahuah's (LORD’S)" in the scripture text in the app (105 verses per King James edition) and in the cards that quote them.
# Live database only; no app rebuild, so NOTHING will show as a deploy in Render. Safe to re-run (second run changes 0 rows).
# Run from Terminal on the Mac:  bash ~/Desktop/App/_session531_possessive_deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
{
  echo "=== S531 possessive deploy $(date)"
  python3 -c "import asyncpg" 2>/dev/null || pip3 install asyncpg --break-system-packages -q || pip3 install asyncpg -q
  python3 api/apply_migration.py data-schema/migrations/session531_lord_possessive.sql
  echo "=== done $(date)"
} 2>&1 | tee -a _session531_possessive_deploy.log
echo
echo "Expected: a NOTICE line 'S531 possessives restored — verses changed: 105 or more ...', then 'Migration committed'."
echo "Send Claude a screenshot of the NOTICE line."
