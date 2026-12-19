#!/usr/bin/env bash
# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
# Builds mbl-charts-<version>.zip from the committed code (tests and tools left out).
# Run from the repository root: tools/make-release.sh
set -euo pipefail
python3 tools/radius_twins.py --check
v=$(cat latest-version.txt)
git archive --format=zip --prefix=mbl-charts/ -o "mbl-charts-$v.zip" HEAD
echo "Built mbl-charts-$v.zip"
