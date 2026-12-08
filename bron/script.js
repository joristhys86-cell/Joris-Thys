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
  var imgs = Array.prototype.slice.call(document.querySelectorAll('.gallery img, .cb-beelden img, .print:not([hidden]):not(.tegel) img'));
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

// Kleurenpalet: schuifje met drie standen
(function () {
  var schuif = document.getElementById('palet-schuif');
  if (!schuif) return;
  var html = document.documentElement;
  function zet(n) {
    if (n === '1') delete html.dataset.palet; else html.dataset.palet = n;
    schuif.value = n;
    schuif.setAttribute('aria-valuetext', 'Palet ' + n);
    pijlen.forEach(function (p) { p.disabled = (p.dataset.stap === '-1' && n === '1') || (p.dataset.stap === '1' && n === '3'); });
  }
  var pijlen = document.querySelectorAll('.palet-pijl');
  pijlen.forEach(function (p) {
    p.addEventListener('click', function () {
      var n = String(Math.min(3, Math.max(1, +schuif.value + +p.dataset.stap)));
      zet(n);
      try { localStorage.setItem('palet', n); } catch (e) {}
    });
  });
  zet(html.dataset.palet || '1');
  schuif.addEventListener('input', function () {
    zet(schuif.value);
    try { localStorage.setItem('palet', schuif.value); } catch (e) {}
  });
})();
