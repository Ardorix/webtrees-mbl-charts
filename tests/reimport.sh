#!/bin/bash
# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
# Re-import family.ged into the "family" tree of the local test site.
set -e
B=http://127.0.0.1:8080/index.php
J=/tmp/cj
rm -f "$J"
tok() { grep -o 'name="csrf" content="[^"]*"' | head -1 | sed 's/.*content="//;s/"//'; }
curl -s -c $J -b $J "$B?route=%2Flogin%2Ffamily" -o /dev/null
T=$(curl -s -c $J -b $J "$B?route=%2Flogin%2Ffamily" | tok)
curl -s -c $J -b $J -X POST "$B?route=%2Flogin%2Ffamily" -d "_csrf=$T&username=admin&password=admin12345" -o /dev/null
T=$(curl -s -c $J -b $J "$B?route=%2Ftree%2Ffamily%2Fimport" | tok)
curl -s -c $J -b $J -X POST "$B?route=%2Ftree%2Ffamily%2Fimport" -F "_csrf=$T" -F source=client -F encoding= -F GEDCOM_MEDIA_PATH= -F client_file=@${1:-/home/claude/test/family.ged} -o /dev/null -w "import %{http_code}\n"
for i in $(seq 1 15); do
  curl -s -c $J -b $J -X POST "$B?route=%2Ftree%2Ffamily%2Fload" -H "X-CSRF-TOKEN: $T" -o /tmp/load.html
  grep -q progress /tmp/load.html || break
done
H=$(cd "$(dirname "$0")" && pwd)
MBL_TESTDB="$H/testdb.php" php -r 'require getenv("MBL_TESTDB"); $d=mbl_test_db(); echo "individuals ", $d->query("select count(*) from wt_individuals")->fetchColumn(), "\n";'
