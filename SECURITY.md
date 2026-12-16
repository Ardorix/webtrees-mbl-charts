# Reporting a privacy or security problem

MBL Charts is meant to show only what webtrees' privacy rules allow. If you find a way it shows more, for example a private person's name, dates, places, facts or photo, or whether they're living, please tell us privately so it can be fixed before anyone else learns of it.

## How to report

Use GitHub's private reporting: on this repository's **Security** tab, choose **Report a vulnerability**. Only the maintainers can see the report.

Please include:

- your webtrees and MBL Charts versions;
- the privacy settings involved (for example *Show dead individuals*, *Show private relationships*, or a restriction on one record);
- what you saw, and as whom (visitor, member, editor);
- the steps to see it again, using made-up data if you can. **Please don't send real details of living people.**

Please don't open a public issue or discussion for these.

## What happens next

You'll get an acknowledgement as soon as it's seen; this is a spare-time project, so allow a few days. A confirmed problem is fixed in a new release, the [automated privacy audit](tests/privacy_audit.py) gains a check for it, and the changelog notes the fix once the release is out. You'll be credited if you'd like.

## Supported versions

Fixes go into the latest release only. Please update before reporting.
