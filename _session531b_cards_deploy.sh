#!/usr/bin/env bash
# S531b deploy — the cards that quote "the LORD's" with a straight apostrophe or small s, and the one Jasher verse with "(Jehovah)".
# Live database only; nothing shows in Render. Safe to re-run.
# Run from Terminal on the Mac:  bash ~/Desktop/App/_session531b_cards_deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
{
  echo "=== S531b cards deploy $(date)"
  python3 api/apply_migration.py data-schema/migrations/session531b_possessive_cards.sql
  echo "=== done $(date)"
} 2>&1 | tee -a _session531b_cards_deploy.log
echo
echo "Expected: a NOTICE line starting 'S531b', ending 'left: verses 0  cards 0', then 'Migration committed'."
