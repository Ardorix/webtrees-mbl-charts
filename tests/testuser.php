<?php
// MBL Charts test helper. Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
// usage: php testuser.php member   — creates (or resets) a plain member account "member" / "member12345"
//        php testuser.php signin 1|0 — turns “visitors must sign in” on or off
//        php testuser.php access LEVEL — sets who may use MBL Charts' chart and tab (2 visitors, 1 members, 0 managers)
//        php testuser.php link XREF STEPS — links "member" to a person, with “Restrict to immediate family” at STEPS (0 = off)
//        php testuser.php resn TAG|@XREF LEVEL — adds a privacy restriction by fact type (TAG) or for one record (@XREF)
//        php testuser.php resnclear — removes the restrictions added by “resn”
//        php testuser.php nowife on|off — takes the wife out of family F1 (a father with children and
//                                          no partner recorded), or puts her back
//        php testuser.php hostile on|off — puts markup and quotes into one person's name, occupation and
//                                           birthplace (I8), or puts the record back
//        php testuser.php nick on|givn|off — gives Gordon (I3) a nickname ("Gordy"), entered the textbook way
//                                    or also typed into Given names, or takes it away
//        php testuser.php lang CODE — sets the language of the "member" account (en-US, nl, …)
require __DIR__ . '/testdb.php';
$d  = mbl_test_db();
$id = $d->query("select gedcom_id from wt_gedcom where gedcom_name='family'")->fetchColumn();
if ($argv[1] === 'member') {
    $u = $d->query("select user_id from wt_user where user_name='member'")->fetchColumn();
    if (!$u) {
        $d->prepare("insert into wt_user (user_name, real_name, email, password) values ('member','Test Member','member@example.com',?)")->execute([password_hash('member12345', PASSWORD_DEFAULT)]);
        $u = $d->lastInsertId();
    }
    foreach (['verified' => '1', 'verified_by_admin' => '1', 'language' => 'en-US'] as $k => $v) {
        $d->prepare('delete from wt_user_setting where user_id=? and setting_name=?')->execute([$u, $k]);
        $d->prepare('insert into wt_user_setting values (?,?,?)')->execute([$u, $k, $v]);
    }
    $d->prepare('delete from wt_user_gedcom_setting where user_id=? and gedcom_id=?')->execute([$u, $id]);
    $d->prepare("insert into wt_user_gedcom_setting values (?,?,'canedit','access')")->execute([$u, $id]);
    echo "member ready\n";
}
if ($argv[1] === 'signin') {
    // “Visitors must sign in” (Control panel → Trees → Privacy) is the tree's “private” flag.
    $d->prepare('update wt_gedcom set private=? where gedcom_id=?')->execute([(int) $argv[2], $id]);
    echo "sign-in required: {$argv[2]}\n";
}
if ($argv[1] === 'access') {
    $d->prepare("delete from wt_module_privacy where module_name='_mbl-charts_' and gedcom_id=?")->execute([$id]);
    foreach (['Fisharebest\\Webtrees\\Module\\ModuleChartInterface', 'Fisharebest\\Webtrees\\Module\\ModuleTabInterface'] as $i) {
        $d->prepare("insert into wt_module_privacy (module_name, gedcom_id, interface, access_level) values ('_mbl-charts_',?,?,?)")->execute([$id, $i, (int) $argv[2]]);
    }
    echo "access set to {$argv[2]}\n";
}
if ($argv[1] === 'link') {
    $u = $d->query("select user_id from wt_user where user_name='member'")->fetchColumn();
    foreach (['gedcomid' => $argv[2], 'RELATIONSHIP_PATH_LENGTH' => $argv[3]] as $k => $v) {
        $d->prepare('delete from wt_user_gedcom_setting where user_id=? and gedcom_id=? and setting_name=?')->execute([$u, $id, $k]);
        $d->prepare('insert into wt_user_gedcom_setting values (?,?,?,?)')->execute([$u, $id, $k, $v]);
    }
    echo "member linked to {$argv[2]}, steps {$argv[3]}\n";
}
if ($argv[1] === 'resn') {
    [$xref, $tag] = str_starts_with($argv[2], '@') ? [substr($argv[2], 1), null] : [null, $argv[2]];
    $d->prepare("insert into wt_default_resn (gedcom_id, xref, tag_type, resn, comment) values (?,?,?,?,'mbl-audit')")->execute([$id, $xref, $tag, $argv[3]]);
    echo "restriction {$argv[2]} {$argv[3]}\n";
}
if ($argv[1] === 'resnclear') {
    $d->prepare("delete from wt_default_resn where comment='mbl-audit'")->execute();
    echo "audit restrictions removed\n";
}
if ($argv[1] === 'hostile') {
    $keep = sys_get_temp_dir() . '/mbl-hostile-I8.ged';
    $get  = $d->prepare("select i_gedcom from wt_individuals where i_id='I8' and i_file=?");
    $set  = $d->prepare("update wt_individuals set i_gedcom=? where i_id='I8' and i_file=?");
    if ($argv[2] === 'on') {
        $get->execute([$id]);
        $g = $get->fetchColumn();
        if (!is_file($keep)) file_put_contents($keep, $g);
        $g = file_get_contents($keep);
        $g = str_replace('1 NAME Frederick Otto /Halvorsen/', '1 NAME Frederick "Fred<img src=x onerror=window.__mblXss=1>" O\'Neill /Halvorsen/', $g);
        $g = str_replace('1 OCCU Fisherman', '1 OCCU <script>window.__mblXss=2</script>Fish & "Chips" O\'Brien', $g);
        $g = str_replace('2 PLAC Bergen, Norway', '2 PLAC St. John\'s <b onmouseover=window.__mblXss=3>Harbour</b>, Norway', $g);
        $set->execute([$g, $id]);
        echo "hostile text on\n";
    } elseif (is_file($keep)) {
        $set->execute([file_get_contents($keep), $id]);
        unlink($keep);
        echo "hostile text off\n";
    }
}
if ($argv[1] === 'nowife') {
    $keep = sys_get_temp_dir() . '/mbl-nowife-F1.ged';
    $get  = $d->prepare("select f_gedcom from wt_families where f_id='F1' and f_file=?");
    $set  = $d->prepare("update wt_families set f_gedcom=?, f_wife=? where f_id='F1' and f_file=?");
    if ($argv[2] === 'on') {
        $get->execute([$id]);
        $g = $get->fetchColumn();
        if (!is_file($keep)) file_put_contents($keep, $g);
        $set->execute([str_replace("\n1 WIFE @I2@", '', file_get_contents($keep)), '', $id]);
        echo "F1 has no wife\n";
    } elseif (is_file($keep)) {
        $set->execute([file_get_contents($keep), 'I2', $id]);
        unlink($keep);
        echo "F1 restored\n";
    }
}
if ($argv[1] === 'nick') {
    // on:   the textbook form: quotes in the name, given names clean, Nickname field
    // givn: the quotes typed into Given names too
    // off:  no nickname
    $name = [
        'on'   => "1 NAME Gordon \"Gordy\" R /Halvorsen/\n2 GIVN Gordon R\n2 SURN Halvorsen\n2 NICK Gordy",
        'givn' => "1 NAME Gordon \"Gordy\" R /Halvorsen/\n2 GIVN Gordon \"Gordy\" R\n2 SURN Halvorsen\n2 NICK Gordy",
        'off'  => '1 NAME Gordon R /Halvorsen/',
    ][$argv[2]];
    $get = $d->prepare("select i_gedcom from wt_individuals where i_id='I3' and i_file=?");
    $get->execute([$id]);
    $g = preg_replace('/^1 NAME .*(\n[2-9] .*)*$/m', $name, $get->fetchColumn(), 1);
    $d->prepare("update wt_individuals set i_gedcom=? where i_id='I3' and i_file=?")->execute([$g, $id]);
    echo "nickname {$argv[2]}\n";
}
if ($argv[1] === 'lang') {
    $u = $d->query("select user_id from wt_user where user_name='member'")->fetchColumn();
    $d->prepare("delete from wt_user_setting where user_id=? and setting_name='language'")->execute([$u]);
    $d->prepare("insert into wt_user_setting values (?,'language',?)")->execute([$u, $argv[2]]);
    echo "language {$argv[2]}\n";
}
