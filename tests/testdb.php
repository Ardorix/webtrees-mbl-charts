<?php
// Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
// The test site's database, whichever kind its config.ini.php names (SQLite or MySQL/MariaDB),
// so the test tools work against both.
function mbl_test_db(): PDO
{
    $ini = parse_ini_file(getenv('MBL_TEST_CONFIG') ?: '/home/claude/site/webtrees/data/config.ini.php');
    if (($ini['dbtype'] ?? 'sqlite') === 'mysql') {
        $dsn = 'mysql:host=' . ($ini['dbhost'] ?: 'localhost') . ($ini['dbport'] ? ';port=' . $ini['dbport'] : '') . ';dbname=' . $ini['dbname'] . ';charset=utf8mb4';
        return new PDO($dsn, $ini['dbuser'], $ini['dbpass'], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    }
    return new PDO('sqlite:/home/claude/site/webtrees/data/' . $ini['dbname'] . '.sqlite', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
}
