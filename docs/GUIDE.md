# <img src="images/icons/logo.svg" alt="" width="32" height="32"> MBL Charts — User Guide

**MBL Charts** is a modern, interactive family tree for [webtrees](https://webtrees.net), the free open-source genealogy program. It shows your family as a **Tree** or a **Timeline**, from a single entry in webtrees' Charts menu.

It gives you one tree that you can pan, zoom and explore like a map. You can open anyone's profile with a tap, see how any two people are related, and grow the tree outward (ancestors, descendants, aunts, uncles and cousins) without leaving the page. It works on desktop computers, tablets and phones, and it takes its colors from your webtrees theme.

> **About the name.** *MBL* are the initials of the author's father, who spent years traveling and researching his family's history, especially in his retirement. He would have loved to see a tree like this, and to have helped build it. MBL Charts is made in his memory.

---

## Contents

1. [Getting around](#getting-around)
   (see also [Timeline](#timeline))
2. [The cards](#the-cards)
3. [The profile panel](#the-profile-panel)
   (see also [The MBL monogram](#the-mbl-monogram) and [Adding people and events](#adding-people-and-events))
4. [How are two people related?](#how-are-two-people-related)
5. [Growing the tree](#growing-the-tree)
   (see also [Generation labels](#generation-labels))
6. [Layouts](#layouts)
7. [Settings](#settings)
8. [The person-page tab](#the-person-page-tab)
9. [Printing](#printing)
   (see also [Research gaps](#research-gaps))
10. [What it replaces and what it adds](#what-it-replaces-and-what-it-adds)
11. [Privacy](#privacy)
12. [For site administrators](#for-site-administrators)
13. [Keyboard shortcuts](#keyboard-shortcuts)
14. [Questions](#questions)

---

## Getting around

Open the tree from **Charts → MBL Charts**, or from the **MBL Charts** tab on anyone's page.

| To… | On a computer | On a phone or tablet |
|---|---|---|
| Move around | Drag the background or any card | Drag with one finger |
| Zoom | Scroll wheel or trackpad pinch, or the **<img src="images/icons/plus.svg" alt="+" width="16" height="16">** / **<img src="images/icons/minus.svg" alt="−" width="16" height="16">** buttons | Pinch |
| Zoom in on a spot | Double-click the background | Pinch |
| See everything | **<img src="images/icons/fit.svg" alt="⛶" width="16" height="16">** Fit button | **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16"> → Show the whole tree** |
| Find yourself | **Me** (your picture, left of the search box) | **Me** |
| Find the center person again | **<img src="images/icons/home.svg" alt="⌖" width="16" height="16"> Show the center person** | **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16"> → Show the center person** |
| Find someone | Type in **Find an individual** | Tap **<img src="images/icons/search.svg" alt="🔍" width="16" height="16">**: the search box opens across the top, with room to see what you type; **<img src="images/icons/close.svg" alt="✕" width="16" height="16">** closes it |
| Go back to someone you've visited | Click **Find an individual**: before you type, it lists **Recent** people | The same, after tapping **<img src="images/icons/search.svg" alt="🔍" width="16" height="16">** |
| Full screen | **<img src="images/icons/full.svg" alt="⤢" width="16" height="16">** Full screen button | **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16"> → Full screen** |
| Hide or show spouses | **Spouses** switch | **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16"> → Spouses** switch |

**The Spouses switch.** Next to **Tree | Timeline**, this on/off switch decides whether husbands, wives and partners are shown. **On** (the default), everyone's every marriage is shown, each with its own children, so you can always tell who the other parent was. **Off**, the tree shows only **the family line of the person in the center**: relatives by birth or adoption, with no one who married into the family, not even the center person's own spouse. Every child from every marriage still hangs from their parent, so no one is left out, and adopted children keep their **Adopted** label. Both parents of every ancestor couple stay, since they're both in the line. On a busy tree, a person's ring badge (**<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> −**) folds away their extra marriages on that card alone, keeping their earliest; **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2** brings them back.

**The center person** is the one the tree is arranged around: their card glows gold, like the sun, and the generation labels down the side count from them. Tap any card and choose **<img src="images/icons/target.svg" alt="◎" width="16" height="16"> Center the tree here** to move the center.

**Me** (your picture, beside the search box) finds you, the record your webtrees account is linked to, without changing who's in the center. If your card is on the tree, the view glides to it and it pulses. If it isn't, the tree shows how you're connected to the center person, opening just the branches needed (the same as **Show on tree**), with the relationship named in the banner. Visitors, and accounts not linked to anyone, see **Start** instead, which does the same for the tree's starting person. Finding the connection can take a moment on a slow server: the button shows **Finding…** straight away, a note appears if it takes more than a few seconds, and pressing it again meanwhile does nothing. **Show on tree** works the same way. To make yourself the center, open your card and choose **Center the tree here**. **<img src="images/icons/home.svg" alt="⌖" width="16" height="16"> Show the center person** in the toolbar doesn't change who's in the center: it brings their card back into view after you've wandered off.

**Recent people.** Click or tap **Find an individual** and, before you type anything, it lists the people you've recently put in the center, newest first (up to 8), with the current center tagged **Center** and your own record tagged **Me**. Pick one to go back to them, or start typing to search as usual. **Clear** empties the list. It's remembered in this browser, and it only ever shows people you're allowed to see.

**On phones** the top bar keeps **Me**, **<img src="images/icons/search.svg" alt="🔍" width="16" height="16">** search, the **<img src="images/icons/treeView.svg" alt="tree" width="16" height="16"> Tree** | **<img src="images/icons/timeline.svg" alt="timeline" width="16" height="16"> Timeline** switch, and **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16">**. The **<img src="images/icons/dots.svg" alt="⋯" width="16" height="16">** menu holds the other tools, each with its name: the **Spouses** switch (the same as on the toolbar), showing the center person, showing the whole tree, full screen, research gaps, help and preferences. Tablets and computers show all the buttons, as there's room.

The browser's **Back** button returns to the previous person, and the page address always matches the person in the center, so you can bookmark or share it.

## The cards

Each card shows a person's photo (or a silhouette or initials), name and years. The colored edge shows **blue for men and rose for women**, in your theme's colors. The person in the center of the tree has a highlighted card.

- **Compact cards** (the default) show one extra fact, such as an occupation or birthplace.
- **Detailed cards** show birth and death dates and places, **age at death**, and every fact your site chooses to show in charts.

Small buttons on some cards:

| Button | Meaning |
|---|---|
| **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 1** / **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2** / **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> −** | The gold rings always mean marriages, on this badge, on marriage labels and on children chips. With spouses off, **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 1** or **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2** shows this person's spouse(s). With spouses on, **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> −** folds away this person's extra marriages (keeping the earliest) and **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2** brings them back. The number is how many marriages with a spouse you can see: someone whose only family has children but no partner recorded gets no rings at all, and a spouse your privacy settings hide isn't counted. On an ancestor, **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2** centers the tree on them with all their spouses shown. |
| **<img src="images/icons/up.svg" alt="↑" width="16" height="16"> 2** (or **<img src="images/icons/up.svg" alt="↑" width="16" height="16"> Adopted**) | This person has more than one set of parents: switch between them |
| **<img src="images/icons/people.svg" alt="👥" width="16" height="16"> 2** / **<img src="images/icons/people.svg" alt="👥" width="16" height="16"> −** | Show or hide brothers and sisters, on an ancestor or on the person in the center. The people icon always means brothers and sisters. |

Small **labels** on the lines show the year of marriage (**<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 1958**, when the marriage has a date) and mark adoptive or foster parents (**Adopted**, **Foster**). They are always shown.

## The profile panel

**Tap or click any card** to open their profile beside the tree (it slides up from the bottom on phones). It shows:

- photo, full name, years, birth and death with places, **age at death** (shown as "about" when a date is approximate), and parents' ages at the birth (if your site shows them)
- **Relationship to me**, under birth and death, if you're signed in and your account is linked to your own record, for example *4× great-grandmother, on your father's side*, with a small **<img src="images/icons/relate.svg" alt="path" width="16" height="16"> Show on tree** link
- a short list of their other life events (baptism, marriage, occupation, residence, census, burial…). Birth and death are already at the top, so they appear here only when there's a second record of them.
- parents, spouses with their children, and brothers and sisters. Tap any of them to jump to them on the tree.
- links to the person's full webtrees page and to the other charts on your site (Pedigree, Fan chart, Descendants and so on)
- for editors: **Add an event**, and **Add a father / mother / spouse / child** (see [Adding people and events](#adding-people-and-events))

Close it with **<img src="images/icons/close.svg" alt="✕" width="16" height="16">**, the **Esc** key, or (on phones) by swiping it down.

## The MBL monogram

The small **MBL** square in the bottom-left corner of the tree (beside the years in the Timeline) shows the name **MBL Charts** when you point at it. Tap or click it for a short **About** card: the version, a link to this guide, and the story of the name. MBL are the initials of the author's father, who spent years traveling and researching his family's history, especially in his retirement; MBL Charts is made in his memory. Printed trees carry a small "Made with MBL Charts" line at the foot of the page.

## Adding people and events

If you're allowed to edit the tree, you can add to it straight from the chart:

- **Add an event**, under **Events** in the profile panel, opens a short list: Baptism, Occupation, Residence, Census, Emigration, Immigration and Burial. **Other events…** goes to the person's webtrees page for everything else.
- **Add a father / mother / spouse / child**, at the bottom of the panel, and the dashed **Add father / Add mother** cards on the tree add people.

Each of these opens **webtrees' own form**, already set up for that person and that kind of event. MBL Charts never changes your records itself. That's deliberate: going through webtrees means every change follows the same rules as an edit made on the person's page. Dates and places are checked, you can attach sources and notes, changes wait for approval if your site uses it, and everything is recorded in webtrees' change log, so it can be reviewed and undone. Keeping the records accurate matters more than saving a click.

**After you save, webtrees shows the person's webtrees page, not the chart.** That's how webtrees' forms work, and MBL Charts doesn't change webtrees. To get back, open the **MBL Charts** tab on that page, or choose **MBL Charts** from the Charts menu.

## How are two people related?

Pick any two people and the tree tells you how they're related, in webtrees' own wording and your site's language, for example *"Mary Smith is the paternal great-grandmother of Thomas Smith"*.

| On a… | Do this |
|---|---|
| **Windows / Linux computer** | Hold **Ctrl**, press on one card and drag it onto another |
| **Mac** | Hold **⌘ Command**, press on one card and drag it onto another |
| **Phone or tablet** | **Press and hold** a card for half a second until it pops, then drag it onto another |

While you drag, a see-through copy of the card moves with your pointer (or finger), tied to the original by a dashed line, with a small tag: **Relationship to…** Over another person, that card lights up and the tag already shows the answer, for example *Frederick Otto Halvorsen — grandfather*, meaning Frederick is the grandfather of the person you're holding. Let go to see the full answer; press **Esc** (or let go over empty space) to cancel.

When you let go, a banner appears at the top with the answer. The cards and lines connecting the two people light up, and the tree moves so the whole connection is in view. If part of the connection isn't on the tree yet, the tree opens just the people on it: the line of ancestors, the one brother or sister it crosses to, and the one child at each step down. The others in those families stay folded: a chip like **+2 ▾** under a parent, or the number on their **<img src="images/icons/people.svg" alt="👥" width="16" height="16">** button, shows how many were left out, and tapping it shows them. When it can be shown better from someone else, the tree re-centers there, for example on a child of a husband and wife whose two families the connection joins. After a few seconds the rest of the tree comes back into view, while the connection stays highlighted. To clear it, tap **<img src="images/icons/close.svg" alt="✕" width="16" height="16">**, tap any empty space, or press **Esc**. The banner also links to webtrees' detailed relationship chart.

Some connections can't be opened in a tree centered on one person, such as one that runs through an in-law's own family or through someone's second set of parents, and very long ones (more than 8 steps) would spread across the whole screen. These are shown on their own instead: just the people on the path, each step up or down a row, like webtrees' relationship chart but with the same cards. **Back to the tree** (or **×**) returns to the tree exactly as it was.

**Relationship to me:** when you're signed in and linked to your own record, every profile shows how that person is related to you, with a **Show on tree** link that draws the whole connection, opening the tree as needed, the same way as above.

Without Ctrl, ⌘ or the long press, a drag always just moves the tree.

## Growing the tree

You don't have to reload or change charts to see more:

- **"Show great-grandparents"** (and so on) above the top row adds a whole generation of ancestors; **"Show grandchildren"** below the bottom row adds one of descendants. It appears only when someone on that row really has another generation beyond it, and it's named for the next row past what you can see. The small **−** beside it always removes the outermost row you can see. These change the same **Ancestors** and **Descendants** settings as the <img src="images/icons/gear.svg" alt="⚙" width="16" height="16"> menu.
- **<img src="images/icons/up.svg" alt="↑" width="16" height="16"> arrows** resting on the top edge of a card load more ancestors for just that branch.
- **The children chip** on a couple shows whether their children are hidden: **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 1970 · 2 ▾** means married in 1970, two children not shown. Tap it to show them; it then reads **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 1970 ▴**, and tapping again folds them away. When the marriage is recorded without a date it reads **<img src="images/icons/rings.svg" alt="⚭" width="18" height="12"> 2 children ▾**; when no marriage is recorded for the couple, just **2 children ▾** (the rings only ever mark a marriage that's in the records). With spouses hidden it sits just under the person's card. When someone's spouses are all showing, each marriage has its own chip with its own count, so you can always tell which children belong to which husband or wife; tapping one shows (or hides) the children of that marriage only. Each marriage's line to its children also runs at its own height, so two big families never run into each other. Because it's part of the couple's own label, it can't be mistaken for part of another family's line.
- **The <img src="images/icons/people.svg" alt="👥" width="16" height="16"> button** just above the top-left corner of the center person's card shows or hides **their own brothers and sisters** (<img src="images/icons/people.svg" alt="👥" width="16" height="16"> 2 when hidden, <img src="images/icons/people.svg" alt="👥" width="16" height="16"> − when shown). The <img src="images/icons/gear.svg" alt="⚙" width="16" height="16"> **Siblings** setting decides whether they start shown.
- **The <img src="images/icons/people.svg" alt="👥" width="16" height="16"> button** just above the outer top corner of an ancestor's card opens that ancestor's **brothers and sisters** right beside them. The rest of the tree moves over to make room, so lines never cross into other families. Their arrows then open their spouses and children: your **aunts, uncles and cousins**. Where a cousin's family can't fit without crossing other lines, the arrow re-centers the tree on that aunt or uncle instead.
- **Dashed "Add father / Add mother" cards** (editors only) mark missing parents. Tap one to add that person in webtrees.
- **Every card is a way in.** Anyone on the tree whose parents, brothers and sisters, or children are in your records but not shown has an arrow (or, for children, a children chip) for them. Where that family opens in place, it does. Where it can't, for example the parents of a husband or wife who **married into** the family, whose parents would land among the other side's relatives, the arrow or chip has a **dashed outline** and **re-centers the tree** on that person instead. They stay where they were on screen while their own family unfolds around them, and your browser's **Back** button (or the back gesture on a phone) takes you back to whoever you came from. The browser's Back button works too.

## Timeline

The **Tree | Timeline** switch at the top shows the same family as **lifelines across the years**. Generations are grouped from the oldest down (great-grandparents, grandparents, parents, the center person's generation, children…), and within each one people are in order of birth.

- Each line runs from birth to death. A faded end means the date is estimated, or the person is living.
- <img src="images/icons/marriageMark.svg" alt="◆" width="16" height="16"> marks a marriage and <img src="images/icons/childMark.svg" alt="•" width="16" height="16"> marks the birth of a child. Hover over them (or tap) for details.
- **Point at any year** (on a phone, tap an empty part of the lines) and a marker shows that year, with **everyone's age** in it beside their name. It's an easy way to see how old a grandmother was when a grandchild was born, or who was alive at the same time.
- **World events** (switch them on or off in **<img src="images/icons/gear.svg" alt="⚙" width="16" height="16">**) are named in a strip at the top, and the ones that lasted a few years also appear as faint bands behind the lives. The list runs from 1600 to today with something in every year. It leans toward **American, Irish and German** history, plus headline world events, with a few memorable moments (the *War of the Worlds* broadcast, *Star Wars*) where history was quiet. Some are there for research value, such as the start of Irish civil registration (1864) and the surviving Irish censuses (1901 and 1911). When names don't all fit, the best-known events are named first and the rest show as small marks under them: **zoom in** to read more, or **tap** any name or mark to read it in full. On a computer the strip stays at the top, under the years, while you scroll down through the family; on a phone it scrolls with the people, to leave room for them.
- Tap any name or line to open the same **profile panel** as the tree. Relationship highlights and research-gap badges show here too.
- Zoom the years with **+ / −** or **Ctrl/⌘ + scroll**, and use **Fit** to see the whole span.

The timeline uses the same people as the tree, so the **Ancestors**, **Descendants** and **Siblings** settings choose who appears.

**Finding people on the timeline.** **<img src="images/icons/home.svg" alt="⌖" width="16" height="16"> Show the center person** and **Me** scroll to that person's row, with their lifetime in view, and light it up for a moment, without changing who's in the center. **Center the tree here** makes someone the center and lights up their row the same way. If **Me** can't find you on the timeline, it switches to the tree to show how you're connected, and **Show on tree** always switches to the tree, since that's where the lines between people are.

## Research gaps

Turn on **Research gaps** with the <img src="images/icons/gaps.svg" alt="🔎" width="16" height="16"> button in the toolbar (or in **<img src="images/icons/gear.svg" alt="⚙" width="16" height="16">**) to see where your research is incomplete. Each card is outlined and tinted in its color, with the count in a colored dot in its top-left corner:

| Color | Meaning |
|---|---|
| Green ✓ | Nothing missing |
| Amber | 1–2 things missing |
| Red | 3 or more things missing |

The number in the dot is how many items are missing (✓ when nothing is). Hover over it (or open the person's profile) to see which. It checks for:

- birth date (christening or baptism dates count)
- birth place
- death date and death place, for people who have died
- parents
- at least one source citation

**Choosing what counts:** while Research gaps is on, **<img src="images/icons/gear.svg" alt="⚙" width="16" height="16">** shows the six items as chips under **Count as a gap**. Tap a chip to stop counting that item (it turns gray and struck through), and tap it again to count it again. **None** and **All** switch them all at once, so to look for one thing, such as every missing birth place, tap **None** and then **Birth place**. If few of your records have sources, switching **Sources** off lets cards turn green once everything else is there. The counts, colors and lists everywhere (cards, profiles and the timeline) use only the items you count. Your choice is remembered in this browser.

Private people aren't checked. The view stays on until you turn it off, and it's included when you print.

## Generation labels

A strip down the left edge names each row of the tree by **generation, counted from the person in the center**: *Grandparents' generation · 2 up*, *Parents' generation · 1 up*, *Same generation*, *Children's generation · 1 down*, and so on. Faint bands help your eye follow a row across a wide tree.

The labels describe generations, not relationships, so they stay true whatever you open: great-aunts and great-uncles sit on the grandparents' row, aunts and uncles on the parents' row, cousins on the center person's row, and nephews and nieces on the children's row. For someone's exact relationship, tap them and look at **Relationship to me**.

In the sideways pedigrees the labels run along the top instead. On phones the strip shrinks to just the count (**2↑**, **1↓**). Turn it off with **Generation labels** in <img src="images/icons/gear.svg" alt="⚙" width="16" height="16">.

## Layouts

Choose in the **<img src="images/icons/gear.svg" alt="⚙" width="16" height="16">** menu:

- **Family**: ancestors above as couples, the center person with brothers and sisters, descendants below. The most complete view.
- **Pedigree → / ←**: direct ancestors only, running sideways on wide cards, like webtrees' pedigree chart.
- **Pedigree ↑ / ↓**: direct ancestors above or below.

## Settings

The **<img src="images/icons/gear.svg" alt="⚙" width="16" height="16">** button (its tooltip says **Preferences**) holds settings, which your browser remembers:

| Setting | What it does |
|---|---|
| Layout | Family view or one of the four pedigree directions |
| Ancestors | How many generations up (1–8) |
| Descendants | How many generations down (0–5) |
| Siblings | Show the center person's brothers and sisters when you center on someone. The people button beside the center person shows or hides them for that person either way. |
| Spouses | **Shown** or **Hidden**: the same as the **Spouses** switch in the toolbar. Shown is every marriage; Hidden is the family line of the center person only (relatives by birth or adoption, no one who married in). Changing it clears any choices made with the card buttons. |
| Research gaps | Colors every card by what's missing; the same as the **Research gaps** button in the toolbar (see [Research gaps](#research-gaps)) |
| World events | Timeline only: the strip of world events above the lifelines (on by default) |
| Compact cards | Small cards (on) or detailed cards (off). Switching keeps your zoom, so you really see more or less. |
| Nicknames on cards | Adds nicknames, in quotes, to the names on the cards (off by default, because a nickname can push other given names off a small card). The profile panel, search and relationship sentences always show them. |
| Generation labels | The strip naming each row's generation (on by default) |
| Dark mode | A dark background, for evenings |

The **<img src="images/icons/help.svg" alt="?" width="16" height="16">** button reopens the quick tour.

## The person-page tab

Each person's page in webtrees gets an **MBL Charts** tab with a compact version of the tree centered on them. Its <img src="images/icons/full.svg" alt="⤢" width="16" height="16"> button opens the full tree.

## Printing

The **<img src="images/icons/print.svg" alt="🖨" width="16" height="16"> Print** button (on larger screens) prints the tree exactly as it is now, with its title, fitted to one landscape page, without the toolbar or panels. Arrange the tree first: open the branches you want and choose a layout and card size.

## What it replaces and what it adds

MBL Charts is **added** to webtrees. It doesn't remove or change anything: all of webtrees' own charts remain in the Charts menu.

| Built into webtrees | MBL Charts |
|---|---|
| **Lifespans** and **Timeline** charts | The Timeline view: lifelines by generation, marriages and births marked, ages at any year, world events, and the shared profile panel |
| **Pedigree chart** (four directions, fixed boxes) | The same four directions, plus the family view, with pan/zoom and on-demand expansion |
| **Interactive tree** (pan, expand, compact mode) | All of that, plus modern cards, photos, a profile panel, search, relationships and phone gestures |
| **Hourglass chart** (ancestors and descendants) | Combined in the family view, with spouses and siblings |
| **Chart boxes** ("zoom" details, links menu) | The profile panel: richer details, relationship to you, chart links |
| **Relationships chart** (pick two people from forms) | Ctrl/⌘-drag or long-press one person onto another, with the path highlighted on the tree. The full chart is still one tap away. |
| Your **Control panel** chart settings | Followed: chart facts, thumbnails, silhouettes, parents' ages, estimated dates, place-name abbreviation |
| Your **theme** | Followed: colors and fonts come from the active theme (webtrees, Clouds, Colors, F.A.B., Minimal, Xenea) |

New things it adds: aunts, uncles and cousins without leaving the page; all spouses at once; switching between birth and adoptive or foster parents; marriage-year and adoption labels; age at death; dark mode; a phone-friendly layout with gestures; and an **MBL Charts** tab on every person's page.

## Privacy

MBL Charts is designed to follow webtrees' own privacy rules everywhere: it shows each person exactly what your site's privacy settings allow them to see, no more, and the details those settings hide are not sent to the browser. If your settings let visitors see living people, MBL Charts shows them too. It **only reads** your family tree. Adding or editing people always happens in webtrees' own forms. That includes every privacy control webtrees offers: the tree's privacy settings, restrictions by fact type or record, and a member's **Restrict to immediate family** limit (set per user under **Control panel → Users**), which MBL Charts follows exactly as webtrees' own pages do.

## For site administrators

**Install:** copy the `mbl-charts` folder into webtrees' `modules_v4/` folder, so that you have `modules_v4/mbl-charts/module.php`. Then enable it under **Control panel → Modules → Charts** and **→ Tabs**. There are no database changes. **Uninstall:** delete the folder, or rename it `mbl-charts.disable` to switch it off.

**Requirements:** webtrees 2.2 (PHP 8.3 or later) and any modern browser.

**Privacy:** MBL Charts follows your tree's privacy settings (Control panel → Trees → Privacy) exactly as webtrees' own charts do: living people, records and facts marked private or confidential, private families and photos, *Show private relationships*, and *Visitors must sign in*. MBL Charts shows each visitor, member or editor exactly what those settings allow them, no more and no less; whatever the settings hide from someone appears to them only as **Private**, with no dates, places or facts, and without saying whether they're living. If your settings let visitors see living people, MBL Charts will show those people to visitors too. To limit MBL Charts to signed-in members, set its access level under **Control panel → Modules → Charts** and **→ Tabs**.

**Settings it follows** (Control panel → Trees → Preferences): *Other facts to show in charts*, *Thumbnail images*, *Use silhouettes*, *Age of parents next to child's birth date*, *Estimated dates for birth and death*, *Abbreviate place names*, and *Default individual*.

**Relationship to me** needs each user's account to be linked to their own record (**My account → Individual record**, or by an administrator under user settings).

**Docker:** if webtrees runs in a container, put the folder in whatever host folder is mapped to `/var/www/html/modules_v4` (or `/var/www/webtrees/modules_v4`, depending on the image).

## Keyboard shortcuts

| Key | Action |
|---|---|
| Arrow keys | Move around |
| + / − | Zoom in / out |
| 0 | Fit the whole tree |
| Esc | Close the panel and clear a relationship |
| Ctrl / ⌘ + drag | Compare two people |

## Questions

**The tree looks the same after an update.** Your browser may have kept the old version. Press **Ctrl+F5** (Windows) or **⌘⇧R** (Mac).

**I don't see "Relationship to me".** Sign in, and link your account to your own record under **My account**.

**Someone's photo doesn't show.** The tree uses each person's *highlighted* (main) image in webtrees, and only if your site shows thumbnails in charts.

**Why does saving an event or a new person take me to their webtrees page?** MBL Charts uses webtrees' own forms for every change, so your edits follow webtrees' rules, approvals and change log (see [Adding people and events](#adding-people-and-events)). Those forms always return to the person's page. Use the **MBL Charts** tab there to get back to the tree.

**Why don't the people in the top row have "Add father / Add mother" cards?** The top row is as far up as the tree is set to show, so it draws nothing above it. Use **Show great-grandparents** (or whichever generation is next), or tap the person and use **Add a father / Add a mother** in their profile.

**Why can't I open the parents of someone who married into the family right where they are?** Their parents would sit in the row above, among the other family's relatives, with lines crossing between two unrelated families. So their arrow (dashed outline) re-centers the tree on them instead, and your browser's **Back** button returns you.

**Cousins re-center the tree instead of opening in place.** This happens when their family can't be drawn there without crossing other families' lines. Centering on their parent shows them clearly.

---

*MBL Charts is copyright © 2026 Ardorix and free software under the GNU General Public License, version 3 or later, the same license as webtrees. It comes with no warranty; see the license for details.*
