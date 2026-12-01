#!/usr/bin/env bash
# Upload the built site to the VPS as a new release and point "current" at it.
# Usage: deploy/deploy.sh user@VPS_IP
# Rollback: ssh in and re-point /var/www/kryodyne-group/current at an older release.
set -euo pipefail
TARGET="${1:?usage: deploy/deploy.sh user@VPS_IP}"
BASE=/var/www/kryodyne-group
REL="$BASE/releases/$(date +%Y%m%d-%H%M%S)"
cd "$(dirname "$0")/.."
python3 build.py
ssh "$TARGET" "mkdir -p '$REL'"
rsync -az --delete public/ "$TARGET:$REL/"
ssh "$TARGET" "ln -sfn '$REL' '$BASE/current' && ls -1dt $BASE/releases/* | tail -n +6 | xargs -r rm -rf"
echo "Deployed $REL — check https://kryodyne.com/"
