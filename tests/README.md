# Tests

Browser tests (Python + Playwright) used while building MBL Charts. They are
not part of the module and are left out of release zips.

- `gen_ged.py` makes `family.ged`, a made-up test family (no real people).
- `reimport.sh` / `setpref.php` load it into a local webtrees and set preferences.
- The other scripts drive the chart in Chromium and print what they find,
  ending with `errors []` when the page raised no script errors.

They expect a throwaway webtrees 2.2 site at `http://127.0.0.1:8080` with an
`admin` / `admin12345` account, and some scripts still contain the paths of the
workspace they were written in (`/home/claude/...`). Adjust those to your setup.

The PHP helpers (`setpref.php`, `testuser.php`, and the count in `reimport.sh`) reach the database through
`testdb.php`, which reads the site's `data/config.ini.php`, so they work with MySQL/MariaDB or SQLite.
Set `MBL_TEST_CONFIG` to point at a different config file.

**Before every release, run `python tests/privacy_audit.py`.** It imports a copy of the test family with
private "canary" data, reads everything MBL Charts sends to a visitor and to a member under each of
webtrees' privacy controls (relationship limits per user, show dead people, show living names, the age
at which people are presumed dead, keep-private years, restrictions by fact type or record), and must print
`PRIVACY AUDIT: PASS`. It needs `testuser.php` (creates a `member` account, links it to a person with a relationship limit,
adds privacy restrictions, and changes MBL Charts' access level) and restores the normal test family when it finishes.

    pip install playwright && playwright install chromium
    python tests/func.py
