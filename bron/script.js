// Joris Thys — sliders, fietsende leeuw en lightbox.
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // sliders: knoppen en pijltjestoetsen
  document.querySelectorAll('.topic').forEach(function (t) {
    var track = t.querySelector('.track');
    function go(d) { track.scrollBy({ left: d * track.clientWidth * 0.8, behavior: reduce ? 'auto' : 'smooth' }); }
    t.querySelector('.prev').addEventListener('click', function () { go(-1); });
    t.querySelector('.next').addEventListener('click', function () { go(1); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    });
  });

  // contactformulier in een venster
  var dlg = document.getElementById('contact-dlg');
  function openContact(e) {
    if (!dlg || !dlg.showModal) return;
    if (e) e.preventDefault();
    // data-contact="Lezing of workshop" kiest meteen het juiste onderwerp
    var keuze = e && e.currentTarget && e.currentTarget.getAttribute && e.currentTarget.getAttribute('data-contact');
    var soort = dlg.querySelector('input[name="soort"]');
    if (soort) soort.value = keuze || 'Samenwerking';
    dlg.showModal();
  }
  document.querySelectorAll('[data-contact]').forEach(function (a) { a.addEventListener('click', openContact); });
  if (dlg) {
    dlg.querySelector('.dlg-close').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    if (location.hash === '#contact') openContact();
  }

  // beeldsliders in de cases
  document.querySelectorAll('.carousel').forEach(function (c) {
    var track = c.querySelector('.ctrack'), count = c.querySelector('.ccount');
    var n = track.children.length;
    if (n < 2) return;
    function idx() { return Math.round(track.scrollLeft / track.clientWidth); }
    function go(i) { i = (i + n) % n; track.scrollTo({ left: i * track.clientWidth, behavior: reduce ? 'auto' : 'smooth' }); }
    c.querySelector('.cprev').addEventListener('click', function () { go(idx() - 1); });
    c.querySelector('.cnext').addEventListener('click', function () { go(idx() + 1); });
    track.addEventListener('scroll', function () { count.textContent = (idx() + 1) + ' / ' + n; }, { passive: true });
  });

  // knop "Terug": ga terug naar de vorige pagina van deze site, anders naar Meer werk
  document.querySelectorAll('[data-terug]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (document.referrer && document.referrer.indexOf(location.host) !== -1 && history.length > 1) { e.preventDefault(); history.back(); }
    });
  });

  // na het versturen terug naar de bedankpagina van déze site (werkt ook op github.io)
  document.querySelectorAll('input[data-bedankt]').forEach(function (i) {
    try { if (location.protocol.indexOf('http') === 0) i.value = new URL(i.getAttribute('data-bedankt'), location.href).href; } catch (e) {}
  });

  // animatie-lagen in het groene vlak: wissel de lagen af (bv. lopend water)
  document.querySelectorAll('.spot-lagen').forEach(function (w) {
    var l = w.children, i = 0;
    if (!l.length) return;
    l[0].classList.add('aan');
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    setInterval(function () {
      l[i].classList.remove('aan');
      i = (i + 1) % l.length;
      l[i].classList.add('aan');
    }, parseInt(w.getAttribute('data-tempo'), 10) || 150);
  });

  // filters op de archiefpagina (Alles / Illustratie / Grafisch ontwerp / Branding)
  function filter(f) {
    var chip = document.querySelector('.chip[data-filter="' + f + '"]');
    if (!chip) return false;
    document.querySelectorAll('.chip').forEach(function (c) { c.classList.toggle('is-on', c === chip); });
    document.querySelectorAll('.print').forEach(function (p) {
      p.hidden = f !== 'alles' && (' ' + p.dataset.groups + ' ').indexOf(' ' + f + ' ') === -1;
    });
    var leeg = document.querySelector('.leeg-filter');
    if (leeg) leeg.hidden = !!document.querySelector('.prints .print:not([hidden])');
    return true;
  }
  document.querySelectorAll('.chip').forEach(function (chip) {
    chip.addEventListener('click', function () { filter(chip.dataset.filter); });
  });
  // een kader met data-goto zet een filter aan (bv. "Branding")
  document.querySelectorAll('[data-goto]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (filter(a.dataset.goto)) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); }
    });
  });
  if (location.hash && document.querySelector('.chips, .filters')) filter(location.hash.slice(1));

  // de leeuw fietst onderaan met je mee (achteruit als je terug scrolt)
  var rider = document.querySelector('.rider');
  var foot = document.querySelector('.foot');
  var lastY = window.scrollY, dir = 1, idle, ticking = false;
  function update() {
    ticking = false;
    if (reduce || !rider) return;
    var y = window.scrollY;
    if (y !== lastY) {
      dir = y > lastY ? 1 : -1; lastY = y;
      rider.classList.add('moving');
      clearTimeout(idle);
      idle = setTimeout(function () { rider.classList.remove('moving'); }, 160);
    }
    var max = document.documentElement.scrollHeight - window.innerHeight;
    var p = max > 0 ? y / max : 0;
    var footTop = foot ? foot.getBoundingClientRect().top : Infinity;
    rider.classList.toggle('on', y > 300 && footTop > window.innerHeight * 0.75);
    var w = rider.offsetWidth;
    rider.style.transform = 'translateX(' + (p * (window.innerWidth - w - 16) + 8) + 'px) scaleX(' + dir + ')';
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  update();

  // de leeuw parkeert in de voet
  if (foot) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { foot.classList.add('arrived'); io.disconnect(); }
      }, { threshold: 0.2 });
      io.observe(foot);
    } else { foot.classList.add('arrived'); }
  }

  // lightbox met vorige/volgende
  var box = document.querySelector('.lightbox');
  if (!box) return;
  var big = box.querySelector('img');
  var imgs = Array.prototype.slice.call(document.querySelectorAll('.gallery img, .cb-beelden figure:not(.b-car) img, .print:not([hidden]):not(.tegel) img'));
  var i = 0;
  function show(n) { i = (n + imgs.length) % imgs.length; big.src = imgs[i].currentSrc || imgs[i].src; }
  function close() { box.hidden = true; big.removeAttribute('src'); }
  imgs.forEach(function (im, n) { im.addEventListener('click', function () { show(n); box.hidden = false; }); });
  box.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(i - 1); });
  box.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(i + 1); });
  box.querySelector('.lb-close').addEventListener('click', close);
  box.addEventListener('click', function (e) { if (e.target === box) close(); });
  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
})();

// Kleurenpalet: pijltjes links en rechts, het bolletje toont het palet
(function () {
  var bol = document.querySelector('.palet-bol');
  if (!bol) return;
  var html = document.documentElement;
  function nu() { return +(html.dataset.palet || 1); }
  function zet(n) {
    if (n === 1) delete html.dataset.palet; else html.dataset.palet = String(n);
    bol.firstChild.textContent = 'Palet ' + n;
    bol.classList.remove('wissel'); void bol.offsetWidth; bol.classList.add('wissel');
    try { localStorage.setItem('palet', String(n)); } catch (e) {}
  }
  document.querySelectorAll('.palet-pijl').forEach(function (p) {
    p.addEventListener('click', function () { zet((nu() - 1 + +p.dataset.stap + 3) % 3 + 1); });
  });
  bol.firstChild.textContent = 'Palet ' + nu();
})();

// Over: schetsblok om in te tekenen
(function () {
  var blok = document.querySelector('.o-schets');
  if (!blok) return;
  var doek = blok.querySelector('.sb-doek'), cx = doek.getContext('2d'), tekent = false, vorige = null;
  function maat() {
    var r = doek.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    var oud = doek.width ? doek.toDataURL() : null, ow = doek.width;
    doek.width = Math.round(r.width * dpr); doek.height = Math.round(r.height * dpr);
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (oud && ow) { var im = new Image(); im.onload = function () { cx.drawImage(im, 0, 0, r.width, im.height * r.width / im.width); }; im.src = oud; }
  }
  maat();
  var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(maat, 150); });
  function punt(e) { var r = doek.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  var gekozen = blok.querySelector('.sb-kleur[aria-pressed="true"]');
  function kleur() { return gekozen ? getComputedStyle(gekozen).backgroundColor : '#1d1e21'; }
  blok.querySelectorAll('.sb-kleur').forEach(function (k) {
    k.addEventListener('click', function () {
      blok.querySelectorAll('.sb-kleur').forEach(function (x) { x.setAttribute('aria-pressed', x === k ? 'true' : 'false'); });
      gekozen = k;
    });
  });
  doek.addEventListener('pointerdown', function (e) {
    tekent = true; vorige = punt(e); blok.classList.add('bezig');
    doek.setPointerCapture(e.pointerId);
    cx.fillStyle = kleur(); cx.beginPath(); cx.arc(vorige.x, vorige.y, 1.6, 0, 7); cx.fill();
  });
  doek.addEventListener('pointermove', function (e) {
    if (!tekent) return;
    var p = punt(e);
    cx.strokeStyle = kleur(); cx.lineWidth = 3.2; cx.lineCap = 'round'; cx.lineJoin = 'round';
    cx.beginPath(); cx.moveTo(vorige.x, vorige.y); cx.lineTo(p.x, p.y); cx.stroke();
    vorige = p;
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { doek.addEventListener(n, function () { tekent = false; }); });
  blok.querySelector('.sb-wis').addEventListener('click', function () {
    cx.clearRect(0, 0, doek.width, doek.height); blok.classList.remove('bezig');
  });
})();

// Over: sterretjes spatten uit Instagram en LinkedIn
(function () {
  var tegel = document.querySelector('.o-volg');
  if (!tegel || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var kleuren = ['--c-bar', '--c-contact', '--c-go', '--c-about', '#fff'];
  tegel.querySelectorAll('.o-icons a').forEach(function (a) {
    a.addEventListener('pointerenter', function () {
      var t = tegel.getBoundingClientRect(), r = a.getBoundingClientRect();
      var x = r.left + r.width / 2 - t.left, y = r.top + r.height / 2 - t.top;
      for (var n = 0; n < 9; n++) {
        var s = document.createElement('span'), hoek = Math.random() * Math.PI * 2, af = 38 + Math.random() * 34;
        var k = kleuren[n % kleuren.length];
        s.className = 'spat'; s.textContent = '✦';
        s.style.left = x + 'px'; s.style.top = y + 'px';
        s.style.setProperty('--kl', k.charAt(0) === '-' ? 'var(' + k + ')' : k);
        s.style.setProperty('--dx', Math.cos(hoek) * af + 'px');
        s.style.setProperty('--dy', Math.sin(hoek) * af + 'px');
        s.style.setProperty('--dr', (Math.random() * 180 - 90) + 'deg');
        s.style.fontSize = (10 + Math.random() * 10) + 'px';
        tegel.appendChild(s);
        s.addEventListener('animationend', function () { this.remove(); });
      }
    });
  });
})();

// Over: bovenaan steekt je hoofd boven de navigatiebalk uit, bij scrollen schuift het erachter
(function () {
  if (!document.querySelector('.o-portret.jt')) return;
  function kijk() { document.documentElement.classList.toggle('portret-boven', window.scrollY <= 4); }
  kijk(); window.addEventListener('scroll', kijk, { passive: true });
})();

// gekleurd vlak met meer dan 3 beelden: verschuiven met de pijltjes
document.querySelectorAll('.vlak-schuif').forEach(function (v) {
  var rij = v.querySelector('.vlak-rij'), pijlen = v.querySelectorAll('.vlak-pijl');
  function stap() { var it = rij.querySelector('.vlak-item'); return it ? it.getBoundingClientRect().width + parseFloat(getComputedStyle(rij).columnGap || 0) : rij.clientWidth; }
  function check() {
    pijlen[0].disabled = rij.scrollLeft < 4;
    pijlen[1].disabled = rij.scrollLeft + rij.clientWidth > rij.scrollWidth - 4;
  }
  pijlen.forEach(function (p) {
    p.addEventListener('click', function () { rij.scrollBy({ left: +p.dataset.stap * stap(), behavior: 'smooth' }); });
  });
  rij.addEventListener('scroll', check, { passive: true }); window.addEventListener('resize', check); check();
});
