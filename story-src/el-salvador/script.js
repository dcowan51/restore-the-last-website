(() => {
  const root = document.documentElement;

  // Theme: black is the default; the switch remembers a choice where storage allows.
  document.querySelector('[data-theme-toggle]')?.addEventListener('click', () => {
    const light = root.dataset.theme ? root.dataset.theme === 'light' : matchMedia('(prefers-color-scheme: light)').matches;
    root.dataset.theme = light ? 'dark' : 'light';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
  });

  // Reading level: Summary (the highlights), Easy (the default) or Full detail. Remembered where storage allows.
  const LEVELS = ['summary', 'plain', 'full'];
  const setLevel = (lv) => {
    lv = LEVELS.includes(lv) && (lv !== 'summary' || document.querySelector('button[data-level="summary"]')) ? lv : 'plain';
    if (lv === 'plain') delete root.dataset.level; else root.dataset.level = lv;
    document.querySelectorAll('button[data-level]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.level === lv)));
    const rule = document.querySelector('[data-rule]');
    if (rule) rule.setAttribute('href', lv === 'summary' ? '#sum' : '#p1');
    try { localStorage.setItem('level', lv); } catch (e) {}
  };
  document.querySelectorAll('button[data-level]').forEach((b) => b.addEventListener('click', () => setLevel(b.dataset.level)));
  document.querySelectorAll('[data-pick-level]').forEach((b) => b.addEventListener('click', () => {
    setLevel(b.dataset.pickLevel);
    document.getElementById('p1')?.scrollIntoView();
  }));
  // In Summary mode the parts are folded away; following a link into one opens the Easy version first.
  document.addEventListener('click', (ev) => {
    const a = ev.target.closest('a[href^="#"]');
    if (!a || root.dataset.level !== 'summary') return;
    const target = document.getElementById(a.getAttribute('href').slice(1));
    if (target && !target.closest('#top, #sum')) setLevel('plain');
  }, true);
  let saved = null;
  try { saved = localStorage.getItem('level'); } catch (e) {}
  setLevel(saved || 'plain');

  // Setting the stage: skipping or finishing the backstory folds it away again.
  const stageEl = document.querySelector('[data-stage]');
  document.querySelectorAll('[data-stage-skip],[data-stage-done]').forEach((l) => l.addEventListener('click', () => { if (stageEl) stageEl.open = false; }));

  // The sticky header's height, so anchors and the leg tracker sit just below it.
  const header = document.querySelector('header.top');
  const setHH = () => root.style.setProperty('--hh', `${header.offsetHeight}px`);
  setHH(); addEventListener('resize', setHH);

  // Progress: the part being read is marked in the header; parts already passed are filled.
  // Part 3: each part of their argument is marked once the reader has scrolled past its findings.
  // Both follow scroll position, so jumping straight to a later part updates them too.
  const progLinks = [...document.querySelectorAll('[data-prog]')];
  const order = ['top', ...progLinks.map((a) => a.dataset.prog)];
  const sections = order.map((id) => document.getElementById(id)).filter(Boolean);
  const tracker = document.querySelector('.tracker');
  // Part 2: the count follows the step the reader is on.
  const sc = document.querySelector('[data-scrolly]');
  const scSteps = sc ? [...sc.querySelectorAll('.sstep')] : [];
  const scDots = sc ? [...sc.querySelectorAll('.dot[data-out]')] : [];
  const scCounts = sc ? JSON.parse(sc.dataset.counts) : [];
  const scLabels = sc ? JSON.parse(sc.dataset.labels) : [];
  let scAt = -1;
  const scShow = (n) => {
    if (n === scAt) return;
    scAt = n; sc.dataset.at = n;
    scDots.forEach((d) => {
      const out = +d.dataset.out;
      d.classList.toggle('gone', out <= Math.min(n, 2));
      d.classList.toggle('lit', out === 9 && n >= 2);
      d.classList.toggle('none', out === 9 && n >= 4);
    });
    sc.querySelector('[data-snum]').textContent = scCounts[n];
    sc.querySelector('[data-slbl]').textContent = scLabels[n];
    scSteps.forEach((st, i) => st.classList.toggle('on', i === n));
  };
  const groups = [...document.querySelectorAll('[data-leg-group]')];
  if (tracker) tracker.classList.add('js');
  let ticking = false;
  const update = () => {
    ticking = false;
    const line = innerHeight * 0.4;
    let cur = 'top';
    sections.forEach((sec) => { if (sec.getBoundingClientRect().top <= line) cur = sec.id; });
    const at = order.indexOf(cur);
    progLinks.forEach((a) => {
      const i = order.indexOf(a.dataset.prog);
      a.classList.toggle('seen', i < at);
      if (i === at) a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current');
    });
    if (sc) {
      let n = 0;
      scSteps.forEach((st, i) => { if (st.getBoundingClientRect().top <= innerHeight * 0.62) n = i; });
      scShow(n);
    }
    groups.forEach((g) => {
      if (g.getBoundingClientRect().bottom <= innerHeight * 0.6) {
        tracker?.querySelector(`[data-track="${g.dataset.legGroup}"]`)?.classList.add('done');
      }
    });
  };
  const onScroll = () => { if (!ticking) { ticking = true; setTimeout(update, 60); } };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);
  update();

  // The record: filter findings by rank and by the part of the argument each one hits.
  const fds = [...document.querySelectorAll('.fd')];
  const tierBtns = [...document.querySelectorAll('.flt')];
  const legBtns = [...document.querySelectorAll('.lf')];
  const shown = document.querySelector('[data-shown]');
  let tier = null, leg = 'all';
  const apply = () => {
    let n = 0;
    fds.forEach((f) => {
      const hit = (!tier || f.dataset.tier === tier) && (leg === 'all' || f.dataset.leg === leg);
      f.hidden = !hit; n += hit;
    });
    tierBtns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.tier === tier)));
    legBtns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.leg === leg)));
    if (shown) shown.textContent = `Showing ${n} of ${fds.length}`;
  };
  tierBtns.forEach((b) => b.addEventListener('click', () => { tier = tier === b.dataset.tier ? null : b.dataset.tier; apply(); }));
  legBtns.forEach((b) => b.addEventListener('click', () => { leg = b.dataset.leg; apply(); }));

  // The short version: step through the deck, with the narration as the caption.
  const viewer = document.querySelector('[data-viewer]');
  const deck = JSON.parse(document.getElementById('deck-data')?.textContent || '[]');
  let vi = 0;
  const vshow = (i) => {
    if (!viewer || !deck.length) return;
    vi = Math.max(0, Math.min(deck.length - 1, i));
    const x = deck[vi];
    const img = viewer.querySelector('[data-vimg]');
    img.src = x.img; img.alt = x.alt;
    viewer.querySelector('.vshot').setAttribute('href', x.img);
    viewer.querySelector('[data-vtitle]').textContent = x.title;
    viewer.querySelector('[data-vcap]').textContent = x.caption;
    viewer.querySelector('[data-vcount]').textContent = `Slide ${x.n} of ${deck.length}`;
    viewer.querySelector('[data-vprev]').disabled = vi === 0;
    viewer.querySelector('[data-vnext]').disabled = vi === deck.length - 1;
    viewer.querySelectorAll('[data-vgo]').forEach((a) => {
      const on = +a.dataset.vgo === vi;
      a.setAttribute('aria-current', String(on));
      if (on) a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    });
    const nextImg = deck[vi + 1]; if (nextImg) new Image().src = nextImg.img;
  };
  if (viewer) {
    viewer.querySelector('[data-vprev]').addEventListener('click', () => vshow(vi - 1));
    viewer.querySelector('[data-vnext]').addEventListener('click', () => vshow(vi + 1));
    viewer.querySelectorAll('[data-vgo]').forEach((a) => a.addEventListener('click', (ev) => { ev.preventDefault(); vshow(+a.dataset.vgo); }));
    viewer.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowRight') { vshow(vi + 1); ev.preventDefault(); }
      if (ev.key === 'ArrowLeft') { vshow(vi - 1); ev.preventDefault(); }
    });
    document.querySelectorAll('[data-vjump]').forEach((a) => a.addEventListener('click', () => vshow(+a.dataset.vjump - 1)));
  }

  // The copy tracer: pick a source and the path it comes from lights up.
  const tracer = document.querySelector('[data-tracer]');
  if (tracer) {
    const pick = (id) => {
      const res = tracer.querySelector(`[data-res="${id}"]`);
      const path = new Set(res.dataset.path.split(' '));
      tracer.querySelectorAll('[data-pick]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pick === id)));
      tracer.querySelectorAll('[data-res]').forEach((r) => { r.hidden = r !== res; });
      tracer.querySelectorAll('[data-n]').forEach((g) => g.classList.toggle('on', path.has(g.dataset.n)));
      tracer.querySelectorAll('[data-e]').forEach((p) => {
        const [a, b] = p.dataset.e.split('>');
        p.classList.toggle('on', path.has(a) && path.has(b));
      });
    };
    tracer.querySelectorAll('[data-pick]').forEach((b) => b.addEventListener('click', () => pick(b.dataset.pick)));
    tracer.classList.add('js');
    pick(tracer.querySelector('[data-pick][aria-pressed="true"]').dataset.pick);
  }

  // What was cut: each passage starts as the slide showed it; the button restores the rest.
  document.querySelectorAll('[data-cut]').forEach((c) => {
    const btn = c.querySelector('[data-cut-toggle]');
    const set = (open) => {
      c.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', String(open));
      btn.textContent = open ? 'Show only what the slide showed' : 'Show what was cut';
    };
    btn.addEventListener('click', () => set(!c.classList.contains('open')));
    set(false);
  });

  // A link to a finding always shows it, even when a filter would hide it.
  const unhide = (id) => {
    const el = id && document.getElementById(id);
    if (el && el.classList.contains('fd') && el.hidden) { tier = null; leg = 'all'; apply(); return el; }
    return null;
  };
  addEventListener('hashchange', () => unhide(location.hash.slice(1))?.scrollIntoView());
  document.querySelectorAll('a[href^="#f"]').forEach((a) => a.addEventListener('click', () => unhide(a.getAttribute('href').slice(1))));
  unhide(location.hash.slice(1))?.scrollIntoView();

  // Slide screenshots open in a dialog; without script the link opens the image itself.
  const dlg = document.querySelector('dialog.zoom');
  if (dlg && dlg.showModal) {
    const big = dlg.querySelector('img');
    document.querySelectorAll('[data-zoom]').forEach((a) => a.addEventListener('click', (ev) => {
      ev.preventDefault();
      big.src = a.getAttribute('href'); big.alt = a.querySelector('img').alt; dlg.showModal();
    }));
    dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) dlg.close(); });
  }

  // Copy the page's link; where the clipboard is refused, show the address to copy by hand.
  const copyBtn = document.querySelector('[data-copy]');
  const copied = document.querySelector('[data-copied]');
  copyBtn?.addEventListener('click', () => {
    const url = location.href.split('#')[0];
    navigator.clipboard?.writeText(url).then(
      () => { copied.textContent = 'Link copied.'; },
      () => { copied.textContent = url; },
    ) ?? (copied.textContent = url);
  });
})();
