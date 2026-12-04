#!/usr/bin/env bash
# Copy the forward-test market files from the VPS (where cron pulls them) to this machine for grading.
# The VPS is the only writer; this machine only reads, so a plain copy can't conflict.
#   scripts/fetch_forward_odds.sh [season]      (default 2026)
set -euo pipefail
season="${1:-2026}"
here="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$here/data/forward_odds"
scp -q -r "nflvps:nflsim/nfl-sim/data/forward_odds/$season" "$here/data/forward_odds/"
echo "copied to $here/data/forward_odds/$season:"; ls -l "$here/data/forward_odds/$season" | tail -n +2
