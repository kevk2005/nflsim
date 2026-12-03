#!/usr/bin/env bash
# Nightly backup of everything that can't be re-downloaded: saved bets, odds
# history (paid credits), model inputs and results. Keeps the last 14.
# Usage: deploy/backup.sh   (from cron; see deploy/crontab.example)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p backups
tar -czf "backups/processed-$(date -u +%Y%m%d).tar.gz" data/processed data/raw/odds data/raw/manifest.json
ls -1t backups/processed-*.tar.gz | tail -n +15 | xargs -r rm --
