#!/usr/bin/env python3
"""
joristhys.be — bouwt de website uit de inhoud in de map content/.

Je hoeft dit niet zelf te draaien: GitHub doet het automatisch na elke wijziging
(zie .github/workflows/website.yml). Teksten en beelden pas je aan via Pages CMS.

Gebruik:  python3 bron/bouw.py <uitvoermap>
"""
import os, re, sys, json, html, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site")
PREVIEW = os.environ.get("PREVIEW_MAP")          # alleen voor voorbeelden buiten GitHub
PMAP = json.load(open(PREVIEW)) if PREVIEW else {}
E = html.escape


def lees(naam):
    return json.load(open(os.path.join(ROOT, "content", naam), encoding="utf-8"))


SITE = lees("algemeen.json")
HOME = lees("home.json")
OVER = lees("over.json")
MW = lees("meer-werk.json")
try:
    PORTRET = lees("portret.json")
except FileNotFoundError:
    PORTRET = {}

CASES = []
for f in sorted(os.listdir(os.path.join(ROOT, "content", "cases"))):
    if f.endswith(".json"):
        c = lees(os.path.join("cases", f))
        c["slug"] = re.sub(r"[^a-z0-9-]+", "-", (c.get("slug") or f[:-5]).lower()).strip("-")
        c.setdefault("beelden", [])
        blokken = []
        for n, b in enumerate(c["beelden"]):
            if isinstance(b, str):
                b = {"beeld": b, "stijl": "tegel", "breedte": "vol" if n == 0 else "half"}
            if isinstance(b, dict):   # CMS-groepen (weergave/meer/tekstvak) plat maken
                b = dict(b)
                for _g in ("weergave", "meer", "tekstvak"):
                    _gv = b.pop(_g, None) or {}
                    if isinstance(_gv, list): _gv = _gv[0] if _gv and isinstance(_gv[0], dict) else {}
                    for _k, _v in _gv.items():
                        b.setdefault(_k, _v)
            if b and not b.get("beeld") and b.get("carrousel"):   # alleen carrousel ingevuld: eerste beeld vooraan
                car = [x for x in b["carrousel"] if x]
                if car: b = {**b, "beeld": car[0], "carrousel": car[1:]}
            if b and (b.get("beeld") or (b.get("tekst") or "").strip()):
                b.setdefault("stijl", "tegel"); b.setdefault("breedte", "half")
                blokken.append(b)
        c["blokken"] = blokken
        c["beelden"] = [b["beeld"] for b in blokken if b.get("beeld")]
        hp = c.get("homepage") or {}
        c["cover"] = hp.get("cover") or c.get("cover") or (c["beelden"][0] if c["beelden"] else "")
        c["home_beelden"] = hp.get("home_beelden") or c.get("home_beelden") or []
        c["tags"] = c.get("tags") or []
        c["credits"] = c.get("credits") or []
        CASES.append(c)
CASES.sort(key=lambda c: (c.get("volgorde") or 999, c["titel"].lower()))
C = {c["slug"]: c for c in CASES}


# ---------------------------------------------------------------- beelden
def img(pad, depth):
    """pad zoals Pages CMS het bewaart, bv. /images/eos/vogel.png"""
    if not pad:
        return ""
    if pad.startswith("http"):
        return pad
    p = "/" + pad.lstrip("/")
    if PREVIEW and p in PMAP:
        return PMAP[p]
    return ("../" * depth) + p.lstrip("/")


def _links(h):
    """[tekst](adres) in een tekst wordt een echte link."""
    def ln(m):
        url = m.group(2).replace("&amp;", "&")
        if not re.match(r"(https?:|mailto:|tel:|\.\./|/|#)", url): url = "https://" + url
        ext = ' target="_blank" rel="noopener"' if url.startswith("http") and "joristhys" not in url else ""
        dc = ' data-contact="Lezing of workshop"' if url.endswith("#contact") else ""
        return f'<a class="tlink" href="{E(url)}"{ext}{dc}>{m.group(1)}</a>'
    h = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", h)   # **vet**
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", ln, h)


def alinea(tekst, ind="    "):
    # laatste twee woorden aan elkaar (vaste spatie): nooit één los woord op de laatste regel
    return "\n".join(f"{ind}<p>{_links('<br>'.join(re.sub(r' ([^ ]+)$', '&nbsp;\\1', E(r.strip())) for r in a.strip().split(chr(10))))}</p>" for a in re.split(r"\n\s*\n", tekst or "") if a.strip())


LEEUW = "/images/home/1-leeuw-transparante-achtergrond.png"
LINKEDIN = SITE.get("linkedin", "")
INSTAGRAM = SITE.get("instagram", "")
MAIL = SITE.get("email", "info@joristhys.be")
TEL = SITE.get("telefoon", "")
FORM_SLEUTEL = SITE.get("formulier_sleutel", "")
GC = re.sub(r"[^a-z0-9-]", "", (SITE.get("statistieken") or "").strip().lower().replace(".goatcounter.com", "").replace("https://", ""))
GC_HTML = f'<script data-goatcounter="https://{GC}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' if GC else ""
TEL_LINK = "+32" + re.sub(r"\D", "", TEL)[1:] if TEL.startswith("0") else re.sub(r"[^\d+]", "", TEL)

IG_SVG = '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
LI_SVG = '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/></svg>'
ARROW_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
LINK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
MAIL_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>'
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23ef6a2a'/%3E%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='30' text-anchor='middle' fill='%23fff'%3EJT%3C/text%3E%3C/svg%3E"

CSS = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()
JS = open(os.path.join(HERE, "script.js"), encoding="utf-8").read()
PJS = open(os.path.join(HERE, "portret.js"), encoding="utf-8").read()
import hashlib
VER = hashlib.md5((CSS + JS + PJS).encode("utf-8")).hexdigest()[:8]   # nieuwe versie = browser laadt opnieuw

HEADER = """<header class="top">
  <a class="wordmark" href="{r}index.html">Joris Thys</a>
  <nav aria-label="Hoofdmenu">
    <a href="{r}werk/index.html">Werk</a>
    <a href="{r}over/index.html">Over mij</a>
    <a href="{r}index.html#contact" data-contact>Contact</a>
  </nav>
</header>"""


def page(title, body, depth, desc=None, home=False):
    desc = desc or "Joris Thys — illustrator & grafisch ontwerper in Gent. Prentenboeken, campagnebeelden, boekvormgeving en branding."
    r = "../" * depth
    t = f"{title} — Joris Thys" if title else "Joris Thys — illustrator & grafisch ontwerper"
    css = f"<style>{CSS}</style>" if PREVIEW else f'<link rel="stylesheet" href="{r}style.css?v={VER}">'
    js = f"<script>{JS}</script>" if PREVIEW else f'<script src="{r}script.js?v={VER}"></script>'
    leeuw = img(LEEUW, depth)
    tel = f'<a href="tel:{TEL_LINK}">{E(TEL)}</a>' if TEL else ""
    li = f'<a href="{E(LINKEDIN)}" target="_blank" rel="noopener">LinkedIn ↗</a>' if LINKEDIN else ""
    ig = f'<a href="{E(INSTAGRAM)}" target="_blank" rel="noopener">Instagram ↗</a>' if INSTAGRAM else ""
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(t)}">
<meta property="og:description" content="{E(desc)}">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Caudex:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
{css}
{GC_HTML}
<script>try{{var p=localStorage.getItem("palet");if(p==="2"||p==="3")document.documentElement.dataset.palet=p}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#inhoud">Naar de inhoud</a>
{"" if home else HEADER.format(r=r)}
<main id="inhoud">
{body}
</main>
<footer class="foot">
  <img class="foot-leeuw" src="{leeuw}" alt="" loading="lazy">
  <p class="foot-big">{E(SITE.get("footer_tekst", ""))}<br><a href="mailto:{E(MAIL)}">{E(MAIL)}</a></p>
  <div class="foot-row">
    {tel}
    {ig}
    {li}
  </div>
</footer>
<dialog class="contact-dlg" id="contact-dlg" aria-labelledby="dlg-title">
  <button class="dlg-close" type="button" aria-label="Sluiten">×</button>
  <h2 id="dlg-title">Samen<em>werken?</em></h2>
  <p class="contact-intro">Heb je een boek, campagne of huisstijl in gedachten? Vertel me er meer over, ik antwoord meestal binnen een paar dagen.</p>
  <form action="https://api.web3forms.com/submit" method="POST">
    <input type="hidden" name="access_key" value="{E(FORM_SLEUTEL)}">
    <input type="hidden" name="subject" value="Nieuw bericht via joristhys.be">
    <input type="hidden" name="from_name" value="joristhys.be">
    <input type="hidden" name="redirect" value="https://www.joristhys.be/bedankt/" data-bedankt="{r}bedankt/index.html">
    <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">
    <div class="row2">
      <label>Naam<input type="text" name="naam" autocomplete="name" required></label>
      <label>E-mail<input type="email" name="email" autocomplete="email" required></label>
    </div>
    <input type="hidden" name="soort" value="Samenwerking">
    <label>Bericht<textarea name="bericht" rows="5" required></textarea></label>
    <button class="btn-send" type="submit">Verstuur bericht →</button>
    <p class="direct">Of rechtstreeks: <a href="mailto:{E(MAIL)}">{E(MAIL)}</a>{" · " + tel if tel else ""}</p>
  </form>
</dialog>
<div class="lightbox" hidden>
  <button class="lb-btn lb-close" aria-label="Sluiten">×</button>
  <button class="lb-btn lb-prev" aria-label="Vorige">←</button>
  <img alt="">
  <button class="lb-btn lb-next" aria-label="Volgende">→</button>
</div>
{js}
</body>
</html>
"""


def write(path, content):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)


def tags_html(tags):
    return "".join(f'<span class="tag">{E(t)}</span>' for t in tags)


VLAK = {"roze": "#ffb8e3", "lila": "#e3e3ff", "geel": "#ffe08a", "groen": "#cfe8d6", "blauw": "#cfe2f3", "grijs": "#f3f2ee"}
_vlakcache = {}
def vlakkleur(b):
    """Kleur van het vlak achter een beeld: gekozen, eigen code, of afgeleid uit de prent."""
    k = b.get("kleur") or ""
    if k in VLAK: return VLAK[k]
    if k == "eigen":
        c = (b.get("eigen_kleur") or "").strip().lstrip("#")
        return "#" + c if re.fullmatch(r"[0-9a-fA-F]{6}", c) else ""
    if k != "prent" or not b.get("beeld"): return ""
    pad_ = os.path.join(ROOT, b["beeld"].lstrip("/"))
    if pad_ in _vlakcache: return _vlakcache[pad_]
    try:
        import colorsys
        from PIL import Image as _I
        im = _I.open(pad_).convert("RGB"); im.thumbnail((120, 120))
        best, score = (255, 184, 227), -1
        for n, (r, g, bl) in im.quantize(8).convert("RGB").getcolors(20000) or []:
            h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, bl / 255)
            sc = n * (sat ** 1.5) * (1 - abs(l - .5))      # veel voorkomend en kleurrijk
            if sc > score: best, score = (r, g, bl), sc
        h, l, sat = colorsys.rgb_to_hls(*(v / 255 for v in best))
        r, g, bl = colorsys.hls_to_rgb(h, .86, min(.75, max(.35, sat)))   # zachte, lichte tint
        c = "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(bl * 255))
    except Exception:
        c = ""
    _vlakcache[pad_] = c
    return c


def linkknop(tekst, url):
    """Knop met pijl, bv. naar het contactvak."""
    tekst = (tekst or "").strip()
    if not tekst: return ""
    url = (url or "").strip() or "../index.html#contact"
    if not re.match(r"(https?:|mailto:|tel:|\.\./|/|#)", url): url = "https://" + url
    ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
    dc = ' data-contact="Lezing of workshop"' if url.endswith("#contact") else ""
    return f'\n    <a class="b-tekst-link" href="{E(url)}"{ext}{dc}>{E(tekst)} <span aria-hidden="true">→</span></a>'


def groups(tags):
    t = set(tags)
    return " ".join(g for g, ok in (("illustratie", "Illustratie" in t),
                                    ("grafisch", bool(t & {"Vormgeving", "Grafisch ontwerp"})),
                                    ("branding", "Branding" in t),
                                    ("workshop", "Workshop" in t),
                                    ("infographics", "Infographics" in t)) if ok)


# ---------------------------------------------------------------- case-pagina's
for i, c in enumerate(CASES):
    nxt = CASES[(i + 1) % len(CASES)]
    s = c["slug"]
    blokken = c["blokken"] or ([{"beeld": c["cover"], "stijl": "tegel", "breedte": "vol"}] if c["cover"] else [])
    regels = [("Klant", c.get("klant")), ("Uitgeverij", c.get("uitgeverij")), ("Functie", " · ".join(c.get("tags") or [])),
              ("Tekst", c.get("tekst")), ("Illustratie", c.get("illustratie")), ("Vormgeving", c.get("vormgeving")),
              ("Samenwerking", c.get("samenwerking"))]
    regels += [(x.get("rol", ""), x.get("naam", "")) for x in c["credits"]]
    def _dd(r, n):
        if r == "Functie" and " · " in n:   # functies onder elkaar, met een stippellijn ertussen
            return '<dd class="cb-functies">' + "".join(f"<span>{E(f)}</span>" for f in n.split(" · ")) + "</dd>"
        return f"<dd>{E(n)}</dd>"
    cred = "\n".join(f'      <div><dt>{E(r)}</dt>{_dd(r, n)}</div>' for r, n in regels if (n or "").strip())
    cred = f'    <dl class="cb-lijst">\n{cred}\n    </dl>' if cred else ""
    # elk beeld: stijl tegel / los (tekening zonder achtergrond) / roze (op een roze vlak), breedte vol / half
    # breedtes op een raster van 4 kolommen: vol/scherm/smal = 4, half = 2, kwart = 1.
    # Een rij die niet vol raakt, wordt opgevuld door de laatste beelden van die rij breder te maken.
    WAARDE = {"half": 2, "kwart": 1}
    soorten = [b.get("breedte") if b.get("breedte") in ("vol", "half", "kwart", "scherm", "smal") else "half" for b in blokken]
    span = [4] * len(blokken)
    start = {}
    gemengd = set()                   # rijen met kwarten: alle beelden even hoog
    k = 0
    while k < len(blokken):
        if soorten[k] not in WAARDE:
            k += 1; continue
        rij, som = [], 0
        while k < len(blokken) and soorten[k] in WAARDE and som + WAARDE[soorten[k]] <= 4:
            rij.append(k); som += WAARDE[soorten[k]]; k += 1
        for r in rij: span[r] = WAARDE[soorten[r]]
        if any(soorten[r] == "kwart" for r in rij) and len(rij) > 1:
            for r in rij: gemengd.add(r)
        tekort = 4 - som
        if tekort > 0 and all(soorten[r] == "kwart" for r in rij):
            start[rij[0]] = 1 + tekort // 2  # alleen kwarten: klein houden en centreren
        elif len(rij) == 1:
            span[rij[0]] = 4                 # alleen in de rij: volle breedte
        else:
            while tekort > 0:                # anders de kleinste (laatste) beelden ophogen
                r = min(reversed(rij), key=lambda x: span[x])
                span[r] += 1; tekort -= 1
    figs = []
    for n, b in enumerate(blokken):
        stijl = b.get("stijl") if b.get("stijl") in ("tegel", "los", "roze", "volledig") else "tegel"
        breed = soorten[n] if soorten[n] in ("scherm", "smal") else {4: "vol", 2: "half", 1: "kwart"}.get(span[n], "half")
        if soorten[n] in WAARDE and span[n] == 3: breed = "driekwart"
        lazy = "" if n == 0 else ' loading="lazy"'
        extra = [x for x in (b.get("carrousel") or []) if x]
        naast = [x for x in (b.get("naast") or []) if x]
        onder = [x for x in (b.get("eronder") or []) if x]
        if b.get("beeld") and onder:   # gestapeld: beelden onder elkaar in één vak
            figs.append(f'  <figure class="b-stapel b-{stijl} b-{breed}">' + "".join(f'<span class="st-item"><img loading="lazy" src="{img(x, 1)}" alt=""></span>' for x in [b["beeld"]] + onder) + '</figure>')
            continue
        if not b.get("beeld"):   # tekstkader
            _knop = ""
            if (b.get("link_tekst") or "").strip():
                _url = (b.get("link") or "").strip()
                if not _url or " " in _url: _url = "../index.html#contact"   # geen geldig adres: naar het contactvak
                if not re.match(r"(https?:|mailto:|tel:|\.\./|/|#)", _url): _url = "https://" + _url
                _ext = ' target="_blank" rel="noopener"' if _url.startswith("http") else ""
                _dc = ' data-contact="Lezing of workshop"' if _url.endswith("#contact") else ""
                _knop = f'\n      <a class="b-tekst-link" href="{E(_url)}"{_ext}{_dc}>{E(b["link_tekst"].strip())} <span aria-hidden="true">→</span></a>'
            _tk = alinea(b.get("tekst"), "      ")
            figs.append(f'  <figure class="b-tekst b-{breed}"><div class="b-tekst-in">\n{_tk}{_knop}\n  </div></figure>')
        elif naast and stijl == "roze":
            reeks = [b["beeld"]] + naast
            imgs_html = "".join(f'<span class="vlak-item"><img loading="lazy" src="{img(x, 1)}" alt=""></span>' for x in reeks)
            pijlen = ('<div class="vlak-pijlen"><button type="button" class="vlak-pijl" data-stap="-1" aria-label="Vorige beelden"><svg viewBox="0 0 24 24"><path d="M21 12H4M10 5l-7 7 7 7"/></svg></button>'
                      '<button type="button" class="vlak-pijl" data-stap="1" aria-label="Volgende beelden"><svg viewBox="0 0 24 24"><path d="M3 12h17M14 5l7 7-7 7"/></svg></button></div>') if len(reeks) > 3 else ""
            figs.append(f'  <figure class="b-roze b-{breed} b-meer{" vlak-schuif" if len(reeks) > 3 else ""}" style="--n:{min(len(reeks), 3)}"><div class="vlak-rij">{imgs_html}</div>{pijlen}</figure>')
        elif extra:
            reeks = [b["beeld"]] + extra
            slides = "".join(f'<div class="cslide"><img loading="lazy" src="{img(x, 1)}" alt=""></div>' for x in reeks)
            vh = ""
            if stijl in ("roze", "volledig"):          # op een vlak: beelden heel tonen, in hun eigen verhouding
                try:
                    from PIL import Image as _I
                    _w, _h = _I.open(os.path.join(ROOT, b["beeld"].lstrip("/"))).size
                    vh = f' style="--ratio:{_w} / {_h}"'
                except Exception:
                    vh = ' style="--ratio:3 / 2"'
            figs.append(f'  <figure class="b-{stijl} b-{breed} b-car{" b-heel" if vh else ""}{" b-rij" if n in gemengd else ""}"><div class="carousel"{vh}><div class="ctrack">{slides}</div>'
                        f'<span class="ccount">1 / {len(reeks)}</span>'
                        + (f'<button class="cbtn cprev cpijl" aria-label="Vorig beeld"><svg viewBox="0 0 24 24"><path d="M21 12H3.5"/><path d="M11 4Q8 10 3 12M11 20Q8 14 3 12"/></svg></button>'
                           f'<button class="cbtn cnext cpijl" aria-label="Volgend beeld"><svg viewBox="0 0 24 24"><path d="M3 12h17.5"/><path d="M13 4Q16 10 21 12M13 20Q16 14 21 12"/></svg></button></div></figure>' if vh else
                           f'<button class="cbtn cprev" aria-label="Vorig beeld">←</button><button class="cbtn cnext" aria-label="Volgend beeld">→</button></div></figure>'))
        else:
            figs.append(f'  <figure class="b-{stijl} b-{breed}{" b-rij" if n in gemengd else ""}"><img{lazy} src="{img(b["beeld"], 1)}" alt=""></figure>')
    for _n, _b in enumerate(blokken):
        _vk = vlakkleur(_b)
        if _n < len(figs) and _vk and (_b.get("stijl") in ("roze", "volledig")):
            figs[_n] = figs[_n].replace("<figure ", f'<figure data-vlak style="--vlak:{_vk}" ', 1)
    for _n, _b in enumerate(blokken):
        if _n < len(figs) and _b.get("uitlijning") in ("onder", "boven"):
            figs[_n] = figs[_n].replace('class="', f'class="u-{_b["uitlijning"]} ', 1)
    for _n, _st in start.items():
        if _n < len(figs):
            figs[_n] = figs[_n].replace("<figure ", f'<figure style="grid-column-start:{_st}" ', 1)
    lead, rest = "", "\n".join(figs)
    body = f"""<section class="case-bento wrap">
  <div class="cb-tekst">
    <p class="kicker">{E(c.get('ondertitel', ''))}</p>
    <h1>{E(c['titel'])}</h1>
    {'' if [t.strip().lower() for t in c['tags']] == [(c.get('ondertitel') or '').strip().lower()] else f'<div class="tags">{tags_html(c["tags"])}</div>'}
{alinea(c.get('uitleg'))}{linkknop(c.get('uitleg_link_tekst'), c.get('uitleg_link'))}
  </div>
  <aside class="cb-info">
    <div class="cb-notch"><a class="terug" href="../werk/index.html" data-terug aria-label="Terug"><span class="terug-cirkel">{ARROW_SVG}</span><span>Terug</span></a></div>
{cred}
  </aside>
</section>
<section class="wrap cb-beelden">
{lead}
{rest}
</section>
<div class="next-rij wrap">
<a class="next" href="../{nxt['slug']}/index.html">
  <span><span class="next-label">Volgend project</span>
  <span class="next-title">{E(nxt['titel'])}</span></span>
  <span class="next-go">{ARROW_SVG}</span>
</a>
<a class="alle-cases" href="../werk/index.html"><span class="ac-raster" aria-hidden="true"><i></i><i></i><i></i><i></i></span>Alle cases</a>
</div>"""
    first = (re.split(r"\n\s*\n", c.get("uitleg") or "") or [""])[0].strip() or c["titel"]
    write(f"{s}/index.html", page(c["titel"], body, 1, first))


# ---------------------------------------------------------------- Meer werk
TAG_NAAM = {"illustratie": "Illustratie", "grafisch": "Grafisch ontwerp", "branding": "Branding", "workshop": "Workshop", "infographics": "Infographics"}
FULL = [c for c in CASES if c.get("full_case")]
TEGELS = [c for c in FULL if not c.get("in_de_kijker")]   # het boek in de kijker staat al groot op home: geen extra tegel


def tegel(c):
    kicker = c.get("ondertitel", "")
    return (f'  <figure class="print groot tegel" data-groups="{groups(c["tags"])}">'
            f'<a class="tegel-link" href="../{c["slug"]}/index.html" aria-label="{E(c["titel"])}"></a>'
            f'<img loading="lazy" src="{img(c["cover"], 1)}" alt="">'
            f'<div class="spot-info"><div><p class="spot-kicker">{E(kicker)}</p><h2>{E(c["titel"])}</h2></div>'
            f'<span class="spot-go">{ARROW_SVG}</span></div></figure>')


def raster():
    out = ['<div class="prints">']
    # geen verwijs-tegels naar full cases meer in het raster: die staan al in het lijstje Full cases
    items = [b for b in MW.get("beelden", []) if b.get("beeld") or b.get("video")]
    for i, b in enumerate(items):
        tags = b.get("tag") or ["illustratie"]
        if isinstance(tags, str): tags = [tags]          # oude tegels: één tag
        tags = [t for t in tags if t] or ["illustratie"]
        tag = " ".join(tags)
        vorm = b.get("vorm") or ("groot" if b.get("groot") else "vierkant")
        size = (f" {vorm}" if vorm in ("groot", "liggend", "staand") else "") + (" los" if b.get("stijl") == "los" else "")
        titel = b.get("titel") or ""
        cap = (f"<strong>{E(titel)}</strong>" if titel else "") + '<span class="tag-rij">' + "".join(f'<span class="tag tag-{t}">{E(TAG_NAAM.get(t, t))}</span>' for t in tags) + '</span>'
        if b.get("video"):
            poster = f' poster="{img(b["beeld"], 1)}"' if b.get("beeld") else ""
            media = (f'<video src="{img(b["video"], 1)}"{poster} autoplay muted loop playsinline preload="metadata" '
                     f'aria-label="{E(titel)}"></video>')
        else:
            media = f'<img loading="lazy" src="{img(b["beeld"], 1)}" alt="{E(titel)}">'
        out.append(f'  <figure class="print{size}" data-groups="{tag}">{media}<figcaption>{cap}</figcaption></figure>')
    out.append("</div>")
    return "\n".join(out)


lijst = "".join(f'  <li><a href="../{c["slug"]}/index.html"><span class="nr">{n}</span><span class="cl-titel">{E(c["titel"])}</span><span class="cl-pijl">{ARROW_SVG}</span></a></li>\n'
                for n, c in enumerate(FULL, 1))
kader = f"""<div class="cases-kader">
<h2 class="ck-titel">Full cases</h2>
<ol class="cases-lijst" style="--r3:{-(-len(FULL) // 3)};--r2:{-(-len(FULL) // 2)}">
{lijst}</ol>
</div>""" if FULL else ""
write("werk/index.html", page("Al het werk", f"""<section class="wrap archief">
{kader}
<div class="filters" role="group" aria-label="Filter">
  <button class="chip is-on" data-filter="alles">Alles</button>
  <button class="chip" data-filter="illustratie">Illustratie</button>
  <button class="chip" data-filter="grafisch">Grafisch ontwerp</button>
  <button class="chip" data-filter="branding">Branding</button>
  <button class="chip" data-filter="workshop">Workshop</button>
  <button class="chip" data-filter="infographics">Infographics</button>
</div>
{raster()}
<p class="leeg-filter" hidden>Hier komt binnenkort werk.</p>
</section>""", 1))

# oude adressen doorsturen naar Meer werk
for oud in ("illustratie", "grafisch", "infographics"):
    write(f"{oud}/index.html", '<!DOCTYPE html><meta charset="utf-8"><title>Doorsturen…</title><meta http-equiv="refresh" content="0; url=../werk/"><a href="../werk/">Ga verder</a>')


# ---------------------------------------------------------------- home
try:
    WERK_AANTAL = int(HOME.get("werk_aantal") or 4)
except (TypeError, ValueError):
    WERK_AANTAL = 4
if WERK_AANTAL not in (2, 4, 6): WERK_AANTAL = 4

def case_kaart(c):
    s = c["slug"]
    eigen = [x for x in (c.get("home_beelden") or []) if x]
    if eigen:                         # eigen beelden voor de homepage (CMS), na de cover
        imgs = ([c["cover"]] if c["cover"] else []) + eigen
    else:                             # anders: cover + de eerste beelden van de case-pagina
        imgs = ([c["cover"]] if c["cover"] else []) + [u for u in c["beelden"] if u != c["cover"]]
        imgs = imgs[:3]
    slides = "\n".join(f'        <div class="cslide"><img loading="lazy" src="{img(u, 0)}" alt="{E(c["titel"])}, beeld {i + 1}"></div>' for i, u in enumerate(imgs))
    ctrl = ""
    if len(imgs) > 1:
        ctrl = f"""
      <span class="ccount">1 / {len(imgs)}</span>
      <button class="cbtn cprev" aria-label="Vorig beeld">←</button>
      <button class="cbtn cnext" aria-label="Volgend beeld">→</button>"""
    ctrl += f"""
      <a class="cgo" href="{s}/index.html">Bekijk project →</a>"""
    return f"""  <article class="case">
    <div class="carousel">
      <div class="ctrack">
{slides}
      </div>{ctrl}
    </div>
    <div class="case-meta">
      <div><h2 class="case-title"><a href="{s}/index.html">{E(c['titel'])}</a></h2><p class="case-sub">{E(c.get('ondertitel', ''))}</p></div>
      <div class="tags">{tags_html(c['tags'])}</div>
    </div>
  </article>"""


def merk_li(m):
    naam = m.get("naam", "")
    if not m.get("logo"):
        return f'<li class="merk-txt">{E(naam)}</li>'
    return f'<li><img src="{img(m["logo"], 0)}" alt="{E(naam)}" onerror="this.parentNode.className=\'merk-txt\';this.replaceWith(this.alt)"></li>'


merken = "".join(merk_li(m) for m in HOME.get("merken", []))
kijker = next((c for c in CASES if c.get("in_de_kijker")), CASES[0] if CASES else None)
kbeeld = HOME.get("kijker_beeld") or (kijker["cover"] if kijker else "")
# animatie: png-lagen die na elkaar over het beeld wisselen (bv. lopend water)
focus = {"links": "15% 50%", "midden": "50% 50%", "rechts": "85% 50%"}.get(HOME.get("kijker_focus") or "midden", "50% 50%")
lagen = [l for l in (HOME.get("kijker_lagen") or []) if l]
lagen_html = ""
if lagen:
    tempo = int(HOME.get("kijker_tempo") or 150)
    lagen_html = (f'\n    <div class="spot-lagen" data-tempo="{tempo}" aria-hidden="true">'
                  + "".join(f'<img src="{img(l, 0)}" alt="" style="object-position: {focus}">' for l in lagen)
                  + "</div>")
kijker_html = ""
if kijker:
    kijker_html = f"""<div class="spot-info">
      <div>
        <p class="spot-kicker">{E(HOME.get('kijker_label', ''))}</p>
        <h2>{E(kijker['titel'])}</h2>
      </div>
      <a class="spot-go" href="{kijker['slug']}/index.html" aria-label="Meer over {E(kijker['titel'])}">{ARROW_SVG}</a>
    </div>"""

home = f"""<div class="intro">
  <header class="ibar">
    <a class="ibar-name" href="index.html"><strong>Joris Thys</strong><span class="ib-role"> · illustrator &amp; grafisch ontwerper</span><span class="ib-city"> · Gent</span></a>
    <a class="ibar-btn" href="over/index.html">Over mij <span class="ibar-go">{ARROW_SVG}</span></a>
  </header>

  <section class="about" id="over">
    <div class="about-notch"><span class="palet-hint" aria-hidden="true"><span>kleur</span><i></i></span><div class="palet">
      <p class="palet-tekst visueel-verborgen" id="palet-titel">Verander kleurenpalet</p>
      <div class="palet-rij" role="group" aria-labelledby="palet-titel" title="Verander kleurenpalet">
        <button type="button" class="palet-pijl" data-stap="-1" aria-label="Vorig kleurenpalet"><svg viewBox="0 0 24 24"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button>
        <span class="palet-bol" role="status" aria-live="polite"><span class="visueel-verborgen">Palet 1</span></span>
        <button type="button" class="palet-pijl" data-stap="1" aria-label="Volgend kleurenpalet"><svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
      </div>
    </div></div>
    <h1>{E(HOME.get('titel', ''))} <em>{E(HOME.get('titel_kleur', ''))}</em></h1>
    <p>{E(HOME.get('tekst', ''))}</p>
    <div class="about-cta">
      <a class="btn btn-light" href="#werk">Bekijk het werk →</a>
      <a class="btn btn-line" href="#contact" data-contact>Samenwerken?</a>
    </div>
  </section>

  <section class="spot" aria-label="Nieuw werk">
    <img class="spot-bg" src="{img(kbeeld, 0)}" alt="" style="object-position: {focus}">{lagen_html}
    <span class="spot-tag"><i class="spark s1">✦</i><i class="spark s2">✦</i><i class="spark s3">✦</i>Nieuw werk</span>
    <div class="spot-notch"><a class="spot-contact" href="#contact" data-contact><span class="mail">{MAIL_SVG}</span><span>Contact</span></a></div>
    {kijker_html}
  </section>

  <section class="merken" aria-label="Werkte voor">
    <div class="marquee"><ul>{merken}</ul><ul aria-hidden="true">{merken}</ul></div>
  </section>

  <a class="scroll-pijl" href="#werk" aria-label="Scroll naar het werk">{ARROW_SVG}</a>
</div>

<section id="werk" class="werk wrap">
  <h2 class="visueel-verborgen">Werk</h2>
  <div class="cases">
{chr(10).join(case_kaart(c) for c in [c for c in CASES if c.get("op_home")][:WERK_AANTAL])}
  </div>
</section>

<p class="more-btn"><a class="btn btn-dark" href="werk/index.html">Meer werk →</a></p>
"""
write("index.html", page("", home, 0, home=True))


# ---------------------------------------------------------------- over mij
portret = OVER.get("portret", "")
INTERACTIEF = bool(PORTRET.get("aan"))
if INTERACTIEF:
    D = "/images/portret/"
    # Patronen zonder ingevulde kleuren: kies zelf een hemd- en achtergrondkleur die afsteken tegen het motief
    PALET = ["#F2B5A5", "#A9CBE4", "#2F5C4E", "#F4C95D"]
    def _rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    def patroon_kleuren(x, i):
        hemd, achter = x.get("hemdkleur") or "", x.get("achtergrond") or ""
        if not hemd or not achter:
            try:
                from PIL import Image as _I
                t = _I.open(os.path.join(ROOT, x["beeld"].lstrip("/"))).convert("RGBA")
                px = [p[:3] for p in t.getdata() if p[3] > 128]
                m = tuple(sum(c[k] for c in px) / len(px) for k in range(3)) if px else (47, 92, 78)
            except Exception:
                m = (47, 92, 78)
            afst = lambda h: sum((a - b) ** 2 for a, b in zip(_rgb(h), m))
            rang = sorted(PALET, key=afst, reverse=True)          # verst van de motiefkleur eerst
            hemd = hemd or rang[i % 2]                               # wat afwisseling tussen de patronen
            achter = achter or next(c for c in PALET if c != hemd and afst(c) < afst(hemd) + 1e9 and c != rang[(i + 1) % 2]) if not achter else achter
        return {"beeld": img(x["beeld"], 1), "achtergrond": achter, "hemd": hemd, "tegel": x.get("tegel") or 180}
    # Drie eenvoudige uploads in het CMS (Basis, Shirt, Hemd) -> alle lagen automatisch
    AUTO = {}
    if PORTRET.get("laag_basis") and PORTRET.get("laag_hemd"):
        try:
            sys.path.insert(0, HERE)
            import portretlagen
            pad = lambda v: os.path.join(ROOT, v.lstrip("/")) if v else None
            gemaakt = portretlagen.maak(pad(PORTRET["laag_basis"]), pad(PORTRET.get("laag_shirt")), pad(PORTRET["laag_hemd"]),
                                        os.path.join(ROOT, "images", "portret", "krabbels.webp"), os.path.join(OUT, "portret-auto"))
            import hashlib as _h
            _v = _h.md5(b"".join(open(pad(PORTRET[k]), "rb").read() for k in ("laag_basis", "laag_shirt", "laag_hemd") if PORTRET.get(k))).hexdigest()[:8]
            AUTO = {k: "/portret-auto/" + v + "?v=" + _v for k, v in gemaakt.items()}   # nieuwe upload = browser laadt opnieuw
        except Exception as fout:
            print("Portretlagen konden niet gemaakt worden:", fout)
    data = {
        "hemden": [{"beeld": img(h.get("beeld", ""), 1), "achtergrond": h.get("achtergrond", "")}
                   for h in PORTRET.get("hemden") or [] if h.get("beeld")],
        "eerste": img(AUTO["eigen_hemd"], 1) if AUTO.get("eigen_hemd") else "",
        "patronen": [patroon_kleuren(x, i) for i, x in enumerate(PORTRET.get("patronen") or []) if x.get("beeld")],
        "petten": ([img(AUTO["pet"], 1)] if AUTO.get("pet") else []) + [img(x["beeld"], 1) for x in PORTRET.get("petten") or [] if x.get("beeld")],
    }
    laag = lambda veld, std: img(AUTO.get(veld) or PORTRET.get(veld) or D + std, 1)
    knop = E(PORTRET.get("knop_tekst") or "Verander hemd")
    pjs = f"<script>{PJS}</script>" if PREVIEW else f'<script src="../portret.js?v={VER}"></script>'
    portret_html = f"""<div class="jt-clip"><div class="jt-stage">
      {"" if PORTRET.get("geen_silhouet") else f"""<div class="jt-layer jt-sil" data-depth="0.25" style="background-image:url('{laag("silhouet", "silhouet.webp")}')"></div>"""}
      {f"""<div class="jt-layer" data-depth="0.55" style="background-image:url('{img(AUTO['shirt_onder'], 1)}')"></div>""" if AUTO.get("shirt_onder") else ""}
      <div class="jt-layer jt-mask jt-fill jt-clothes" data-depth="0.55" style="-webkit-mask-image:url('{laag("hemd_vorm", "hemd-vorm.webp")}');mask-image:url('{laag("hemd_vorm", "hemd-vorm.webp")}')"></div>
      <div class="jt-layer jt-mask jt-pat jt-pattern" data-depth="0.55" style="-webkit-mask-image:url('{laag("hemd_vorm", "hemd-vorm.webp")}');mask-image:url('{laag("hemd_vorm", "hemd-vorm.webp")}')"></div>
      <div class="jt-layer jt-mask jt-pat jt-fill jt-scrib" data-depth="0.55" style="-webkit-mask-image:url('{laag("krabbels", "krabbels.webp")}');mask-image:url('{laag("krabbels", "krabbels.webp")}')"></div>
      <div class="jt-layer jt-pat jt-eigen" data-depth="0.55"></div>
      <div class="jt-layer jt-plooi" data-depth="0.55" style="background-image:url('{laag("tshirt", "t-shirt.webp")}')"></div>
    </div></div>
    <div class="jt-kop"><div class="jt-stage">
      <div class="jt-layer jt-head" data-depth="0.95" style="background-image:url('{laag("hoofd", "hoofd.webp")}')"></div>
      <div class="jt-layer jt-pet" data-depth="0.95"></div>
    </div></div>
    <button class="jt-knop" type="button" aria-label="{knop}: klik">
      <svg class="jt-ster" viewBox="0 0 120 120" aria-hidden="true"><polygon points="60.0,10.0 65.2,17.3 72.0,11.5 75.2,19.8 83.2,15.7 84.4,24.6 93.2,22.6 92.2,31.5 101.1,31.6 98.1,40.0 106.8,42.3 101.8,49.7 109.6,54.0 103.0,60.0 109.6,66.0 101.8,70.3 106.8,77.7 98.1,80.0 101.1,88.4 92.2,88.5 93.2,97.4 84.4,95.4 83.2,104.3 75.2,100.2 72.0,108.5 65.2,102.7 60.0,110.0 54.8,102.7 48.0,108.5 44.8,100.2 36.8,104.3 35.6,95.4 26.8,97.4 27.8,88.5 18.9,88.4 21.9,80.0 13.2,77.7 18.2,70.3 10.4,66.0 17.0,60.0 10.4,54.0 18.2,49.7 13.2,42.3 21.9,40.0 18.9,31.6 27.8,31.5 26.8,22.6 35.6,24.6 36.8,15.7 44.8,19.8 48.0,11.5 54.8,17.3"/></svg>
      <span class="jt-tekst" aria-hidden="true"><small>{knop}</small><b>KLIK</b></span>
    </button>
    <script type="application/json" class="jt-data">{json.dumps(data, ensure_ascii=False)}</script>
    {pjs}"""
elif portret.lower().endswith((".mp4", ".webm", ".mov")):
    portret_html = f'<video src="{img(portret, 1)}" autoplay muted loop playsinline></video>'
elif portret.lower().endswith((".html", ".htm")):
    portret_html = f'<iframe src="{img(portret, 1)}" title="Interactief zelfportret van Joris Thys" loading="lazy" scrolling="no"></iframe>'
else:
    portret_html = f'<img src="{img(portret, 1)}" alt="Getekend zelfportret van Joris Thys">'



write("over/index.html", page("Over mij", f"""<section class="over wrap{' has-jt' if INTERACTIEF else ''}">
  <figure class="o-portret{' jt' if INTERACTIEF else (' is-interactief' if portret.lower().endswith(('.html', '.htm')) else '')}" aria-label="Zelfportret van Joris Thys">
    {portret_html}
  </figure>

  <div class="o-tekst">
    <h1>{E(OVER.get('titel', ''))} <em>{E(OVER.get('titel_kleur', ''))}</em></h1>
{alinea(OVER.get('tekst'))}
    <p class="o-cta"><a class="btn btn-light" href="#contact" data-contact>Laten we samenwerken →</a></p>
  </div>

  <div class="o-lezing">
    <p class="o-kicker">{E(OVER.get('lezing_label', ''))}</p>
    <h2>{E(OVER.get('lezing_titel', ''))}</h2>
{alinea(OVER.get('lezing_tekst'))}
    <div class="o-knoppen">
      <a class="btn btn-light" href="{E(OVER.get('link_lezingen', ''))}" target="_blank" rel="noopener">Via Auteurslezingen.be ↗</a>
      <a class="btn btn-line" href="#contact" data-contact="Lezing of workshop">Rechtstreeks vragen</a>
    </div>
  </div>

  <a class="o-tegel o-eenhoorn" href="{E(OVER.get('link_eenhoorn', ''))}" target="_blank" rel="noopener">
    <span class="o-kicker">Mijn boeken bij</span>
    <strong>De Eenhoorn</strong>
    <span class="o-pijl">{LINK_SVG}</span>
  </a>
  <a class="o-tegel o-pelckmans" href="{E(OVER.get('link_pelckmans', ''))}" target="_blank" rel="noopener">
    <span class="o-kicker">Over mij bij</span>
    <strong>Pelckmans</strong>
    <span class="o-pijl">{LINK_SVG}</span>
  </a>

  <div class="o-schets">
    <canvas class="sb-doek" aria-label="Schetsblok: teken hier met je muis of vinger"></canvas>
    <span class="o-kicker sb-titel">Schetsblok</span>
    <div class="sb-kleuren" role="group" aria-label="Kleur van je potlood">
      <button type="button" class="sb-kleur" style="--k: var(--ink)" data-kleur="var(--ink)" aria-pressed="true" aria-label="Zwart"></button>
      <button type="button" class="sb-kleur" style="--k: #2e9b62" data-kleur="#2e9b62" aria-pressed="false" aria-label="Groen"></button>
      <button type="button" class="sb-kleur" style="--k: #f4b400" data-kleur="#f4b400" aria-pressed="false" aria-label="Geel"></button>
    </div>
    <button class="sb-wis" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/></svg>Wissen</button>
  </div>
  <div class="o-volg">
    <span class="o-kicker dans" aria-label="Volg mijn werk"><span aria-hidden="true"><i style="--i:0">V</i><i style="--i:1">o</i><i style="--i:2">l</i><i style="--i:3">g</i><i class="spatie"> </i><i style="--i:5">m</i><i style="--i:6">i</i><i style="--i:7">j</i><i style="--i:8">n</i><i class="spatie"> </i><i style="--i:10">w</i><i style="--i:11">e</i><i style="--i:12">r</i><i style="--i:13">k</i></span></span>
    <span class="o-icons">
      <a href="{E(INSTAGRAM)}" target="_blank" rel="noopener" aria-label="Instagram">{IG_SVG}</a>
      <a href="{E(LINKEDIN)}" target="_blank" rel="noopener" aria-label="LinkedIn">{LI_SVG}</a>
    </span>
  </div>
</section>""", 1))

write("bedankt/index.html", page("Bedankt", """<section class="phead wrap solo">
  <div class="phead-main"><h1>Bedankt!</h1><p>Je bericht is goed aangekomen. Ik antwoord zo snel mogelijk.</p>
  <p><a class="pill pill-orange" href="../index.html">Terug naar home →</a></p></div>
</section>""", 1))

write("404.html", page("Pagina niet gevonden", """<section class="phead wrap solo">
  <div class="phead-main"><h1>Oei, die pagina is weggelopen.</h1>
  <p><a class="pill pill-orange" href="index.html">Naar de homepagina →</a></p></div>
</section>""", 0))

# ---------------------------------------------------------------- bestanden erbij
if not PREVIEW:
    shutil.copy(os.path.join(HERE, "style.css"), os.path.join(OUT, "style.css"))
    shutil.copy(os.path.join(HERE, "script.js"), os.path.join(OUT, "script.js"))
    shutil.copy(os.path.join(HERE, "portret.js"), os.path.join(OUT, "portret.js"))
    if os.path.isdir(os.path.join(ROOT, "images")):
        shutil.copytree(os.path.join(ROOT, "images"), os.path.join(OUT, "images"), dirs_exist_ok=True)
        # zware foto's verkleinen voor het web (het origineel in de repo blijft onaangeroerd)
        try:
            from PIL import Image as _I, ImageOps as _O
            for _r, _d, _fs in os.walk(os.path.join(OUT, "images")):
                for _f in _fs:
                    _p = os.path.join(_r, _f); _e = _f.lower().rsplit(".", 1)[-1]
                    if _e not in ("jpg", "jpeg", "png") or os.path.getsize(_p) < 1_200_000:
                        continue
                    _im = _I.open(_p)
                    if max(_im.size) <= 2400 and _e == "png":
                        continue
                    _im = _O.exif_transpose(_im); _im.thumbnail((2400, 2400))
                    if _e == "png":
                        _im.save(_p)
                    else:
                        _im.convert("RGB").save(_p, quality=84, progressive=True)
        except ImportError:
            pass
    write(".nojekyll", "")

print(f"Klaar: {len(CASES)} cases, {len(MW.get('beelden', []))} beelden in Meer werk → {OUT}")
