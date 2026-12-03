#!/usr/bin/env bash
# S570 deploy — the three bare-GOD verses (Genesis 6:5, 2 Samuel 12:22, Deuteronomy 28:58) in the app's scripture text, and in the cards that quote them.
# Live database only. Safe to re-run (second run changes 0 rows).
# Run from Terminal on the Mac:  bash ~/Desktop/App/_session570_bare_god_deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
{
  echo "=== S570 bare GOD deploy $(date)"
  python3 -c "import asyncpg" 2>/dev/null || pip3 install asyncpg --break-system-packages -q || pip3 install asyncpg -q
  python3 api/apply_migration.py data-schema/migrations/session570_bare_god.sql
  echo "=== done $(date)"
} 2>&1 | tee -a _session570_bare_god_deploy.log
echo
echo "Expected: a NOTICE line 'S570 bare GOD — verses changed: 3 ...' (or more if the app holds more than one edition), then each of the three verses printed with 'Yahuah (GOD)' or 'Yahuah Elohayka (THE LORD THY GOD)', then 'Migration committed'."
