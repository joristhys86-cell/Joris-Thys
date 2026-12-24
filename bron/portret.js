/* joristhys.be — interactief zelfportret op Over mij.
   De lagen en hemden komen uit content/portret.json (aan te passen via Pages CMS).
   Zijn er nog geen eigen hemden, dan tekent dit script zelf patronen in roze, groen en lichtblauw. */
(() => {
  const fig = document.querySelector('.jt');
  if (!fig) return;
  const D = JSON.parse(fig.querySelector('.jt-data').textContent);
  const stages = [...fig.querySelectorAll('.jt-stage')], stage = stages[0];
  const $ = s => fig.querySelector(s);
  const clothes = $('.jt-clothes'), pattern = $('.jt-pattern'), scrib = $('.jt-scrib'), eigen = $('.jt-eigen');
  const knop = $('.jt-knop');
  const layers = [...fig.querySelectorAll('.jt-layer')].map(el => ({ el, d: +el.dataset.depth }));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- ingebouwde patronen ---------- */
  const W = 1000, H = 1198;
  const P = {
    ruit(c) { let s = '';
      for (let x = -40; x < W + 80; x += 110) s += `<rect x='${x}' y='-50' width='18' height='${H+100}' fill='${c}'/><rect x='${x+52}' y='-50' width='5' height='${H+100}' fill='${c}'/>`;
      for (let y = 380; y < H + 80; y += 110) s += `<rect x='-50' y='${y}' width='${W+100}' height='18' fill='${c}'/><rect x='-50' y='${y+52}' width='${W+100}' height='5' fill='${c}'/>`;
      return `<g transform='rotate(-4 500 800)'>${s}</g>`; },
    stippen(c) { let s = '';
      for (let y = 420, r = 0; y < H + 40; y += 58, r++) for (let x = (r % 2) * 29 - 20; x < W + 40; x += 58) s += `<circle cx='${x}' cy='${y}' r='13' fill='${c}'/>`;
      return s; },
    strepen(c) { let s = '';
      for (let x = -1400; x < W + 200; x += 74) s += `<line x1='${x}' y1='${H+50}' x2='${x+1300}' y2='-50' stroke='${c}' stroke-width='24'/>`;
      return s; },
    zigzag(c) { let s = '';
      for (let y = 420; y < H + 60; y += 70) { let d = `M-40 ${y}`;
        for (let x = -40, up = 1; x < W + 60; x += 40, up = !up) d += ` L${x + 40} ${y + (up ? -22 : 22)}`;
        s += `<path d='${d}' fill='none' stroke='${c}' stroke-width='11' stroke-linejoin='round'/>`; }
      return s; },
    golven(c) { let s = '';
      for (let y = 420; y < H + 60; y += 66) { let d = `M-60 ${y}`;
        for (let x = -60; x < W + 80; x += 120) d += ` q30 -34 60 0 t60 0`;
        s += `<path d='${d}' fill='none' stroke='${c}' stroke-width='12' stroke-linecap='round'/>`; }
      return s; },
    sterren(c) { let s = '';
      const star = (x, y, r) => { let p = '';
        for (let i = 0; i < 10; i++) { const a = Math.PI / 5 * i - Math.PI / 2, rr = i % 2 ? r * .45 : r; p += `${(x + rr * Math.cos(a)).toFixed(1)},${(y + rr * Math.sin(a)).toFixed(1)} `; }
        return `<polygon points='${p}' fill='${c}'/>`; };
      for (let y = 430, r = 0; y < H + 40; y += 95, r++) for (let x = (r % 2) * 55 - 10; x < W + 60; x += 110) s += star(x, y, 22);
      return s; }
  };
  const svgUrl = inner => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 ${W} ${H}' preserveAspectRatio='none'><defs><filter id='k' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.025' numOctaves='2' seed='4' result='w'/><feDisplacementMap in='SourceGraphic' in2='w' scale='9' xChannelSelector='R' yChannelSelector='G' result='d'/><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='1' seed='2' result='g'/><feColorMatrix in='g' type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.75' result='gm'/><feComposite in='d' in2='gm' operator='in'/></filter></defs><g filter='url(#k)'>${inner}</g></svg>`)}")`;

  const ROOS = '#F2B5A5', GROEN = '#2F5C4E', BLAUW = '#A9CBE4';
  const kleuren = [{ bg: GROEN, cloth: ROOS, ink: BLAUW }, { bg: BLAUW, cloth: GROEN, ink: ROOS }, { bg: ROOS, cloth: BLAUW, ink: GROEN }];
  const ingebouwd = ['krabbels', 'ruit', 'stippen', 'strepen', 'zigzag', 'golven', 'sterren'];
  const eigenPat = (D.patronen || []).filter(p => p.beeld);
  eigenPat.forEach(p => { const i = new Image(); i.src = p.beeld; });
  // eigen patronen eerst, daarna de ingebouwde
  // zijn er eigen patronen, dan alleen die; anders de ingebouwde
  const patronen = eigenPat.length ? eigenPat.map((p, i) => 'eigen' + i) : ingebouwd;

  /* ---------- eigen hemden uit Pages CMS ---------- */
  const hemden = (D.hemden || []).filter(h => h.beeld);
  hemden.forEach(h => { const i = new Image(); i.src = h.beeld; });
  const eigenMode = hemden.length > 0;
  fig.classList.toggle('jt-met-eigen', eigenMode);

  /* ---------- petten (optioneel): wisselen mee met het hemd ---------- */
  const petten = D.petten || [], pet = $('.jt-pet');
  petten.forEach(u => { const i = new Image(); i.src = u; });
  function zetPet(first) {
    if (!pet || !petten.length) return;
    const u = petten[n % petten.length];
    if (first) { pet.style.backgroundImage = `url("${u}")`; return; }
    pet.style.opacity = 0;
    setTimeout(() => { pet.style.backgroundImage = `url("${u}")`; pet.style.opacity = 1; }, 280);
  }
  let n = 0, kick = 0, vorigeBg = ''; const cache = {};
  function toon(first) {
    let bg, show;
    if (eigenMode) {
      const h = hemden[n % hemden.length];
      bg = h.achtergrond || GROEN;
      show = () => { eigen.style.backgroundImage = `url("${h.beeld}")`; eigen.style.opacity = 1; };
      if (!first) eigen.style.opacity = 0;
    } else if (D.eerste && n % (patronen.length + 1) === 0) {
      // eerst het hemd zoals Joris het zelf tekende
      fig.classList.add('jt-met-eigen', 'jt-toon-eigen');
      bg = GROEN;
      show = () => { eigen.style.backgroundImage = `url("${D.eerste}")`; eigen.style.opacity = 1; };
      if (!first) eigen.style.opacity = 0;
    } else {
      if (D.eerste) { fig.classList.remove('jt-met-eigen', 'jt-toon-eigen'); eigen.style.opacity = 0; }
      const m = D.eerste ? n - 1 - Math.floor(n / (patronen.length + 1)) : n;
      const t = kleuren[m % kleuren.length], pat = patronen[m % patronen.length];
      bg = t.bg; clothes.style.backgroundColor = t.cloth;
      if (pat.startsWith('eigen')) { const ep = eigenPat[+pat.slice(5)]; if (ep.achtergrond) bg = ep.achtergrond; if (ep.hemd) clothes.style.backgroundColor = ep.hemd; }
      show = () => {
        pattern.style.backgroundSize = ''; pattern.style.backgroundRepeat = '';
        if (pat.startsWith('eigen')) {
          const ep = eigenPat[+pat.slice(5)];
          pattern.style.backgroundImage = `url("${ep.beeld}")`;
          pattern.style.backgroundSize = (ep.tegel || 220) + 'px auto'; pattern.style.backgroundRepeat = 'repeat';
          pattern.style.opacity = 1; scrib.style.opacity = 0;
        } else if (pat === 'krabbels') { scrib.style.backgroundColor = t.ink; scrib.style.opacity = 1; pattern.style.opacity = 0; }
        else { const k = pat + t.ink; pattern.style.backgroundImage = cache[k] || (cache[k] = svgUrl(P[pat](t.ink))); pattern.style.opacity = 1; scrib.style.opacity = 0; }
      };
      if (!first) { pattern.style.opacity = 0; scrib.style.opacity = 0; }
    }
    // nooit twee keer na elkaar dezelfde achtergrond: kies dan de volgende kleur uit de rij
    const ACHTER = ['#2F5C4E', '#A9CBE4', '#F2B5A5', '#F4C95D'];
    const norm = c => (c || '').toLowerCase();
    if (!first && norm(bg) === norm(vorigeBg)) {
      const hemd = getComputedStyle(clothes).backgroundColor.match(/\d+/g) || [];
      const hex = '#' + hemd.slice(0, 3).map(v => (+v).toString(16).padStart(2, '0')).join('');
      let i = ACHTER.findIndex(c => norm(c) === norm(bg));
      for (let k = 1; k <= ACHTER.length; k++) {                 // volgende kleur, maar niet die van het hemd
        const c = ACHTER[(i + k) % ACHTER.length];
        if (norm(c) !== norm(vorigeBg) && norm(c) !== hex) { bg = c; break; }
      }
    }
    vorigeBg = bg;
    fig.style.backgroundColor = bg;
    // 'Volg mijn werk' kleurt mee met de achtergrond van het portret (met leesbare tekstkleur)
    const hx = (bg || '').replace('#', ''), rgb = hx.length === 6 ? [0, 2, 4].map(i => parseInt(hx.substr(i, 2), 16)) : null;
    if (rgb) {
      const lum = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255;
      document.documentElement.style.setProperty('--volg-bg', bg);
      document.documentElement.style.setProperty('--volg-ink', lum < 0.55 ? '#fff' : '#1d1e21');
    }
    first ? show() : setTimeout(show, 280);
  }
  toon(true); zetPet(true);
  knop.addEventListener('click', () => {
    n++; toon(); zetPet(); kick = 1;
    knop.classList.remove('draai', 'wiebel'); void knop.offsetWidth; knop.classList.add('draai');
  });
  fig.addEventListener('click', e => { if (!e.target.closest('button, a')) knop.click(); });   // klik op de tegel = ander hemd
  setTimeout(() => knop.classList.add('wiebel'), 2500);

  /* ---------- maat: onderaan in het vak, hoofd steekt boven het kader uit ---------- */
  const F = 0.145;                       // waar de bovenkant van het hoofd zit (fractie van de hoogte)
  function fit() {
    const bw = fig.clientWidth, bh = fig.clientHeight;
    const X = Math.max(28, Math.min(80, bh * .13));   // hoeveel het hoofd uitsteekt
    let sh = (bh + X) / (1 - F), sw = sh / 1.198;
    if (sw < bw) { sw = bw; sh = sw * 1.198; }
    stages.forEach(s => { s.style.width = sw + 'px'; s.style.height = sh + 'px'; });
  }
  fit(); new ResizeObserver(fit).observe(fig);

  /* ---------- beweging met de cursor ---------- */
  let tx = 0, ty = 0, cx = 0, cy = 0, last = -1e9;
  addEventListener('pointermove', e => {
    const r = fig.getBoundingClientRect();
    tx = Math.max(-1, Math.min(1, (e.clientX - (r.left + r.width / 2)) / (innerWidth * .5)));
    ty = Math.max(-1, Math.min(1, (e.clientY - (r.top + r.height / 2)) / (innerHeight * .5)));
    last = performance.now();
  }, { passive: true });
  function frame(t) {
    if (t - last > 2500 && !reduce) { tx = Math.sin(t / 1700) * .3; ty = Math.sin(t / 2400) * .12; }
    cx += (tx - cx) * .07; cy += (ty - cy) * .07; kick *= .9;
    const w = stage.clientWidth;
    stages.forEach(s => s.style.transform = 'translateX(-50%)');   // de foto zelf beweegt niet meer
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();

/* ---------- spoor in de achtergrond: één effen kleur, als een dikke penseelstreek ---------- */
(function () {
  const fig = document.querySelector('.o-portret.jt');
  if (!fig || matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(hover: hover)').matches) return;
  const c = document.createElement('canvas'); c.className = 'jt-spoor'; fig.prepend(c);
  const ctx = c.getContext('2d'); let w = 0, h = 0;
  function maat() { const r = fig.getBoundingClientRect(), dpr = devicePixelRatio || 1; w = r.width; h = r.height; c.width = w * dpr; c.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  maat(); new ResizeObserver(maat).observe(fig);
  // kies uit het palet de kleur die het meest afsteekt tegen de huidige achtergrond
  const PALET = [[242,181,165],[47,92,78],[169,203,228],[244,201,93]];
  let kleur = 'rgb(242,181,165)';
  function kies() {
    const m = getComputedStyle(fig).backgroundColor.match(/\d+/g); if (!m) return;
    const bg = m.slice(0, 3).map(Number);
    let best = PALET[0], d = -1;
    for (const p of PALET) { const e = (p[0]-bg[0])**2 + (p[1]-bg[1])**2 + (p[2]-bg[2])**2; if (e > d) { d = e; best = p; } }
    kleur = `rgb(${best.join(',')})`;
  }
  kies(); new MutationObserver(() => setTimeout(kies, 650)).observe(fig, { attributes: true, attributeFilter: ['style'] });
  // de pen volgt de muis met wat vertraging: zo wordt de lijn vloeiend
  const punten = []; let doel = null, pen = null, binnen = false;
  fig.addEventListener('pointermove', e => { const r = fig.getBoundingClientRect(); doel = { x: e.clientX - r.left, y: e.clientY - r.top }; if (!binnen) { pen = { ...doel }; binnen = true; } });
  fig.addEventListener('pointerleave', () => { binnen = false; });
  const LEVEN = 1100, DIK = 22;
  (function teken(nu) {
    if (binnen && doel && pen) {
      pen.x += (doel.x - pen.x) * .22; pen.y += (doel.y - pen.y) * .22;
      const l = punten[punten.length - 1];
      if (!l || Math.hypot(pen.x - l.x, pen.y - l.y) > 1.5) punten.push({ x: pen.x, y: pen.y, t: nu });
    }
    while (punten.length && nu - punten[0].t > LEVEN) punten.shift();
    ctx.clearRect(0, 0, w, h);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = kleur;
    // vloeiende bochten door de middens van de stukjes, dunner naar achteren
    for (let i = 2; i < punten.length; i++) {
      const p0 = punten[i - 2], p1 = punten[i - 1], p2 = punten[i];
      const m1 = { x: (p0.x + p1.x) / 2, y: (p0.y + p1.y) / 2 }, m2 = { x: (p1.x + p2.x) / 2, y: (p1.y + p2.y) / 2 };
      const k = 1 - (nu - p1.t) / LEVEN;
      ctx.lineWidth = Math.max(1, DIK * Math.sqrt(Math.max(0, k)));
      ctx.beginPath(); ctx.moveTo(m1.x, m1.y); ctx.quadraticCurveTo(p1.x, p1.y, m2.x, m2.y); ctx.stroke();
    }
    requestAnimationFrame(teken);
  })(performance.now());
})();
