// rvier.fr: rune decoding and forge embers. No dependency, safe to fail:
// every text is in the HTML first, this only animates it.
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ';
  const rune = () => RUNES[Math.floor(Math.random() * RUNES.length)];
  const now = () => performance.now();
  const items = new Map(); // element -> array of {s, c, until, last, done}
  let running = false;

  // Rebuild el as one span per character, grouped by word so lines only
  // break between words. Each character shows runes until its "until" time.
  function setText(el, text, start, step) {
    el.textContent = '';
    const chars = [];
    text.split(' ').forEach((word, i) => {
      if (i) el.appendChild(document.createTextNode(' '));
      const w = document.createElement('span');
      w.className = 'w';
      w.setAttribute('aria-hidden', 'true');
      for (const c of word) {
        const s = document.createElement('span');
        s.className = 'ch';
        s.textContent = c;
        w.appendChild(s);
        chars.push({ s, c, until: reduce ? 0 : start + chars.length * step + Math.random() * 220, last: 0, done: reduce });
      }
      el.appendChild(w);
    });
    items.set(el, chars);
    el.classList.add('ready');
    if (!reduce) loop();
  }

  function scramble(el, ms, step) {
    const t = now();
    (items.get(el) || []).forEach((ch, i) => { ch.until = Math.max(ch.until, t + ms + i * (step || 0)); ch.done = false; });
    loop();
  }

  function frame(t) {
    let busy = false;
    for (const chars of items.values()) {
      for (const ch of chars) {
        if (t < ch.until) {
          busy = true;
          if (t - ch.last > 55) { ch.s.textContent = rune(); ch.s.classList.add('r'); ch.last = t; }
        } else if (!ch.done) {
          ch.s.textContent = ch.c; ch.s.classList.remove('r'); ch.done = true;
        }
      }
    }
    if (busy) requestAnimationFrame(frame); else running = false;
  }
  function loop() { if (!running && !reduce) { running = true; requestAnimationFrame(frame); } }

  // Headings that arrive in runes: <h1 data-decode data-delay="500">Text</h1>
  document.querySelectorAll('[data-decode]').forEach(el => {
    const text = el.textContent.trim().replace(/\s+/g, ' ');
    if (!el.hasAttribute('aria-label')) el.setAttribute('aria-label', text);
    setText(el, text, now() + Number(el.dataset.delay || 400), Number(el.dataset.step || 80));
    if (el.hasAttribute('data-hover') && !reduce) {
      el.addEventListener('pointermove', e => {
        const t = now();
        for (const ch of items.get(el)) {
          const r = ch.s.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
          if (dx * dx + dy * dy < 1600) { ch.until = Math.max(ch.until, t + 260 + Math.random() * 200); ch.done = false; }
        }
        loop();
      });
    }
  });

  // Taglines cycling through a list: <p data-cycle='["a","b"]'>a</p>
  document.querySelectorAll('[data-cycle]').forEach(el => {
    let list;
    try { list = JSON.parse(el.dataset.cycle); } catch (e) { return; }
    el.setAttribute('aria-label', list.join(', '));
    setText(el, list[0], now() + Number(el.dataset.delay || 1600), 45);
    el.classList.add('ready');
    if (reduce || list.length < 2) return;
    let i = 0;
    setInterval(() => {
      if (document.hidden) return;
      scramble(el, 400);
      setTimeout(() => { i = (i + 1) % list.length; setText(el, list[i], now() + 100, 40); }, 420);
    }, 3800);
  });

  // Navigation labels re-encrypt when pointed at or focused.
  document.querySelectorAll('.nav a .lbl').forEach(el => {
    const a = el.closest('a'), text = el.textContent.trim();
    a.setAttribute('aria-label', text);
    setText(el, text, 0, 0);
    items.get(el).forEach(ch => { ch.done = true; ch.until = 0; ch.s.textContent = ch.c; ch.s.classList.remove('r'); });
    const go = () => scramble(el, 140, 45);
    a.addEventListener('pointerenter', go);
    a.addEventListener('focus', go);
  });

  // Forge embers rising from the logo's flame, and the logo/photo switch.
  const stone = document.querySelector('.stone');
  if (!stone) return;
  const cv = stone.querySelector('canvas');
  if (stone.tagName === 'BUTTON') {
    stone.addEventListener('click', () => {
      const ph = stone.querySelector('.photo');
      if (ph && ph.dataset.src && !ph.src) ph.src = ph.dataset.src;
      const on = stone.classList.toggle('flip');
      stone.setAttribute('aria-pressed', String(on));
      if (!on) spawn(60, true);
    });
  }
  if (!cv || reduce) return;
  const cx = cv.getContext('2d');
  const cols = ['#fabd2f', '#fe8019', '#fb4934', '#fe8019'];
  // Flame position in the logo (viewBox 128.93 x 129.76), mapped to the
  // stone box where the logo covers 11.7% to 88.3%.
  const fx = x => .117 + x / 128.93 * .766, fy = y => .117 + y / 129.76 * .766;
  let W = 0, P = [], prev = 0;
  const t0 = now();
  function size() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    W = stone.clientWidth;
    cv.width = Math.round(W * dpr); cv.height = Math.round(W * dpr);
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  new ResizeObserver(size).observe(stone);
  size();
  function spawn(n, burst) {
    const k = W / 600;
    for (let i = 0; i < n; i++) {
      P.push({
        x: W * fx(61.5 + Math.random() * 4), y: W * fy(95 + Math.random() * 5),
        vx: (Math.random() - .5) * (burst ? 7 : 1.2) * k, vy: -(burst ? 3 + Math.random() * 7 : 1.1 + Math.random() * 1.8) * k,
        life: 0, max: burst ? .7 + Math.random() * .8 : 1.6 + Math.random() * 1.6,
        r: (burst ? 1.4 : 1.6 + Math.random() * 1.8) * Math.max(.8, k * 1.4),
        c: cols[Math.floor(Math.random() * cols.length)], w: Math.random() * 6.28
      });
    }
  }
  function tick(t) {
    const dt = Math.min(.05, (t - (prev || t)) / 1000); prev = t;
    cx.clearRect(0, 0, W, W);
    if (!document.hidden && !stone.classList.contains('flip') && t - t0 > 900 && Math.random() < dt * 14) spawn(1, false);
    const k = W / 600;
    for (const p of P) { p.life += dt; p.w += dt * 3; p.vx += Math.sin(p.w) * .04 * k; p.vy -= .012 * k; p.x += p.vx; p.y += p.vy; }
    P = P.filter(p => p.life < p.max && p.y > 0);
    for (const p of P) {
      cx.globalAlpha = Math.max(0, 1 - p.life / p.max); cx.fillStyle = p.c;
      cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.2832); cx.fill();
    }
    cx.globalAlpha = 1;
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
