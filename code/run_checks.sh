#!/usr/bin/env bash
# run_checks.sh -- recompute every number, record, table and figure reported in
# the manuscript, then check the numbers quoted in the text.
#
# The step list lives in verify_release.py (single source of truth).
#   ./run_checks.sh            full mode (author workspace: every step must run)
#   ./run_checks.sh reviewer   reviewer mode (public supplement: steps that need
#                              third-party files not redistributed are skipped)
# Report: outputs/release_verification.json
#
# Programmer : Americo Cunha Jr  (LNCC / UERJ, Brazil), December 2026
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${DCE_PYTHON:-python3}
exec "$PYTHON" verify_release.py --mode "${1:-full}"
