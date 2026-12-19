/*!
 * MBL Charts for webtrees — Timeline view: the family's lives on one time line.
 * Adds the “Timeline” view to MBL Charts; shares its data, profile panel,
 * search, theme and relationships.
 * Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
 */
(function () {
  'use strict';

  const App = window.MblFamilyTree;
  if (!App || !App.Class) return;
  const { el, esc, clamp } = App.util;

  const ROWH = 34;         // height of one person's row
  const NAMEW = 210;       // width of the names column
  const NAMEW_SM = 128;    // … on phones

  // World events come from world-events.js (one line each, easy to edit).
  const WORLD = Array.isArray(window.MblWorldEvents) ? window.MblWorldEvents : [];
  // British spelling for visitors who use webtrees in British-style English.
  const UK = { color: 'colour', colors: 'colours', center: 'centre', centers: 'centres', organized: 'organised', honor: 'honour', favorite: 'favourite', labor: 'labour' };
  const britishSpelling = (text) => text.replace(/\b[A-Za-z]+\b/g, (w) => {
    const b = UK[w.toLowerCase()];
    return b ? (w[0] === w[0].toUpperCase() ? b[0].toUpperCase() + b.slice(1) : b) : w;
  });


  const THIS_YEAR = new Date().getFullYear();

  Object.assign(App.Class.prototype, {
    // Who is on the timeline: the same circle the tree shows — ancestors and
    // descendants to the chosen depth, brothers and sisters, and spouses.
    tlPeople() {
      const P = this.people, F = this.families, s = this.settings;
      const gen = new Map();
      const add = (id, g) => { if (P[id] && !gen.has(id)) gen.set(id, g); };
      add(this.focus, 0);
      const up = (id, g, left) => {
        if (left <= 0) return;
        const fam = this.parentFamOf(P[id]);
        if (!fam) return;
        [fam.husb, fam.wife].forEach((x) => { if (x && P[x]) { add(x, g - 1); up(x, g - 1, left - 1); } });
      };
      up(this.focus, 0, s.up);
      const down = (id, g, left) => {
        (P[id] ? P[id].fams : []).forEach((fid) => {
          const fam = F[fid];
          if (!fam) return;
          const sp = fam.husb === id ? fam.wife : fam.husb;
          if (sp) add(sp, g);
          if (left > 0) fam.children.forEach((c) => { if (P[c]) { add(c, g + 1); down(c, g + 1, left - 1); } });
        });
      };
      down(this.focus, 0, s.down);
      if (s.siblings) {
        const fam = this.parentFamOf(P[this.focus]);
        if (fam) fam.children.forEach((c) => { if (c !== this.focus) { add(c, 0); down(c, 0, 0); } });
      }
      return gen;
    },

    // Years a life covers on the line (with flags for unknown ends).
    tlSpan(p) {
      let b = p.birth && p.birth.year, d = p.death && p.death.year;
      const est = { b: false, d: false };
      if (b == null && d != null) { b = d - 60; est.b = true; }
      if (b != null && d == null) {
        if (!p.dead) d = THIS_YEAR;
        else { d = Math.min(b + 70, THIS_YEAR); est.d = true; }
      }
      return b == null ? null : { b, d, est, living: !p.dead && !(p.death && p.death.year) };
    },

    tlGenLabel(g) {
      const t = this.t;
      if (g === 0) return t.tlYourGen || 'Same generation';
      if (g === -1) return t.parents || 'Parents';
      if (g === -2) return t.tlGrandparents || 'Grandparents';
      if (g === -3) return t.tlGreatGrandparents || 'Great-grandparents';
      if (g < -3) return (t.tlGreatN || '%s× great-grandparents').replace('%s', String(-g - 2));
      if (g === 1) return t.children || 'Children';
      if (g === 2) return t.tlGrandchildren || 'Grandchildren';
      if (g === 3) return t.tlGreatGrandchildren || 'Great-grandchildren';
      return (t.tlGreatNc || '%s× great-grandchildren').replace('%s', String(g - 2));
    },

    renderTimeline(keepScroll) {
      const P = this.people, F = this.families, t = this.t;
      const phone = window.innerWidth < 760;
      const nameW = phone ? NAMEW_SM : NAMEW;
      const gen = this.tlPeople();

      // Rows: oldest generation first, then by year of birth.
      const rows = [...gen.entries()].map(([id, g]) => ({ id, g, p: P[id], span: this.tlSpan(P[id]) }))
        .sort((a, b) => a.g - b.g || ((a.span ? a.span.b : 9999) - (b.span ? b.span.b : 9999)));
      const spans = rows.map((r) => r.span).filter(Boolean);
      const y0 = Math.floor((Math.min(...spans.map((x) => x.b), THIS_YEAR - 50) - 5) / 10) * 10;
      const y1 = Math.min(Math.ceil((Math.max(...spans.map((x) => x.d), y0 + 50) + 5) / 10) * 10, THIS_YEAR + 10);

      const prevScroll = keepScroll && this.tlScroll ? { l: this.tlScroll.scrollLeft, t: this.tlScroll.scrollTop } : null;
      const avail = Math.max(200, (this.tl.clientWidth || this.root.clientWidth) - nameW - 24);
      if (!this.tlK || !keepScroll) this.tlK = clamp(avail / (y1 - y0), 2, 60);
      const k = this.tlK;
      const x = (yr) => (yr - y0) * k;
      const W = (y1 - y0) * k;

      // Rows grouped by generation, each with a heading.
      let body = '', lastG = null, rowIndex = 0;
      const rowY = new Map();
      rows.forEach((r) => {
        if (r.g !== lastG) {
          body += `<div class="ftv-tl-gen"><span>${esc(this.tlGenLabel(r.g))}</span></div>`;
          lastG = r.g;
        }
        rowY.set(r.id, rowIndex++);
        const p = r.p, sx = p.sex === 'M' ? 'm' : p.sex === 'F' ? 'f' : 'u';
        let bar = '';
        if (r.span) {
          const { b, d, est, living } = r.span;
          const left = x(b), width = Math.max(3, x(d) - x(b));
          const marks = [];
          // Marriages and the births of their children, on this person's line.
          p.fams.forEach((fid) => {
            const fam = F[fid];
            if (!fam) return;
            if (fam.marriage && fam.marriage.year) {
              const sp = fam.husb === r.id ? fam.wife : fam.husb;
              const tip = (t.married || 'Marriage') + ' ' + fam.marriage.year + (sp && P[sp] ? ' · ' + P[sp].name : '');
              marks.push(`<i class="ftv-tl-marr" style="left:${x(fam.marriage.year) - left}px" title="${esc(tip)}"></i>`);
            }
            fam.children.forEach((c) => {
              const cp = P[c];
              if (cp && cp.birth && cp.birth.year) marks.push(`<i class="ftv-tl-kid" style="left:${x(cp.birth.year) - left}px" title="${esc((t.born || 'Birth') + ' ' + cp.birth.year + ' · ' + cp.name)}"></i>`);
            });
          });
          const cls = ['ftv-tl-bar', 'ftv-' + sx, est.b ? 'est-b' : '', est.d ? 'est-d' : '', living ? 'living' : ''].join(' ');
          const label = phone ? '' : `<span class="ftv-tl-years">${esc(p.lifespan)}</span>`;
          bar = `<div class="${cls}" style="left:${left}px;width:${width}px">${label}${marks.join('')}</div>`;
        } else {
          bar = `<div class="ftv-tl-nodates">${esc(t.tlNoDates || 'Dates not known')}</div>`;
        }
        let gapDot = '';
        const gaps = this.gapsOf(p);
        if (gaps) {
          const n = gaps.length;
          gapDot = `<b class="ftv-tl-gap ${n === 0 ? 'g0' : n <= 2 ? 'g1' : 'g2'}" title="${esc(n ? (t.gapsMissing || 'Missing') + ': ' + this.gapNames(gaps).join(', ') : (t.gapsNone || 'Nothing missing'))}">${n || '✓'}</b>`;
        }
        body +=
          `<div class="ftv-tl-row${r.id === this.focus ? ' focus' : ''}" data-id="${esc(r.id)}">` +
            `<div class="ftv-tl-name" role="button" tabindex="0"><span class="ftv-tl-dot ftv-${sx}"></span><span class="ftv-tl-nm">${esc(p.name)}</span>${gapDot}<em class="ftv-tl-age"></em></div>` +
            `<div class="ftv-tl-lane" style="width:${W}px">${bar}</div>` +
          `</div>`;
      });

      // Time axis: a label every 10, 20 or 50 years depending on the zoom.
      const step = k >= 9 ? 10 : k >= 4 ? 20 : 50;
      let axis = '', grid = '';
      for (let yr = Math.ceil(y0 / step) * step; yr <= y1; yr += step) {
        axis += `<span style="left:${x(yr)}px">${yr}</span>`;
        grid += `<i style="left:${x(yr)}px"></i>`;
      }
      // World events: faint bands behind the lives for those that lasted a while, and
      // names in their own strip at the top. When names don't fit, the headline
      // events get the room first and the rest show as small marks; zoom in to read them.
      let bands = '', chips = '', ticks = '';
      if (this.settings.events) {
        const maxLanes = this.vp.clientWidth < 600 || window.innerWidth < 600 ? 2 : 3;
        const lanes = [];   // per line of the strip: the [left, right] spans already taken
        const seen = WORLD.filter(([a, b]) => !(b < y0 || a > y1))
          .map(([a, b, name, regions, type, major]) => ({ a, b, name: this.cfg.british ? britishSpelling(name) : name, regions, type, major: !!major }));
        seen.forEach((e) => {
          if (e.b > e.a && e.b - e.a <= 25) bands += `<div class="ftv-tl-band" style="left:${x(e.a)}px;width:${Math.max(2, x(e.b + 1) - x(e.a))}px" title="${esc(e.name + ' (' + e.a + '–' + e.b + ')')}"></div>`;
        });
        const rank = (e) => (e.major ? 0 : e.type === 'H' ? (e.b > e.a ? 1 : 2) : 3);
        seen.slice().sort((p, q) => rank(p) - rank(q) || p.a - q.a).forEach((e) => {
          const tip = e.name + ' (' + (e.a === e.b ? e.a : e.a + '–' + e.b) + ')';
          const w = Math.min(170, e.name.length * 6.2 + 14);
          const l = x(e.a), r = l + w + 4;
          const lane = lanes.findIndex((spans) => spans.every(([sl, sr]) => r <= sl || l >= sr));
          if (lane >= 0 || lanes.length < maxLanes) {
            const n = lane >= 0 ? lane : lanes.push([]) - 1;
            lanes[n].push([l, r]);
            chips += `<span class="ftv-tl-chip" role="button" tabindex="0" data-tip="${esc(tip)}" style="left:${l}px;top:${4 + n * 18}px;max-width:${w}px" title="${esc(tip)}">${esc(e.name)}</span>`;
          } else {
            ticks += `<span class="ftv-tl-tick" role="button" tabindex="0" data-tip="${esc(tip)}" style="left:${l}px" title="${esc(tip)}"></span>`;
          }
        });
        this.tlEventLanes = Math.max(1, lanes.length);
        this.tlHasTicks = !!ticks;
      }

      this.tl.innerHTML =
        `<div class="ftv-tl-scroll">` +
          `<div class="ftv-tl-inner" style="--ftv-namew:${nameW}px;width:${nameW + W + 24}px">` +
            `<div class="ftv-tl-axis"><div class="ftv-tl-corner"></div><div class="ftv-tl-ticks" style="width:${W}px">${axis}</div></div>` +
            (chips || ticks ? `<div class="ftv-tl-events"><div class="ftv-tl-name ftv-tl-evname">${esc(t.worldEvents || 'World events')}</div><div class="ftv-tl-lane" style="width:${W}px;height:${8 + this.tlEventLanes * 18 + (this.tlHasTicks ? 12 : 0)}px">${chips}<div class="ftv-tl-ticks-row" style="top:${6 + this.tlEventLanes * 18}px">${ticks}</div></div></div>` : '') +
            `<div class="ftv-tl-body">` +
              `<div class="ftv-tl-under" style="left:${nameW}px;width:${W}px">${grid}${bands}<div class="ftv-tl-now" style="left:${x(THIS_YEAR)}px"></div></div>` +
              body +
              `<div class="ftv-tl-cursor" style="left:${nameW}px"><span></span></div>` +
            `</div>` +
          `</div>` +
        `</div>`;

      this.tlScroll = this.tl.querySelector('.ftv-tl-scroll');
      // How tall the frozen header is (years, plus World events on larger screens), so the
      // year marker's label sits just under it.
      const evRow = this.tlScroll.querySelector('.ftv-tl-events');
      const frozen = evRow && getComputedStyle(evRow).position === 'sticky' ? evRow.offsetHeight : 0;
      this.tlScroll.style.setProperty('--ftv-tl-head', (28 + frozen) + 'px');
      if (this.placeBrand) this.placeBrand();
      this.tlMeta = { y0, y1, k, nameW, x, avail };
      this.tlSpans = new Map(rows.map((r) => [r.id, r.span]));
      if (prevScroll) { this.tlScroll.scrollLeft = prevScroll.l; this.tlScroll.scrollTop = prevScroll.t; }
      else {
        // Start with the focus person's life in view.
        const fr = rows.find((r) => r.id === this.focus);
        if (fr && fr.span) this.tlScroll.scrollLeft = Math.max(0, x(fr.span.b) - avail * 0.25);
      }
      this.tlBind(rows);
      this.tlHighlight();
    },

    tlBind(rows) {
      const sc = this.tlScroll, meta = this.tlMeta;
      const body = sc.querySelector('.ftv-tl-body');
      const cursor = sc.querySelector('.ftv-tl-cursor');
      const span = new Map(rows.map((r) => [r.id, r.span]));

      // Tap an event's name or mark to read it in full (phones have no hover).
      sc.querySelectorAll('.ftv-tl-chip, .ftv-tl-tick').forEach((ev) => {
        const read = () => this.say(ev.dataset.tip);
        ev.addEventListener('click', read);
        ev.addEventListener('keydown', (e) => { if (e.key === 'Enter') read(); });
      });

      // Tap a name or a bar to open the profile (the same panel as the tree).
      sc.querySelectorAll('.ftv-tl-row').forEach((row) => {
        const open = (e) => { if (e.target.closest('.ftv-tl-marr, .ftv-tl-kid')) return; this.openPanel(row.dataset.id); };
        row.querySelector('.ftv-tl-name').addEventListener('click', open);
        row.querySelector('.ftv-tl-name').addEventListener('keydown', (e) => { if (e.key === 'Enter') open(e); });
        const bar = row.querySelector('.ftv-tl-bar');
        if (bar) bar.addEventListener('click', open);
      });

      // The year under the pointer, and everyone's age in that year.
      const show = (clientX) => {
        const r = body.getBoundingClientRect();
        const px = clientX - r.left - meta.nameW;
        if (px < 0) { cursor.style.display = 'none'; sc.querySelectorAll('.ftv-tl-age').forEach((a) => { a.textContent = ''; }); return; }
        const yr = Math.round(meta.y0 + px / meta.k);
        cursor.style.display = 'block';
        cursor.style.left = (meta.nameW + (yr - meta.y0) * meta.k) + 'px';
        cursor.firstChild.textContent = yr;
        sc.querySelectorAll('.ftv-tl-row').forEach((row) => {
          const s = span.get(row.dataset.id);
          const a = row.querySelector('.ftv-tl-age');
          a.textContent = s && yr >= s.b && yr <= s.d && !s.est.b ? String(yr - s.b) : '';
        });
      };
      body.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') show(e.clientX); });
      body.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') show(-1e6); });
      // On touch screens, tap an empty part of the lines to place the year marker.
      body.addEventListener('click', (e) => {
        if (e.target.closest('.ftv-tl-name, .ftv-tl-bar')) return;
        show(e.clientX);
      });

      // Ctrl/⌘ + wheel zooms the years.
      sc.addEventListener('wheel', (e) => {
        if (!(e.ctrlKey || e.metaKey)) return;
        e.preventDefault();
        this.tlZoom(Math.exp(-e.deltaY * 0.01), e.clientX);
      }, { passive: false });
    },

    // Zoom the years, keeping the year under the pointer (or the middle) still.
    tlZoom(f, clientX) {
      if (!this.tlScroll || !this.tlMeta) return;
      const sc = this.tlScroll, meta = this.tlMeta;
      const r = sc.getBoundingClientRect();
      const px = (clientX == null ? r.left + meta.nameW + (r.width - meta.nameW) / 2 : clientX) - r.left - meta.nameW;
      const yr = meta.y0 + (sc.scrollLeft + px) / meta.k;
      this.tlK = clamp(meta.k * f, 1.5, 80);
      this.renderTimeline(true);
      this.tlScroll.scrollLeft = Math.max(0, (yr - this.tlMeta.y0) * this.tlK - px);
    },

    // Bring someone's row into view (a third of the way down, with their life near the left)
    // and light it up for a moment. False when they aren't on the timeline.
    tlReveal(id) {
      const sc = this.tlScroll;
      if (!sc || !id) return false;
      const row = sc.querySelector(`.ftv-tl-row[data-id="${CSS.escape(id)}"]`);
      if (!row) return false;
      const head = parseFloat(getComputedStyle(sc).getPropertyValue('--ftv-tl-head')) || 28;
      const rowTop = row.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop;
      const top = Math.max(0, rowTop - head - (sc.clientHeight - head) / 3);
      const span = this.tlSpans && this.tlSpans.get(id), m = this.tlMeta;
      const left = span && m ? Math.max(0, m.x(span.b) - m.avail * 0.25) : sc.scrollLeft;
      const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      sc.scrollTo({ top, left, behavior: still ? 'auto' : 'smooth' });
      row.classList.remove('ftv-flash');
      void row.offsetWidth;   // restart the animation
      row.classList.add('ftv-flash');
      setTimeout(() => row.classList.remove('ftv-flash'), 2200);
      return true;
    },

    tlFit() {
      this.tlK = null;
      this.renderTimeline(false);
      this.tlScroll.scrollLeft = 0;
    },

    // Rows on a relationship path light up, as cards do on the tree.
    tlHighlight() {
      if (!this.tlScroll) return;
      const ids = new Set((this.relPath || []).filter((_, i) => i % 2 === 0));
      this.tlScroll.querySelectorAll('.ftv-tl-row').forEach((row) => row.classList.toggle('path', ids.has(row.dataset.id)));
      this.tl.classList.toggle('relating', ids.size > 0);
    },
  });
})();
