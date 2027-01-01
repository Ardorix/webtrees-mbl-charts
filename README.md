# MBL Charts for webtrees

**MBL Charts** — a modern, interactive family tree for [webtrees](https://webtrees.net), the free open-source genealogy program.

Pan and zoom around your tree like a map. Tap anyone for their profile. Drag one person onto another to see how they're related. Grow the tree outward to ancestors, descendants, aunts, uncles and cousins without leaving the page. It works on computers, tablets and phones, and it takes its colors from your webtrees theme.

> **About the name.** *MBL* are the initials of the author's father, who spent years traveling and researching his family's history, especially in his retirement. He would have loved to see a tree like this, and to have helped build it. MBL Charts is made in his memory.

![The tree, centered on one person, with four generations of ancestors and the generation labels on the left](docs/images/tree.png)

## Highlights

- **One tree you can explore**: ancestors above as couples, the center person with brothers and sisters, descendants below. It also has pedigree layouts running right, left, up or down.
- **Profile panel**: tap a card for photo, life events, age at death, parents, spouses, children, brothers and sisters, and links to every other chart.
- **How are they related?** Ctrl-drag (⌘-drag on a Mac, long-press then drag on a phone) one person onto another. A see-through copy of the card follows your pointer and previews the answer before you let go; then a banner states the relationship in webtrees' own words, in your language, and the connecting path lights up on the tree. Signed-in users also see their **relationship to anyone** they open.
- **Timeline view**: the same family as lifelines across the years, by generation, with marriages and births marked, everyone's age at any year you point to, and world events for every year since 1600, focused on American, Irish and German history.
- **Research gaps**: color every card by what's missing (dates, places, parents, sources) to see where your research needs work.
- **Grow it as you go**: more generations with the arrow buttons or **Show great-grandparents** / **Show grandchildren**, an ancestor's brothers and sisters beside them (the tree makes room, so lines never cross into other families), and their children: your cousins. **Every card is a way in**: where someone's family can't open in place (a spouse who married in, say), their arrow re-centers the tree on them, with a **Back** button to return.
- **Find your way**: a **Me** button finds you on the tree, recently viewed people are a tap away in the search box, and **Show on tree** opens just the branches that connect two people.
- **Generation labels**: a strip names each row's generation from the center person (Grandparents' generation, Same generation…), and stays right whatever you open.
- **Spouses switch**: one tap hides husbands, wives and partners so the line of descent stands out, and brings them back.
- **Spouses and parents**: show all of a person's marriages at once, and switch between birth, adoptive and foster parents.
- **Your settings and theme**: it follows your Control panel chart settings and the active webtrees theme.
- **Compact or detailed cards**, marriage-year and adoption labels on the lines, dark mode, printing, and a tab on every person's page.
- **Built to respect privacy**: it follows webtrees' privacy rules and only reads your data. Editors can add events and people from the chart, and every edit happens in webtrees' own forms.

| Profile panel | Timeline |
|---|---|
| ![The profile panel open beside the tree](docs/images/profile.png) | ![The timeline view, with lifelines by generation and world events along the top](docs/images/timeline.png) |

*Screenshots show an invented test family.*

See the full **[User Guide](docs/GUIDE.md)** for everything it does, and how it compares with webtrees' built-in charts.

## How it treats your data

MBL Charts only **reads** your family tree. When an editor adds a parent, spouse, child or event from the chart, MBL Charts opens **webtrees' own form** for it, already set up for that person. So every change follows webtrees' editing rules, its pending-change approval (if your site uses it) and its change log, exactly as if it were made on the person's page. After saving, webtrees shows the person's page; that's webtrees' own behavior, which MBL Charts doesn't change.

MBL Charts doesn't modify webtrees or its database, and it is designed to show each person exactly what your webtrees privacy settings allow them to see, no more. Whatever those settings hide from a visitor or member appears to them only as "Private", without dates, places, facts, or even whether they're living. If your settings let visitors see living people, MBL Charts shows them too. Before each release an automated privacy audit (`tests/privacy_audit.py`) plants unique words in private records of a test tree and checks that visitors and members don't receive them, under each of webtrees' privacy controls, including per-user **Restrict to immediate family** limits, **Show dead people**, **Show living names**, keep-private years and restrictions by fact type. That's a strong check, not a guarantee; see **No warranty** below, and please report anything you find (see [SECURITY.md](SECURITY.md)). The reasons behind these and other choices are in [docs/DESIGN.md](docs/DESIGN.md).

## Install

1. Download the latest `mbl-charts-<version>.zip` from **Releases**. Use that file, under **Assets**, not GitHub's automatic **Source code** zip, which unpacks to a differently named folder that webtrees won't recognize as MBL Charts.
2. Unzip it and copy the `mbl-charts` folder into your webtrees `modules_v4/` folder, so that you have `modules_v4/mbl-charts/module.php`.
3. In webtrees, go to **Control panel → Modules** and make sure **MBL Charts** is enabled under **Charts** and **Tabs**.
4. Open anyone and choose **Charts → MBL Charts**, or open the **MBL Charts** tab on their page.

There are no database changes. To uninstall, delete the folder, or rename it `mbl-charts.disable` to switch it off.

**To upgrade**, replace the `mbl-charts` folder with the one from the new zip (delete the old folder first, so no leftover files remain). The Control panel shows when a newer version is out. Your visitors' own preferences are kept in their browsers and carry over.

**Requirements:** webtrees 2.2 (tested with 2.2.6, 2.2.8 and 2.2.9) on PHP 8.3 or later, with MySQL/MariaDB or SQLite, and any modern browser (tested in Chrome, Edge and Safari).

## For site owners

- **Your privacy settings still decide.** MBL Charts shows only what webtrees' privacy rules allow for each visitor, member or editor. It can't protect information that your tree's own settings make public, so check **Control panel → Trees → Privacy** before opening your site to visitors.
- **Update check.** Like other webtrees modules, it lets the Control panel check GitHub for a newer version. That request sends no family data, only the usual web request to GitHub.
- **No family data leaves your server.** The tree, photos and relationships are served by your own webtrees; the module loads nothing from other websites.

## Known limitations

- Made for **webtrees 2.2**. It won't run on 2.1 or earlier.
- Checked with webtrees' six built-in themes (webtrees, clouds, colors, fab, minimal, xenea). Third-party themes may need small style fixes.
- Printing is laid out for one landscape page of US Letter paper. On other sizes, such as A4, check the print preview first.
- The tree draws one set of parents at a time; a person with adoptive or foster parents too has a button to switch between them.
- Accessibility: cards, buttons and panels work from the keyboard and have screen-reader labels, and text passes an automated WCAG AA contrast check in the default colors. A screen reader reads a card as the person's name and years, not every detail printed on it.
- Not yet measured on very large trees (tens of thousands of people). Charts show a few generations at a time, so they should stay quick, but please report anything slow.
- The interface follows webtrees' language for relationships and dates; the module's own words are in English (American, with British spelling for British and Australian English users).

## Support and feedback

Questions and ideas are welcome in **Discussions**, and bugs in **Issues**. This is a personal, spare-time project offered free, with no guaranteed support, so replies may take a while. **Found a privacy or security problem?** Please don't post it publicly; report it privately as described in [SECURITY.md](SECURITY.md).

MBL Charts is an independent module. It isn't part of, or endorsed by, the webtrees project.

## Files

```
mbl-charts/
  module.php                    entry point
  MblChartsModule.php           chart and tab, JSON endpoints, privacy checks, relationships
  resources/views/              page and tab templates
  resources/js/tree.js          the interactive tree and shared parts: panel, search, theme, relationships (plain JavaScript)
  resources/js/timeline.js      the Timeline view
  resources/js/world-events.js  the Timeline's world events, one per line
  resources/css/tree.css        styles, including dark mode, phone layout and printing
  resources/docs/guide.html     the user guide, linked from the tree
  resources/docs/guide-en-GB.html  the same guide in British spelling
  docs/GUIDE.md                 the user guide (source)
  docs/DESIGN.md                design decisions and the reasons for them
  CHANGELOG.md                  what changed in each version
  SECURITY.md                   how to report a privacy or security problem
  latest-version.txt            used by webtrees to tell administrators about updates
```

## License

Copyright © 2026 Ardorix. Free software under the **GNU General Public License v3.0 or later**, the same license as webtrees. See [LICENSE.md](LICENSE.md).

**No warranty.** MBL Charts is provided "as is", without warranty of any kind, and you use it at your own risk, as sections 15 and 16 of the license set out. Keep regular backups of your webtrees site, as you would anyway.
