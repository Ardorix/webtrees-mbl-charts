# Changelog

All releases of MBL Charts (called MBL Extensions before 0.13.0). Versions before 1.0.0 are pre-releases.

## 0.23.2

- **Spouses is a checkbox in Preferences**, like Siblings and the other options, instead of Hidden and Shown buttons. The toolbar keeps its Spouses switch; both stay in step.
- **A color key beside Research gaps in Preferences:** three small cards (✓, 1–2 and 3+) in the green, gold and red the cards use. Hover over one, or tap it on a phone, to see what it means.

## 0.23.1

- **Words from webtrees' translations show properly.** In Dutch, for example, “echtgenoot” showed as `echt&shy;genoot` (#2).
- **Nicknames show in quotation marks, as in webtrees** (Edward “Eddie” Jones), on the cards, in the profile panel, in search and in relationship sentences. Before, the quotes were lost and a nickname looked like another given name (#3).
- **MBL Charts has its own picture in the Charts menu**, a small version of its tree, instead of sharing the Interactive tree's.
- **Each marriage's children chip now works on its own.** For a person shown with two or more spouses, tapping one marriage's chip used to show or hide the children of every marriage at once. Now it shows or hides only that marriage's children.
- **Lines to children no longer run into each other.** When a person has big families from two or more marriages, each marriage's line to its children now runs at its own height, in the order that keeps one family's lines from crossing the other's. Before, the lines ran almost on top of each other and were hard to tell apart.
- **The guide shows the same symbols as the tree:** the gold marriage rings, the people icon and every toolbar button, drawn exactly as you see them on screen.
- **The same Spouses switch on phones as on computers.** The ⋯ menu used to show Hidden and Shown buttons beside the people icon, which elsewhere means brothers and sisters. It now has the toolbar's own switch.
- **The welcome tour shows the real buttons** (Preferences, Help, ⋯ and the gold rings) instead of look-alike characters.

## 0.23.0 — Find your way

- **Tested with webtrees 2.2.8**, the latest release, as well as 2.2.6, on both MySQL/MariaDB and SQLite, and with all six built-in themes in light and dark.
- **Easier to read.** Gray text (places, occupations, labels) is now dark enough to meet the WCAG AA contrast standard on every theme, as are the children and research-gap chips, the **Me** tag, the timeline's year labels and the center person's name on the timeline.
- The profile panel, when closed, can no longer be reached with the Tab key or read out by screen readers.
- **Me / Start and Show on tree show they're working.** The button changes to **Finding…** with a spinning ring the moment you press it. If the server takes more than 3 seconds, a note says it's still working. Pressing again in the meantime no longer starts a second search. Before, on a slow server, nothing seemed to happen for many seconds.
- The loading spinner now stops once it fades out. Before, it kept spinning invisibly, a small but needless drain on phone batteries.
- The README now has screenshots (of an invented test family), upgrade steps, and more known limitations.
- For developers: the privacy audit now gets past webtrees 2.2.8's new first-visit *Cookie check* page, and fails rather than passing silently if that page ever stands in for real data. The test helpers work with MySQL/MariaDB as well as SQLite.
- **Show on tree (and Me) open only the people on the path.** Before, each branch opened in full, every brother, sister and cousin along the way, so a distant relative's connection could fill a very wide tree. Now only the line itself opens; **+2 ▾** chips and the **👥** count show how many were left out in each family, one tap away. Anything you had already opened stays open.
- **Generation labels when zoomed far out.** Instead of piling on top of each other, they shorten to *2 down*, then hide until you zoom back in.
- Fixed: webtrees' own stylesheet squares the corners of every button on the page, which flattened MBL Charts' rounded buttons (the Tree | Timeline switch, the toolbar, the Spouses switch, the ⚭ and 👥 badges, the ↑ buttons, the panel's close button and more). They're now rounded as designed on every webtrees site. A small tool (`tools/radius_twins.py`) keeps this in step with the stylesheet, and the release script checks it.
- **Finding people on the timeline.** **⌖** and **Me** scroll to that person's row (lifetime in view) and light it up for a moment, without changing the center; **Center the tree here** lights up the new center's row. **Me** for someone not on the timeline, and **Show on tree**, switch to the tree to draw the connection. On the tree, **⌖** now also pulses the center card. (Before, ⌖ on the timeline did the same as Fit, and Me re-centered it.)
- **Me.** A new button beside the search box, with your picture in your color, finds your own card without changing who's in the center: the view glides to it and it pulses, or, when you're not on the tree, the connection from the center person to you is drawn and named, the same as **Show on tree**. Visitors (and accounts not linked to anyone) see **Start**, which does the same for the tree's starting person; when that person is private, there's no button.
- **Recent people.** Click **Find an individual** before typing to see the people you've recently centered on, newest first (up to 8), with the center and **Me** tagged. **Clear** empties the list. Only record IDs are kept in the browser, so names and pictures follow the privacy settings of whoever is looking, and people they may not see are left out.
- **The center person glows** gold, like the sun, so it's clear who the tree is arranged around. The glow sits behind the card, works with Research gaps, and isn't printed.
- **⌖ Show the center person** (was *Go back to the starting person*) now brings the center person's card back into view without changing who's in the center; its tooltip names them.
- The search icon's handle is a little longer, so it reads more clearly as a magnifying glass.
- Fixed: a person whose family has children but no partner recorded showed a **⚭ 1** badge with no one to open. The rings now count only marriages with a spouse you're allowed to see, following the same privacy rule as webtrees' own family pages, and the privacy audit checks that count too.
- Fixed: with spouses hidden, opening the **center person's** spouse with the ⚭ badge left no way to close it again; the badge now turns into **⚭ −** as on every other card.
- **Research gaps: choose what counts.** With Research gaps on, **⚙** shows six chips (Birth date, Birth place, Death date, Death place, Parents, Sources) under **Count as a gap**, with **All** and **None**. Only the items switched on count toward each card's number and color, the profile panel's list and the timeline. Switch Sources off if your tree has few citations, or tap None and one item to hunt for just that. The choice is remembered in the browser.
- **Show on tree draws the whole connection.** It used to light up only the people already on the tree, so a distant relative's link to you could stop after a card or two. Now the tree opens just the branches the path runs through (a line of ancestors, one person's brothers and sisters, the children leading down), re-centering only when the path can be shown better from someone else, and the view glides and zooms so it all fits under the banner. The same applies to Ctrl/⌘-drag and long-press relationships.
- A connection the tree can't open from one center (through an in-law's own family, or someone's second set of parents), or one longer than 8 steps, is shown on its own: just the people on the path, laid out like webtrees' relationship chart with MBL cards. **Back to the tree** puts the tree back exactly as it was.
- Fixed: names, places, dates and facts with an apostrophe, ampersand or quotes showed HTML codes in some places, such as *O&amp;#039;Rourke* in the relationship banner. A new test puts markup and quotes into a person's name, occupation and birthplace and checks they show as plain text everywhere and never run.

## 0.22.1 — First public release

- MBL Charts now lives at **[github.com/Ardorix/webtrees-mbl-charts](https://github.com/Ardorix/webtrees-mbl-charts)**. The Control panel's update check and support link point there.
- Copyright and license notices in every source file.
- **The children chip.** A couple's hidden children are now shown and hidden from the couple's own marriage label, **⚭ 1970 · 2 ▾** (married 1970, two children not shown), which turns into **⚭ 1970 ▴** once they're showing. It replaces the separate ↓ and − buttons under couples, which could sit on another family's line and look like part of it. Without a marriage date it reads **2 children ▾**; with spouses hidden it sits under the person's card. With several spouses showing, each marriage has its own chip and count, so it's always clear which children belong to which husband or wife.
- **Spouses is now simply on or off.** On (the default) shows everyone's every marriage, each with its own children. Off shows only the family line of the person in the center, relatives by birth or adoption, hiding everyone who married in (the center person's own spouses too), while every child of every marriage still shows. The **One each** setting is gone: whichever marriage it chose was wrong for someone, and it hid the children of the others. A saved One each becomes On. A card's people badge can still fold one person's extra marriages (keeping the earliest by date) when a tree gets wide.
- Fixed: with spouses hidden, someone with children from more than one marriage showed only one marriage's children, with nothing to say the others existed.
- The brothers-and-sisters button looks the same everywhere: the people icon with a count (**👥 2**) when they're hidden, and **👥 −** when they're shown. Every one sits just above its own card's top corner (the outer corner for ancestors, the left for the center person), so neighbors' buttons never collide in the gap between cards, and the center person's no longer jumps sides.
- Fixed: an ancestor at the top of the visible tree showed the brothers-and-sisters button without its count until you opened it once. The count now shows from the start (and an ancestor with no brothers or sisters gets no button). Counts follow webtrees' **Show private relationships** setting exactly, as webtrees' own family pages do: with it on, private brothers and sisters are counted; with it off, they don't appear even as a number. The privacy audit checks both.
- Marriages have their own symbol: two linked **gold rings**, on the spouses badge (**⚭ 2** when extra marriages are hidden, **⚭ −** when all are shown, instead of **+2** / **−2**), on marriage labels (**⚭ 1932**) and on children chips (**⚭ 1970 · 2 ▾**). The badge is compact enough to stay clear of the photo.
- The dedication in the **About** card, README and guide now reads: *MBL are the initials of the author's father, who spent years traveling and researching his family's history, especially in his retirement. MBL Charts is made in his memory.*
- Every recorded marriage now shows the gold rings, with its year when known. A marriage recorded without a date shows the rings alone (**⚭**, and **⚭ 4 children ▾** on a chip); a couple with no marriage recorded shows no rings, so the chart never claims a marriage the records don't have.
- When a spouse's children chip belongs to the partner shown right beside them, it now sits between the two cards from the first render, instead of under the spouse's card until it's used.
- The **↑** button that shows someone's parents now rests on the top edge of their card, so it can't be mistaken for a mark on a line passing above. The pedigree views' **›** and **‹** buttons sit the same way against their cards.
- **Research gaps** colors are bolder: each card is tinted and outlined in green, amber or red, and the count sits in a colored dot in the card's top-left corner (it used to hang off the bottom corner, next to the marriage label).
- The **Research gaps** color legend at the bottom of the chart is gone; it covered part of the tree, and each card's dot already shows the count and, on hover or tap, what's missing. The guide explains the colors.
- Fixed: turning **Research gaps** on or off piled the generation labels on top of each other at the top of the strip, until the tree was moved.
- The separate **Back to …** button that appeared after re-centering is gone. Your browser's **Back** button (or the back gesture on a phone) already returns to the previous person, as every change of center is in the browser's history; the extra button only duplicated it and could be mistaken for the highlighted person.
- The privacy audit now also tests every other webtrees privacy control: a member's **Restrict to immediate family** limit, **Show dead people**, **Show living names**, the age at which people are presumed dead, keeping people private for years after birth or death, and privacy restrictions by fact type or for one record. Each has a control proving the setting was exercised. All pass; no changes to the module were needed.
- The README and guide now say plainly that MBL Charts shows each person what *your* site's privacy settings allow: if your settings let visitors see living people, MBL Charts does too.

## 0.22.0 — Ready for public release

- **README**: new sections for site owners (your privacy settings still decide; what the update check sends), known limitations, support, and a plain-language no-warranty note.
- **SECURITY.md**: how to report a privacy or security problem privately.
- **Test family**: the sample tree used by the automated tests is now entirely invented, and the guide's examples use it.
- **World events**: two entries reworded to read as general history.

## 0.21.2 — A shorter ⚙ menu

- The **Relationship labels** setting is gone: marriage years (**⚭ 1932**) and **Adopted** / **Foster** tags on the lines are now always shown. They're small and only appear where there's something to say, so a switch wasn't earning its place.

## 0.21.1 — The Spouses switch

- The **Families | Bloodline** switch is now a simpler on/off **Spouses** switch next to **Tree | Timeline**. Off hides husbands, wives and partners; on brings back **One each** or **All**, whichever you last chose.
- In ⚙, **Spouses** is now three buttons (**Hidden | One each | All**) instead of a drop-down. Choosing **Hidden** turns the toolbar switch off.
- On phones, the **⋯** menu starts with the same **Spouses: Hidden | One each | All** row, one tap each.
- The ⚙ panel is a little wider, and the **Tree | Timeline** labels fold to icons a little sooner, so the search box keeps its room.

## 0.21.0 — Families | Bloodline

- A **Families | Bloodline** switch in the toolbar, next to **Tree | Timeline**. **Bloodline** hides husbands, wives and partners so the line of descent stands out; **Families** brings them back, as **One each** or **All**, whichever you last chose in ⚙ **Spouses**. On phones it's in the **⋯** menu. People with more than one partner keep their **+2** badge either way.
- Fixed: the **Show … great-grandchildren** button could appear when the family simply ends sooner than the **Descendants** setting allows. Clicking it changed nothing visible and left a lone **−**. The button now counts from the rows you can see, appears only when there really is another generation, and **−** always removes a visible row.

## 0.20.1 — Privacy hardening

A full privacy audit, now an automated test (`tests/privacy_audit.py`) run before every release. It found no private names, dates, places, facts, marriages or photos reaching visitors, but tightened these details for people a visitor may not see:

- They are no longer labeled **Living** or **Deceased**: whether someone is alive is exactly what privacy protects.
- Whether their parent family is a **birth, adoptive or foster** family is no longer sent.
- A relationship whose path runs through someone private now answers **No relationship found**, rather than saying it is private (which revealed that a hidden link exists).
- A marriage is shown in the profile only when that family may be seen; a photo only when the photo itself may be seen; the research-gaps check reads only what the visitor may see. (Belt and braces: webtrees already hid these in testing.)

Also: the **Show great-grandparents** / **Show grandchildren** buttons now sit well clear of the rows they add to, in every layout.

The user guide (For site administrators), README and docs/DESIGN.md describe how privacy is handled and checked.

## 0.20.0 — The MBL monogram

- A small **MBL** monogram sits in the bottom-left corner of the tree, and beside the years in the Timeline. Pointing at it shows the name **MBL Charts**; tapping it opens a short **About** card with the version, a link to the user guide, and the story of the name: *MBL are the initials of the author's father, who spent his retirement researching his family. It is made in his honor.*
- Printed trees carry a small "Made with MBL Charts" line at the foot of the page.
- The person-page tab is now called **MBL Charts** too (it was **MBL Tree**), so one name covers everything the module adds.

## 0.19.0 — A roomier toolbar on phones

- On phones (any chart narrower than about 640 pixels), the top bar now holds just **🔍**, the **Tree | Timeline** switch and **⋯**. Before, the search box was squeezed too small to see what you typed, and the last button was cut off.
- Tapping **🔍** opens the search box across the whole bar, with a **✕** to close it; picking a name closes it too.
- **⋯** opens a menu of the other tools, each with its name, so the icons explain themselves.
- Computers and tablets keep the full toolbar. The user guide's Getting around table now covers both.

## 0.18.3 — World events stay in view

- On computers and tablets, the Timeline's **World events** strip now stays at the top under the years while you scroll down through the family, so lives can always be read against the events. On phones it still scrolls with the people, to leave them room.
- All event names and bands now look the same. Well-known events still get a name first when space is short, but are no longer bold, which raised the question of what bold meant.

## 0.18.2 — Fix: sibling button hidden behind a spouse

- When the person in the center has their husband or wife on their left (as with most women), their brothers-and-sisters button was drawn under the spouse's card. It now goes on the side away from the spouse.

## 0.18.1 — Brothers and sisters of the center person

- The person in the center now has their own **brothers-and-sisters button**, so they can always be shown or hidden right there, even with the ⚙ **Siblings** setting off. Before, they were only reachable through that setting, which broke the "every card is a way in" rule from 0.18.0.

## 0.18.0 — Every card is a doorway

- Anyone on the tree whose parents, brothers and sisters, or children are in your records but not shown now has an arrow for them. Most open in place as before. Where a family can't open in place, such as the parents of someone who **married into** the family, the arrow (with a dashed outline) **re-centers the tree** on that person.
- Re-centering keeps the person where they were on screen while their family unfolds around them, and a **Back to …** button at the top returns to whoever you came from. It also appears after other moves, such as **Center the tree here** or a search.
- No duplicate arrows: a parents arrow isn't added when a brother or sister on the tree already has one, nor a children arrow when the other parent already has one.
- The user guide, its FAQ and docs/DESIGN.md explain how this works and why some families re-center instead of opening in place.

## 0.17.0 — Clearer drag-to-relate

- Dragging one person onto another (Ctrl/⌘-drag, or press and hold on phones) now shows a **see-through copy of the card** that stays exactly where you grabbed it, a **dashed line** back to the original, and a short tag: **Relationship to…**
- Over another person the tag **previews the answer** (*Frederick Otto Halvorsen — grandfather*) before you let go. Over the same person it says **Pick someone else**. **Esc** cancels.
- Relationship wording such as "paternal-grandfather" is tidied the same way as in the profile panel.

## 0.16.0 — 227 world events on the Timeline

- The Timeline's world events grow from 15 to **227**, covering **every year from 1600 to today**, chosen for American, Irish and German family history plus headline world events, with memorable moments where history was quiet. Several mark records that matter for research, such as Irish civil registration (1864) and the 1901 and 1911 Irish censuses.
- When names don't all fit, headline events are named first and the rest show as small marks; zoom in to read more, or tap a name or mark to read it in full (phones too).
- Events that lasted a few years show as faint bands behind the lives; only headline ones are a little stronger.
- The list lives in `resources/js/world-events.js`, one event per line with a region tag, ready for showing only the regions your family lived in.
- README `Files` and docs/DESIGN.md updated.

## 0.15.0 — Add an event from the chart

- **Add an event** (editors only), under **Events** in the profile panel, lists common events (Baptism, Occupation, Residence, Census, Emigration, Immigration, Burial) plus **Other events…**. Each opens webtrees' own form for that person and event, so the change follows webtrees' rules, approvals and change log. After saving, webtrees shows the person's page.
- New **docs/DESIGN.md** explains the main design decisions and the reasons for them. The README and the user guide now explain, in plain terms, why changes always go through webtrees' own forms.

## 0.14.0 — Generation labels and a clearer profile panel

- **Generation labels:** a strip down the left edge names each row by generation, counted from the person in the center (*Grandparents' generation · 2 up*, *Same generation*, *Children's generation · 1 down*…), with faint bands across the rows. The labels stay right when you open great-aunts, cousins or nephews, because they describe generations, not relationships. Sideways pedigrees show them along the top; phones show just **2↑** / **1↓**. Can be turned off in ⚙.
- **Show another generation:** buttons above the top row and below the bottom row (*Show great-grandparents*, *Show grandchildren*) add a generation, and a small **−** removes one. They only appear when there's more to show, and they change the same ⚙ settings.
- **Relationship to me** now sits under birth and death with its own label, in plainer English (*4× great-grandmother*, *on your father's side*), and its **Show on tree** link replaces the separate button.
- The panel's **Events** list no longer repeats birth and death (unless there's a second record of them), and disappears when there are no other events.
- **Age at death** says *about* when the birth or death date is approximate (about, estimated, a year only…).

## 0.13.1 — Spelling follows your webtrees language

- MBL Charts is written in American English, like webtrees itself. If you use webtrees in **English (United Kingdom)** or **English (Australia)**, its on-screen text and the built-in user guide switch to British spelling (centre, colour…).
- The README, guide and change log now use American spelling throughout.

## 0.13.0 — Renamed to MBL Charts

- The module is now **MBL Charts** (folder `mbl-charts`), and that is also its entry in the Charts menu. The person-page tab is still **MBL Tree**.
- Its home is now on GitHub, and the Control panel can tell you when a new version is out.
- **Upgrading from MBL Extensions:** delete `modules_v4/mbl-extensions`, copy in `mbl-charts`, then check **Control panel → Modules → Charts** and **→ Tabs**. webtrees sees it as a new module, so its Control panel settings start fresh. Your tree's ⚙ settings in the browser are kept.

## 0.12.0 — Spouses: All / One each / Hidden

- The **Show all spouses** checkbox is now a three-way **Spouses** choice in ⚙: **All** (every marriage), **One each** (the main spouse; the default) or **Hidden** (no spouse cards except your own and the ancestor couples, which keeps big brother-and-sister groups compact).
- Each card's spouses button works with all three: with **Hidden**, **+1** / **+2** shows that person's spouses, and **−** hides them again. Changing the ⚙ choice resets those one-off changes. An older "Show all spouses" setting carries over as **All**.

## 0.11.0 — Timeline

- **Timeline view**: a **Tree | Timeline** switch in the toolbar shows the same family as lifelines across the years, grouped by generation (great-grandparents down to grandchildren). Each line shows the years, with marriages (◆) and children's births (•) marked on it.
- **Ages at a glance**: point at any year (or tap on a phone) to see everyone's age that year.
- **World events** (optional, in ⚙): faint bands for major events such as wars, the Great Famine and pandemics, named in a strip at the top.
- Shares everything with the tree: tap a name for the profile panel, the relationship highlight lights up rows, research gaps show as badges, and search, theme and settings are the same. **Ctrl/⌘ + scroll** or the **+ / −** buttons zoom the years.
- A link with `&view=timeline` opens the timeline directly.

## 0.10.0 — Research gaps

- **Research gaps view**: the magnifier button in the toolbar (or ⚙ → Research gaps) colors each card by how complete the record is. Green means nothing missing, amber means 1–2 gaps and red means 3 or more. A small badge shows the count (hover to see what's missing), a legend explains the colors, and the profile panel lists the gaps. It checks birth date and place, death date and place (for people who have died), parents and source citations.

## 0.9.8 — Uses the full window width

- On computers, the MBL Family Tree page now uses the whole width of the window instead of webtrees' centered column, with a small margin each side. Other webtrees pages, the person-page tab and phones are unchanged.

## 0.9.7 — Spouses button on ancestors

- The **+2** spouses button now also appears on ancestors' cards. There's no room in the ancestor rows for other marriages, so tapping it centers the tree on that person with all their spouses and children shown.

## 0.9.6 — Welcome tour, phone gestures and a full guide

- **Welcome tour** the first time someone opens the tree: what the page does and the less obvious gestures. The **?** button shows it again.
- **Long-press, then drag** one person onto another on phones and tablets to see how they're related, as Ctrl-drag (⌘-drag on a Mac) already does on computers. A quick drag still moves the tree.
- **A full user guide** is built in (linked from the tour) and included as `docs/GUIDE.md`.
- Project files for publishing: license, changelog and version file.

## 0.9.5 — Improvements

- When you're signed in and linked to your own record, opening anyone's side panel shows **how they're related to you** straight away, under their name, for example "Relationship to me: paternal great-grandfather". The **Show on tree** button lights up the path between you.

## 0.9.4 — How are they related?

- **Ctrl-drag (⌘-drag on a Mac)** one person's card onto another's. A banner shows how they're related, using webtrees' own wording in your language, for example "Mary Smith is the paternal great-grandmother of Thomas Smith". The cards and lines connecting them light up, and the tree moves so the whole path is visible. A plain drag (without the key) still moves the tree as before.
- **Relationship to me** in the side panel, for signed-in users whose account is linked to their own record (My account → "Individual record").
- The rest of the tree fades for a few seconds, then returns. The path stays highlighted until you close the banner (×), tap empty space, press Esc, or compare two other people. The banner links to webtrees' full relationship chart.

## 0.9.3 — Improvements

- **Spouses button on each card**: anyone with more than one spouse has a small "+2" button. Tap it to show all their spouses, and tap "−2" to go back to one.
- **"Show all spouses" in the ⚙ menu is a master switch**: ticking it opens everyone's spouses and unticking it collapses them all, replacing any per-card choices. This is handy for tidying a big chart.

## 0.9.2 — Improvements

- The profile panel shows **age at death** on the death line and in the Death event, for example "1981 · Age about 75 · Superior, Wisconsin, USA". It only appears when both birth and death dates are known.

## 0.9.1 — Fixes

- An ancestor's brothers and sisters now always open right beside them. The rest of the tree moves over to make room, so their family line never runs across other people's lines. Previously they could land several branches away, making unrelated people look like siblings.
- Cousins open inline when they fit cleanly. Where their lines would cross the ancestor's own children's line, the arrow on that aunt or uncle centers the tree on them instead, so their family is laid out properly.

## 0.9.0 — Detailed cards

- Cards are **compact** by default: photo, name, one extra fact and years.
- Untick **Compact cards** in the ⚙ menu for **detailed cards**, which add birth date and place, death date with age at death and place, and every fact chosen under Control panel → "Other facts to show in charts". Sideways pedigrees get wide detailed cards too.
- Switching card size now keeps your zoom, so compact cards really do fit more on screen. Previously the tree re-zoomed and the cards looked the same size.

## 0.8.1 — Fixes

- A marriage-year or "Adopted" label could appear twice, the extra copy in the wrong place, after opening an aunt's or uncle's children.

## 0.8.0 — Compact cards, line labels and printing

- **Compact cards** (⚙ menu): smaller cards so more of the tree fits on screen.
- **Relationship labels** (⚙ menu, on by default): the marriage year appears on the line under each couple (⚭ 1958), and "Adopted", "Foster" and similar appear on the line to a child where those parents aren't the birth parents.
- **Print** button (on larger screens): prints the tree as it is now, with its title, fitted to one landscape page, without the toolbar or panels. Pressing Ctrl+P / ⌘P also hides the controls.

## 0.7.0 — New name

The package is now **MBL Extensions** (folder `mbl-extensions`). The tree appears as **MBL Family Tree** in the Charts menu and as the **MBL Tree** tab on each person's page.

## 0.6.0 — Chart links and a person tab

- The profile panel now lists **the other charts** enabled on your site for that person (Pedigree, Fan chart, Descendants, Hourglass and so on), the same links webtrees' own chart boxes offer.
- Each person's page has an **"MBL Tree" tab** with a compact version of the tree centered on them. The full-screen button in the tab opens the full tree page. You can switch the tab off, or move it, under **Control panel → Modules → Tabs**.

## 0.5.0 — Aunts, uncles and cousins

In the family layout, each ancestor's card has a small "people" button with the number of brothers and sisters they had. Tap it to show them beside that ancestor: the father's side opens to the left and the mother's side to the right. Each aunt and uncle can then be opened further, with the usual arrow button, to show their spouse and children (your cousins). The tree moves these groups outwards as needed so nothing overlaps. Tap the button again to hide them.

## 0.4.0 — Spouses and parents

- **Show all spouses** (in the ⚙ menu, family layout): people who married more than once are shown with every spouse beside them, and each marriage's children appear under that couple. When this is off, one spouse is shown at a time; the spouses button on a card opens that person's other marriages.
- **Adoptive, foster and other parents**: the tree shows birth parents by default. If someone has more than one set of parents, a badge on their card switches to the next set and names it, for example "Adopted". The profile panel lists every set of parents with its label. Parents' ages at birth always use the birth parents.

## 0.3.0 — Matches your theme

The tree takes its colors and font from whichever webtrees theme is active: webtrees, Clouds, Colors (including the palette you choose), F.A.B., Minimal or Xenea. It uses each theme's own colors for men and women, its highlight and button color, and its chart lines. The modern card design stays the same. Colors are adjusted automatically where needed so names stay easy to read. The ⚙ menu still has a dark mode.

## 0.2.0 — Layouts

Choose a layout from the ⚙ menu:

- **Family**: the vertical family view, with ancestors above and descendants and siblings below.
- **Pedigree → Right / ← Left**: direct ancestors only, running sideways on wide, short cards, like the webtrees pedigree chart.
- **Pedigree ↑ Up / ↓ Down**: direct ancestors above or below the person, on the regular cards.

Each browser remembers the layout it was last set to. The arrow buttons, the "Add father/mother" cards, search and the profile panel work in every layout.

## 0.1.0 — Your Control Panel settings

The tree follows these settings from **Control panel → Trees → Preferences**:

- **Other facts to show in charts**: the first of these facts that a person has (for example, occupation) appears as one extra line on their card. If they have none, their birthplace is shown. Every chosen fact also appears in the profile panel.
- **Thumbnail images**: if this is set to hide, the cards and the profile panel show no photos.
- **Use silhouettes**: if this is off, people without a photo get their initials instead of the silhouette.
- **Age of parents next to child's birth date**: for example, "Father 24 · Mother 23" on the birth line. A † means that parent had died before the birth.
- **Estimated dates for birth and death**: if this is on, missing years are estimated and shown with ≈.

## 0.1.0 – 0.7.0 — First builds

The first builds, published under the working name "Family Tree View", introduced the interactive tree, the profile panel, search, pan and zoom, and the items above marked 0.1.0–0.7.0.
