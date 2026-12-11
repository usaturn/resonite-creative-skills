#!/usr/bin/env bash
set -euo pipefail

git diff --check "$(git hash-object -t tree /dev/null)" HEAD
uv run --no-project --python 3.14 scripts/check_skills.py
