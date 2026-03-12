#!/usr/bin/env bash
set -euo pipefail

python3 ./scripts/check_cross_repo_duplicate_content.py --appspace-root ..
