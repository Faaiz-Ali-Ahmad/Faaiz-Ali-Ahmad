#!/usr/bin/env bash
# Publishes ./dist as the single-commit `output` branch (no history growth on main).
set -euo pipefail
cd dist
rm -rf .git
git init -q -b output
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A
git commit -q -m "Live profile assets ($(date -u +%Y-%m-%dT%H:%MZ))"
# LEASE_SHA (optional): only overwrite if output is still the commit we built on
if [ -n "${LEASE_SHA:-}" ]; then LEASE="--force-with-lease=output:${LEASE_SHA}"; else LEASE="-f"; fi
git push -q $LEASE "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" output
