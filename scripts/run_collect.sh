#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/flight-advisor"
mkdir -p data/logs
sleep $((RANDOM % 900))
source .venv/bin/activate
python scripts/collect.py --headless >> data/logs/cron.log 2>&1