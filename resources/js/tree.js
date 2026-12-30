/*!
 * MBL Charts for webtrees — interactive family tree (Tree view).
 * Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
 * No external dependencies.
 */
(function () {
  'use strict';

  // ---------------------------------------------------------------- geometry
  // Card sizes and gaps. These change with the “compact cards” setting.
  let W = 136;            // card width
  let H = 176;            // card height
  let HG = 9;             // half the gap between two partners
  const UPY = 14;         // the ↑ button rests on the top edge of the card it opens
  let SG = 26;            // gap between neighbouring branches
  let VG = 70;            // vertical gap between generations
  let ROW = H + VG;

  // Pedigree layout: wide, short cards when the tree runs sideways.
  let PW = 214;           // wide card width
  let PH = 80;            // wide card height

  // Compact cards (the default) or detailed cards with dates, places and facts.
  const setDims = (compact) => {
    if (compact) { W = 136; H = 176; HG = 9; SG = 26; VG = 70; PW = 214; PH = 80; }
    else { W = 168; H = 236; HG = 10; SG = 28; VG = 76; PW = 276; PH = 104; }
    ROW = H + VG;
  };
  const LAYOUTS = ['family', 'pedigree-right', 'pedigree-left', 'pedigree-up', 'pedigree-down'];

  const rowY = (r) => r * ROW;
  // How many marriages a person has with a spouse who can be shown: what the ⚭ badge counts.
  const spouseCount = (p) => (p && typeof p.nsp === 'number' ? p.nsp : p ? p.fams.length : 0);
  const RECENT_MAX = 8;   // people kept in the search box's Recent list
  const GAP_ITEMS = ['birthDate', 'birthPlace', 'deathDate', 'deathPlace', 'parents', 'sources'];

  // ---------------------------------------------------------------- helpers
  const el = (tag, cls, attrs) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (attrs) for (const k in attrs) {
      if (k === 'text') n.textContent = attrs[k];
      else if (k === 'html') n.innerHTML = attrs[k];
      else n.setAttribute(k, attrs[k]);
    }
    return n;
  };
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const withParams = (url, params) => {
    const u = new URL(url, window.location.href);
    for (const k in params) u.searchParams.set(k, params[k]);
    return u.toString();
  };
  // The order (0 = highest) for the children's lines of a person's marriages, side by side
  // under the couple, that crosses the fewest lines of the other marriages. A line crosses
  // another family's when one of that family's drops passes through its height.
  function multiLevels(drops) {
    const n = drops.length;
    const natural = drops.map((_, i) => i);
    if (n < 2 || n > 4) return natural;
    const spans = drops.map((d) => { const xs = [d.ax, ...d.ks.map((k) => k.x)]; return [Math.min(...xs), Math.max(...xs)]; });
    const crossings = (lv) => {
      let c = 0;
      drops.forEach((d, i) => drops.forEach((e, j) => {
        if (i === j) return;
        const [lo, hi] = spans[i];
        const inside = (x) => x > lo + 1 && x < hi - 1;
        if (lv[i] < lv[j] && inside(e.ax)) c++;                                   // e's drop from the couple passes d's line
        if (lv[i] > lv[j]) e.ks.forEach((k) => { if (inside(k.x)) c++; });        // e's drops to its children pass d's line
      }));
      return c;
    };
    const perms = (a) => a.length < 2 ? [a] : a.flatMap((v, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((r) => [v, ...r]));
    let best = natural, bestC = crossings(natural);
    perms(natural).forEach((lv) => { const c = crossings(lv); if (c < bestC) { best = lv; bestC = c; } });
    return best;
  }

  const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // Two linked wedding rings, in gold: the symbol for marriages on a card's spouse badge.
  const RINGS = '<svg class="ftv-ring" viewBox="0 0 24 16" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.6"/><circle cx="15.5" cy="8.5" r="5.6"/></svg>';

  const ICON = {
    search: '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="7"/><path d="m21 21-5.6-5.6"/></svg>',
    plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
    minus: '<svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg>',
    fit: '<svg viewBox="0 0 24 24"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>',
    home: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>',
    full: '<svg viewBox="0 0 24 24"><path d="M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5"/></svg>',
    gear: '<svg viewBox="0 0 24 24"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    dots: '<svg viewBox="0 0 24 24"><circle cx="5" cy="12" r="1.4"/><circle cx="12" cy="12" r="1.4"/><circle cx="19" cy="12" r="1.4"/></svg>',
    up: '<svg viewBox="0 0 24 24"><path d="m6 15 6-6 6 6"/></svg>',
    down: '<svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>',
    right: '<svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg>',
    left: '<svg viewBox="0 0 24 24"><path d="m15 6-6 6 6 6"/></svg>',
    swap: '<svg viewBox="0 0 24 24"><path d="M7 7h11l-3-3M17 17H6l3 3"/></svg>',
    addPerson: '<svg viewBox="0 0 24 24"><circle cx="10" cy="8" r="4"/><path d="M3 21c0-4 3-7 7-7s7 3 7 7M19 8v6M16 11h6"/></svg>',
    link: '<svg viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/></svg>',
    people: '<svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.6"/><path d="M16 14.2c2.9.3 5 2.6 5 5.8"/></svg>',
    print: '<svg viewBox="0 0 24 24"><path d="M7 9V3h10v6M7 17H4v-7h16v7h-3"/><path d="M7 14h10v7H7z"/></svg>',
    relate: '<svg viewBox="0 0 24 24"><circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M6 9v3a3 3 0 0 0 3 3h6"/></svg>',
    help: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.01"/></svg>',
    move: '<svg viewBox="0 0 24 24"><path d="M12 3v18M3 12h18M12 3l-3 3M12 3l3 3M12 21l-3-3M12 21l3-3M3 12l3-3M3 12l3 3M21 12l-3-3M21 12l-3 3"/></svg>',
    tap: '<svg viewBox="0 0 24 24"><path d="M9 11V5a2 2 0 0 1 4 0v6M13 10a2 2 0 0 1 4 0v3M9 11a2 2 0 0 0-4 0v2c0 4 3 8 7 8s7-3 7-7v-2a2 2 0 0 0-4 0"/></svg>',
    gaps: '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8M8 10.5l2 2 3.5-3.5"/></svg>',
    treeView: '<svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4M6 16v-4h12v4"/></svg>',
    timeline: '<svg viewBox="0 0 24 24"><path d="M4 6h10M7 12h13M4 18h8"/><circle cx="14" cy="6" r="1.5"/><circle cx="20" cy="12" r="1.5"/><circle cx="12" cy="18" r="1.5"/></svg>',
    target: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/></svg>',
  };

  // A simple, neutral silhouette used when there is no photo.
  const silhouette = (sex) => {
    const hair = sex === 'F'
      ? '<path class="ftv-sil-hair" d="M30 50c-2-16 6-27 20-27s22 11 20 27c-1 8 2 14 6 18-8 2-14-2-17-7H41c-3 5-9 9-17 7 4-4 7-10 6-18z"/>'
      : '<path class="ftv-sil-hair" d="M32 44c0-14 8-21 18-21s18 7 18 21c-3-6-8-9-18-9s-15 3-18 9z"/>';
    return '<svg class="ftv-sil" viewBox="0 0 100 100" aria-hidden="true">' +
      '<circle class="ftv-sil-bg" cx="50" cy="50" r="50"/>' +
      '<path class="ftv-sil-body" d="M18 100c0-20 14-32 32-32s32 12 32 32z"/>' +
      '<circle class="ftv-sil-head" cx="50" cy="45" r="17"/>' + hair + '</svg>';
  };

  const initials = (p) => {
    const a = (p.given || '').replace(/[^\p{L}]/gu, '').charAt(0);
    const b = (p.surname || '').replace(/[^\p{L}]/gu, '').charAt(0);
    return esc((a + b).toUpperCase() || '?');
  };


  // ---------------------------------------------------------------- color helpers
  // Used to take the palette from the active webtrees theme and keep it readable.
  const C = {
    parse(str) {
      const m = /rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+%?))?/.exec(str || '');
      if (!m) return null;
      const a = m[4] == null ? 1 : (m[4].endsWith('%') ? parseFloat(m[4]) / 100 : +m[4]);
      return { r: +m[1], g: +m[2], b: +m[3], a };
    },
    css(c, a) { return `rgba(${Math.round(c.r)},${Math.round(c.g)},${Math.round(c.b)},${a == null ? 1 : a})`; },
    mix(a, b, t) { return { r: a.r + (b.r - a.r) * t, g: a.g + (b.g - a.g) * t, b: a.b + (b.b - a.b) * t, a: 1 }; },
    lum(c) {
      const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
      return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
    },
    contrast(a, b) { const x = C.lum(a), y = C.lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); },
    hsl(c) {
      const r = c.r / 255, g = c.g / 255, b = c.b / 255;
      const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
      let h = 0, s = 0;
      if (max !== min) {
        const d = max - min;
        s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
        h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
        h /= 6;
      }
      return { h, s, l };
    },
    fromHsl({ h, s, l }) {
      const f = (p, q, t) => { if (t < 0) t += 1; if (t > 1) t -= 1; if (t < 1 / 6) return p + (q - p) * 6 * t; if (t < 1 / 2) return q; if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6; return p; };
      if (!s) return { r: l * 255, g: l * 255, b: l * 255, a: 1 };
      const q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
      return { r: f(p, q, h + 1 / 3) * 255, g: f(p, q, h) * 255, b: f(p, q, h - 1 / 3) * 255, a: 1 };
    },
    // Darken (or lighten) until the color reads against the background.
    readable(c, bg, min) {
      let h = C.hsl(c);
      const darker = C.lum(bg) > 0.4;
      for (let i = 0; i < 20 && C.contrast(C.fromHsl(h), bg) < min; i++) h = { h: h.h, s: h.s, l: clamp(h.l + (darker ? -0.04 : 0.04), 0, 1) };
      return C.fromHsl(h);
    },
    // A theme color that is too gray to tell men from women gets a gentle hue.
    vivid(c, hue) {
      const h = C.hsl(c);
      if (h.s >= 0.22) return c;
      return C.fromHsl({ h: hue, s: 0.45, l: clamp(h.l, 0.42, 0.6) });
    },
  };

  // ======================================================================
  class MblFamilyTree {
    constructor(root, config) {
      this.root = root;
      this.cfg = config;
      this.t = config.i18n || {};
      this.people = Object.create(null);
      this.families = Object.create(null);
      this.focus = config.root;
      this.expandedUp = new Set();
      this.expandedDown = new Set();
      this.collapsedDown = new Set();
      // Marriages whose children are folded away while the person's other marriages stay open
      // (a person shown with all their spouses has one chip per marriage).
      this.collapsedFams = new Set();
      this.selFam = new Map();
      this.selParents = new Map();
      this.spouseMode = new Map();     // per person: 'all' | 'one' | 'none' (overrides the ⚙ setting)
      this.expandedSibs = new Set();   // ancestors whose brothers and sisters are shown
      this.pathUp = new Set();         // people whose parents are shown because a relationship path runs through them
      this.pathKids = new Map();       // parent → the one child a relationship path runs down through (the others stay folded)
      this.pathSibs = new Map();       // person → the one brother or sister a relationship path runs across to
      this.pathView = null;            // { ids, types, why, saved } while a relationship path is shown on its own
      this.pathMaxSteps = 8;           // longer relationship paths are shown on their own, not opened in the tree
      this.cards = new Map();
      this.view = { x: 0, y: 0, k: 1 };
      this.loaded = new Set();

      const saved = this.loadSettings();
      this.settings = Object.assign({
        up: config.up || 4,
        genRail: true,
        down: config.down != null ? config.down : 2,
        siblings: true,
        spouses: 'all',
        compact: true,
        nickCards: false,   // nicknames on the cards (they can push other given names off)
        labels: true,
        gaps: false,
        gapOff: [],             // research-gap items not counted (Sources, say)
        view: config.view || 'tree',
        events: true,
        layout: config.layout || 'family',
        dark: window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches,
      }, saved);

      // Control panel → Trees → Preferences: thumbnails and silhouettes.
      this.showPhotos = config.showPhotos !== false;
      this.useSilhouette = config.silhouette !== false;

      if (!LAYOUTS.includes(this.settings.layout)) this.settings.layout = 'family';
      if (config.view) this.settings.view = config.view;   // a link that asks for the timeline (or tree) wins
      // Earlier versions had a “Show all spouses” checkbox, then All / One each / Hidden.
      // Spouses is on ('all') or off ('none'); older saved choices ('one', allSpouses) mean on.
      if (this.settings.spouses !== 'none') this.settings.spouses = 'all';
      delete this.settings.allSpouses;
      if (!Array.isArray(this.settings.gapOff)) this.settings.gapOff = [];
      this.settings.gapOff = this.settings.gapOff.filter((g) => GAP_ITEMS.includes(g));

      this.build();
      this.bindPanZoom();
      this.bindKeys();
      this.readTheme();
      this.applyTheme();
      this.applyGaps(true);
      this.applyView();

      window.addEventListener('popstate', (e) => {
        if (e.state && e.state.ftv) this.setFocus(e.state.ftv, false);
      });
      if (!config.demo && !config.embed) history.replaceState({ ftv: this.focus }, '', window.location.href);

      this.setFocus(this.focus, false, true);

      let seen = false;
      try { seen = localStorage.getItem('ftv-tour') === '1'; } catch (e) { /* ignore */ }
      if (!seen && !config.embed) setTimeout(() => this.showTour(), 700);
    }

    // A short welcome tour: what the page does, and the things that aren't obvious.
    showTour() {
      const t = this.t;
      const touch = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
      // The buttons the text names are drawn with their real icons, as on the toolbar.
      const icons = (text) => esc(text).replace(/⚙\uFE0E?/g, ICON.gear).replace(/⋯/g, ICON.dots).replace(/⚭ ?/g, RINGS).replace(/(^|\s)\?(?=\s)/g, '$1' + ICON.help);
      const row = (icon, text) => `<li><span class="ftv-tour-icon">${ICON[icon]}</span><span>${icons(text)}</span></li>`;
      if (this.tour) this.tour.remove();
      this.tour = el('div', 'ftv-tour', { role: 'dialog', 'aria-modal': 'true', 'aria-label': t.tourTitle || 'Welcome' });
      this.tour.innerHTML =
        `<div class="ftv-tour-card">` +
          `<h3>${esc(t.tourTitle || 'Welcome to MBL Charts')}</h3>` +
          `<p class="ftv-tour-intro">${esc(t.tourIntro || 'Explore your family like a map.')}</p>` +
          `<ul>` +
            row('move', touch ? (t.tourMoveT || 'Drag to move around. Pinch to zoom.') : (t.tourMove || 'Drag to move around. Scroll or pinch to zoom.')) +
            row('tap', t.tourTap || 'Tap anyone to see their profile, and how they are related to you.') +
            row('people', t.tourGrow || 'Arrows show more generations. The people button on an ancestor shows their brothers and sisters.') +
            row('relate', touch ? (t.tourRelT || 'Press and hold a person, then drag them onto another to see how they are related.') : (t.tourRel || 'Hold Ctrl (⌘ on a Mac) and drag one person onto another to see how they are related.')) +
            row('gear', this.root.classList.contains('ftv-narrow')
              ? (t.tourSetNarrow || 'The ⋯ menu has the other tools: Preferences changes the layout, card size and dark mode, and Help shows this again.')
              : (t.tourSet || 'The ⚙ button changes the layout, card size and dark mode. The ? button shows this again.')) +
          `</ul>` +
          `<div class="ftv-tour-actions">` +
            `<button type="button" class="ftv-action ftv-primary" data-go>${esc(t.tourGo || 'Start exploring')}</button>` +
            (this.cfg.guideUrl ? `<a class="ftv-tour-link" href="${esc(this.cfg.guideUrl)}" target="_blank" rel="noopener">${esc(t.tourGuide || 'Read the full guide')}</a>` : '') +
          `</div>` +
        `</div>`;
      const close = () => {
        try { localStorage.setItem('ftv-tour', '1'); } catch (e) { /* ignore */ }
        this.tour.classList.remove('on');
        setTimeout(() => { if (this.tour) { this.tour.remove(); this.tour = null; } }, 250);
      };
      this.tour.querySelector('[data-go]').addEventListener('click', close);
      this.tour.addEventListener('click', (e) => { if (e.target === this.tour) close(); });
      this.tour.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
      this.root.append(this.tour);
      requestAnimationFrame(() => { this.tour.classList.add('on'); this.tour.querySelector('[data-go]').focus(); });
    }

    // ------------------------------------------------------------ settings
    loadSettings() {
      try { return JSON.parse(localStorage.getItem('ftv-settings') || '{}'); } catch (e) { return {}; }
    }
    saveSettings() {
      try { localStorage.setItem('ftv-settings', JSON.stringify(this.settings)); } catch (e) { /* private mode */ }
    }

    // ------------------------------------------------------------ DOM
    build() {
      const t = this.t;
      this.root.innerHTML = '';
      this.root.classList.add('ftv-ready');

      // Toolbar
      const bar = el('div', 'ftv-bar');
      const search = el('div', 'ftv-search');
      search.innerHTML = ICON.search;
      this.searchInput = el('input', 'ftv-search-input', { type: 'search', placeholder: t.findPerson || 'Find a person', 'aria-label': t.search || 'Search', autocomplete: 'off' });
      this.searchList = el('div', 'ftv-search-list', { role: 'listbox' });
      // On narrow screens the search box is just its icon until tapped; then it takes the
      // whole bar, with a close button, so you can see what you type.
      const closeSearch = el('button', 'ftv-search-close', { type: 'button', title: t.close || 'Close', 'aria-label': t.close || 'Close', html: ICON.close });
      search.append(this.searchInput, this.searchList, closeSearch);
      // Me: center on your own record (or, for visitors, the tree's starting person).
      this.homeId = this.cfg.me || this.cfg.start || '';
      if (!this.cfg.embed && this.homeId) {
        this.meBtn = el('button', 'ftv-me', { type: 'button' });
        this.meBtn.addEventListener('click', () => { this.closeSearch(); this.working(this.meBtn, () => this.findMe()); });
        bar.append(this.meBtn);
        this.updateMe();
      }
      if (!this.cfg.embed) bar.append(search);
      this.closeSearch = () => {
        this.root.classList.remove('ftv-searching');
        this.searchList.classList.remove('open');
        this.searchInput.blur();
      };
      search.addEventListener('click', (e) => {
        if (!this.root.classList.contains('ftv-narrow') || this.root.classList.contains('ftv-searching') || closeSearch.contains(e.target) || this.searchList.contains(e.target)) return;
        this.root.classList.add('ftv-searching');
        this.searchInput.focus();
      });
      closeSearch.addEventListener('click', (e) => { e.stopPropagation(); this.searchInput.value = ''; this.closeSearch(); });

      const tools = el('div', 'ftv-tools');
      const btn = (icon, title, fn, cls) => {
        const b = el('button', 'ftv-btn ' + (cls || ''), { type: 'button', title, 'aria-label': title, html: ICON[icon] });
        b.addEventListener('click', fn);
        tools.append(b);
        return b;
      };
      // Tree | Timeline switch (the timeline lives in timeline.js).
      if (this.renderTimeline && !this.cfg.embed) {
        const sw = el('div', 'ftv-viewswitch', { role: 'group' });
        [['tree', 'treeView', t.treeView || 'Tree'], ['timeline', 'timeline', t.timelineView || 'Timeline']].forEach(([v, icon, label]) => {
          const b = el('button', 'ftv-vs', { type: 'button', 'data-view': v, title: label, 'aria-label': label, html: ICON[icon] + '<span>' + esc(label) + '</span>' });
          b.addEventListener('click', () => this.setView(v));
          sw.append(b);
        });
        tools.append(sw);
        this.viewSwitch = sw;
      }
      // Spouses on/off switch: off shows the center person's family line only;
      // on shows every marriage, each with its own children.
      if (!this.cfg.embed) {
        const ls = el('button', 'ftv-spswitch ftv-tree-only', { type: 'button', role: 'switch', html: '<i class="ftv-sw"></i><span>' + esc(t.spouses || 'Spouses') + '</span>' });
        ls.addEventListener('click', () => this.setBloodline(this.settings.spouses !== 'none'));
        tools.append(ls);
        this.lineSwitch = ls;
        this.applyLineSwitch();
      }
      // ⌖ brings the center person back into view; it doesn't change who's in the center.
      this.showCenterBtn = btn('home', t.showCenter || 'Show the center person', () => {
        if (this.isTimeline()) this.tlReveal(this.focus);
        else { this.centerOnFocus(true); this.pulse(this.focus); }
      });
      btn('fit', t.fit || 'Fit', () => (this.isTimeline() ? this.tlFit(true) : this.fit(true)));
      btn('minus', t.zoomOut || 'Zoom out', () => (this.isTimeline() ? this.tlZoom(1 / 1.3) : this.zoomBy(1 / 1.25)), 'ftv-hide-sm');
      btn('plus', t.zoomIn || 'Zoom in', () => (this.isTimeline() ? this.tlZoom(1.3) : this.zoomBy(1.25)), 'ftv-hide-sm');
      if (this.cfg.embed) btn('full', t.openFull || 'Full screen', () => { window.location.href = withParams(this.cfg.chartUrl, { xref: this.focus }); });
      else if (!this.cfg.demo) btn('full', t.fullscreen || 'Full screen', () => this.toggleFull());
      if (!this.cfg.demo) btn('print', t.print || 'Print', () => this.printTree(), 'ftv-hide-sm ftv-tree-only');
      this.gapsBtn = btn('gaps', t.gapsView || 'Research gaps', () => this.toggleGaps());
      btn('help', t.help || 'Help', () => this.showTour(), 'ftv-help');
      this.gearBtn = btn('gear', t.settings || 'Settings', () => this.toggleSettings(), 'ftv-gear');
      // On narrow screens the tools fold into a “⋯” menu, each with its name.
      this.moreBtn = btn('dots', t.moreTools || 'More', (e) => { e.stopPropagation(); this.toggleToolMenu(); }, 'ftv-more-tools');
      bar.append(tools);
      this.toolMenu = el('div', 'ftv-toolmenu', { role: 'menu' });
      this.toolMenu.hidden = true;

      // Settings popover
      this.settingsBox = el('div', 'ftv-settings');
      this.settingsBox.hidden = true;
      this.renderSettings();

      // Viewport
      this.vp = el('div', 'ftv-vp');
      this.stage = el('div', 'ftv-stage');
      this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      this.svg.setAttribute('class', 'ftv-links');
      this.layer = el('div', 'ftv-layer');
      this.svgHl = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      this.svgHl.setAttribute('class', 'ftv-links ftv-hl');
      this.bands = el('div', 'ftv-bands');   // faint stripes behind each generation row
      this.stage.append(this.bands, this.svg, this.svgHl, this.layer);
      // Relationship banner
      this.relBar = el('div', 'ftv-relbar', { role: 'status', 'aria-live': 'polite' });
      this.relGhost = el('div', 'ftv-relghost');   // the tag under the card being dragged
      this.relTether = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      this.relTether.setAttribute('class', 'ftv-reltether');
      this.relTether.innerHTML = '<path/>';
      this.vp.append(this.stage);
      this.rail = el('div', 'ftv-rail', { 'aria-hidden': 'true' });   // generation labels, pinned to the edge
      this.vp.append(this.rail);

      // Profile panel
      this.panel = el('aside', 'ftv-panel', { 'aria-hidden': 'true' });
      this.panel.inert = true;

      this.printTitle = el('div', 'ftv-print-title');
      this.spinner = el('div', 'ftv-spinner', { html: '<span></span>' });
      this.toast = el('div', 'ftv-toast');

      this.tl = el('div', 'ftv-tl');
      // A small nameplate in the corner, like the credit line on a map; it opens a short
      // About card. MBL are the initials of the author's father, in whose memory it's made.
      this.brand = el('button', 'ftv-brand', { type: 'button', title: t.aboutBrand || 'About MBL Charts', 'aria-label': t.aboutBrand || 'About MBL Charts',
        html: '<span class="ftv-mono" aria-hidden="true">MBL</span><b>MBL Charts</b>' });
      this.about = el('div', 'ftv-about', { role: 'dialog', 'aria-label': t.aboutBrand || 'About MBL Charts' });
      this.about.hidden = true;
      this.about.innerHTML = `<h3><span class="ftv-mono" aria-hidden="true">MBL</span>MBL Charts</h3>` +
        (this.cfg.version ? `<p class="ftv-about-v">${esc((t.versionN || 'Version %s').replace('%s', this.cfg.version))}</p>` : '') +
        `<p>${esc(t.dedication || '')}</p>` +
        (this.cfg.guideUrl ? `<a href="${esc(this.cfg.guideUrl)}" target="_blank" rel="noopener">${esc(t.userGuide || 'User guide')}</a>` : '');
      this.brand.addEventListener('click', (e) => { e.stopPropagation(); this.about.hidden = !this.about.hidden; });
      document.addEventListener('pointerdown', (e) => { if (!this.about.hidden && !this.about.contains(e.target) && !this.brand.contains(e.target)) this.about.hidden = true; });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') this.about.hidden = true; });
      this.printCredit = el('div', 'ftv-print-credit', { text: t.madeWith || 'Made with MBL Charts' });
      if (this.cfg.embed) { this.brand.hidden = true; }

      this.root.append(bar, this.toolMenu, this.settingsBox, this.printTitle, this.vp, this.tl, this.relBar, this.relTether, this.relGhost, this.brand, this.about, this.printCredit, this.panel, this.spinner, this.toast);

      // Search behavior
      const run = debounce(() => this.search(this.searchInput.value), 220);
      this.searchInput.addEventListener('input', run);
      this.searchInput.addEventListener('focus', () => {
        if (!this.searchInput.value.trim()) this.showRecent();
        else if (this.searchList.childElementCount) this.searchList.classList.add('open');
      });
      document.addEventListener('pointerdown', (e) => {
        if (!search.contains(e.target)) this.searchList.classList.remove('open');
        if (!this.toolMenu.hidden && !this.toolMenu.contains(e.target) && !this.moreBtn.contains(e.target)) this.toolMenu.hidden = true;
        if (!this.settingsBox.hidden && !this.settingsBox.contains(e.target) && !this.gearBtn.contains(e.target)) this.settingsBox.hidden = true;
      });
      this.searchInput.addEventListener('keydown', (e) => {
        const items = [...this.searchList.querySelectorAll('.ftv-sr')];
        const cur = items.indexOf(document.activeElement);
        if (e.key === 'ArrowDown' && items.length) { e.preventDefault(); items[0].focus(); }
        if (e.key === 'Enter' && items.length && cur < 0) { e.preventDefault(); items[0].click(); }
      });

      document.addEventListener('keydown', (e) => {
        if (e.key !== 'Escape') return;
        if (!this.toolMenu.hidden) this.toolMenu.hidden = true;
        if (this.root.classList.contains('ftv-searching')) this.closeSearch();
      });

      // A tab starts hidden: center the tree once it can be seen.
      const narrow = () => {
        const n = !this.cfg.embed && this.root.clientWidth > 0 && this.root.clientWidth < 640;
        this.root.classList.toggle('ftv-narrow', n);
        if (!n) { this.root.classList.remove('ftv-searching'); this.toolMenu.hidden = true; }
      };
      narrow();
      if (window.ResizeObserver) new ResizeObserver(narrow).observe(this.root);
      if (window.ResizeObserver) {
        this._ro = new ResizeObserver(() => {
          if (this._needCenter && this.nodes && this.vp.clientWidth > 0) { this._needCenter = false; this.centerOnFocus(false); }
        });
        this._ro.observe(this.vp);
      }

      this.sizeToWindow();
      window.addEventListener('resize', () => this.sizeToWindow());
      document.addEventListener('fullscreenchange', () => setTimeout(() => this.sizeToWindow(), 50));
    }

    // The “⋯” menu on narrow screens: the toolbar's own buttons, each with its name.
    toggleToolMenu() {
      const m = this.toolMenu;
      if (!m.hidden) { m.hidden = true; return; }
      this.settingsBox.hidden = true;
      m.innerHTML = '';
      this.root.querySelectorAll('.ftv-tools > .ftv-btn:not(.ftv-more-tools)').forEach((b) => {
        if (getComputedStyle(b).display === 'none' && !this.root.classList.contains('ftv-narrow')) return;
        if (b.classList.contains('ftv-hide-sm') || (b.classList.contains('ftv-tree-only') && this.isTimeline())) return;
        const item = el('button', 'ftv-toolmenu-item' + (b.classList.contains('on') ? ' on' : ''), { type: 'button', role: 'menuitem', html: b.innerHTML + `<span>${esc(b.getAttribute('aria-label') || '')}</span>` });
        item.addEventListener('click', (e) => { e.stopPropagation(); m.hidden = true; b.click(); });
        m.append(item);
      });
      // Spouses: the same on/off switch as the toolbar, right at the top.
      if (this.lineSwitch && !this.isTimeline()) {
        const t = this.t, on = this.settings.spouses !== 'none';
        const row = el('button', 'ftv-toolmenu-item ftv-toolmenu-sp' + (on ? ' sw-on' : ''), { type: 'button', role: 'menuitemcheckbox', 'aria-checked': on ? 'true' : 'false', html: '<i class="ftv-sw"></i><span>' + esc(t.spouses || 'Spouses') + '</span>' });
        row.addEventListener('click', (e) => { e.stopPropagation(); m.hidden = true; this.setBloodline(on); });
        m.prepend(row);
      }
      m.hidden = false;
    }

    sizeToWindow() {
      const st = this.root.style;
      st.width = ''; st.marginLeft = ''; st.marginRight = '';
      if (this.root.classList.contains('ftv-max') || document.fullscreenElement === this.root || this.cfg.demo || this.cfg.embed) {
        st.height = '';
        return;
      }
      const top = this.root.getBoundingClientRect().top + window.scrollY;
      const phone = window.innerWidth < 760;
      // Webtrees keeps page content in a centered column; the tree uses the
      // whole width of the window instead, with a small margin each side.
      if (!phone) {
        const own = this.root.getBoundingClientRect();
        const vw = document.documentElement.clientWidth, gutter = 12;
        if (own.width < vw - gutter * 2) {
          st.width = (vw - gutter * 2) + 'px';
          if (getComputedStyle(this.root).direction === 'rtl') st.marginRight = (gutter - (vw - own.right)) + 'px';
          else st.marginLeft = (gutter - own.left) + 'px';
        }
      }
      // On phones the webtrees header is tall, so give the tree (almost) the
      // whole screen and scroll it into view once.
      const h = phone ? window.innerHeight - 56 : window.innerHeight - top - 12;
      this.root.style.height = Math.max(phone ? 380 : 440, h) + 'px';
      if (phone && !this._scrolled) {
        this._scrolled = true;
        setTimeout(() => window.scrollTo({ top: top - 48, behavior: 'smooth' }), 300);
      }
    }

    renderSettings() {
      const t = this.t, s = this.settings;
      const opt = (n, v) => `<option value="${n}"${n === v ? ' selected' : ''}>${n}</option>`;
      const range = (a, b, v) => { let h = ''; for (let i = a; i <= b; i++) h += opt(i, v); return h; };
      const ped = s.layout !== 'family';
      if (this.isTimeline && this.isTimeline()) {
        this.settingsBox.innerHTML =
          `<label><span>${esc(t.ancestors || 'Ancestors')}</span><select data-k="up">${range(1, 8, s.up)}</select></label>` +
          `<label><span>${esc(t.descendants || 'Descendants')}</span><select data-k="down">${range(0, 5, s.down)}</select></label>` +
          `<label class="ftv-check"><input type="checkbox" data-k="siblings"${s.siblings ? ' checked' : ''}><span>${esc(t.siblings || 'Siblings')}</span></label>` +
          `<label class="ftv-check"><input type="checkbox" data-k="events"${s.events ? ' checked' : ''}><span>${esc(t.worldEvents || 'World events')}</span></label>` +
          `<label class="ftv-check"><input type="checkbox" data-k="gaps"${s.gaps ? ' checked' : ''}><span>${esc(t.gapsView || 'Research gaps')}</span></label>` + this.gapChooser() +
          `<label class="ftv-check"><input type="checkbox" data-k="dark"${s.dark ? ' checked' : ''}><span>${esc(t.dark || 'Dark mode')}</span></label>`;
        this.bindSettings();
        return;
      }
      const lay = (v, label) => `<option value="${v}"${v === s.layout ? ' selected' : ''}>${esc(label)}</option>`;
      const pedName = t.pedigree || 'Pedigree';
      this.settingsBox.innerHTML =
        `<label><span>${esc(t.layout || 'Layout')}</span><select data-k="layout" data-type="text">` +
          lay('family', t.familyView || 'Family') +
          lay('pedigree-right', pedName + ' → ' + (t.right || 'Right')) +
          lay('pedigree-left', pedName + ' ← ' + (t.left || 'Left')) +
          lay('pedigree-up', pedName + ' ↑ ' + (t.upDir || 'Up')) +
          lay('pedigree-down', pedName + ' ↓ ' + (t.downDir || 'Down')) +
        `</select></label>` +
        `<label><span>${esc(t.ancestors || 'Ancestors')}</span><select data-k="up">${range(1, 8, s.up)}</select></label>` +
        (ped ? '' :
          `<label><span>${esc(t.descendants || 'Descendants')}</span><select data-k="down">${range(0, 5, s.down)}</select></label>` +
          `<label class="ftv-check"><input type="checkbox" data-k="siblings"${s.siblings ? ' checked' : ''}><span>${esc(t.siblings || 'Siblings')}</span></label>` +
          `<div class="ftv-setrow"><span>${esc(t.spouses || 'Spouses')}</span><div class="ftv-toolmenu-seg ftv-set-sp" role="group" aria-label="${esc(t.spouses || 'Spouses')}">` +
            [['none', t.spNone || 'Hidden'], ['all', t.spShown || 'Shown']].map(([v, l]) => `<button type="button" data-sp="${v}" aria-pressed="${s.spouses === v}"${s.spouses === v ? ' class="on"' : ''}>${esc(l)}</button>`).join('') +
          `</div></div>`) +
        `<label class="ftv-check"><input type="checkbox" data-k="gaps"${s.gaps ? ' checked' : ''}><span>${esc(t.gapsView || 'Research gaps')}</span></label>` + this.gapChooser() +
        `<label class="ftv-check"><input type="checkbox" data-k="compact"${s.compact ? ' checked' : ''}><span>${esc(t.compact || 'Compact cards')}</span></label>` +
        `<label class="ftv-check"><input type="checkbox" data-k="nickCards"${s.nickCards ? ' checked' : ''}><span>${esc(t.nickCards || 'Nicknames on cards')}</span></label>` +
        (this.cfg.embed ? '' : `<label class="ftv-check"><input type="checkbox" data-k="genRail"${s.genRail ? ' checked' : ''}><span>${esc(t.genRail || 'Generation labels')}</span></label>`) +
        `<label class="ftv-check"><input type="checkbox" data-k="dark"${s.dark ? ' checked' : ''}><span>${esc(t.dark || 'Dark mode')}</span></label>`;
      this.bindSettings();
    }

    bindSettings() {
      this.settingsBox.querySelectorAll('[data-sp]').forEach((b) => b.addEventListener('click', () => this.setSpouses(b.dataset.sp)));
      this.settingsBox.querySelectorAll('[data-gap]').forEach((b) => b.addEventListener('click', () => this.setGapItems(b.dataset.gap)));
      this.settingsBox.querySelectorAll('[data-k]').forEach((input) => {
        input.addEventListener('change', () => {
          const k = input.dataset.k;
          this.settings[k] = input.type === 'checkbox' ? input.checked : input.dataset.type === 'text' ? input.value : parseInt(input.value, 10);
          this.saveSettings();
          if (k === 'dark') { this.applyTheme(); return; }
          if (k === 'gaps') { this.renderSettings(); this.applyGaps(); return; }
          if (k === 'genRail') { this.drawGenerations(); this.placeRail(); return; }
          if (k === 'events') { if (this.isTimeline()) this.renderTimeline(true); return; }
          if (k === 'spouses') {
            // Master switch: everyone on or off, clearing per-card choices.
            this.applyLineSwitch();
            this.spouseMode.clear();
            this.relayout(this.focus);
            return;
          }
          if (k === 'nickCards') { this.render(false); return; }
          if (k === 'compact') {
            // Keep the zoom, so smaller or bigger cards really show less or more.
            this.relayout(this.focus);
            return;
          }
          if (k === 'layout') {
            this.renderSettings();
            this.layout();
            this.render(true);
            this.centerOnFocus(false, true);
            return;
          }
          this.expandedUp.clear(); this.expandedDown.clear(); this.collapsedDown.clear(); this.collapsedFams.clear(); this.pathUp.clear(); this.pathKids.clear(); this.pathSibs.clear();
          if (k === 'siblings') this.focusSibs = null;
          this.setFocus(this.focus, false);
        });
      });
    }

    toggleSettings() { this.settingsBox.hidden = !this.settingsBox.hidden; }
    // Take colors and fonts from the active webtrees theme (its link and
    // button colors, its man/woman chart-box colors and its chart lines),
    // keeping the modern card design. Falls back to the built-in palette.
    readTheme() {
      const probe = el('div', 'ftv-probe');
      probe.innerHTML = '<button class="btn btn-primary" type="button">x</button><span class="ftv-probe-c"></span><span class="ftv-probe-line"></span>';
      this.root.append(probe);
      const cs = (n) => getComputedStyle(n);
      const colorOf = (value) => {
        if (!value || !value.trim()) return null;
        const span = probe.querySelector('.ftv-probe-c');
        span.style.color = '';
        span.style.color = value.trim();
        return span.style.color ? C.parse(cs(span).color) : null;
      };
      const root = cs(document.documentElement);
      const v = (name) => colorOf(root.getPropertyValue(name));
      const body = cs(document.body);

      let bg = C.parse(body.backgroundColor);
      if (!bg || bg.a === 0) bg = { r: 255, g: 255, b: 255, a: 1 };
      const text = C.parse(body.color) || { r: 35, g: 33, b: 29, a: 1 };
      const btn = C.parse(cs(probe.querySelector('.btn')).backgroundColor);
      let accent = btn && btn.a > 0 && C.hsl(btn).s > 0.15 ? btn : (v('--link-color') || v('--bs-primary') || btn);
      // The “Colors” theme has palettes of its own: use the chosen one.
      if (document.body.classList.contains('wt-theme-colors') && v('--color-1')) accent = v('--color-1');
      const line = C.parse(cs(probe.querySelector('.ftv-probe-line')).borderTopColor);
      const sex = (k) => ({ fg: v(`--sex-${k}-fg`), bg: v(`--sex-${k}-bg`) });
      const m = sex('m'), f = sex('f'), u = sex('u');
      const font = body.fontFamily;
      probe.remove();

      if (!accent || !m.fg || !f.fg) { this.theme = null; return; }   // not a webtrees page (e.g. the demo without theme)
      this.theme = { bg, text, accent, line, m, f, u, font };
    }

    applyTheme() {
      const dark = !!this.settings.dark;
      this.root.classList.toggle('ftv-dark', dark);
      const st = this.root.style;
      const names = ['--ftv-bg', '--ftv-dot', '--ftv-card', '--ftv-card-2', '--ftv-text', '--ftv-muted', '--ftv-line', '--ftv-border', '--ftv-accent', '--ftv-accent-soft', '--ftv-accent-text', '--ftv-m', '--ftv-m-soft', '--ftv-f', '--ftv-f-soft', '--ftv-u', '--ftv-u-soft', '--ftv-bar', 'font-family'];
      names.forEach((n) => st.removeProperty(n));
      const T = this.theme;
      if (!T) return;

      const set = (n, c, a) => st.setProperty(n, typeof c === 'string' ? c : C.css(c, a));
      const white = { r: 255, g: 255, b: 255, a: 1 };
      // Cards stay white unless the theme's page color is already near-white.
      const card = dark ? { r: 35, g: 38, b: 43, a: 1 } : (C.lum(T.bg) > 0.93 ? T.bg : white);
      const text = dark ? { r: 236, g: 234, b: 230, a: 1 } : T.text;
      const lift = (c) => (dark ? C.readable(C.fromHsl(Object.assign(C.hsl(c), { l: Math.max(C.hsl(c).l, 0.62) })), card, 3) : c);

      const accent = lift(C.readable(T.accent, card, 3.2));
      const strong = (s, hue) => lift(C.readable(C.vivid(s.fg, hue), card, 2.4));
      const soft = (s, strongC) => {
        if (dark) return C.mix(card, strongC, 0.28);
        const b = s.bg;
        // Use the theme's pale background unless it is white or gray.
        return b && C.hsl(b).s > 0.15 && C.lum(b) < 0.97 ? b : C.mix(white, strongC, 0.18);
      };
      const mC = strong(T.m, 0.6), fC = strong(T.f, 0.95);
      const uC = T.u && T.u.fg ? strong(T.u, 0.33) : C.mix(text, card, 0.5);

      set('--ftv-card', card);
      set('--ftv-card-2', C.mix(card, text, 0.04));
      set('--ftv-text', text);
      const pageBg = dark ? { r: 21, g: 23, b: 26, a: 1 } : C.mix(C.mix(card, T.bg, 0.5), accent, 0.045);
      // Secondary text (years, places, labels) as light as it can be while staying easy to read:
      // at least 4.5:1 against both the cards and the page, as accessibility guidelines ask.
      let mt = 0.42;
      while (mt > 0 && Math.min(C.contrast(C.mix(text, card, mt), card), C.contrast(C.mix(text, card, mt), pageBg)) < 4.5) mt -= 0.02;
      set('--ftv-muted', C.mix(text, card, Math.max(0, mt)));
      set('--ftv-bg', pageBg);
      set('--ftv-dot', dark ? 'rgba(255,255,255,.06)' : C.css(accent, 0.13));
      set('--ftv-line', dark ? C.mix(card, text, 0.35) : C.readable(T.line || C.mix(text, card, 0.6), card, 1.6));
      set('--ftv-border', C.css(text, dark ? 0.1 : 0.12));
      set('--ftv-accent', accent);
      set('--ftv-accent-soft', accent, 0.14);
      // Accent-colored text on the pale accent backgrounds of chips and tags: deepened until it reads at 4.5:1.
      set('--ftv-accent-text', C.readable(accent, C.mix(card, accent, 0.14), 4.6));
      set('--ftv-m', mC); set('--ftv-m-soft', soft(T.m, mC));
      set('--ftv-f', fC); set('--ftv-f-soft', soft(T.f, fC));
      set('--ftv-u', uC); set('--ftv-u-soft', soft(T.u || {}, uC));
      set('--ftv-bar', card, 0.88);
      if (T.font) st.setProperty('font-family', T.font);
    }

    toggleFull() {
      const r = this.root;
      if (document.fullscreenElement) { document.exitFullscreen(); return; }
      if (r.requestFullscreen && !/iPhone|iPad/.test(navigator.userAgent)) {
        r.requestFullscreen().catch(() => r.classList.toggle('ftv-max'));
      } else {
        r.classList.toggle('ftv-max');
        this.sizeToWindow();
      }
    }

    busy(on) { this.spinner.classList.toggle('on', on); }
    say(msg, ms = 2600) {
      this.toast.textContent = msg;
      this.toast.classList.add('on');
      clearTimeout(this._toast);
      this._toast = setTimeout(() => this.toast.classList.remove('on'), ms);
    }

    // Me / Start and Show on tree can need several trips to the server. The button shows
    // “Finding…” at once, so the press visibly registered; after 3 seconds a note explains
    // the wait; and pressing again meanwhile does nothing, rather than starting over.
    async working(btn, fn) {
      if (this._working) return;
      this._working = true;
      const t = this.t, label = btn && btn.querySelector('.ftv-me-label, .ftv-linkbtn-text');
      const was = label ? label.textContent : '';
      if (btn) { btn.classList.add('ftv-working'); btn.setAttribute('aria-busy', 'true'); }
      if (label) label.textContent = t.finding || 'Finding…';
      const slowMsg = t.stillWorking || 'Still working. Your server is taking a while…';
      const slow = setTimeout(() => this.say(slowMsg, 60000), 3000);
      try {
        await fn();
      } finally {
        clearTimeout(slow);
        if (this.toast.textContent === slowMsg) { clearTimeout(this._toast); this.toast.classList.remove('on'); }
        if (label) label.textContent = was;
        if (btn) { btn.classList.remove('ftv-working'); btn.removeAttribute('aria-busy'); }
        this._working = false;
      }
    }

    // ------------------------------------------------------------ data
    async fetchJSON(url) {
      const r = await fetch(url, { credentials: 'same-origin', headers: { Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }

    async load(xref, up, down, famc, sibs) {
      const withSibs = sibs || this.settings.siblings;
      const key = xref + ':' + up + ':' + down + ':' + (withSibs ? 1 : 0) + ':' + (famc || '');
      if (this.loaded.has(key)) return;
      if (this.cfg.demo) {
        Object.assign(this.people, this.cfg.demo.people);
        Object.assign(this.families, this.cfg.demo.families);
        this.loaded.add(key);
        return;
      }
      const params = { xref, up, down, siblings: withSibs ? 1 : 0 };
      if (famc) params.famc = famc;
      const data = await this.fetchJSON(withParams(this.cfg.dataUrl, params));
      Object.assign(this.people, data.people);
      Object.assign(this.families, data.families);
      this.loaded.add(key);
    }

    async setFocus(xref, push = true, first = false, opts = {}) {
      const from = this.focus;
      this.busy(true);
      try {
        await this.load(xref, this.settings.up, this.settings.down);
      } catch (e) {
        this.busy(false);
        this.say(this.t.error || 'Error');
        return;
      }
      this.busy(false);
      if (!this.people[xref]) return;

      const changed = this.focus !== xref;
      this.focus = xref;
      if (this.pathView) { this.pathView = null; this.root.classList.remove('ftv-pathview'); }
      if (changed) { this.expandedDown.clear(); this.collapsedDown.clear(); this.collapsedFams.clear(); this.expandedSibs.clear(); this.pathUp.clear(); this.pathKids.clear(); this.pathSibs.clear(); this.focusSibs = null; }
      this.layout();
      this.render(!first);
      const n = this.nodeFor(xref);
      if (this.vp.clientWidth === 0) this._needCenter = true;
      else if (opts.anchor && n) {
        // Keep the person where they were on screen, so their family unfolds around them.
        const k = this.view.k;
        this.animateTo(opts.anchor.sx - (n.x + n.w / 2) * k, opts.anchor.sy - (n.y + n.h / 2) * k, k);
      } else this.centerOnFocus(!first);
      if (this.isTimeline()) {
        this.renderTimeline(!first && !changed);
        if (changed && !first) this.tlReveal(xref);   // the new center's row, brought into view and lit up
      }

      if (push && !this.cfg.demo && !this.cfg.embed) {
        history.pushState({ ftv: xref }, '', withParams(this.cfg.chartUrl, { xref }));
      }
      const p = this.people[xref];
      if (!this.cfg.demo && !this.cfg.embed && p) document.title = p.name + ' – ' + (this.cfg.treeTitle || 'webtrees');
      this.focusChanged();
    }

    // After the center changes: remember it, and name them on the ⌖ button.
    focusChanged() {
      const p = this.people[this.focus], t = this.t;
      if (this.showCenterBtn && p) {
        const tip = (t.showCenterN || 'Show the center person (%s)').replace('%s', p.name);
        this.showCenterBtn.title = tip;
        this.showCenterBtn.setAttribute('aria-label', tip);
      }
      if (this.cfg.embed || this.cfg.demo) return;
      const list = [this.focus, ...this.recent().filter((id) => id !== this.focus)].slice(0, RECENT_MAX);
      try { localStorage.setItem(this.recentKey(), JSON.stringify(list)); } catch (e) { /* private mode */ }
      this.updateMe();
    }

    // Recently centered people, newest first: record IDs only, so names and pictures are
    // fetched fresh each time and follow the privacy settings of whoever is looking.
    recentKey() { return 'ftv-recent:' + (this.cfg.tree || ''); }
    recent() {
      try {
        const v = JSON.parse(localStorage.getItem(this.recentKey()) || '[]');
        return Array.isArray(v) ? v.filter((id) => typeof id === 'string' && /^[A-Za-z0-9_-]{1,20}$/.test(id)) : [];
      } catch (e) { return []; }
    }

    async showRecent() {
      const ids = this.recent();
      const list = this.searchList, t = this.t;
      if (!ids.length) { list.classList.remove('open'); list.innerHTML = ''; return; }
      await Promise.all(ids.filter((id) => !this.people[id]).map((id) => this.load(id, 0, 0).catch(() => {})));
      if (this.searchInput.value.trim()) return;   // they started typing meanwhile
      // Someone this visitor may not see is left out, not listed as “Private”.
      const shown = ids.filter((id) => this.people[id] && !this.people[id].private);
      list.innerHTML = '';
      if (!shown.length) { list.classList.remove('open'); return; }
      const head = el('div', 'ftv-recent-head');
      head.append(el('span', '', { text: t.recent || 'Recent' }));
      const clear = el('button', 'ftv-recent-clear', { type: 'button', text: t.clear || 'Clear' });
      clear.addEventListener('click', (e) => {
        e.stopPropagation();
        try { localStorage.removeItem(this.recentKey()); } catch (er) { /* ignore */ }
        list.innerHTML = ''; list.classList.remove('open');
        this.searchInput.focus();
      });
      head.append(clear);
      list.append(head);
      shown.forEach((id) => {
        const p = this.people[id];
        const item = el('button', 'ftv-sr', { type: 'button', role: 'option' });
        const tag = id === this.focus ? `<span class="ftv-sr-tag ftv-sr-center">${esc(t.centerTag || 'Center')}</span>`
          : id === this.cfg.me ? `<span class="ftv-sr-tag ftv-sr-me">${esc(t.me || 'Me')}</span>` : '';
        item.innerHTML = `${this.showPhotos ? `<span class="ftv-sr-photo ftv-${p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u'}">${this.avatar(p)}</span>` : ''}<span><b>${esc(p.name)}</b><small>${esc(p.lifespan || '')}${p.birth && p.birth.short ? ' · ' + esc(p.birth.short) : ''}</small></span>${tag}`;
        item.addEventListener('click', () => {
          list.classList.remove('open');
          this.root.classList.remove('ftv-searching');
          this.searchInput.blur();
          this.setFocus(id);
        });
        list.append(item);
      });
      list.classList.add('open');
    }

    // Me finds you without changing the center: the view glides to your card and it pulses.
    // When you're not on the tree, it shows how you're connected to the center person,
    // opening just the branches needed (the same as Show on tree).
    async findMe() {
      const id = this.homeId;
      if (!id) return;
      // On the timeline: your row, brought into view and lit up. Not on it: the tree shows the connection.
      if (this.isTimeline()) {
        if (this.tlReveal(id)) return;
        this.setView('tree');
      }
      if (this.pathView) this.clearRel();
      const n = this.nodeFor(id);
      if (n) {
        const r = this.vp.getBoundingClientRect(), ins = this.railInset(), k = this.view.k;
        this.animateTo(ins.l + (r.width - ins.l) / 2 - (n.x + n.w / 2) * k, ins.t + (r.height - ins.t) / 2 - (n.y + n.h / 2) * k, k);
        this.pulse(id);
        return;
      }
      await this.relate(id, this.focus);
      this.pulse(id);
    }

    pulse(id) {
      const c = this.layer.querySelector(`.ftv-card[data-id="${CSS.escape(id)}"]`);
      if (!c) return;
      c.classList.remove('ftv-pulse');
      void c.offsetWidth;   // restart the animation
      c.classList.add('ftv-pulse');
      setTimeout(() => c.classList.remove('ftv-pulse'), 2000);
    }

    // The Me button: your picture in your color, with “Me” (or “Start” for visitors).
    async updateMe() {
      if (!this.meBtn) return;
      const t = this.t, id = this.homeId;
      if (!this.people[id]) { try { await this.load(id, 0, 0); } catch (e) { /* shown without a picture */ } }
      const p = this.people[id];
      const sx = p ? (p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u') : 'u';
      const mine = !!this.cfg.me;
      const label = mine ? t.me || 'Me' : t.start || 'Start';
      const tip = p ? (mine ? t.findMe || 'Find me (%s)' : t.findStart || 'Find the tree’s starting person (%s)').replace('%s', p.name) : label;
      this.meBtn.className = 'ftv-me ftv-' + sx;
      this.meBtn.title = tip;
      this.meBtn.setAttribute('aria-label', tip);
      this.meBtn.innerHTML = `<span class="ftv-me-pic ftv-${sx}">${p ? this.avatar(p) : silhouette('')}</span><span class="ftv-me-label">${esc(label)}</span>`;
    }


    // ------------------------------------------------------------ layout
    layout() {
      setDims(this.settings.compact !== false);
      this.root.classList.toggle('ftv-detailed', this.settings.compact === false);
      this.sibExtra = new Map();   // extra room reserved for sibling groups whose children would collide
      this.sibNoKids = new Set();  // sibling groups whose children can't be shown without crossing lines

      for (let pass = 0; pass < 5; pass++) {
        this.nodes = [];
        this.links = [];
        this.buttons = [];
        this.used = new Map();
        this.ancInfo = new Map();
        this.labels = [];
        this.sibPlaced = [];

        if (this.pathView) {
          this.layoutPathView();
          return;
        }
        if (this.settings.layout !== 'family') {
          this.layoutPedigree(this.settings.layout.slice(9));
          return;
        }
        this.layoutFamily();
        if (!this.reserveSibRoom()) break;
      }
      this.addDoorways();
    }

    // Every card is a doorway: anyone whose parents or children exist but aren't on the
    // tree, and who has no other control for them, gets an arrow. Where their family
    // can't open in place (a spouse who married in, say), the arrow re-centers the tree
    // on them; the Back chip returns to where you were.
    addDoorways() {
      const P = this.people, F = this.families;
      const shown = new Set(this.nodes.filter((n) => n.type === 'person').map((n) => n.id));
      const has = (id, dirs) => this.buttons.some((b) => b.id === id && dirs.includes(b.dir));
      const done = new Set();
      for (const n of this.nodes) {
        if (n.type !== 'person' || done.has(n.id) || n.id === this.focus) continue;
        done.add(n.id);
        const p = P[n.id];
        if (!p) continue;
        // Parents are covered when they're on the tree, or when a brother or sister on the
        // tree (an ancestor whose siblings are open) has the ↑ arrow for them.
        const parentsCovered = p.famc.some((fid) => {
          const f = F[fid];
          if (!f) return false;
          if ((f.husb && shown.has(f.husb)) || (f.wife && shown.has(f.wife))) return true;
          return f.children.some((c) => c !== n.id && shown.has(c) && has(c, ['up']));
        });
        if (p.famc.length && !parentsCovered && !has(n.id, ['up', 'sibs'])) {
          this.buttons.push({ dir: 'focus', recenter: 'family', icon: 'up', id: n.id, x: n.x + n.w / 2, y: n.y - UPY });
        }
        // Children are covered when they're on the tree, or when the other parent is on the
        // tree with their own arrow for them.
        const kidsCovered = p.fams.every((fid) => {
          const f = F[fid];
          if (!f) return false;
          if (!f.children.length || f.children.some((c) => shown.has(c))) return true;
          const other = f.husb === n.id ? f.wife : f.husb;
          return !!(other && shown.has(other) && has(other, ['down', 'collapse', 'focus']));
        });
        if ((p.kids || 0) > 0 && !kidsCovered && !has(n.id, ['down', 'collapse', 'focus'])) {
          // When all of their children belong to the partner shown right beside them,
          // the chip sits between the two cards, where the couple's chip always goes.
          let x = n.x + n.w / 2, y = n.y + n.h + 16;
          const withKids = p.fams.map((fid) => F[fid]).filter((f) => f && f.children.length);
          if (withKids.length === 1 && p.fams.every((fid) => F[fid])) {
            const f = withKids[0], other = f.husb === n.id ? f.wife : f.husb;
            const o = other && this.nodes.find((m) => m.type === 'person' && m.id === other && Math.abs(m.y - n.y) < 1);
            const gap = o ? (o.x > n.x ? o.x - (n.x + n.w) : n.x - (o.x + (o.w || W))) : Infinity;
            if (o && gap >= 0 && gap <= 2 * HG + 1) { x = o.x > n.x ? n.x + n.w + gap / 2 : o.x + (o.w || W) + gap / 2; y = n.y + n.h + 10; }
          }
          this.buttons.push({ dir: 'focus', recenter: 'children', chip: true, count: p.kids, id: n.id, x, y });
        }
      }
    }

    // After placing everything: if the children (cousins) of an opened
    // sibling group land on someone in the rows below, reserve that much
    // extra room beside the ancestor and lay the tree out again.
    reserveSibRoom() {
      let changed = false;
      const rowOf = (n) => Math.round(n.y / ROW);
      for (const g of this.sibPlaced) {
        const mine = new Set(g.nodes);
        let need = 0;
        for (const a of g.nodes) {
          if (rowOf(a) <= g.row) continue;
          for (const b of this.nodes) {
            if (mine.has(b) || rowOf(b) !== rowOf(a)) continue;
            const aw = a.w || W, bw = b.w || W;
            if (a.x < b.x + bw + SG && a.x + aw + SG > b.x) {
              need = Math.max(need, g.side === 'left' ? a.x + aw + SG - b.x : b.x + bw + SG - a.x);
            }
          }
        }
        if (need > 0.5) {
          this.sibExtra.set(g.id, (this.sibExtra.get(g.id) || 0) + Math.ceil(need));
          changed = true;
          continue;
        }
        // Children lines that would cross another family's lines: show this group without them.
        if (!this.sibNoKids.has(g.id) && g.links.some((d) => /V/.test(d)) && this.crosses(g.links, this.links)) {
          this.sibNoKids.add(g.id);
          changed = true;
        }
      }
      return changed;
    }

    // Do any vertical/horizontal stretches of lines in `mine` cross lines
    // in `all` (other than themselves), away from their ends?
    crosses(mine, all) {
      const segs = (d) => {
        const out = [];
        const t = d.match(/[MHV]?-?[\d.]+(?:,-?[\d.]+)?/g) || [];
        let x = 0, y = 0;
        t.forEach((tok) => {
          const c = tok[0];
          if (c === 'M') { [x, y] = tok.slice(1).split(',').map(Number); return; }
          const v = Number(tok.slice(1));
          if (c === 'H') { out.push({ h: true, y, a: Math.min(x, v), b: Math.max(x, v) }); x = v; }
          if (c === 'V') { out.push({ h: false, x, a: Math.min(y, v), b: Math.max(y, v) }); y = v; }
        });
        return out;
      };
      const set = new Set(mine);
      const others = all.filter((d) => !set.has(d)).flatMap(segs);
      const own = mine.flatMap(segs);
      const e = 1;
      for (const p of own) {
        for (const q of others) {
          if (p.h === q.h) continue;
          const H = p.h ? p : q, V = p.h ? q : p;
          // A crossing, or one line ending on the middle of another family's line.
          const vInside = V.x > H.a + e && V.x < H.b - e, vTouch = V.x >= H.a - e && V.x <= H.b + e;
          const hInside = H.y > V.a + e && H.y < V.b - e, hTouch = H.y >= V.a - e && H.y <= V.b + e;
          if ((vInside && hTouch) || (vTouch && hInside)) return true;
        }
      }
      return false;
    }

    layoutFamily() {
      const P = this.people, F = this.families, s = this.settings;
      const focus = P[this.focus];
      const parentFam = this.parentFamOf(focus);

      // Row 0: the focus person with brothers and sisters.
      // The ⚙ Siblings setting decides whether they start shown; the people button
      // beside the center person shows or hides them for this person alone.
      const showSibs = this.focusSibs != null ? this.focusSibs : s.siblings;
      let rowIds = [this.focus];
      if (parentFam && showSibs) rowIds = parentFam.children.filter((c) => P[c]);
      // Opened only for a relationship path: just the one brother or sister on it.
      const pathSib = this.pathSibs.get(this.focus);
      if (pathSib && showSibs) rowIds = rowIds.filter((c) => c === this.focus || c === pathSib);
      if (!rowIds.includes(this.focus)) rowIds = [this.focus];

      const units = rowIds.map((id) => this.unit(id, id === this.focus ? s.down : 0));
      const rowW = units.reduce((a, u) => a + u.w, 0) + SG * (units.length - 1);

      // Center the row so the focus person sits under x = 0 where possible.
      let left = -rowW / 2;
      const fi = rowIds.indexOf(this.focus);
      let offset = 0;
      for (let i = 0; i < fi; i++) offset += units[i].w + SG;
      const focusCenter = offset + units[fi].selfX;
      left = -focusCenter;

      const selfCenters = [];
      units.forEach((u) => { this.placeUnit(u, left, 0); selfCenters.push(left + u.selfX); left += u.w + SG; });

      const nSibs = parentFam ? parentFam.children.filter((c) => c !== this.focus).length : 0;
      if (nSibs > 0) {
        // Partly open (a path showed one of them): the button offers the rest, with how many.
        const partial = rowIds.length > 1 && rowIds.length - 1 < nSibs;
        const open = rowIds.length > 1 && !partial;
        // The center person's card is centered on x = 0. The button always sits just above
        // the card's top-left corner, clear of a spouse on either side, so it never moves.
        this.buttons.push({ dir: 'sibs', focusRow: true, id: this.focus, open, count: partial ? nSibs - (rowIds.length - 1) : nSibs, partial, x: -W / 2 + 14, y: -16 });
      }

      // Above row 0: the parents and their ancestors.
      const block = this.ancestorBlock(this.focus, s.up);
      if (block) {
        // Put the parents' junction above the middle of the children.
        const bx = (Math.min(...selfCenters) + Math.max(...selfCenters)) / 2;
        this.placeAncestors(block, bx, -1, selfCenters, true);
        if (block.fam && selfCenters.length > 1) rowIds.forEach((rid, i) => this.adoptLabel(rid, block.fam, selfCenters[i], -VG / 4));
      } else {
        this.upButton(this.focus, 0, 0);
      }
    }

    key(id) {
      const n = (this.used.get(id) || 0) + 1;
      this.used.set(id, n);
      return n === 1 ? id : id + '~' + n;
    }

    // The family shown for a person (the one chosen with the "swap" badge).
    famFor(id) {
      const p = this.people[id];
      const fams = p.fams.filter((f) => this.families[f]);
      if (!fams.length) return null;
      const sel = this.selFam.get(id);
      if (fams.includes(sel)) return this.families[sel];
      // Otherwise the earliest marriage by date; undated ones keep the record's order.
      const yr = (f) => { const m = this.families[f].marriage; const y = m && parseInt(m.year, 10); return Number.isFinite(y) ? y : Infinity; };
      return this.families[fams.slice().sort((a, b) => yr(a) - yr(b) || fams.indexOf(a) - fams.indexOf(b))[0]];
    }

    // The parents shown for a person: the set chosen with the parents
    // badge, else the birth parents, else the first family.
    parentFamOf(p) {
      if (!p || !p.famc.length) return null;
      const F = this.families;
      const sel = this.selParents.get(p.id);
      if (sel && p.famc.includes(sel) && F[sel]) return F[sel];
      if (p.birthFam && F[p.birthFam]) return F[p.birthFam];
      const first = p.famc.find((f) => F[f]);
      return first ? F[first] : null;
    }

    unit(id, depth, focusOnly) {
      const P = this.people;
      const p = P[id];
      if (this.expandedDown.has(id) && !focusOnly) depth = Math.max(depth, 2);
      // A relationship path runs down through one child: show just that child.
      const pathKid = !focusOnly && !this.expandedDown.has(id) && depth <= 0 ? this.pathKids.get(id) : null;
      if (pathKid) depth = 1;
      if (this.collapsedDown.has(id) || focusOnly) depth = 0;

      const mode = this.spouseModeFor(id);
      if (mode === 'all' && p.fams.filter((f) => this.families[f]).length > 1) return this.multiUnit(id, depth, depth > 0 ? pathKid : null);

      const fam = this.famFor(id);
      const spouseId = fam ? (fam.husb === id ? fam.wife : fam.husb) : null;
      // “Hidden”: no spouse card (their children still hang from this person).
      const spouse = mode !== 'none' && spouseId && P[spouseId] ? spouseId : null;
      // With spouses hidden, the line of descent includes the children of every
      // marriage, each remembering which family it belongs to.
      const famsShown = mode === 'none' && !spouse ? p.fams.map((f) => this.families[f]).filter(Boolean) : fam ? [fam] : [];
      const kidFam = {};
      const kidsIds = [];
      if (depth > 0) famsShown.forEach((f) => f.children.filter((c) => P[c] && !(c in kidFam) && (!pathKid || c === pathKid)).forEach((c) => { kidFam[c] = f; kidsIds.push(c); }));
      const kids = kidsIds.map((c) => this.unit(c, depth - 1));
      const allKids = famsShown.reduce((a, f) => a + f.children.length, 0);
      const more = pathKid && this.collapsedDown.has(id) === false ? Math.max(0, allKids - kids.length) : 0;

      const cardsW = spouse ? 2 * W + 2 * HG : W;
      const kidsW = kids.length ? kids.reduce((a, k) => a + k.w, 0) + SG * (kids.length - 1) : 0;
      const w = Math.max(cardsW, kidsW);
      const cx = w / 2;
      const selfIsLeft = spouse ? (fam.husb === id || (fam.wife !== id && p.sex !== 'F')) : true;
      const selfX = spouse ? (selfIsLeft ? cx - HG - W / 2 : cx + HG + W / 2) : cx;

      const hasMore = p.fams.length > 0 && (depth <= 0 || more > 0 || p.fams.some((f) => !this.families[f]) || famsShown.some((f) => f.children.some((c) => !P[c])));
      const canCollapse = kids.length > 0;
      const kidCount = mode === 'none' && !spouse && p.fams.length > 1 ? (p.kids != null ? p.kids : famsShown.reduce((a, f) => a + f.children.length, 0)) : null;

      return { id, fam, spouse, kids, kidFam, kidCount, more, w, cx, selfX, selfIsLeft, kidsW, hasMore, canCollapse, nFams: spouseCount(p), spMode: mode };
    }

    // A person shown with all their spouses: the first spouse on the left,
    // the others on the right, and each marriage's children below it.
    multiUnit(id, depth, pathKid) {
      const P = this.people, F = this.families, p = P[id];
      const groups = p.fams.filter((f) => F[f]).map((fid) => {
        const fam = F[fid];
        const sid = fam.husb === id ? fam.wife : fam.husb;
        // A relationship path through one child: only that marriage's child, the rest folded.
        // A marriage folded on its own chip shows no children, whatever the others do.
        const folded = this.collapsedFams.has(fid);
        const kids = depth > 0 && !folded ? fam.children.filter((c) => P[c] && (!pathKid || c === pathKid)).map((c) => this.unit(c, depth - 1)) : [];
        return { fam, folded, spouse: sid && P[sid] ? sid : null, kids, more: pathKid && !folded ? fam.children.length - kids.length : 0, kidsW: kids.length ? kids.reduce((a, k) => a + k.w, 0) + SG * (kids.length - 1) : 0 };
      });
      const withSpouse = groups.filter((g) => g.spouse);
      const order = [];
      if (withSpouse.length) order.push(withSpouse[0].spouse);
      order.push(id);
      withSpouse.slice(1).forEach((g) => { if (!order.includes(g.spouse)) order.push(g.spouse); });
      groups.forEach((g, i) => { g.idx = (g.spouse ? order.indexOf(g.spouse) : order.indexOf(id)) + i / 100; });
      groups.sort((a, b) => a.idx - b.idx);

      const pi = order.indexOf(id);
      const cardsW = order.length * W + (order.length - 1) * 2 * HG;
      const withKids = groups.filter((g) => g.kids.length);
      const kidsTotal = withKids.length ? withKids.reduce((a, g) => a + g.kidsW, 0) + SG * (withKids.length - 1) : 0;
      const w = Math.max(cardsW, kidsTotal);
      const selfX = (w - cardsW) / 2 + pi * (W + 2 * HG) + W / 2;
      const hasMore = depth <= 0 || !!pathKid || p.fams.some((f) => !F[f]) || groups.some((g) => g.folded || g.fam.children.some((c) => !P[c]));
      return { multi: true, id, order, pi, groups, w, cx: w / 2, selfX, cardsW, kidsTotal, hasMore, canCollapse: withKids.length > 0, nFams: spouseCount(p) };
    }

    placeMulti(u, left, row) {
      const y = rowY(row);
      const c0 = left + (u.w - u.cardsW) / 2;
      const xs = u.order.map((_, i) => c0 + i * (W + 2 * HG));
      u.order.forEach((cid, i) => this.addCard(cid, xs[i], y, { fams: cid === u.id ? u.nFams : 0, owner: u.id, spMode: cid === u.id ? 'all' : '' }));
      const px = xs[u.pi] + W / 2;

      let kl = left + (u.w - u.kidsTotal) / 2;
      const drops = [];   // each marriage with children: where its line starts, and its children
      u.groups.forEach((g) => {
        let ax = px, ay = y + H;
        if (g.spouse) {
          const si = u.order.indexOf(g.spouse);
          if (Math.abs(si - u.pi) === 1) {
            ax = xs[Math.min(si, u.pi)] + W + HG;
            ay = y + H / 2;
            this.links.push(`M${ax - HG},${ay}H${ax + HG}`);
            if (!this.familyChip(u, g, ax, y + H + 10)) this.marriageLabel(g.fam, ax, y + H + 10);
          } else {
            // Not next to each other: join them with a bracket under the cards.
            const sx = xs[si] + W / 2, by = y + H + 10;
            this.links.push(`M${px},${y + H}V${by}H${sx}V${y + H}`);
            ax = (px + sx) / 2;
            ay = by;
            if (!this.familyChip(u, g, ax, by)) this.marriageLabel(g.fam, ax, by);
          }
        } else {
          // Children with no other parent recorded: the chip sits under the person.
          this.familyChip(u, g, px, y + H + 16);
        }
        if (g.kids.length) {
          const ks = g.kids.map((k) => { const at = { k, left: kl, x: kl + k.selfX }; kl += k.w + SG; return at; });
          drops.push({ g, ax, ay, ks });
        }
      });
      // Each marriage's children hang from their own horizontal line. With several marriages
      // those lines run side by side, so each gets its own height, in the order that crosses
      // the fewest of the other families' lines.
      const n = drops.length;
      const step = n > 1 ? Math.min(10, 18 / (n - 1)) : 0;
      const level = multiLevels(drops);
      drops.forEach((d, i) => {
        const midY = y + H + VG / 2 - step * (n - 1) / 2 + level[i] * step;
        d.ks.forEach(({ k, left: kLeft, x }) => {
          this.links.push(`M${d.ax},${d.ay}V${midY}H${x}V${y + ROW}`);
          this.adoptLabel(k.id, d.g.fam, x, y + ROW - VG / 4);
          this.placeUnit(k, kLeft, row + 1);
        });
      });
    }

    // With several spouses on screen, each marriage carries its own chip, so the
    // count and the arrow always say whose children they are.
    familyChip(u, g, x, y) {
      const n = g.fam.children.length;
      if (!n) return false;
      const shown = g.kids.length > 0;
      if (g.more && shown) {
        const year = g.fam.marriage && g.fam.marriage.year ? g.fam.marriage.year : '';
        this.buttons.push({ dir: 'down', chip: true, id: u.id, fam: g.fam.id, x, y, year, married: !!(g.fam.married && g.spouse), count: g.more, more: true, couple: !!g.spouse });
        return true;
      }
      if (!shown && !g.folded && !u.hasMore) return false;
      const year = g.fam.marriage && g.fam.marriage.year ? g.fam.marriage.year : '';
      this.buttons.push({ dir: shown ? 'collapse' : 'down', chip: true, id: u.id, fam: g.fam.id, x, y, year, married: !!(g.fam.married && g.spouse), count: n, couple: !!g.spouse });
      return true;
    }

    placeUnit(u, left, row) {
      if (u.multi) { this.placeMulti(u, left, row); return; }
      const y = rowY(row);
      const cx = left + u.cx;
      if (u.spouse) {
        const lId = u.selfIsLeft ? u.id : u.spouse;
        const rId = u.selfIsLeft ? u.spouse : u.id;
        this.addCard(lId, cx - HG - W, y, { fams: lId === u.id ? u.nFams : 0, owner: u.id, spMode: lId === u.id ? u.spMode : '' });
        this.addCard(rId, cx + HG, y, { fams: rId === u.id ? u.nFams : 0, owner: u.id, spMode: rId === u.id ? u.spMode : '' });
        this.links.push(`M${cx - HG},${y + H / 2}H${cx + HG}`);
        if (!this.childChip(u, cx, y + H + 10, u.fam)) this.marriageLabel(u.fam, cx, y + H + 10);
      } else {
        this.addCard(u.id, cx - W / 2, y, { fams: u.nFams, owner: u.id, spMode: u.spMode });
      }

      const startY = u.spouse ? y + H / 2 : y + H;
      if (u.kids.length) {
        const midY = y + H + VG / 2;
        let kl = left + (u.w - u.kidsW) / 2;
        u.kids.forEach((k) => {
          const kx = kl + k.selfX;
          this.links.push(`M${cx},${startY}V${midY}H${kx}V${y + ROW}`);
          this.adoptLabel(k.id, (u.kidFam && u.kidFam[k.id]) || u.fam, kx, y + ROW - VG / 4);
          this.placeUnit(k, kl, row + 1);
          kl += k.w + SG;
        });
      }
      if (!u.spouse) this.childChip(u, cx, y + H + 16, null);
    }

    // The control that shows or hides a couple's children lives in the couple's
    // marriage chip (year · count ▾), so it can't be mistaken for part of another
    // family's line. With no spouse on screen it sits just under the card.
    // Returns true when a chip was placed.
    childChip(u, x, y, fam) {
      if (!(u.hasMore || u.canCollapse)) return false;
      const p = this.people[u.id];
      const dir = u.focusOnly ? 'focus' : u.canCollapse && !u.hasMore ? 'collapse' : 'down';
      // Opened only for a relationship path: the chip offers the brothers and sisters left out (+2).
      const count = u.more ? u.more : u.kidCount != null ? u.kidCount : fam && this.families[fam.id] ? fam.children.length : (p && p.kids) || 0;
      if (dir !== 'collapse' && count === 0) return false;
      const year = fam && fam.marriage && fam.marriage.year ? fam.marriage.year : '';
      this.buttons.push({ dir, chip: true, id: u.id, x, y, year, married: !!(fam && fam.married && u.spouse), count, more: !!u.more, couple: !!u.spouse });
      return true;
    }

    // Ancestors: each couple sits at the "junction" between the father's
    // branch (on the left) and the mother's branch (on the right).
    ancestorBlock(id, gens) {
      const p = this.people[id];
      if (!p) return null;
      if (gens <= 0) {
        if (this.expandedUp.has(id)) gens = 3;
        else if (this.pathUp.has(id)) gens = 1;   // just their parents, for a relationship path
        else return null;
      }
      const fam = this.parentFamOf(p);
      const ghosts = this.cfg.canEdit && p.canEdit;

      if (!fam) {
        if (p.famc.length) return null;               // exists, not loaded yet
        if (!ghosts) return null;
        return { child: id, fam: null, f: null, m: null, ghostF: true, ghostM: true, bxF: -(HG + W / 2), bxM: HG + W / 2, l: HG + W, r: HG + W };
      }

      const f = fam.husb && this.people[fam.husb] ? fam.husb : null;
      const m = fam.wife && this.people[fam.wife] ? fam.wife : null;
      const lb = f ? this.ancestorBlock(f, gens - 1) : null;
      const rb = m ? this.ancestorBlock(m, gens - 1) : null;

      const cF = -(HG + W / 2), cM = HG + W / 2;
      const bxF = lb ? Math.min(cF, -SG / 2 - lb.r) : cF;
      const bxM = rb ? Math.max(cM, SG / 2 + rb.l) : cM;
      // Brothers and sisters that have been opened sit right beside the
      // ancestor (father's on the left, mother's on the right), and the
      // block grows so the rest of the tree moves out of their way.
      const sibF = f ? this.sibGroup(f, 'left') : null;
      const sibM = m ? this.sibGroup(m, 'right') : null;
      const l = Math.max(HG + W, lb ? lb.l - bxF : 0, sibF ? HG + W + SG + sibF.extra + sibF.w : 0);
      const r = Math.max(HG + W, rb ? bxM + rb.r : 0, sibM ? HG + W + SG + sibM.extra + sibM.w : 0);

      return { child: id, fam, f, m, ghostF: !f && ghosts, ghostM: !m && ghosts, lb, rb, bxF, bxM, l, r, gens, sibF, sibM };
    }

    placeAncestors(b, bx, row, childXs, top) {
      const y = rowY(row);
      const fx = bx - HG - W, mx = bx + HG;
      const child = this.people[b.child];

      if (b.f) this.addCard(b.f, fx, y, { fams: spouseCount(this.people[b.f]), anc: true });
      else if (b.ghostF) this.addGhost(b.child, 'M', fx, y, child.addFather);
      if (b.m) this.addCard(b.m, mx, y, { fams: spouseCount(this.people[b.m]), anc: true });
      else if (b.ghostM) this.addGhost(b.child, 'F', mx, y, child.addMother);

      const hasF = b.f || b.ghostF, hasM = b.m || b.ghostM;
      let sx = bx, sy = y + H / 2;
      if (hasF && hasM) this.links.push(`M${bx - HG},${sy}H${bx + HG}`);
      if (b.fam && hasF && hasM) this.marriageLabel(b.fam, bx, y + H + 10);
      if (b.fam && childXs.length === 1) this.adoptLabel(b.child, b.fam, childXs[0], y + ROW - VG / 4);
      else if (hasF) { sx = fx + W / 2; sy = y + H; }
      else if (hasM) { sx = mx + W / 2; sy = y + H; }

      // Remember where things are, for the “brothers and sisters” buttons.
      const info = this.ancInfo.get(b.child);
      if (info && (hasF || hasM)) info.junction = { x: sx, y: sy };
      if (b.f) { this.ancInfo.set(b.f, { x: fx, y, row, side: 'left' }); this.sibButton(b.f, fx, y, 'left'); }
      if (b.m) { this.ancInfo.set(b.m, { x: mx, y, row, side: 'right' }); this.sibButton(b.m, mx, y, 'right'); }
      // Siblings hang from the same point as the ancestor's own line from their parents.
      // The group stays beside the ancestor; any extra room reserved for it
      // widens the branch, which moves the branch (and the group) clear of
      // whatever its children would otherwise land on.
      // Your own parents' row has no branch below it to widen, so there the
      // group itself moves out by the reserved room.
      const outF = top && b.sibF ? b.sibF.extra : 0, outM = top && b.sibM ? b.sibM.extra : 0;
      if (b.sibF) this.placeSibGroup(b.sibF, fx - SG - outF - b.sibF.w, row, b.lb ? this.blockJunction(b.lb, bx + b.bxF, row - 1) : { x: fx + W / 2, y });
      if (b.sibM) this.placeSibGroup(b.sibM, mx + W + SG + outM, row, b.rb ? this.blockJunction(b.rb, bx + b.bxM, row - 1) : { x: mx + W / 2, y });

      if (hasF || hasM) {
        const midY = y + H + VG / 2;
        childXs.forEach((cx) => this.links.push(`M${sx},${sy}V${midY}H${cx}V${y + ROW}`));
      }

      if (b.f) {
        if (b.lb) this.placeAncestors(b.lb, bx + b.bxF, row - 1, [fx + W / 2]);
        else this.upButton(b.f, fx + W / 2, y);
      }
      if (b.m) {
        if (b.rb) this.placeAncestors(b.rb, bx + b.bxM, row - 1, [mx + W / 2]);
        else this.upButton(b.m, mx + W / 2, y);
      }
    }

    // Small button just above the outer top corner of an ancestor's card that shows or
    // hides their brothers and sisters.
    sibButton(id, x, y, side) {
      const p = this.people[id];
      if (!p || !p.famc.length) return;
      const fam = this.parentFamOf(p);
      const n = fam ? fam.children.filter((c) => c !== id).length : typeof p.sibs === 'number' ? p.sibs : -1;
      if (n === 0) return;
      // Partly open (a path showed one of them): the button offers the rest, with how many.
      const partial = this.expandedSibs.has(id) && this.pathSibs.has(id) && n > 1;
      const open = this.expandedSibs.has(id) && !partial;
      this.buttons.push({ dir: 'sibs', id, open, partial, count: partial ? n - 1 : n, x: side === 'left' ? x + 14 : x + W - 14, y: y - 16 });
    }

    // An ancestor's opened brothers and sisters, nearest one next to them.
    sibGroup(id, side) {
      if (!this.expandedSibs.has(id)) return null;
      const fam = this.parentFamOf(this.people[id]);
      if (!fam) return null;
      // Opened only for a relationship path: just the one brother or sister on it.
      const pathSib = this.pathSibs.get(id);
      const sibs = fam.children.filter((c) => c !== id && this.people[c] && (!pathSib || c === pathSib));
      if (!sibs.length) return null;
      // Where their children would cross other lines, show the siblings
      // without them; their arrow re-centers the tree on them instead.
      const focusOnly = this.sibNoKids.has(id);
      const units = sibs.map((c) => { const u = this.unit(c, 0, focusOnly); if (focusOnly && this.people[c].fams.length) { u.focusOnly = true; u.hasMore = true; u.canCollapse = false; } return u; });
      // Kept in birth order, left to right, on either side.
      const w = units.reduce((a, u) => a + u.w, 0) + SG * (units.length - 1);
      return { id, units, w, side, extra: this.sibExtra.get(id) || 0 };
    }

    // Place a sibling group starting at x = left, joined to the line that
    // comes down to the ancestor from their parents (at x = anchorX).
    placeSibGroup(g, left, row, from) {
      const y = rowY(row);
      const first = this.nodes.length;
      const own = [];
      let l = left;
      g.units.forEach((u) => {
        const a = this.links.length;
        this.placeUnit(u, l, row);
        for (let i = a; i < this.links.length; i++) own.push(this.links[i]);
        this.links.push(`M${from.x},${from.y}V${y - VG / 2}H${l + u.selfX}V${y}`);
        l += u.w + SG;
      });
      this.sibPlaced.push({ id: g.id, side: g.side, row, nodes: this.nodes.slice(first), links: own });
    }

    // Where the line down from a parents' block starts (as in placeAncestors).
    blockJunction(b, bx, row) {
      const y = rowY(row);
      const hasF = b.f || b.ghostF, hasM = b.m || b.ghostM;
      if (hasF && hasM) return { x: bx, y: y + H / 2 };
      if (hasF) return { x: bx - HG - W / 2, y: y + H };
      return { x: bx + HG + W / 2, y: y + H };
    }

    // Per row: the leftmost and rightmost card edges (or every card's span).
    extents(nodes, all) {
      const m = new Map();
      for (const n of nodes) {
        const r = Math.round(n.y / ROW);
        if (all) { if (!m.has(r)) m.set(r, []); m.get(r).push([n.x, n.x + (n.w || W)]); continue; }
        const e = m.get(r);
        if (!e) m.set(r, [n.x, n.x + (n.w || W)]);
        else { e[0] = Math.min(e[0], n.x); e[1] = Math.max(e[1], n.x + (n.w || W)); }
      }
      return m;
    }

    upButton(id, x, y) {
      const p = this.people[id];
      if (p && p.famc.length) this.buttons.push({ dir: 'up', id, x, y: y - UPY });
    }

    // Small labels on the lines: marriage year (⚭ 1958) and adoptive/foster parents.
    // The rings mean a marriage is recorded: with its year when known, alone when not.
    // A couple with no marriage recorded gets no rings.
    marrText(fam) {
      if (!fam) return '';
      if (fam.marriage && fam.marriage.year) return '⚭ ' + fam.marriage.year;
      return fam.married ? '⚭' : '';
    }

    marriageLabel(fam, x, y) {
      const text = this.marrText(fam);
      if (text) this.labels.push({ x, y, text, kind: 'marr' });
    }
    linkType(childId, fam) {
      const p = this.people[childId];
      const lt = p && fam && p.famcType ? p.famcType[fam.id] : null;
      return lt && lt.type && lt.type !== 'BIRTH' ? lt.label : '';
    }
    adoptLabel(childId, fam, x, y) {
      const text = this.linkType(childId, fam);
      if (text) this.labels.push({ x, y, text, kind: 'adopt' });
    }

    addCard(id, x, y, extra) {
      this.nodes.push(Object.assign({ key: this.key(id), id, x, y, w: W, h: H, type: 'person' }, extra));
    }

    addGhost(childId, sex, x, y, url, wide) {
      this.nodes.push({ key: 'ghost-' + childId + '-' + sex, type: 'ghost', id: childId, sex, x, y, url, wide: !!wide, w: wide ? PW : W, h: wide ? PH : H });
    }

    // Pedigree: the focus person and their direct ancestors, pointing
    // right, left, up or down (like the webtrees pedigree chart).
    layoutPedigree(dir) {
      const P = this.people, F = this.families;
      const horiz = dir === 'right' || dir === 'left';
      const cw = horiz ? PW : W, ch = horiz ? PH : H;
      const breadth = horiz ? ch : cw;
      const bGap = horiz ? 16 : SG;
      const dGap = horiz ? 60 : VG;
      const step = breadth + bGap;
      let slot = 0;

      // (generation, position across) → top-left corner on the stage
      const at = (g, pos) => {
        switch (dir) {
          case 'right': return { x: g * (cw + dGap), y: pos };
          case 'left': return { x: -g * (cw + dGap), y: pos };
          case 'up': return { x: pos, y: -g * (ch + dGap) };
          default: return { x: pos, y: g * (ch + dGap) };
        }
      };
      // Elbow line from a child to one of its parents.
      const link = (c, p) => {
        switch (dir) {
          case 'right': { const m = c.x + cw + dGap / 2; return `M${c.x + cw},${c.y + ch / 2}H${m}V${p.y + ch / 2}H${p.x}`; }
          case 'left': { const m = c.x - dGap / 2; return `M${c.x},${c.y + ch / 2}H${m}V${p.y + ch / 2}H${p.x + cw}`; }
          case 'up': { const m = c.y - dGap / 2; return `M${c.x + cw / 2},${c.y}V${m}H${p.x + cw / 2}V${p.y + ch}`; }
          default: { const m = c.y + ch + dGap / 2; return `M${c.x + cw / 2},${c.y + ch}V${m}H${p.x + cw / 2}V${p.y}`; }
        }
      };
      // Where the “more ancestors” button goes, beyond a card.
      const more = (c) => {
        switch (dir) {
          case 'right': return { x: c.x + cw + UPY, y: c.y + ch / 2 };
          case 'left': return { x: c.x - UPY, y: c.y + ch / 2 };
          case 'up': return { x: c.x + cw / 2, y: c.y - UPY };
          default: return { x: c.x + cw / 2, y: c.y + ch + UPY };
        }
      };

      const pending = [];  // nodes and links, made once all positions are known

      const place = (id, g, gens) => {
        const p = P[id];
        if (gens <= 0 && this.expandedUp.has(id)) gens = 3;
        const fam = gens > 0 ? this.parentFamOf(p) : null;
        const ghosts = gens > 0 && !p.famc.length && this.cfg.canEdit && p.canEdit;

        let fp = null, mp = null;
        const parents = [];
        if (fam) {
          if (fam.husb && P[fam.husb]) { fp = place(fam.husb, g + 1, gens - 1); parents.push(fp); }
          if (fam.wife && P[fam.wife]) { mp = place(fam.wife, g + 1, gens - 1); parents.push(mp); }
        }
        if (ghosts || (fam && this.cfg.canEdit && p.canEdit)) {
          if (fp === null && (ghosts || !fam.husb)) { fp = slot++ * step; pending.push({ ghost: 'M', child: id, g: g + 1, pos: fp }); parents.push(fp); }
          if (mp === null && (ghosts || !fam.wife)) { mp = slot++ * step; pending.push({ ghost: 'F', child: id, g: g + 1, pos: mp }); parents.push(mp); }
        }

        const pos = parents.length ? (Math.min(...parents) + Math.max(...parents)) / 2 : slot++ * step;
        pending.push({ id, g, pos, parents, fam, more: !parents.length && p.famc.length > 0 });
        return pos;
      };
      place(this.focus, 0, this.settings.up);

      for (const it of pending) {
        const c = at(it.g, it.pos);
        if (it.ghost) {
          const child = P[it.child];
          this.addGhost(it.child, it.ghost, c.x, c.y, it.ghost === 'M' ? child.addFather : child.addMother, horiz);
          continue;
        }
        this.addCard(it.id, c.x, c.y, { w: cw, h: ch, wide: horiz, fams: it.id === this.focus ? 0 : spouseCount(P[it.id]), anc: true });
        it.parents.forEach((pp) => this.links.push(link(c, at(it.g + 1, pp))));
        if (it.fam && it.parents.length) {
          // One label where the child's line meets the parents' line.
          const j = dir === 'right' ? { x: c.x + cw + dGap / 2, y: c.y + ch / 2 } : dir === 'left' ? { x: c.x - dGap / 2, y: c.y + ch / 2 }
            : dir === 'up' ? { x: c.x + cw / 2, y: c.y - dGap / 2 } : { x: c.x + cw / 2, y: c.y + ch + dGap / 2 };
          const parts = [this.linkType(it.id, it.fam), this.marrText(it.fam)].filter(Boolean);
          if (parts.length) this.labels.push({ x: j.x, y: j.y, text: parts.join(' · '), kind: this.linkType(it.id, it.fam) ? 'adopt' : 'marr' });
        }
        if (it.more) { const b = more(c); this.buttons.push({ dir: 'up', icon: dir, id: it.id, x: b.x, y: b.y }); }
      }
    }

    // ------------------------------------------------------------ render
    render(animate) {
      const seen = new Set();
      this.layer.classList.toggle('ftv-anim', !!animate);

      for (const n of this.nodes) {
        seen.add(n.key);
        let c = this.cards.get(n.key);
        const sig = this.signature(n);
        if (!c) {
          c = this.makeCard(n);
          c.style.transform = `translate(${n.x}px,${n.y}px)`;
          c.classList.add('ftv-enter');
          this.layer.append(c);
          this.cards.set(n.key, c);
          requestAnimationFrame(() => requestAnimationFrame(() => c.classList.remove('ftv-enter')));
        } else if (c._sig !== sig) {
          const fresh = this.makeCard(n);
          fresh.style.transform = c.style.transform;
          c.replaceWith(fresh);
          this.cards.set(n.key, fresh);
          c = fresh;
        }
        c._sig = sig;
        c.style.transform = `translate(${n.x}px,${n.y}px)`;
      }
      for (const [k, c] of this.cards) {
        if (!seen.has(k)) {
          this.cards.delete(k);
          c.classList.add('ftv-leave');
          setTimeout(() => c.remove(), 350);
        }
      }

      // Expand / collapse buttons
      this.layer.querySelectorAll('.ftv-more, .ftv-sibs, .ftv-label').forEach((b) => b.remove());
      for (const lb of this.labels) {
        // The ⚭ in a label is drawn as the same gold rings as the spouse badge.
        const e = el('div', 'ftv-label ftv-label-' + lb.kind, { html: esc(lb.text).replace(/⚭ ?/g, RINGS) });
        e.style.transform = `translate(${lb.x}px,${lb.y}px) translate(-50%,-50%)`;
        if (animate) e.classList.add('ftv-late');
        this.layer.append(e);
      }
      for (const b of this.buttons) {
        if (b.dir === 'sibs') {
          const lbl = b.open ? (this.t.hideSiblings || 'Hide brothers and sisters') : (this.t.showSiblings || 'Show brothers and sisters');
          const e = el('button', 'ftv-sibs' + (b.open ? ' open' : ''), { type: 'button', title: lbl, 'aria-label': lbl, html: ICON.people + (b.open ? '<b>−</b>' : b.count > 0 ? '<b>' + b.count + '</b>' : '') });
          e.style.transform = `translate(${b.x}px,${b.y}px) translate(-50%,-50%)`;
          e.addEventListener('click', (ev) => { ev.stopPropagation(); this.expand(b); });
          if (animate) e.classList.add('ftv-late');
          this.layer.append(e);
          continue;
        }
        if (b.chip) { this.layer.append(this.chipEl(b, animate)); continue; }
        const who = this.people[b.id] ? this.people[b.id].name : '';
        const label = b.recenter === 'family' ? (this.t.showFamilyOf || 'Show %s’s parents and family').replace('%s', who)
          : b.recenter === 'children' ? (this.t.showChildrenOf || 'Show %s’s children').replace('%s', who)
          : b.dir === 'up' ? this.t.moreUp : b.dir === 'down' ? this.t.moreDown : b.dir === 'focus' ? (this.t.center || 'Center the tree here') : this.t.close;
        const e = el('button', 'ftv-more ftv-more-' + b.dir + (b.recenter ? ' ftv-more-recenter' : ''), { type: 'button', title: label || '', 'aria-label': label || '', html: b.icon ? ICON[b.icon] : b.dir === 'up' ? ICON.up : b.dir === 'down' ? ICON.down : ICON.minus });
        e.style.transform = `translate(${b.x - 14}px,${b.y - 14}px)`;
        e.addEventListener('click', (ev) => { ev.stopPropagation(); this.expand(b); });
        if (animate) { e.classList.add('ftv-late'); }
        this.layer.append(e);
      }

      this.drawGenerations(animate);
      this.placeRail();  // a redraw without a camera move (Research gaps on or off) still needs the labels placed

      // Lines
      const d = this.links.join('');
      if (animate) {
        this.svg.classList.add('ftv-fade');
        clearTimeout(this._lineT);
        this._lineT = setTimeout(() => { this.setPath(d); this.svg.classList.remove('ftv-fade'); }, 380);
      } else {
        this.setPath(d);
      }
      this.drawRelPath();
    }

    chipEl(b, animate) {
      const t = this.t, open = b.dir === 'collapse';
      const who = this.people[b.id] ? this.people[b.id].name : '';
      const n = b.count;
      const kidsTxt = b.more ? '+' + n : n === 1 ? (t.oneChild || '1 child') : (t.nChildren || '%s children').replace('%s', n);
      const label = b.more ? (n === 1 ? t.showOtherChild || 'Show the other child' : (t.showOtherChildren || 'Show the other %s children').replace('%s', n)) : open ? (b.couple ? (t.hideTheirChildren || 'Hide their children') : (t.hideChildrenOf || 'Hide %s’s children').replace('%s', who))
        : b.couple ? (n === 1 ? (t.showTheirChild || 'Show their child') : (t.showTheirChildren || 'Show their %s children').replace('%s', n))
          : (t.showChildrenOf || 'Show %s’s children').replace('%s', who);
      const parts = [];
      if (b.year) parts.push(RINGS + esc(String(b.year)));
      if (!open) parts.push(b.year ? esc(b.more ? '+' + n : String(n)) : esc(kidsTxt));
      // Married, no date recorded: the rings lead the chip (⚭ 4 children ▾, or ⚭ ▴ when open).
      if (!b.year && b.married) { if (parts.length) parts[0] = RINGS + parts[0]; else parts.push(RINGS); }
      const arrow = `<i aria-hidden="true">${open ? '▴' : '▾'}</i>`;
      const e = el('button', 'ftv-more ftv-kidctl ftv-more-' + b.dir + (open ? ' open' : '') + (b.recenter ? ' ftv-more-recenter' : ''), { type: 'button', title: label, 'aria-label': label, 'aria-expanded': open ? 'true' : 'false', html: parts.join(' · ') + (parts.length ? ' ' : '') + arrow });
      e.style.transform = `translate(${b.x}px,${b.y}px) translate(-50%,-50%)`;
      e.addEventListener('click', (ev) => { ev.stopPropagation(); this.expand(b); });
      if (animate) e.classList.add('ftv-late');
      return e;
    }

    setPath(d) {
      this.svg.innerHTML = `<path d="${d}"/>`;
    }

    // The given names on a card: with the nickname only when Preferences says so (it can push
    // other given names off a small card). The panel, search and sentences always show it.
    cardGiven(p) {
      return (this.settings.nickCards && p.givenNick) || p.given;
    }

    signature(n) {
      if (n.type === 'ghost') return 'g' + n.sex + (n.wide ? 'w' : '') + (this.settings.compact === false ? 'D' : '');
      const p = this.people[n.id];
      return [p.name, p.lifespan, p.photo, p.extra ? p.extra.text : '', n.id === this.focus ? 1 : 0, n.fams, n.spMode || '', this.settings.spouses, n.anc ? 'a' : '', this.settings.gaps ? 'G' + (this.gapsOf(p) || []).join(',') : '', this.selFam.get(n.id) || '', this.selParents.get(n.id) || '', n.wide ? 'w' : '', this.settings.compact === false ? 'D' : 'c', this.settings.nickCards ? 'n' : ''].join('|');
    }

    // Photo, silhouette or initials, following the tree's preferences.
    avatar(p) {
      if (p.photo) return `<img src="${esc(p.photo)}" alt="" loading="lazy" draggable="false">`;
      if (this.useSilhouette) return silhouette(p.sex);
      return `<span class="ftv-initials">${initials(p)}</span>`;
    }

    // “Father 43 · Mother 33”, from the parents’ ages at a birth.
    ages(list) {
      if (!list || !list.length) return '';
      return list.map((a) => (a.sex === 'F' ? (this.t.mother || 'Mother') : (this.t.father || 'Father')) + ' ' + a.age + (a.died ? ' †' : '')).join(' · ');
    }

    // The extra lines on a detailed card: birth, death (with age) and chart facts.
    detailLines(p) {
      const t = this.t, lines = [];
      const ev = (e) => (e ? [e.date, e.short || e.place].filter(Boolean).join(' · ') : '');
      if (p.birth && ev(p.birth)) lines.push({ cls: 'b', text: (t.bornShort || 'b.') + ' ' + ev(p.birth) });
      if (p.death && (ev(p.death) || p.ageDeath != null)) {
        // Age before the place, so a long place name can't hide it.
        const d = p.death || {};
        lines.push({ cls: 'd', text: (t.diedShort || 'd.') + ' ' + [d.date, this.deathAge(p), d.short || d.place].filter(Boolean).join(' · ') });
      }
      (p.facts || []).forEach((f) => lines.push({ cls: 'f', text: f.text, title: f.label + ': ' + f.text }));
      return lines;
    }

    makeCard(n) {
      const t = this.t;
      if (n.type === 'ghost') {
        const label = n.sex === 'M' ? (t.father || 'Father') : (t.mother || 'Mother');
        const c = el('a', 'ftv-card ftv-ghost' + (n.wide ? ' ftv-wide' : ''), { href: n.url || '#', 'aria-label': (n.sex === 'M' ? t.addFather : t.addMother) || label });
        c.innerHTML = `<span class="ftv-ghost-tag">${esc(t.potential || 'Add')}</span><span class="ftv-ghost-icon">${ICON.addPerson}</span><span class="ftv-ghost-label">${esc(label)}</span>`;
        if (this.cfg.demo) c.addEventListener('click', (e) => { e.preventDefault(); this.say((n.sex === 'M' ? t.addFather : t.addMother) + ' →'); });
        return c;
      }
      const p = this.people[n.id];
      const sexCls = p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u';
      const c = el('div', `ftv-card ftv-${sexCls}` + (n.id === this.focus ? ' ftv-focus' : '') + (p.private ? ' ftv-private' : '') + (this.showPhotos ? '' : ' ftv-nophoto') + (n.wide ? ' ftv-wide' : ''), { role: 'button', tabindex: '0', 'aria-label': p.name + ', ' + p.lifespan, 'data-id': n.id });
      const extra = p.extra ? `<div class="ftv-extra" title="${esc(p.extra.label + ': ' + p.extra.text)}">${esc(p.extra.text)}</div>` : '';
      const detailed = this.settings.compact === false;
      const lines = detailed ? this.detailLines(p) : [];
      const lineHtml = (max) => lines.slice(0, max).map((l) => `<span class="ftv-dl ftv-dl-${l.cls}" title="${esc(l.title || l.text)}">${esc(l.text)}</span>`).join('');
      if (n.wide && detailed) {
        c.innerHTML =
          (this.showPhotos ? `<div class="ftv-photo">${this.avatar(p)}</div>` : '') +
          `<div class="ftv-text"><span class="ftv-fullname">${esc(this.cardGiven(p))} <b>${esc(p.surname)}</b></span>` +
          (lines.length ? lineHtml(3) : `<span class="ftv-life">${esc(p.lifespan)}</span>`) + `</div>`;
      } else if (n.wide) {
        c.innerHTML =
          (this.showPhotos ? `<div class="ftv-photo">${this.avatar(p)}</div>` : '') +
          `<div class="ftv-text"><span class="ftv-given">${esc(this.cardGiven(p))}</span><span class="ftv-surname">${esc(p.surname)}</span>` +
          `<span class="ftv-life">${esc(p.lifespan)}${p.extra ? ' · <span title="' + esc(p.extra.label) + '">' + esc(p.extra.text) + '</span>' : ''}</span></div>`;
      } else if (detailed) {
        c.innerHTML =
          (this.showPhotos ? `<div class="ftv-photo">${this.avatar(p)}</div>` : '') +
          `<div class="ftv-name"><span class="ftv-given">${esc(this.cardGiven(p))}</span><span class="ftv-surname">${esc(p.surname)}</span></div>` +
          `<div class="ftv-life">${esc(p.lifespan)}</div>` +
          `<div class="ftv-details">${lineHtml(5)}</div>`;
      } else {
        c.innerHTML =
          (this.showPhotos ? `<div class="ftv-photo">${this.avatar(p)}</div>` : '') +
          `<div class="ftv-name"><span class="ftv-given">${esc(this.cardGiven(p))}</span><span class="ftv-surname">${esc(p.surname)}</span></div>` +
          extra +
          `<div class="ftv-life">${esc(p.lifespan)}</div>`;
      }
      const gaps = this.gapsOf(p);
      if (gaps) {
        const n = gaps.length;
        c.classList.add(n === 0 ? 'ftv-g0' : n <= 2 ? 'ftv-g1' : 'ftv-g2');
        const tip = n ? (t.gapsMissing || 'Missing') + ': ' + this.gapNames(gaps).join(', ') : (t.gapsNone || 'Nothing missing');
        c.append(el('span', 'ftv-gapcount', { title: tip, 'aria-label': tip, text: n ? String(n) : '✓' }));
      }
      if (p.famc.length > 1) {
        const cur = this.parentFamOf(p);
        const info = cur && p.famcType && p.famcType[cur.id] ? p.famcType[cur.id].label : '';
        const label = (t.otherParents || 'Show other parents') + (info ? ' (' + info + ')' : '');
        // Say which parents are shown when they are not the birth parents.
        const type = cur && p.famcType && p.famcType[cur.id] ? p.famcType[cur.id].type : '';
        const tag = type && type !== 'BIRTH' && !n.wide ? esc(info) : String(p.famc.length);
        const pb = el('button', 'ftv-parents-badge', { type: 'button', title: label, 'aria-label': label, html: ICON.up + '<b>' + tag + '</b>' });
        pb.addEventListener('click', (e) => { e.stopPropagation(); this.nextParents(n.id); });
        c.append(pb);
      }
      // Spouses button. Hidden → show them; one of several → show all; all → back.
      // On an ancestor there is no room for other marriages, so the button
      // centers the tree on them with all their spouses shown.
      const spState = n.anc ? (n.fams > 1 ? 'anc' : '') : n.spMode === 'none' ? (n.fams > 0 ? 'hidden' : '') : n.fams > 1 ? n.spMode : (n.spMode && this.settings.spouses === 'none' && n.fams > 0 ? 'shown' : '');
      if (spState) {
        const opens = spState === 'anc' || spState === 'hidden' || spState === 'one';
        const lbl = spState === 'anc' ? (t.allSpouses || 'Show all spouses') + ' · ' + (t.center || 'Center the tree here')
          : opens ? (n.fams > 1 ? (t.allSpouses || 'Show all spouses') : (t.showSpouse || 'Show spouse')) : (t.hideSpouses || 'Hide spouses');
        const sw = el('button', 'ftv-swap' + (opens ? '' : ' open'), { type: 'button', title: lbl, 'aria-label': lbl, html: RINGS + '<b>' + (opens ? n.fams : '−') + '</b>' });
        sw.addEventListener('click', (e) => {
          e.stopPropagation();
          if (n.anc) {
            this.spouseMode.set(n.id, 'all');
            if (this.settings.layout !== 'family') { this.settings.layout = 'family'; this.saveSettings(); this.renderSettings(); }
            this.setFocus(n.id);
          } else {
            this.toggleSpouses(n.id);
          }
        });
        c.append(sw);
      }
      const open = () => this.openPanel(n.id);
      c.addEventListener('click', open);
      c.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
      return c;
    }

    // The Spouses switch applies to everyone, unless a card's own button has
    // been used for that person. On: every marriage. Off: the family line only (by birth or adoption),
    // the center person included (ancestor couples stay, as both are blood).
    // A card's button can fold one person's extra marriages ('one').
    spouseModeFor(id) {
      return this.spouseMode.has(id) ? this.spouseMode.get(id) : this.settings.spouses;
    }

    async toggleSpouses(id) {
      const p = this.people[id];
      const cur = this.spouseModeFor(id);
      const next = cur !== 'all' ? 'all' : this.settings.spouses === 'none' ? 'none' : p.fams.length > 1 ? 'one' : 'none';
      this.spouseMode.set(id, next);
      if (next === 'all' && p.fams.some((f) => !this.families[f])) {
        this.busy(true);
        try { await this.load(id, 0, 2); } catch (e) { this.say(this.t.error || 'Error'); }
        this.busy(false);
      }
      this.relayout(id);
    }

    async nextSpouse(id) {
      const p = this.people[id];
      const cur = this.famFor(id);
      const i = p.fams.indexOf(cur ? cur.id : '');
      const next = p.fams[(i + 1) % p.fams.length];
      if (!this.families[next]) {
        this.busy(true);
        try { await this.load(id, 0, 2); } catch (e) { this.say(this.t.error || 'Error'); }
        this.busy(false);
      }
      this.selFam.set(id, next);
      this.relayout();
    }

    // Print the tree as it is now, fitted to one landscape page.
    preparePrint() {
      this.closePanel();
      this._beforePrint = Object.assign({}, this.view);
      const p = this.people[this.focus];
      this.printTitle.textContent = (p ? p.name + ' — ' : '') + (this.cfg.treeTitle || '');
      document.body.classList.add('ftv-print-mode');
      this.root.classList.add('ftv-printing');
      this.layer.classList.remove('ftv-anim');
      this.fitTo(980, 660);
    }
    restorePrint() {
      document.body.classList.remove('ftv-print-mode');
      this.root.classList.remove('ftv-printing');
      if (this._beforePrint) { this.view = this._beforePrint; this.apply(); }
    }
    printTree() {
      this.preparePrint();
      const done = () => { window.removeEventListener('afterprint', done); this.restorePrint(); };
      window.addEventListener('afterprint', done);
      setTimeout(() => { try { window.print(); } catch (e) { done(); } }, 120);
    }
    fitTo(w, h) {
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const n of this.nodes) { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x + n.w); y1 = Math.max(y1, n.y + n.h); }
      const pad = 16;
      const k = Math.min((w - pad * 2) / (x1 - x0), (h - pad * 2) / (y1 - y0), 1.1);
      this.view = { x: (w - (x1 - x0) * k) / 2 - x0 * k, y: (h - (y1 - y0) * k) / 2 - y0 * k, k };
      this.apply();
    }

    // ------------------------------------------------------------ views
    isTimeline() { return this.settings.view === 'timeline' && !!this.renderTimeline && !this.cfg.embed; }

    setView(v) {
      this.settings.view = v;
      this.saveSettings();
      this.applyView();
      if (this.isTimeline()) this.renderTimeline(false);
      else { this.layout(); this.render(false); this.centerOnFocus(false); }
      this.drawRelPath();
    }

    applyView() {
      const tl = this.isTimeline();
      this.root.classList.toggle('ftv-view-tl', tl);
      if (this.viewSwitch) this.viewSwitch.querySelectorAll('.ftv-vs').forEach((b) => b.classList.toggle('on', b.dataset.view === (tl ? 'timeline' : 'tree')));
      this.renderSettings();
      if (this.nodes) { this.drawGenerations(); this.placeRail(); }
      this.placeBrand();
    }

    // In the Timeline the nameplate sits in the empty corner above the names, so it never
    // covers a person; in the tree it sits in the bottom-left corner.
    placeBrand() {
      if (!this.brand) return;
      const tl = this.isTimeline && this.isTimeline() && this.tl;
      this.brand.classList.toggle('ftv-brand-tl', !!tl);
      if (tl) {
        const axis = this.tl.querySelector('.ftv-tl-axis') || this.tl;
        const r = this.root.getBoundingClientRect(), t = axis.getBoundingClientRect();
        this.brand.style.top = Math.round(t.top - r.top + (t.height - 22) / 2) + 'px';
      } else this.brand.style.top = '';
    }

    // ------------------------------------------------------------ spouses switch
    // Off: the center person's family line only. On: every marriage.
    setBloodline(on) {
      this.setSpouses(on ? 'none' : 'all');
    }

    setSpouses(v) {
      const s = this.settings;
      if (s.spouses === v) return;
      s.spouses = v;
      this.saveSettings();
      this.renderSettings();
      this.applyLineSwitch();
      this.spouseMode.clear();
      this.relayout(this.focus);
    }

    applyLineSwitch() {
      if (!this.lineSwitch) return;
      const on = this.settings.spouses !== 'none', t = this.t;
      this.lineSwitch.classList.toggle('on', on);
      this.lineSwitch.setAttribute('aria-checked', on ? 'true' : 'false');
      const tip = on ? (t.spSwitchOn || 'Spouses shown: every marriage, with its children. Turn off to see only the family line.') : (t.spSwitchOff || 'Spouses hidden: only the family line of the person in the center, relatives by birth or adoption, with no one who married in. Turn on to show husbands, wives and partners.');
      this.lineSwitch.title = tip;
      this.lineSwitch.setAttribute('aria-label', t.spouses || 'Spouses');
    }

    // ------------------------------------------------------------ research gaps
    toggleGaps() {
      this.settings.gaps = !this.settings.gaps;
      this.saveSettings();
      this.renderSettings();
      this.applyGaps();
    }

    // Color every card by how complete the record is. Each card's count dot says what's missing.
    applyGaps(initial) {
      const on = !!this.settings.gaps;
      this.root.classList.toggle('ftv-gaps-on', on);
      if (this.gapsBtn) this.gapsBtn.classList.toggle('on', on);
      if (!initial && this.nodes) this.render(false);
      if (!initial && this.isTimeline()) this.renderTimeline(true);
    }

    // What's missing for this person, leaving out the items switched off in ⚙. Null when the view is off.
    gapsOf(p) {
      if (!this.settings.gaps || !p || !Array.isArray(p.gaps)) return null;
      const off = this.settings.gapOff || [];
      return p.gaps.filter((g) => !off.includes(g));
    }

    // ⚙: which items count as a gap. Shown only while Research gaps is on.
    gapChooser() {
      if (!this.settings.gaps) return '';
      const t = this.t, off = this.settings.gapOff || [];
      const names = this.gapNames(GAP_ITEMS);
      return `<div class="ftv-gapsel" role="group" aria-label="${esc(t.gapsCount || 'Count as a gap')}">` +
        `<div class="ftv-gapsel-head"><span>${esc(t.gapsCount || 'Count as a gap')}:</span><span>` +
          `<button type="button" class="ftv-gapsel-all" data-gap="all">${esc(t.gapsAll || 'All')}</button>` +
          `<button type="button" class="ftv-gapsel-all" data-gap="none">${esc(t.gapsNoneSel || 'None')}</button></span></div>` +
        `<div class="ftv-gapsel-chips">` +
          GAP_ITEMS.map((g, i) => { const on = !off.includes(g);
            return `<button type="button" class="ftv-gapchip${on ? '' : ' off'}" data-gap="${g}" aria-pressed="${on}"><span class="ck" aria-hidden="true">${on ? '✓' : '○'}</span>${esc(names[i])}</button>`; }).join('') +
        `</div></div>`;
    }

    setGapItems(which) {
      let off = (this.settings.gapOff || []).slice();
      if (which === 'all') off = [];
      else if (which === 'none') off = GAP_ITEMS.slice();
      else off = off.includes(which) ? off.filter((g) => g !== which) : off.concat(which);
      this.settings.gapOff = off;
      this.saveSettings();
      this.renderSettings();
      const again = this.settingsBox.querySelector(`[data-gap="${which}"]`);
      if (again) again.focus();
      this.applyGaps();
    }

    gapNames(list) {
      const t = this.t;
      const names = { birthDate: t.gapBirthDate || 'Birth date', birthPlace: t.gapBirthPlace || 'Birth place', deathDate: t.gapDeathDate || 'Death date', deathPlace: t.gapDeathPlace || 'Death place', parents: t.gapParents || 'Parents', sources: t.gapSources || 'Sources' };
      return (list || []).map((g) => names[g] || g);
    }

    // ------------------------------------------------------------ relationships
    async relate(a, b) {
      if (!a || !b || a === b) return;
      let data;
      this.busy(true);
      try {
        data = this.cfg.demo ? this.localRelationship(a, b) : await this.fetchJSON(withParams(this.cfg.relUrl, { a, b }));
      } catch (e) {
        this.busy(false);
        this.say(this.t.error || 'Error');
        return;
      }
      this.relPath = data.found ? data.path : null;
      if (this.pathView) this.leavePathView(false);
      if (this.relPath && !this.isTimeline()) {
        try { await this.revealPath(this.relPath); } catch (e) { /* the path is still highlighted where it's on the tree */ }
      }
      this.busy(false);
      this.showRelBar(data);
      this.root.classList.add('ftv-relating');
      clearTimeout(this._relT);
      // The rest of the tree fades for a few seconds, then comes back; the path stays highlighted.
      this._relT = setTimeout(() => this.root.classList.remove('ftv-relating'), 5000);
      this.drawRelPath();
      this.showPath();
    }

    // How each step of a path goes: 'up' (child to parent), 'down', 'spouse' or 'sib'.
    pathSteps(ids, famIds) {
      const F = this.families, out = [];
      for (let i = 0; i + 1 < ids.length; i++) {
        const f = F[famIds[i]], a = ids[i], b = ids[i + 1];
        if (!f) return null;
        const parent = (x) => f.husb === x || f.wife === x, child = (x) => f.children.includes(x);
        if (child(a) && parent(b)) out.push('up');
        else if (parent(a) && child(b)) out.push('down');
        else if (parent(a) && parent(b)) out.push('spouse');
        else if (child(a) && child(b)) out.push('sib');
        else return null;
      }
      return out;
    }

    // Can the family tree, centered on ids[c], show the whole path? From the center, each
    // way along the path may go up the line of ancestors, across to one brother or sister,
    // down through their descendants, and end with one spouse. Returns what to open, or null.
    pathPlan(ids, famIds, types, c) {
      const rev = { up: 'down', down: 'up', spouse: 'spouse', sib: 'sib' };
      const halves = [
        { people: ids.slice(c), fams: famIds.slice(c), types: types.slice(c) },
        { people: ids.slice(0, c + 1).reverse(), fams: famIds.slice(0, c).reverse(), types: types.slice(0, c).reverse().map((t) => rev[t]) },
      ];
      const plan = { up: [], sibs: [], focusSibs: null, down: [], spouseAll: [] };
      for (const h of halves) {
        const t = h.types, P = h.people;
        let i = 0;
        while (t[i] === 'up') i++;
        const a = i;
        // Across to a brother or sister: their branch opens beside the ancestor (or the center person).
        let across = -1;
        if (t[i] === 'sib') { across = a; i++; }
        else if (a > 0 && t[i] === 'down') across = a - 1;       // up to the parents, down to another child
        // The brother or sister the path crosses to is the person just after the turn.
        if (across === 0) plan.focusSibs = P[a + 1]; else if (across > 0) plan.sibs.push({ id: P[across], sib: P[a + 1] });
        const downFrom = i;
        while (t[i] === 'down') i++;
        for (let j = downFrom; j < i; j++) {
          // Up to the parents and straight back down counts as a turn, not a step down from them.
          if (j === downFrom && across === a - 1 && t[j - 1] === 'up') continue;
          plan.down.push({ id: P[j], kid: P[j + 1] });
          if ((this.people[P[j]].fams || []).length > 1) plan.spouseAll.push(P[j]);
        }
        if (t[i] === 'spouse') { plan.spouseAll.push(P[i]); i++; }
        if (i < t.length) return null;
        for (let j = 0; j < a; j++) plan.up.push({ id: P[j], gen: j });
      }
      return plan;
    }

    // Open just the branches the path runs through, so it can be drawn end to end.
    // A path too long to fit, or one the tree can't lay out, is shown on its own instead.
    async revealPath(path) {
      const ids = path.filter((_, i) => i % 2 === 0), famIds = path.filter((_, i) => i % 2 === 1);
      if (ids.length < 2) return;
      await Promise.all(ids.map((id) => this.load(id, 1, 1, null, true)));
      if (!ids.every((id) => this.people[id])) return;
      const types = this.pathSteps(ids, famIds);
      if (!types) return;
      const shownNow = () => ids.every((id) => this.nodeFor(id));
      if (types.length > this.pathMaxSteps) { this.enterPathView(ids, types, 'long'); return; }
      if (shownNow()) return;
      if (this.settings.layout !== 'family') { this.enterPathView(ids, types, 'shape'); return; }

      // Prefer keeping the current center; otherwise center on the first person on the path who works.
      const order = [ids.indexOf(this.focus), ids.length - 1, 0, ...ids.keys()].filter((i, k, a) => i >= 0 && a.indexOf(i) === k);
      let center = null, plan = null;
      for (const i of order) { plan = this.pathPlan(ids, famIds, types, i); if (plan) { center = ids[i]; break; } }
      // A path that crosses from a husband to his wife can often be shown from one of their
      // children: his family on one side, hers on the other.
      for (let i = 0; !plan && i < types.length; i++) {
        if (types[i] !== 'spouse') continue;
        const fam = this.families[famIds[i]];
        for (const k of fam ? fam.children : []) {
          await this.load(k, 1, 1, null, true);
          if (!this.people[k]) continue;
          const ids2 = [...ids.slice(0, i + 1), k, ...ids.slice(i + 1)];
          const fams2 = [...famIds.slice(0, i), fam.id, fam.id, ...famIds.slice(i + 1)];
          const types2 = [...types.slice(0, i), 'down', 'up', ...types.slice(i + 1)];
          plan = this.pathPlan(ids2, fams2, types2, i + 1);
          if (plan) { center = k; break; }
        }
      }
      if (!plan) { this.enterPathView(ids, types, 'shape'); return; }

      // Try it out of sight first: only a layout that shows the whole path is kept.
      const s = this.settings;
      if (center !== this.focus) await this.load(center, s.up, s.down);
      const saved = { focus: this.focus, sibs: new Set(this.expandedSibs), down: new Set(this.expandedDown), coll: new Set(this.collapsedDown), cf: new Set(this.collapsedFams), up: new Set(this.pathUp),
        kids: new Map(this.pathKids), psibs: new Map(this.pathSibs), sp: new Map(this.spouseMode), fs: this.focusSibs };
      const moved = center !== this.focus;
      if (moved) { this.focus = center; this.expandedDown.clear(); this.collapsedDown.clear(); this.collapsedFams.clear(); this.expandedSibs.clear(); this.pathUp.clear(); this.pathKids.clear(); this.pathSibs.clear(); this.focusSibs = null; }
      // Open only what the path runs through: one line of ancestors, the one brother or sister
      // it crosses to, and the one child at each step down. Anything already open stays as it is.
      plan.up.forEach(({ id, gen }) => { if (s.up - gen <= 0) this.pathUp.add(id); });
      plan.sibs.forEach(({ id, sib }) => { if (!this.expandedSibs.has(id)) { this.expandedSibs.add(id); this.pathSibs.set(id, sib); } });
      if (plan.focusSibs && !(this.focusSibs != null ? this.focusSibs : s.siblings)) { this.focusSibs = true; this.pathSibs.set(this.focus, plan.focusSibs); }
      plan.down.forEach(({ id, kid }) => {
        this.collapsedDown.delete(id);
        Object.values(this.families).forEach((f) => { if (f.children.includes(kid)) this.collapsedFams.delete(f.id); });
        if (!this.expandedDown.has(id)) this.pathKids.set(id, kid);
      });
      plan.spouseAll.forEach((id) => this.spouseMode.set(id, 'all'));
      this.layout();
      if (!shownNow()) {
        // Something on the way couldn't be drawn (lines that would cross, say): put everything back.
        this.focus = saved.focus; this.expandedSibs = saved.sibs; this.expandedDown = saved.down; this.collapsedDown = saved.coll; this.collapsedFams = saved.cf;
        this.pathUp = saved.up; this.pathKids = saved.kids; this.pathSibs = saved.psibs; this.spouseMode = saved.sp; this.focusSibs = saved.fs;
        this.layout();
        this.enterPathView(ids, types, 'shape');
        return;
      }
      if (moved) {
        if (!this.cfg.demo && !this.cfg.embed) history.pushState({ ftv: center }, '', withParams(this.cfg.chartUrl, { xref: center }));
        const p = this.people[center];
        if (!this.cfg.demo && !this.cfg.embed && p) document.title = p.name + ' – ' + (this.cfg.treeTitle || 'webtrees');
        this.focusChanged();
      }
      this.render(true);
    }

    // The path on its own: each step up or down moves one row, each step across moves along
    // the row, so it reads like webtrees' relationship chart, with the same cards.
    enterPathView(ids, types, why) {
      if (!this.pathView) this.pathView = { saved: { ...this.view } };
      this.pathView.why = why;
      this.pathView.ids = ids;
      this.pathView.types = types;
      this.root.classList.add('ftv-pathview');
      this.layout();
      this.render(true);
    }

    leavePathView(redraw = true) {
      if (!this.pathView) return;
      const v = this.pathView.saved;
      this.pathView = null;
      this.root.classList.remove('ftv-pathview');
      if (!redraw) return;
      this.layout();
      this.render(true);
      this.animateTo(v.x, v.y, v.k);
    }

    layoutPathView() {
      const { ids, types } = this.pathView;
      const half = (W + SG) / 2;
      let x = 0, row = 0;
      ids.forEach((id, i) => {
        if (i > 0) {
          const t = types[i - 1];
          if (t === 'up') { row--; x += half; }
          else if (t === 'down') { row++; x += half; }
          else if (t === 'spouse') x += W + 2 * HG;
          else x += W + SG;
        }
        this.addCard(id, x, rowY(row));
      });
    }

    // Glide (and zoom out if needed) so the whole path is in view, below the banner.
    showPath() {
      if (!this.relPath || this.isTimeline()) return;
      const nodes = this.relPath.filter((_, i) => i % 2 === 0).map((id) => this.nodeFor(id)).filter(Boolean);
      if (!nodes.length) return;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      nodes.forEach((n) => { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x + n.w); y1 = Math.max(y1, n.y + n.h); });
      const r = this.vp.getBoundingClientRect();
      const top = this.relBar.offsetTop + this.relBar.offsetHeight + 16 - this.vp.offsetTop, pad = 24;
      const availW = r.width - pad * 2, availH = r.height - top - pad;
      let k = this.view.k;
      if ((x1 - x0) * k > availW || (y1 - y0) * k > availH) k = clamp(Math.min(availW / (x1 - x0), availH / (y1 - y0)), 0.12, this.view.k);
      const sx0 = this.view.x + x0 * this.view.k, sy0 = this.view.y + y0 * this.view.k;
      const sx1 = this.view.x + x1 * this.view.k, sy1 = this.view.y + y1 * this.view.k;
      const inView = k === this.view.k && sx0 >= pad && sx1 <= r.width - pad && sy0 >= top && sy1 <= r.height - pad;
      if (inView) return;
      const x = (r.width - (x1 - x0) * k) / 2 - x0 * k;
      const y = top + (availH - (y1 - y0) * k) / 2 - y0 * k;
      this.animateTo(x, y, k);
    }

    showRelBar(data) {
      const t = this.t;
      this.relBar.innerHTML =
        `<span class="ftv-relbar-icon">${ICON.relate}</span>` +
        `<span class="ftv-relbar-text">${esc(data.sentence)}` +
          (this.pathView ? `<small class="ftv-relbar-note">${esc(this.pathView.why === 'long' ? t.pathLong || 'This path is too long to open in the tree, so it’s shown on its own.' : t.pathShape || 'This path runs through another family’s line, which the tree can’t open from here, so it’s shown on its own.')}</small>` : '') + `</span>` +
        (this.pathView ? `<button type="button" class="ftv-relbar-back">${esc(t.backToTree || 'Back to the tree')}</button>` : '') +
        (data.chartUrl ? `<a class="ftv-relbar-link" href="${esc(data.chartUrl)}">${esc(t.relChart || 'Relationship chart')}</a>` : '') +
        `<button type="button" class="ftv-relbar-close" aria-label="${esc(t.close || 'Close')}">${ICON.close}</button>`;
      this.relBar.querySelector('.ftv-relbar-close').addEventListener('click', () => this.clearRel());
      const back = this.relBar.querySelector('.ftv-relbar-back');
      if (back) back.addEventListener('click', () => this.clearRel());
      this.relBar.classList.add('on');
    }

    clearRel() {
      this.relPath = null;
      this.leavePathView();
      clearTimeout(this._relT);
      this.root.classList.remove('ftv-relating');
      this.relBar.classList.remove('on');
      this.drawRelPath();
    }

    // Light up the cards and draw a line along the path between them.
    drawRelPath() {
      if (this.tlHighlight) this.tlHighlight();
      this.cards.forEach((c) => c.classList.remove('ftv-path'));
      const path = this.relPath;
      if (!path) { this.svgHl.innerHTML = ''; return; }
      const ids = path.filter((_, i) => i % 2 === 0);
      ids.forEach((id) => this.cards.forEach((c, k) => { if (k === id || k.startsWith(id + '~')) c.classList.add('ftv-path'); }));
      let d = '';
      for (let i = 0; i + 1 < ids.length; i++) {
        const a = this.nodeFor(ids[i]), b = this.nodeFor(ids[i + 1]);
        if (!a || !b) continue;
        const acx = a.x + a.w / 2, acy = a.y + a.h / 2, bcx = b.x + b.w / 2, bcy = b.y + b.h / 2;
        const horizontalTree = this.settings.layout === 'pedigree-right' || this.settings.layout === 'pedigree-left';
        if (!horizontalTree && Math.abs(acy - bcy) > 4) {
          const up = a.y < b.y ? a : b, lo = a.y < b.y ? b : a;
          const m = (up.y + up.h + lo.y) / 2;
          d += `M${up.x + up.w / 2},${up.y + up.h}V${m}H${lo.x + lo.w / 2}V${lo.y}`;
        } else if (horizontalTree && Math.abs(acx - bcx) > 4) {
          const le = a.x < b.x ? a : b, ri = a.x < b.x ? b : a;
          const m = (le.x + le.w + ri.x) / 2;
          d += `M${le.x + le.w},${le.y + le.h / 2}H${m}V${ri.y + ri.h / 2}H${ri.x}`;
        } else if (Math.abs(acx - bcx) <= a.w + 2 * HG + 4) {
          d += `M${Math.min(acx, bcx) + a.w / 2},${acy}H${Math.max(acx, bcx) - a.w / 2}`;   // a couple, side by side
        } else {
          const top = Math.min(a.y, b.y), m = top - VG / 2;                                 // brothers and sisters
          d += `M${acx},${a.y}V${m}H${bcx}V${b.y}`;
        }
      }
      this.svgHl.innerHTML = d ? `<path d="${d}"/>` : '';
    }

    // The demo has no server: find the path here and describe it simply.
    localRelationship(a, b) {
      const P = this.people, F = this.families, prev = { [a]: '' }, queue = [a];
      for (let i = 0; i < queue.length && !(b in prev); i++) {
        const n = queue[i];
        const next = P[n] ? [...P[n].famc, ...P[n].fams] : F[n] ? [F[n].husb, F[n].wife, ...F[n].children].filter(Boolean) : [];
        next.forEach((x) => { if (!(x in prev) && (P[x] || F[x])) { prev[x] = n; queue.push(x); } });
      }
      if (!(b in prev)) return { found: false, sentence: 'No relationship found', path: [] };
      const path = [];
      for (let n = b; n !== ''; n = prev[n]) path.unshift(n);
      const names = path.filter((_, i) => i % 2 === 0).map((x) => P[x].name);
      return { found: true, sentence: names.join(' → '), path };
    }

    async nextParents(id) {
      const P = this.people, F = this.families, p = P[id];
      const cur = this.parentFamOf(p);
      const i = p.famc.indexOf(cur ? cur.id : (p.birthFam || p.famc[0]));
      const next = p.famc[(i + 1) % p.famc.length];
      this.selParents.set(id, next);
      const fam = F[next];
      if (!fam || [fam.husb, fam.wife].some((x) => x && !P[x])) {
        this.busy(true);
        try { await this.load(id, 3, 0, next); } catch (e) { this.say(this.t.error || 'Error'); }
        this.busy(false);
      }
      this.relayout(id);
      const info = p.famcType && p.famcType[next] ? p.famcType[next].label : '';
      if (info) this.say((this.t.parents || 'Parents') + ': ' + info);
    }

    async expand(b) {
      if (b.dir === 'sibs' && b.partial) {
        this.pathSibs.delete(b.id);   // show the rest of the brothers and sisters
        this.relayout(b.id);
        return;
      }
      if (b.dir === 'sibs' && b.focusRow) {
        this.focusSibs = !b.open;
        if (this.focusSibs) {
          this.busy(true);
          try { await this.load(this.focus, this.settings.up, this.settings.down, '', true); } catch (e) { this.say(this.t.error || 'Error'); }
          this.busy(false);
        }
        this.relayout(b.id);
        return;
      }
      if (b.dir === 'sibs') {
        if (this.expandedSibs.has(b.id)) {
          this.expandedSibs.delete(b.id);
          this.pathSibs.delete(b.id);
        } else {
          this.expandedSibs.add(b.id);
          this.busy(true);
          try { await this.load(b.id, 1, 1, '', true); } catch (e) { this.say(this.t.error || 'Error'); }
          this.busy(false);
        }
        this.relayout(b.id);
        return;
      }
      if (b.dir === 'up') {
        this.expandedUp.add(b.id);
        this.busy(true);
        try { await this.load(b.id, 3, 0); } catch (e) { this.say(this.t.error || 'Error'); }
        this.busy(false);
      } else if (b.dir === 'focus') {
        this.setFocus(b.id, true, false, { anchor: this.screenPos(this.nodeFor(b.id) ? this.nodeFor(b.id).key : b.id) });
        return;
      } else if (b.dir === 'down') {
        // One marriage's chip (a person shown with all their spouses) opens that marriage's
        // children only. If none of this person's children were showing, the other marriages
        // stay folded; any already open stay open (as does a marriage on a relationship path).
        if (b.fam) {
          const p = this.people[b.id];
          const noneShown = !b.more && (this.collapsedDown.has(b.id) || !this.buttons.some((x) => x.id === b.id && x.dir === 'collapse'));
          if (noneShown && p) p.fams.forEach((f) => { if (f !== b.fam) this.collapsedFams.add(f); });
          this.collapsedFams.delete(b.fam);
        }
        this.collapsedDown.delete(b.id);
        this.expandedDown.add(b.id);
        this.busy(true);
        try { await this.load(b.id, 0, 2); } catch (e) { this.say(this.t.error || 'Error'); }
        this.busy(false);
      } else if (b.fam) {
        // Folding one marriage leaves the others as they are.
        this.collapsedFams.add(b.fam);
      } else {
        this.expandedDown.delete(b.id);
        this.collapsedDown.add(b.id);
      }
      if (b.dir === 'down') {
        // If their children can't be shown here without crossing other
        // lines, center the tree on this person instead.
        this.layout();
        if (this.buttons.some((x) => x.id === b.id && x.dir === 'focus')) {
          this.expandedDown.delete(b.id);
          this.setFocus(b.id, true, false, { anchor: this.screenPos(this.nodeFor(b.id) ? this.nodeFor(b.id).key : b.id) });
          return;
        }
      }
      this.relayout(b.id);
    }

    // Re-layout while keeping a chosen card still on screen.
    // ------------------------------------------------------ generations
    // Rows (or, in the sideways pedigrees, columns) are generations counted from the
    // person in the center: 2 up is the grandparents' generation, which also holds
    // great-aunts and great-uncles; 1 down holds children, nephews and nieces.
    generationRows() {
      const lay = this.settings.layout;
      const horiz = lay === 'pedigree-right' || lay === 'pedigree-left';
      const focus = this.nodeFor(this.focus);
      if (!focus) return null;
      const axis = horiz ? 'x' : 'y';
      const rows = new Map();
      for (const n of this.nodes) {
        const key = Math.round(n[axis]);
        const r = rows.get(key) || { pos: n[axis], size: horiz ? n.w : n.h, min: Infinity, max: -Infinity };
        r.min = Math.min(r.min, horiz ? n.y : n.x);
        r.max = Math.max(r.max, horiz ? n.y + n.h : n.x + n.w);
        r.size = Math.max(r.size, horiz ? n.w : n.h);
        rows.set(key, r);
      }
      const list = [...rows.values()].sort((a, b) => a.pos - b.pos);
      const fi = list.findIndex((r) => Math.round(r.pos) === Math.round(focus[axis]));
      if (fi < 0) return null;
      // Ancestors are above (or to the left) except in the downward and rightward pedigrees.
      const flip = lay === 'pedigree-down' || lay === 'pedigree-right';
      list.forEach((r, i) => { r.gen = flip ? i - fi : fi - i; });
      return { horiz, rows: list };
    }

    genName(g) {
      const t = this.t, n = Math.abs(g);
      if (g === 0) return t.genSame || 'Same generation';
      const names = g > 0
        ? [t.genParents || 'Parents’ generation', t.genGrandparents || 'Grandparents’ generation', t.genGreatGrandparents || 'Great-grandparents’ generation', t.genNGreatGrandparents || '%s× great-grandparents’ generation']
        : [t.genChildren || 'Children’s generation', t.genGrandchildren || 'Grandchildren’s generation', t.genGreatGrandchildren || 'Great-grandchildren’s generation', t.genNGreatGrandchildren || '%s× great-grandchildren’s generation'];
      return n <= 3 ? names[n - 1] : names[3].replace('%s', n - 2);
    }

    genSub(g) {
      const t = this.t;
      if (g === 0) return t.genCenter || 'as the center person';
      return (g > 0 ? t.genUp || '%s up' : t.genDown || '%s down').replace('%s', Math.abs(g));
    }

    // “great-grandparents” etc. for the show-another-row buttons
    genPlural(n, up) {
      const t = this.t;
      const names = up
        ? [t.gParents || 'parents', t.gGrandparents || 'grandparents', t.gGreatGrandparents || 'great-grandparents', t.gGreatGreatGrandparents || 'great-great-grandparents', t.gNGreatGrandparents || '%s× great-grandparents']
        : [t.gChildren || 'children', t.gGrandchildren || 'grandchildren', t.gGreatGrandchildren || 'great-grandchildren', t.gGreatGreatGrandchildren || 'great-great-grandchildren', t.gNGreatGrandchildren || '%s× great-grandchildren'];
      return n <= 4 ? names[n - 1] : names[4].replace('%s', n - 2);
    }

    drawGenerations(animate) {
      this.bands.textContent = '';
      this.rail.textContent = '';
      this.layer.querySelectorAll('.ftv-genmore').forEach((b) => b.remove());
      this.genInfo = null;
      if (this.isTimeline && this.isTimeline()) return;
      // The path view isn't arranged around one person, so its rows have no generation names.
      if (this.pathView) { this.root.classList.remove('ftv-has-rail'); return; }
      const info = this.generationRows();
      if (!info) return;
      this.genInfo = info;
      const { horiz, rows } = info;
      const ped = this.settings.layout !== 'family';
      const showRail = this.settings.genRail && !this.cfg.embed;
      this.rail.classList.toggle('ftv-rail-top', horiz);
      // The rail starts below the floating toolbar, so no label hides behind the search box.
      const bar = this.root.querySelector('.ftv-bar');
      const vpTop = this.vp.getBoundingClientRect().top;
      this.railTop = bar && !this.cfg.embed ? Math.max(0, Math.round(bar.getBoundingClientRect().bottom - vpTop) + 4) : 0;
      this.rail.style.top = this.railTop + 'px';
      this.root.classList.toggle('ftv-has-rail', showRail);

      if (showRail) {
        const lo = Math.min(...rows.map((r) => r.min)) - 2000, hi = Math.max(...rows.map((r) => r.max)) + 2000;
        rows.forEach((r, i) => {
          if (i % 2 === 0) {
            const b = el('div', 'ftv-band');
            const pad = 14;
            Object.assign(b.style, horiz
              ? { left: (r.pos - pad) + 'px', width: (r.size + pad * 2) + 'px', top: lo + 'px', height: (hi - lo) + 'px' }
              : { top: (r.pos - pad) + 'px', height: (r.size + pad * 2) + 'px', left: lo + 'px', width: (hi - lo) + 'px' });
            this.bands.append(b);
          }
          const lab = el('div', 'ftv-rail-item' + (r.gen === 0 ? ' ftv-rail-me' : ''));
          const short = r.gen === 0 ? '•' : Math.abs(r.gen) + (r.gen > 0 ? '↑' : '↓');
          lab.innerHTML = `<b>${esc(this.genName(r.gen))}</b><small>${esc(this.genSub(r.gen))}</small><i>${short}</i>`;
          r.el = lab;
          this.rail.append(lab);
        });
      }

      // Show another generation (or one fewer) at each end of the direct line.
      const s = this.settings;
      const ends = [{ k: 'up', up: true }];
      if (!ped) ends.push({ k: 'down', up: false });
      for (const end of ends) {
        const val = s[end.k], max = end.k === 'up' ? 8 : 5, min = end.k === 'up' ? 1 : 0;
        const outer = end.up ? rows.reduce((a, r) => (r.gen > a.gen ? r : a), rows[0]) : rows.reduce((a, r) => (r.gen < a.gen ? r : a), rows[0]);
        // Count from the rows actually drawn, not the setting: a family can end
        // sooner than the setting allows, and a person's own arrows can fold a branch.
        const shown = Math.abs(outer.gen);
        const axis = horiz ? 'x' : 'y';
        const onOuter = (b) => b.dir === end.k && this.nodes.some((n) => n.id === b.id && n.type === 'person' && Math.round(n[axis]) === Math.round(outer.pos));
        // Only offer a row that exists: someone on the outermost row has more beyond it.
        const more = shown < max && shown === val && this.buttons.some(onOuter);
        const fewer = shown > min && (end.up ? outer.gen > 0 : outer.gen < 0);
        if (!more && !fewer) continue;
        // Beyond the outermost row, in the direction that generation grows.
        const lay = s.layout;
        const lowSide = end.up && !(lay === 'pedigree-down' || lay === 'pedigree-right');   // descendants are always below
        const arrow = horiz ? (lowSide ? ICON.left : ICON.right) : (lowSide ? ICON.up : ICON.down);
        const g = el('div', 'ftv-genmore' + (horiz ? ' ftv-genmore-v' : ''));
        if (more) {
          const label = (this.t.showGen || 'Show %s').replace('%s', this.genPlural(shown + 1, end.up));
          const b = el('button', 'ftv-genmore-add', { type: 'button', html: arrow + `<span>${esc(label)}</span>` });
          b.addEventListener('click', (ev) => { ev.stopPropagation(); this.changeGenerations(end.k, shown + 1 - val); });
          g.append(b);
        }
        if (fewer) {
          const label = this.t.showFewer || 'Show one generation fewer';
          const b = el('button', 'ftv-genmore-less', { type: 'button', title: label, 'aria-label': label, html: ICON.minus });
          // One fewer than what's drawn, so a row always disappears.
          b.addEventListener('click', (ev) => { ev.stopPropagation(); this.changeGenerations(end.k, shown - 1 - val); });
          g.append(b);
        }
        const mid = (outer.min + outer.max) / 2;
        // Well clear of the row: past the cards' own arrows, marriage labels and the band.
        if (horiz) {
          const pos = lowSide ? outer.pos - 62 : outer.pos + outer.size + 62;
          g.style.transform = `translate(${pos}px,${mid}px) translate(${lowSide ? '-100%' : '0'},-50%)`;
        } else {
          const pos = lowSide ? outer.pos - 74 : outer.pos + outer.size + 74;
          g.style.transform = `translate(${mid}px,${pos}px) translate(-50%,-50%)`;
        }
        if (animate) g.classList.add('ftv-late');
        this.layer.append(g);
      }
    }

    placeRail() {
      const info = this.genInfo;
      if (!info || !this.settings.genRail || this.cfg.embed) return;
      const v = this.view;
      // Zoomed far out, rows get thinner than their labels: show just “2 down”, and when even
      // that won't fit, no labels until you zoom in. (Sideways layouts measure across.)
      const at = info.rows.map((r) => r.pos + r.size / 2).sort((x, y) => x - y);
      const gaps = at.slice(1).map((x, i) => x - at[i]);
      const room = (gaps.length ? Math.min(...gaps) : Infinity) * v.k;
      const [full, short] = info.horiz ? [175, 44] : [52, 16];
      this.rail.classList.toggle('ftv-rail-tight', room < full && room >= short);
      this.rail.classList.toggle('ftv-rail-none', room < short);
      for (const r of info.rows) {
        if (!r.el) continue;
        const c = (info.horiz ? v.x : v.y - (this.railTop || 0)) + (r.pos + r.size / 2) * v.k;
        r.el.style.transform = info.horiz ? `translate(${c}px,0) translateX(-50%)` : `translate(0,${c}px) translateY(-50%)`;
      }
    }

    // Room the generation rail takes along the left (or top) edge.
    railInset() {
      if (!this.settings.genRail || this.cfg.embed || !this.rail || !this.rail.childElementCount) return { l: 0, t: 0 };
      return this.rail.classList.contains('ftv-rail-top') ? { l: 0, t: this.rail.offsetHeight } : { l: this.rail.offsetWidth, t: 0 };
    }

    async changeGenerations(k, delta) {
      const max = k === 'up' ? 8 : 5, min = k === 'up' ? 1 : 0;
      const v = clamp(this.settings[k] + delta, min, max);
      if (v === this.settings[k]) return;
      this.settings[k] = v;
      this.saveSettings();
      this.renderSettings();
      this.busy(true);
      try {
        await this.load(this.focus, this.settings.up, this.settings.down);
      } catch (e) {
        this.busy(false);
        this.say(this.t.error || 'Error');
        return;
      }
      this.busy(false);
      this.relayout(this.focus);
      // Bring a newly added row into view if it landed off the edge.
      if (delta > 0 && this.genInfo) {
        const up = k === 'up';
        const rows = this.genInfo.rows;
        const outer = up ? rows.reduce((a, r) => (r.gen > a.gen ? r : a), rows[0]) : rows.reduce((a, r) => (r.gen < a.gen ? r : a), rows[0]);
        const horiz = this.genInfo.horiz, size = horiz ? this.vp.clientWidth : this.vp.clientHeight;
        setTimeout(() => {
          const vw = this.view, k2 = vw.k;
          const a = (horiz ? vw.x : vw.y) + outer.pos * k2, b = a + outer.size * k2;
          let shift = 0;
          const edge = (horiz ? 0 : this.railTop || 0) + 80;
          if (a < edge) shift = edge - a; else if (b > size - 80) shift = size - 80 - b;
          if (shift) this.animateTo(vw.x + (horiz ? shift : 0), vw.y + (horiz ? 0 : shift), k2);
        }, 450);
      }
    }

    relayout(anchorId) {
      const before = this.screenPos(anchorId || this.focus);
      this.layout();
      this.render(true);
      const after = this.nodeFor(anchorId || this.focus);
      if (before && after) {
        const k = this.view.k;
        this.animateTo(before.sx - (after.x + after.w / 2) * k, before.sy - (after.y + after.h / 2) * k, k);
      }
    }

    nodeFor(id) { return this.nodes.find((n) => n.id === id && n.type === 'person'); }
    screenPos(id) {
      const c = this.cards.get(id);
      if (!c) return null;
      const m = /translate\(([-\d.]+)px,\s*([-\d.]+)px\)/.exec(c.style.transform);
      if (!m) return null;
      const x = +m[1] + c.offsetWidth / 2, y = +m[2] + c.offsetHeight / 2;
      return { sx: this.view.x + x * this.view.k, sy: this.view.y + y * this.view.k };
    }

    // ------------------------------------------------------------ camera
    apply() {
      const v = this.view;
      this.stage.style.transform = `translate(${v.x}px,${v.y}px) scale(${v.k})`;
      this.vp.style.setProperty('--ftv-k', v.k);
      this.vp.style.backgroundPosition = `${v.x}px ${v.y}px`;
      this.vp.style.backgroundSize = `${24 * v.k}px ${24 * v.k}px`;
      this.placeRail();
    }

    animateTo(x, y, k, ms = 420) {
      cancelAnimationFrame(this._raf);
      const from = Object.assign({}, this.view);
      const t0 = performance.now();
      const ease = (t) => 1 - Math.pow(1 - t, 3);
      const step = (now) => {
        const t = Math.min(1, (now - t0) / ms), e = ease(t);
        this.view.x = from.x + (x - from.x) * e;
        this.view.y = from.y + (y - from.y) * e;
        this.view.k = from.k + (k - from.k) * e;
        this.apply();
        if (t < 1) this._raf = requestAnimationFrame(step);
      };
      this._raf = requestAnimationFrame(step);
    }

    centerOnFocus(animate, smooth) {
      const n = this.nodeFor(this.focus);
      if (!n) return;
      const r = this.vp.getBoundingClientRect();
      const lay = this.settings.layout;
      let k = this.view.k;
      if (!animate) {
        if (lay === 'pedigree-right' || lay === 'pedigree-left') k = clamp(Math.min(r.width / ((PW + 60) * (r.width < 760 ? 3.1 : 4.6)), r.height / ((PH + 16) * (r.width < 760 ? 9 : 10))), 0.38, 1);
        else k = clamp(Math.min(r.width / (W * (r.width < 760 ? 4.4 : 3.6)), r.height / (ROW * 3.9)), 0.42, 1);
      }
      // Where on screen the focus person sits, depending on the layout.
      const spot = { 'pedigree-right': [0.16, 0.5], 'pedigree-left': [0.84, 0.5], 'pedigree-up': [0.5, 0.78], 'pedigree-down': [0.5, 0.22] }[lay] || [0.5, 0.6];
      if (r.width < 760 && lay === 'pedigree-right') spot[0] = 0.08;
      if (r.width < 760 && lay === 'pedigree-left') spot[0] = 0.92;
      const ins = this.railInset();
      const x = ins.l + (r.width - ins.l) * spot[0] - (lay === 'pedigree-right' ? 0 : lay === 'pedigree-left' ? n.w : n.w / 2) * k - n.x * k;
      const y = ins.t + (r.height - ins.t) * spot[1] - (n.y + n.h / 2) * k;
      if (animate || smooth) this.animateTo(x, y, k); else { this.view = { x, y, k }; this.apply(); }
    }

    fit(animate) {
      if (!this.nodes.length) return;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const n of this.nodes) { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x + n.w); y1 = Math.max(y1, n.y + n.h); }
      const r = this.vp.getBoundingClientRect();
      const pad = 40, ins = this.railInset();
      const w = r.width - ins.l, h = r.height - ins.t;
      const k = clamp(Math.min((w - pad * 2) / (x1 - x0), (h - pad * 2) / (y1 - y0)), 0.12, 1.2);
      const x = ins.l + (w - (x1 - x0) * k) / 2 - x0 * k;
      const y = ins.t + (h - (y1 - y0) * k) / 2 - y0 * k;
      animate ? this.animateTo(x, y, k) : (this.view = { x, y, k }, this.apply());
    }

    zoomBy(f, cx, cy) {
      const r = this.vp.getBoundingClientRect();
      if (cx == null) { cx = r.width / 2; cy = r.height / 2; }
      const v = this.view;
      const k = clamp(v.k * f, 0.12, 2.5);
      const x = cx - (cx - v.x) * (k / v.k);
      const y = cy - (cy - v.y) * (k / v.k);
      this.animateTo(x, y, k, 180);
    }

    bindPanZoom() {
      const vp = this.vp;
      const pts = new Map();
      let start = null, moved = false;

      const local = (e) => { const r = vp.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
      const snapshot = () => {
        const a = [...pts.values()];
        if (a.length === 1) return { view: Object.assign({}, this.view), p: a[0] };
        const m = { x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2 };
        return { view: Object.assign({}, this.view), p: m, d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) };
      };

      // Ctrl-drag (⌘-drag on a Mac) one person onto another to see how they are related.
      let rel = null;
      const cardAt = (x, y) => { const n = document.elementFromPoint(x, y); const c = n && n.closest ? n.closest('.ftv-card[data-id]') : null; return c && this.layer.contains(c) ? c : null; };
      // While dragging: a see-through copy of the card stays exactly where it was grabbed,
      // a dashed line ties it to the original, and a tag says what dropping will do,
      // then previews the answer over another person.
      const relCache = new Map();
      const setTag = (title, answer) => {
        this.relGhost.innerHTML = `<span>${esc(title)}</span>` + (answer ? `<b>${esc(answer)}</b>` : '');
      };
      const placeRel = (x, y) => {
        const r = this.root.getBoundingClientRect();
        const gx = x - r.left - rel.dx, gy = y - r.top - rel.dy;
        rel.ghost.style.transform = `translate(${gx}px,${gy}px) scale(${rel.k})`;
        this.relGhost.style.transform = `translate(${gx}px,${gy + rel.h + 8}px)`;
        const s0 = rel.card.getBoundingClientRect();
        const sx = s0.left - r.left + s0.width / 2, sy = s0.top - r.top + s0.height / 2;
        this.relTether.firstChild.setAttribute('d', `M${sx},${sy}L${x - r.left},${y - r.top}`);
      };
      const preview = (over) => {
        const q = over ? this.people[over.dataset.id] : null;
        if (!over) { setTag(this.t.relTo || 'Relationship to…'); return; }
        const key = rel.from + '|' + over.dataset.id;
        const show = (d) => { if (rel && rel.over === over) setTag(q ? q.name : '', d && d.found ? (d.short || d.name || '') : (this.t.notRelated || 'No relationship found')); };
        setTag(q ? q.name : '', '…');
        if (relCache.has(key)) { show(relCache.get(key)); return; }
        if (this.cfg.demo) return;
        clearTimeout(rel.timer);
        rel.timer = setTimeout(async () => {
          try {
            const d = await this.fetchJSON(withParams(this.cfg.relUrl, { a: key.split('|')[0], b: key.split('|')[1] }));
            relCache.set(key, d);
            show(d);
          } catch (e) { /* the drop still asks again */ }
        }, 140);
      };
      const startRel = (c, x, y, pointerId) => {
        const b = c.getBoundingClientRect();
        const ghost = c.cloneNode(true);
        ghost.classList.remove('ftv-selected', 'ftv-enter', 'ftv-pop');
        ghost.classList.add('ftv-relghost-card');
        ghost.removeAttribute('id');
        ghost.style.width = c.offsetWidth + 'px';
        rel = { from: c.dataset.id, card: c, over: null, ghost, k: b.width / (c.offsetWidth || b.width), dx: x - b.left, dy: y - b.top, h: b.height };
        ghost.style.transformOrigin = '0 0';
        this.root.insertBefore(ghost, this.relGhost);
        c.classList.add('ftv-rel-source');
        setTag(this.t.relTo || 'Relationship to…');
        this.relGhost.classList.add('on');
        this.relTether.classList.add('on');
        placeRel(x, y);
        try { vp.setPointerCapture(pointerId); } catch (ex) { /* ignore */ }
        moved = true;   // no click on the card afterwards
      };
      const stopRel = () => {
        const r = rel;
        rel = null;
        clearTimeout(r.timer);
        r.card.classList.remove('ftv-rel-source');
        if (r.over) r.over.classList.remove('ftv-drop-target');
        this.relGhost.classList.remove('on');
        this.relTether.classList.remove('on');
        r.ghost.classList.add('ftv-relghost-out');
        setTimeout(() => r.ghost.remove(), 180);
        return r;
      };
      document.addEventListener('keydown', (e) => { if (rel && e.key === 'Escape') { stopRel(); pts.clear(); start = null; setTimeout(() => { moved = false; }, 0); } });
      // On phones and tablets: hold a card for half a second, then drag it.
      let hold = null;
      const cancelHold = () => { if (hold) { clearTimeout(hold.timer); hold = null; } };

      vp.addEventListener('pointerdown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.button === 0) {
          const c = cardAt(e.clientX, e.clientY);
          if (c) {
            e.preventDefault();
            startRel(c, e.clientX, e.clientY, e.pointerId);
            return;
          }
        }
        if (e.button !== 0 && e.pointerType === 'mouse') return;
        cancelAnimationFrame(this._raf);
        pts.set(e.pointerId, local(e));
        start = snapshot();
        moved = false;
        cancelHold();
        if (e.pointerType !== 'mouse' && pts.size === 1) {
          const c = cardAt(e.clientX, e.clientY);
          if (c) {
            hold = { x: e.clientX, y: e.clientY, id: e.pointerId, timer: setTimeout(() => {
              if (!hold) return;
              const h = hold;
              hold = null;
              pts.clear();
              start = null;
              if (navigator.vibrate) { try { navigator.vibrate(15); } catch (ex) { /* ignore */ } }
              startRel(c, h.x, h.y, h.id);
              c.classList.add('ftv-pop');
              setTimeout(() => c.classList.remove('ftv-pop'), 250);
            }, 480) };
          }
        }
      });
      vp.addEventListener('pointermove', (e) => {
        if (hold && e.pointerId === hold.id && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) > 8) cancelHold();   // moved early: it's a pan
        if (rel) {
          placeRel(e.clientX, e.clientY);
          const c = cardAt(e.clientX, e.clientY);
          const self = !!(c && c.dataset.id === rel.from);
          const over = c && c.dataset.id !== rel.from ? c : null;
          if (rel.over !== over || rel.self !== self) {
            if (rel.over) rel.over.classList.remove('ftv-drop-target');
            if (over) over.classList.add('ftv-drop-target');
            rel.over = over;
            rel.self = self;
            if (self) setTag(this.t.relSelf || 'Pick someone else'); else preview(over);
          }
          return;
        }
        if (!pts.has(e.pointerId)) return;
        pts.set(e.pointerId, local(e));
        const now = snapshot();
        if (!start) return;
        const dx = now.p.x - start.p.x, dy = now.p.y - start.p.y;
        if (!moved && Math.hypot(dx, dy) < 6 && pts.size < 2) return;
        if (!moved) { moved = true; vp.classList.add('ftv-dragging'); try { vp.setPointerCapture(e.pointerId); } catch (x) { /* ignore */ } }
        let k = start.view.k;
        if (pts.size >= 2 && start.d && now.d) k = clamp(start.view.k * now.d / start.d, 0.12, 2.5);
        const f = k / start.view.k;
        this.view.k = k;
        this.view.x = now.p.x - (start.p.x - start.view.x) * f;
        this.view.y = now.p.y - (start.p.y - start.view.y) * f;
        this.apply();
      });
      const end = (e) => {
        cancelHold();
        if (rel) {
          const r = stopRel();
          setTimeout(() => { moved = false; }, 0);   // only the click that ends this drag is ignored
          if (r.over && e.type === 'pointerup') this.relate(r.from, r.over.dataset.id);
          else if (e.type === 'pointerup') this.say(this.t.relHint || 'Drop on another person to see how they are related');
          pts.clear();
          start = null;
          return;
        }
        if (!pts.has(e.pointerId)) return;
        pts.delete(e.pointerId);
        start = pts.size ? snapshot() : null;
        if (!pts.size) setTimeout(() => vp.classList.remove('ftv-dragging'), 0);
      };
      vp.addEventListener('pointerup', end);
      vp.addEventListener('pointercancel', end);
      // A drag should not count as a click on a card.
      vp.addEventListener('click', (e) => { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
      vp.addEventListener('click', (e) => { if (this.relPath && !e.target.closest('.ftv-card, .ftv-more, .ftv-sibs')) this.clearRel(); });
      // On a Mac, Ctrl-click would open the context menu: not on the tree's cards.
      vp.addEventListener('contextmenu', (e) => { if (e.ctrlKey && e.target.closest('.ftv-card')) e.preventDefault(); });
      // Show a “link” cursor on cards while Ctrl / ⌘ is held.
      const mod = (e) => this.root.classList.toggle('ftv-mod', e.ctrlKey || e.metaKey);
      window.addEventListener('keydown', mod);
      window.addEventListener('keyup', mod);
      window.addEventListener('blur', () => this.root.classList.remove('ftv-mod'));

      vp.addEventListener('wheel', (e) => {
        e.preventDefault();
        const p = local(e);
        if (e.ctrlKey || e.metaKey || Math.abs(e.deltaX) < 1 && e.deltaMode !== 0 || (Math.abs(e.deltaY) >= 50 && Math.abs(e.deltaX) < 1)) {
          const f = Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0018));
          const v = this.view, k = clamp(v.k * f, 0.12, 2.5);
          v.x = p.x - (p.x - v.x) * (k / v.k);
          v.y = p.y - (p.y - v.y) * (k / v.k);
          v.k = k;
        } else {
          this.view.x -= e.deltaX;
          this.view.y -= e.deltaY;
        }
        this.apply();
      }, { passive: false });

      vp.addEventListener('dblclick', (e) => { if (e.target === vp || e.target === this.stage || e.target === this.layer) { const p = local(e); this.zoomBy(1.6, p.x, p.y); } });
    }

    bindKeys() {
      this.root.tabIndex = -1;
      this.root.addEventListener('keydown', (e) => {
        if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) { if (e.key === 'Escape') e.target.blur(); return; }
        const step = 80;
        switch (e.key) {
          case 'ArrowLeft': this.view.x += step; this.apply(); break;
          case 'ArrowRight': this.view.x -= step; this.apply(); break;
          case 'ArrowUp': this.view.y += step; this.apply(); break;
          case 'ArrowDown': this.view.y -= step; this.apply(); break;
          case '+': case '=': this.zoomBy(1.25); break;
          case '-': this.zoomBy(0.8); break;
          case '0': this.fit(true); break;
          case 'Escape': this.closePanel(); this.clearRel(); break;
          default: return;
        }
        e.preventDefault();
      });
    }

    // ------------------------------------------------------------ search
    async search(q) {
      q = q.trim();
      const list = this.searchList;
      if (!q) { this.showRecent(); return; }
      if (q.length < 2) { list.innerHTML = ''; list.classList.remove('open'); return; }
      let results;
      try {
        if (this.cfg.demo) {
          const words = q.toLowerCase().split(/\s+/);
          results = Object.values(this.cfg.demo.people).filter((p) => words.every((w) => p.name.toLowerCase().includes(w))).slice(0, 15);
        } else {
          results = await this.fetchJSON(withParams(this.cfg.searchUrl, { q }));
        }
      } catch (e) { results = []; }
      if (this.searchInput.value.trim() !== q) return;
      list.innerHTML = '';
      if (!results.length) list.append(el('div', 'ftv-sr-empty', { text: this.t.noResults || 'No results' }));
      results.forEach((p) => {
        const item = el('button', 'ftv-sr', { type: 'button', role: 'option' });
        item.innerHTML = `${this.showPhotos ? `<span class="ftv-sr-photo ftv-${p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u'}">${this.avatar(p)}</span>` : ''}<span><b>${esc(p.name)}</b><small>${esc(p.lifespan)}${p.birth && p.birth.short ? ' · ' + esc(p.birth.short) : ''}</small></span>`;
        item.addEventListener('click', () => {
          list.classList.remove('open');
          this.searchInput.value = '';
          this.searchInput.blur();
          this.root.classList.remove('ftv-searching');
          this.people[p.id] = this.people[p.id] || p;
          this.setFocus(p.id);
        });
        item.addEventListener('keydown', (e) => {
          if (e.key === 'ArrowDown' && item.nextElementSibling) { e.preventDefault(); item.nextElementSibling.focus(); }
          if (e.key === 'ArrowUp') { e.preventDefault(); (item.previousElementSibling || this.searchInput).focus(); }
        });
        list.append(item);
      });
      list.classList.add('open');
    }

    // ------------------------------------------------------------ profile panel
    localDetails(id) {
      const P = this.people, F = this.families, p = P[id];
      const d = Object.assign({}, p, { parents: [], siblings: [], spouses: [], events: [], parentFamilies: [] });
      p.famc.forEach((fid) => {
        const f = F[fid]; if (!f) return;
        [f.husb, f.wife].forEach((x) => { if (x && P[x]) d.parents.push(P[x]); });
        d.parentFamilies.push({ family: fid, label: p.famcType && p.famcType[fid] ? p.famcType[fid].label : '', parents: [f.husb, f.wife].filter((x) => x && P[x]).map((x) => P[x]) });
        f.children.forEach((c) => { if (c !== id && P[c]) d.siblings.push(P[c]); });
      });
      p.fams.forEach((fid) => {
        const f = F[fid]; if (!f) return;
        const sid = f.husb === id ? f.wife : f.husb;
        d.spouses.push({ family: fid, person: sid && P[sid] ? P[sid] : null, marriage: f.marriage, children: f.children.filter((c) => P[c]).map((c) => P[c]) });
      });
      if (p.birth) d.events.push({ tag: 'BIRT', label: this.t.born || 'Birth', date: p.birth.date, place: p.birth.short || p.birth.place, year: p.birth.year, ages: p.birth.ages });
      d.spouses.forEach((s) => { if (s.marriage) d.events.push({ label: this.t.married || 'Marriage', date: s.marriage.date, place: s.marriage.place, value: s.person ? s.person.name : '', year: s.marriage.year }); });
      if (p.death) d.events.push({ tag: 'DEAT', label: this.t.died || 'Death', date: p.death.date, place: p.death.short || p.death.place, year: p.death.year });
      d.events.sort((a, b) => (a.year || 0) - (b.year || 0));
      return d;
    }

    // Editors get a short menu of common events. Each opens webtrees' own form, because
    // MBL Charts never edits records itself (see docs/DESIGN.md).
    addEventMenu(d) {
      if (!d.canEdit || this.cfg.demo || !Array.isArray(d.addEvents) || !d.addEvents.length) return '';
      const t = this.t;
      return `<details class="ftv-addev"><summary>${ICON.plus}${esc(t.addEvent || 'Add an event')}</summary><div class="ftv-addev-list">` +
        d.addEvents.map((e) => `<a href="${esc(e.url)}">${esc(e.label)}</a>`).join('') +
        (d.addEventsMore ? `<a href="${esc(d.addEventsMore)}">${esc(t.addEventMore || 'Other events…')}</a>` : '') +
        `</div><p class="ftv-addev-note">${esc(t.addEventNote || '')}</p></details>`;
    }

    /** “Age 72”, or “Age about 72” when a date is approximate; '' when unknown. */
    deathAge(p) {
      if (!p || p.ageDeath == null) return '';
      return (this.t.aged || 'Age') + ' ' + (p.ageAbout ? (this.t.about || 'about') + ' ' : '') + p.ageDeath;
    }

    async openPanel(id) {
      if (!this.people[id]) return;
      this.selected = id;
      this.cards.forEach((c, k) => c.classList.toggle('ftv-selected', k === id || k.startsWith(id + '~')));
      this.renderPanel(this.localDetails(id), true);
      this.panel.classList.add('open');
      this.panel.setAttribute('aria-hidden', 'false');
      this.panel.inert = false;
      this.root.classList.add('ftv-panel-open');
      if (this.cfg.demo) return;
      try {
        const d = await this.fetchJSON(withParams(this.cfg.personUrl, { xref: id }));
        if (this.selected === id) this.renderPanel(d, false);
      } catch (e) { /* keep local details */ }
    }

    closePanel() {
      this.selected = null;
      this.panel.classList.remove('open');
      this.panel.setAttribute('aria-hidden', 'true');
      this.panel.inert = true;   // closed: out of the Tab order too
      this.root.classList.remove('ftv-panel-open');
      this.cards.forEach((c) => c.classList.remove('ftv-selected'));
    }

    renderPanel(d, partial) {
      const t = this.t;
      const sexCls = d.sex === 'M' ? 'm' : d.sex === 'F' ? 'f' : 'u';
      const person = (p, sub) => p ? `<button type="button" class="ftv-rel" data-id="${esc(p.id)}">${this.showPhotos ? `<span class="ftv-rel-photo ftv-${p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u'}">${this.avatar(p)}</span>` : `<span class="ftv-rel-dot ftv-${p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u'}"></span>`}<span class="ftv-rel-text"><b>${esc(p.name)}</b><small>${esc(sub || p.lifespan)}</small></span></button>` : '';
      const section = (title, body) => body ? `<section><h4>${esc(title)}</h4>${body}</section>` : '';

      const ageTxt = this.deathAge(d);
      // Birth and death are in the summary at the top, so the list holds the other life
      // events. A second birth or death record (another date or source) is still listed.
      let events = '';
      const skip = { BIRT: !!d.birth, DEAT: !!d.death };
      (d.events || []).forEach((e) => {
        if (skip[e.tag]) { skip[e.tag] = false; return; }
        events += `<li><span class="ftv-ev-year">${esc(e.year || '')}</span><span class="ftv-ev-body"><b>${esc(e.label)}</b>${e.value ? ' · ' + esc(e.value) : ''}<small>${esc([e.date, e.tag === 'DEAT' ? ageTxt : '', e.place, this.ages(e.ages)].filter(Boolean).join(' · '))}</small></span></li>`;
      });

      let families = '';
      (d.spouses || []).forEach((s) => {
        const sub = s.marriage ? (t.married || 'Married') + ' ' + (s.marriage.date || '') : '';
        families += `<div class="ftv-fam">${person(s.person, s.person ? s.person.lifespan + (sub ? ' · ' + sub : '') : '')}` +
          (s.children && s.children.length ? `<div class="ftv-kids">${s.children.map((c) => person(c)).join('')}</div>` : '') +
          (s.addChild ? `<a class="ftv-add" href="${esc(s.addChild)}">${ICON.plus}${esc(t.addChild || 'Add a child')}</a>` : '') + '</div>';
      });

      let adds = '';
      if (d.canEdit && !this.cfg.demo) {
        const hasF = (d.parents || []).some((p) => p.sex === 'M');
        const hasM = (d.parents || []).some((p) => p.sex === 'F');
        if (!hasF && d.addFather) adds += `<a class="ftv-add" href="${esc(d.addFather)}">${ICON.plus}${esc(t.addFather || 'Add a father')}</a>`;
        if (!hasM && d.addMother) adds += `<a class="ftv-add" href="${esc(d.addMother)}">${ICON.plus}${esc(t.addMother || 'Add a mother')}</a>`;
        if (d.addSpouse) adds += `<a class="ftv-add" href="${esc(d.addSpouse)}">${ICON.plus}${esc(t.addSpouse || 'Add a spouse')}</a>`;
      }

      const born = d.birth ? [d.birth.date, d.birth.short || d.birth.place, this.ages(d.birth.ages)].filter(Boolean).join(' · ') : '';
      const died = d.death ? [d.death.date, ageTxt, d.death.short || d.death.place].filter(Boolean).join(' · ') : '';

      this.panel.innerHTML =
        `<div class="ftv-panel-grip"></div>` +
        `<button type="button" class="ftv-panel-close" aria-label="${esc(t.close || 'Close')}">${ICON.close}</button>` +
        `<header class="ftv-panel-head">` +
          (this.showPhotos ? `<div class="ftv-panel-photo ftv-${sexCls}">${this.avatar(d)}</div>` : '') +
          `<div><h3>${esc(d.name)}</h3><p class="ftv-panel-life">${esc(d.lifespan)}</p>` +
          (born ? `<p class="ftv-panel-fact"><span>${esc(t.born || 'Birth')}</span>${esc(born)}</p>` : '') +
          (died ? `<p class="ftv-panel-fact"><span>${esc(t.died || 'Death')}</span>${esc(died)}</p>` : '') +
          (d.relToMe != null ? `<div class="ftv-panel-rel"><span class="ftv-panel-label">${esc(t.relToMe || 'Relationship to me')}</span>` +
            (d.relToMe
              ? `<b>${esc(d.relToMe)}</b>` + (d.relSide ? `<small>${esc(d.relSide)}</small>` : '') +
                (this.cfg.me && this.cfg.me !== d.id ? `<button type="button" class="ftv-linkbtn" data-relme="1">${ICON.relate}<span class="ftv-linkbtn-text">${esc(t.showOnTree || 'Show on tree')}</span></button>` : '')
              : `<small>${esc(t.notRelated || 'No relationship found')}</small>`) +
            `</div>` : '') +
          `</div></header>` +
        `<div class="ftv-panel-actions">` +
          (d.id !== this.focus ? `<button type="button" class="ftv-action ftv-primary" data-center="${esc(d.id)}">${ICON.target}${esc(t.center || 'Center here')}</button>` : '') +
          (this.cfg.demo ? '' : `<a class="ftv-action" href="${esc(d.url)}">${ICON.link}${esc(t.profile || 'View profile')}</a>`) +
        `</div>` +
        `<div class="ftv-panel-body${partial ? ' ftv-partial' : ''}">` +
          (this.settings.gaps && (this.gapsOf(d) || []).length ? section(t.gapsView || 'Research gaps', `<div class="ftv-gaplist">${this.gapNames(this.gapsOf(d)).map((g) => `<span>${esc(g)}</span>`).join('')}</div>`) : '') +
          section(t.events || 'Events', (events ? `<ul class="ftv-events">${events}</ul>` : '') + this.addEventMenu(d)) +
          section(t.parents || 'Parents', (d.parentFamilies || []).length > 1
            ? d.parentFamilies.map((g) => `<h5 class="ftv-subhead">${esc(g.label)}</h5>` + g.parents.map((p) => person(p)).join('')).join('')
            : (d.parents || []).map((p) => person(p)).join('')) +
          section(t.spouses || 'Spouses', families) +
          section(t.siblings || 'Siblings', (d.siblings || []).map((p) => person(p)).join('')) +
          ((d.charts || []).length ? section(t.charts || 'Charts', `<div class="ftv-chips">${d.charts.map((c) => `<a class="ftv-chip" href="${esc(c.url)}">${esc(c.title)}</a>`).join('')}</div>`) : '') +
          (adds ? `<section class="ftv-adds">${adds}</section>` : '') +
        `</div>`;

      this.panel.querySelector('.ftv-panel-close').addEventListener('click', () => this.closePanel());
      const c = this.panel.querySelector('[data-center]');
      if (c) c.addEventListener('click', () => { this.closePanel(); this.setFocus(d.id); });
      const rm = this.panel.querySelector('[data-relme]');
      if (rm) rm.addEventListener('click', () => {
        if (window.innerWidth < 760) this.closePanel();
        if (this.isTimeline()) this.setView('tree');   // “Show on tree” always shows it on the tree
        this.working(rm, () => this.relate(this.cfg.me, d.id));
      });
      this.panel.querySelectorAll('.ftv-rel').forEach((b) => b.addEventListener('click', () => {
        const id = b.dataset.id;
        const n = this.nodeFor(id);
        if (n) {
          const r = this.vp.getBoundingClientRect(), k = this.view.k;
          const narrow = r.width < 760;
          this.animateTo((narrow ? r.width / 2 : (r.width - 380) / 2) - (n.x + n.w / 2) * k, (narrow ? r.height * 0.28 : r.height / 2) - (n.y + n.h / 2) * k, k);
          this.openPanel(id);
        } else {
          this.closePanel();
          this.setFocus(id);
        }
      }));

      // Swipe the sheet down to close it on phones.
      const grip = this.panel.querySelector('.ftv-panel-grip');
      let y0 = null;
      grip.addEventListener('pointerdown', (e) => { y0 = e.clientY; grip.setPointerCapture(e.pointerId); });
      grip.addEventListener('pointermove', (e) => { if (y0 != null) this.panel.style.transform = `translateY(${Math.max(0, e.clientY - y0)}px)`; });
      grip.addEventListener('pointerup', (e) => { if (y0 != null && e.clientY - y0 > 80) this.closePanel(); this.panel.style.transform = ''; y0 = null; });
    }
  }

  // ---------------------------------------------------------------- boot
  window.MblFamilyTree = window.FamilyTreeView = {
    mount(node, config) { return new MblFamilyTree(node, config); },
    Class: MblFamilyTree,
    util: { el, esc, clamp, ICON, silhouette },
  };

  const boot = () => {
    document.querySelectorAll('.ftv[data-config]').forEach((n) => {
      if (n._ftv) return;
      n._ftv = new MblFamilyTree(n, JSON.parse(n.dataset.config));
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
