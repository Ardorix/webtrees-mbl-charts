#!/usr/bin/env bash
# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
# Builds mbl-charts-<version>.zip from the committed code (tests and tools left out).
# Run from the repository root: tools/make-release.sh
#
# Release candidates (0.24.0-rc.1, …) are tagged but not announced: latest-version.txt,
# which the Control panel's update check reads, names only finished releases. For a
# finished release it must match the module's VERSION.
set -euo pipefail
python3 tools/radius_twins.py --check
v=$(sed -n "s/.*public const VERSION = '\([^']*\)'.*/\1/p" MblChartsModule.php)
latest=$(tr -d '[:space:]' < latest-version.txt)
# webtrees compares this file with the installed version as it stands: a trailing line break
# makes PHP rank 0.24.0 below 0.24.0-rc.1, so people on a release candidate would never be told.
if [ "$(wc -c < latest-version.txt | tr -d " ")" != "${#latest}" ]; then
  echo "latest-version.txt must hold just the version, with no line break or spaces" >&2; exit 1
fi
[ -n "$v" ] || { echo "Could not read VERSION from MblChartsModule.php" >&2; exit 1; }
case "$latest" in
  *-*) echo "latest-version.txt names a pre-release ($latest); it must name only finished releases" >&2; exit 1 ;;
esac
case "$v" in
  *-*) echo "Pre-release $v: tag it, but leave latest-version.txt at $latest (not announced)" ;;
  *)   [ "$v" = "$latest" ] || { echo "Finished release $v: set latest-version.txt to $v first" >&2; exit 1; } ;;
esac
git archive --format=zip --prefix=mbl-charts/ -o "mbl-charts-$v.zip" HEAD
echo "Built mbl-charts-$v.zip"
