# MBL Charts — design decisions

Why MBL Charts works the way it does. Each entry says what was decided, why, and what it costs, so that later changes can keep to the same reasoning or knowingly depart from it. The user guide (`docs/GUIDE.md`) explains the same choices in plain terms for the people using the site.

## 1. MBL Charts never edits your data itself

**Decision.** Every change to the family tree goes through webtrees' own pages and forms. MBL Charts only reads. Its **Add a father / mother / spouse / child** links, the dashed **Add father / Add mother** cards, and the **Add an event** menu all open the matching webtrees form for that person, already set up (for example, the Baptism form for Joseph Halvorsen).

**Why.**
- webtrees' forms apply all of webtrees' editing rules: the date and place formats, sources and notes on each fact, required fields, and which facts a record may have.
- Changes made through webtrees follow the site's **pending changes** approval if moderation is turned on, and appear in the **change log**, so every edit can be reviewed and undone.
- webtrees keeps its link tables (who is related to whom, which media and sources are attached) in step with the records. Editing records any other way can leave those tables out of date.
- Privacy and permissions are checked by webtrees itself on every edit.
- Rebuilding any of this inside MBL Charts would duplicate a large, carefully tested part of webtrees, and a mistake there could damage the family records. Protecting the data matters more than saving a click.

**Cost.** After you save, webtrees takes you to the person's **webtrees page**, not back to the chart. webtrees' forms set that return address themselves, and changing it would mean modifying webtrees, which MBL Charts never does (see 2). To get back, use **MBL Charts** on the person page or the chart link in the Charts menu.

## 2. No changes to webtrees itself

**Decision.** MBL Charts is a standard webtrees custom module. It doesn't change any webtrees files or the database layout.

**Why.** webtrees can be upgraded at any time without breaking MBL Charts or losing anything, and removing MBL Charts is just deleting its folder.

**Cost.** MBL Charts can only do what webtrees allows a module to do. For example, it can't change where webtrees' forms return to (see 1).

## 3. Every request checks privacy

**Decision.** Each request for tree data checks that the visitor may use the chart or tab, and may see each person, using webtrees' own privacy rules (living people, record and fact restrictions, private families and media, "Show private relationships", and sites that require signing in). For a person the visitor may not see, MBL Charts sends only what's needed to draw a "Private" card in the right place (sex, the family links that place the card, how many children and brothers and sisters, and the link webtrees' own charts use), and no dates, places, facts or photo, not even whether they are living or deceased, nor whether a parent family is birth, adoptive or foster. A relationship whose connecting path passes through someone private is answered exactly as "No relationship found", so the reply doesn't reveal that a hidden link exists.

**Why.** The chart must never show more than webtrees' own pages would. Public family-history sites hold details of living people, and a leak could cause real harm.

Counts follow webtrees exactly: they come from webtrees' own family lists, so with **Show private relationships** on they include private people, as webtrees' family pages do, and with it off a private person doesn't add even a number to anyone's count. The principle throughout: webtrees' settings are the single source of truth, and MBL Charts is neither looser nor stricter than webtrees' own pages.

**How it's checked.** `tests/privacy_audit.py` plants unique "canary" words only in data webtrees must hide (a living person's name, birthplace and job; a record marked private; private and confidential facts; a living couple's marriage; a private family; a private photo), then reads every MBL Charts endpoint for every person as an anonymous visitor and as a signed-in member, with "Show private relationships" both off and on, and fails if any canary or private detail appears. A control run as the administrator must see every canary, proving the test can detect a leak. It also checks that a visitor gets nothing when MBL Charts is limited to members or the site requires signing in. Then it runs one scenario for each of webtrees' other privacy controls, with its own "probe" words: **Restrict to immediate family** (a member linked to a person and limited to 1 step must not see the name, places or job of a living cousin), **Show dead people** (members only), **Show living names** (the name may show, nothing else), the **age at which people are presumed dead**, keeping people private for a number of years **after death** or **after birth**, and **privacy restrictions** by fact type and for a single record. Each scenario has a control: the same reader must still see what the setting allows, so a pass proves the setting was really exercised. Run it before every release.

## 4. Rows are labeled by generation, not by relationship

**Decision.** The generation strip names each row by generation, counted from the person in the center: *Grandparents' generation · 2 up*, *Same generation*, *Children's generation · 1 down*.

**Why.** A row holds more than one kind of relative. When you open them, great-aunts and great-uncles sit on the grandparents' row, cousins on the center person's row, and nephews and nieces on the children's row. A label such as "Grandparents" would then be wrong; a generation count is always right. Exact relationships come from tapping a person (**Relationship to me**).

**Rejected.** Number badges on every card: they made the cards busy, and both top corners of a card are already used (the brothers-and-sisters count and the spouses button). Only the strip is shown.

## 5. The top row shows no "Add father / Add mother" cards

**Decision.** The dashed Add cards appear only within the generations being shown. The top row is the limit set by **Ancestors**, so nothing is drawn above it.

**Why.** Otherwise every top-row ancestor would sprout two empty cards, and the top of the tree would fill with placeholders. The **Show great-grandparents** button (or whichever generation is next) makes the limit visible and moves it.

## 6. One module, several views

**Decision.** Tree and Timeline are two views of one module, switched at the top of the chart. Further views of a person's family (for example a fan chart) belong in this module too. Separate modules are only for things that aren't views of a family.

**Why.** The views share the same people, data, side panel, search, relationships and privacy checks, and you keep your place when switching. Split into separate modules, they would be separate installs that have to stay in step. webtrees allows one Charts menu entry per module, which suits a single **MBL Charts** entry.

## 7. Spelling follows the visitor's webtrees language

**Decision.** MBL Charts is written in American English, like webtrees itself. Visitors who use webtrees in English (United Kingdom) or English (Australia) see British spelling on screen and in the built-in guide.

**Why.** It matches webtrees' own text for each visitor, so the chart never mixes "Center" and "Centre" on the same page.

## 8. Relationship wording is tidied in English only

**Decision.** webtrees' "paternal great ×4 grandmother" is shown as **4× great-grandmother**, with **on your father's side** underneath. Other languages keep webtrees' own wording.

**Why.** The rewording relies on English grammar. Other languages are translated by webtrees' translators, whose wording is better left as it is.

## 9. The profile panel shows each fact once

**Decision.** Birth and death appear in the summary at the top of the panel, with **Relationship to me** below them. The **Events** list holds the other life events, and repeats birth or death only when there's a second record of them (for example, another date from a different source). An age is shown as "about" when either date is approximate.

**Why.** Repeating the same facts made the panel longer without adding anything, and an exact-looking age from approximate dates claims more precision than the records have.

## 10. World events: something every year, centered on common family-history regions

**Decision.** The Timeline's world events (in `resources/js/world-events.js`, one line each) cover every year from 1600 to today. They focus on American, Irish and German history plus headline world events, with cultural moments filling quiet years. Each has a region tag (World, America, Ireland, Germany) for a planned option to show only the regions where the family lived. When names don't fit, the headline events are named first and the others show as small marks.

**Why.** A lifeline with long stretches of nothing beside it gives no sense of the times a person lived through. Events from regions that many family histories share (famine, emigration, civil registration, the wars people served in) mean more than a general world history, and several also explain why records exist or are missing.

**Cost.** A long list can't all be named at once. Ranking which names show first keeps the strip readable at any zoom, and every event can be read by zooming in or tapping its mark.

## 11. Every card is a doorway

**Decision.** Anyone on the tree whose parents, brothers and sisters, or children are in the records but not shown gets a control for them. Where that family can open in place (descendants, the direct line's ancestors, and the direct line's brothers and sisters with their families), it does. Where it can't, the control re-centers the tree on that person. That covers a spouse who married in, whose parents would land in the other family's row, and anyone whose family would cross other lines. Re-centering keeps the person where they were on screen, and the browser's Back returns to the previous center. (A separate Back button in the chart was tried and removed: it duplicated the browser's Back, which everyone already uses, and was easy to confuse with the highlighted person.)

**Why.** People should never find someone on the tree with no visible way to explore their family. A tree drawn around one person can only grow cleanly away from that person; growing a second family tree from the middle crosses lines and makes it hard to tell whose family is whose. Re-centering is the standard answer to that limit (Ancestry and FamilySearch do the same), and keeping the person in place plus a one-tap Back makes it feel like digging in rather than jumping.

**Cost.** More small buttons on screen, though only where there's family to show, and a change of view for the cases that re-center. Re-center arrows have a dashed outline and say what they'll do ("Show Honora Dunleavy's parents and family"), so the difference is visible before you tap.

## 12. The Spouses switch in the toolbar

**Decision.** Spouses is a labeled on/off switch, **Spouses**, beside **Tree | Timeline**, because people flip it back and forth while reading a tree, with the same switch in the phone ⋯ menu and a **Spouses** checkbox in Preferences. **On** shows every marriage of everyone, each with its own children. **Off** shows only the family line of the center person, relatives by birth or adoption, with everyone who married in hidden (the center person's own spouses too); ancestor couples stay because both are in the line, and every child of every marriage still shows. Adopted children stay, marked **Adopted**: "spouses off" is about who married in, and hiding an adopted child would surprise and could hurt. A card's people badge can fold one person's extra marriages (keeping the earliest by date) when a tree gets wide.

**Rejected.** A third setting, **One each**, that showed one spouse per person (0.20–0.21): whichever marriage it picked (first listed, earliest, latest) was wrong for someone, and it hid the children of the other marriages, who are just as much blood. A **Families | Bloodline** two-way switch (tried in 0.21.0: two pill switches side by side looked busy, and didn't read as on/off), an icon-only button (you'd have to hover to learn what it does), and a chip cycling One → All → Hidden (wider, and the three-way state is hard to read). **Hidden | Shown** buttons in Preferences and the phone menu (to 0.23.0): a different control for the same on/off setting. The word **Partners** was considered for inclusiveness; **Spouses** was kept as the familiar genealogy term, and the tooltip names husbands, wives and partners.

## 13. Toolbar switches, Preferences checkboxes

**Decision.** On/off settings in the toolbar and the phone ⋯ menu are switches; on/off settings in Preferences are checkboxes. Spouses is in both places, so it's a switch in the toolbar and a checkbox in Preferences. Both carry the same name and always show the same state.

**Why.** A toolbar needs compact controls that read at a glance while you use the tree; a settings list reads best as one plain column of checkboxes, the way webtrees' own forms do. One rule for each place keeps both tidy.

**Rejected.** Switches for every option in Preferences (consistent everywhere, but busier, and unlike webtrees); a switch for Spouses alone in Preferences (one odd control in the list); the earlier **Hidden | Shown** buttons (a third kind of control for an on/off setting).
