#!/usr/bin/env bash
# S565 deploy — "Lord GOD" verses (27) and "GOD the Lord" verses (4) in the app's scripture text, and in the cards that quote them.
# Live database only. Safe to re-run (second run changes 0 rows).
# Run from Terminal on the Mac:  bash ~/Desktop/App/_session565_lord_god_deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
{
  echo "=== S565 Lord GOD deploy $(date)"
  python3 -c "import asyncpg" 2>/dev/null || pip3 install asyncpg --break-system-packages -q || pip3 install asyncpg -q
  python3 api/apply_migration.py data-schema/migrations/session565_lord_god.sql
  echo "=== done $(date)"
} 2>&1 | tee -a _session565_lord_god_deploy.log
echo
echo "Expected: a NOTICE line 'S565 Lord GOD — verses changed: 31 ...', two lines showing Ezekiel 37:3 and Genesis 15:2 with 'Adonai Yahuah (Lord GOD)', then 'Migration committed'."
