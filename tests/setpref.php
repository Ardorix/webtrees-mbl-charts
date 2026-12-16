<?php
// MBL Charts test helper. Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
// usage: php setpref.php NAME=VALUE ...
$d  = new PDO('sqlite:/home/claude/site/webtrees/data/webtrees.sqlite');
$id = $d->query("select gedcom_id from wt_gedcom where gedcom_name='family'")->fetchColumn();
foreach (array_slice($argv, 1) as $kv) {
    [$k, $v] = explode('=', $kv, 2);
    $d->prepare('delete from wt_gedcom_setting where gedcom_id=? and setting_name=?')->execute([$id, $k]);
    $d->prepare('insert into wt_gedcom_setting (gedcom_id,setting_name,setting_value) values (?,?,?)')->execute([$id, $k, $v]);
}
