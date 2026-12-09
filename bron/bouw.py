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
            if b and b.get("beeld"):
                b.setdefault("stijl", "tegel"); b.setdefault("breedte", "half")
                blokken.append(b)
        c["blokken"] = blokken
        c["beelden"] = [b["beeld"] for b in blokken]
        c["cover"] = c.get("cover") or (c["beelden"][0] if c["beelden"] else "")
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


def alinea(tekst, ind="    "):
    return "\n".join(f"{ind}<p>{E(a.strip())}</p>" for a in re.split(r"\n\s*\n", tekst or "") if a.strip())


LEEUW = "/images/home/1-leeuw-transparante-achtergrond.png"
LINKEDIN = SITE.get("linkedin", "")
INSTAGRAM = SITE.get("instagram", "")
MAIL = SITE.get("email", "info@joristhys.be")
TEL = SITE.get("telefoon", "")
FORM_SLEUTEL = SITE.get("formulier_sleutel", "")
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
    <a href="{r}index.html">Home</a>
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


def groups(tags):
    t = set(tags)
    return " ".join(g for g, ok in (("illustratie", "Illustratie" in t),
                                    ("grafisch", bool(t & {"Vormgeving", "Grafisch ontwerp"})),
                                    ("branding", "Branding" in t),
                                    ("workshop", "Workshop" in t)) if ok)


# ---------------------------------------------------------------- case-pagina's
for i, c in enumerate(CASES):
    nxt = CASES[(i + 1) % len(CASES)]
    s = c["slug"]
    blokken = c["blokken"] or ([{"beeld": c["cover"], "stijl": "tegel", "breedte": "vol"}] if c["cover"] else [])
    cred = "\n".join(f'      <div><dt>{E(x.get("rol", ""))}</dt><dd>{E(x.get("naam", ""))}</dd></div>' for x in c["credits"])
    cred = f'    <dl class="cb-lijst">\n{cred}\n    </dl>' if cred else ""
    # elk beeld: stijl tegel / los (tekening zonder achtergrond) / roze (op een roze vlak), breedte vol / half
    figs, open_half = [], 0
    for n, b in enumerate(blokken):
        stijl = b.get("stijl") if b.get("stijl") in ("tegel", "los", "roze") else "tegel"
        breed = "vol" if b.get("breedte") == "vol" else "half"
        if breed == "half":
            open_half += 1
            nxt_b = blokken[n + 1] if n + 1 < len(blokken) else None
            if open_half % 2 == 1 and (nxt_b is None or nxt_b.get("breedte") == "vol"):
                breed = "vol"          # een halve zonder partner wordt breed
        else:
            open_half = 0
        lazy = "" if n == 0 else ' loading="lazy"'
        figs.append(f'  <figure class="b-{stijl} b-{breed}"><img{lazy} src="{img(b["beeld"], 1)}" alt=""></figure>')
    lead, rest = "", "\n".join(figs)
    body = f"""<section class="case-bento wrap">
  <div class="cb-tekst">
    <p class="kicker">{E(c.get('ondertitel', ''))}</p>
    <h1>{E(c['titel'])}</h1>
    <div class="tags">{tags_html(c['tags'])}</div>
{alinea(c.get('uitleg'))}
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
<a class="next wrap" href="../{nxt['slug']}/index.html">
  <span><span class="next-label">Volgend project</span>
  <span class="next-title">{E(nxt['titel'])}</span></span>
  <span class="next-go">{ARROW_SVG}</span>
</a>"""
    first = (re.split(r"\n\s*\n", c.get("uitleg") or "") or [""])[0].strip() or c["titel"]
    write(f"{s}/index.html", page(c["titel"], body, 1, first))


# ---------------------------------------------------------------- Meer werk
TAG_NAAM = {"illustratie": "Illustratie", "grafisch": "Grafisch ontwerp", "branding": "Branding", "workshop": "Workshop"}
FULL = [c for c in CASES if c.get("full_case")]


def tegel(c):
    kicker = c.get("ondertitel", "")
    return (f'  <figure class="print groot tegel" data-groups="{groups(c["tags"])}">'
            f'<a class="tegel-link" href="../{c["slug"]}/index.html" aria-label="{E(c["titel"])}"></a>'
            f'<img loading="lazy" src="{img(c["cover"], 1)}" alt="">'
            f'<div class="spot-info"><div><p class="spot-kicker">{E(kicker)}</p><h2>{E(c["titel"])}</h2></div>'
            f'<span class="spot-go">{ARROW_SVG}</span></div></figure>')


def raster():
    out = ['<div class="prints">']
    covers = {c["cover"] for c in FULL}
    items = [b for b in MW.get("beelden", []) if b.get("beeld") and b["beeld"] not in covers]
    for i, b in enumerate(items):
        if i % 9 == 2 and i // 9 < len(FULL):
            out.append(tegel(FULL[i // 9]))
        tag = b.get("tag") or "illustratie"
        vorm = b.get("vorm") or ("groot" if b.get("groot") else "vierkant")
        size = (f" {vorm}" if vorm in ("groot", "liggend", "staand") else "") + (" los" if b.get("stijl") == "los" else "")
        titel = b.get("titel") or ""
        cap = (f"<strong>{E(titel)}</strong>" if titel else "") + f'<span class="tag tag-{tag}">{E(TAG_NAAM.get(tag, tag))}</span>'
        out.append(f'  <figure class="print{size}" data-groups="{tag}"><img loading="lazy" src="{img(b["beeld"], 1)}" alt="{E(titel)}"><figcaption>{cap}</figcaption></figure>')
    out.append("</div>")
    return "\n".join(out)


lijst = "".join(f'  <li><a href="../{c["slug"]}/index.html"><span class="nr">{n}</span><span class="cl-titel">{E(c["titel"])}</span><span class="cl-pijl">{ARROW_SVG}</span></a></li>\n'
                for n, c in enumerate(FULL, 1))
kader = f"""<div class="cases-kader">
<h2 class="ck-titel">Full cases</h2>
<ol class="cases-lijst">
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
</div>
{raster()}
<p class="leeg-filter" hidden>Hier komt binnenkort werk.</p>
</section>""", 1))

# oude adressen doorsturen naar Meer werk
for oud in ("illustratie", "grafisch", "infographics"):
    write(f"{oud}/index.html", '<!DOCTYPE html><meta charset="utf-8"><title>Doorsturen…</title><meta http-equiv="refresh" content="0; url=../werk/"><a href="../werk/">Ga verder</a>')


# ---------------------------------------------------------------- home
def case_kaart(c):
    s = c["slug"]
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
    <div class="about-notch"><div class="palet">
      <p class="palet-tekst" id="palet-titel">Verander<br>kleurenpalet</p>
      <div class="palet-rij" role="group" aria-labelledby="palet-titel">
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
{chr(10).join(case_kaart(c) for c in CASES if c.get("op_home"))}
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
    data = {
        "hemden": [{"beeld": img(h.get("beeld", ""), 1), "achtergrond": h.get("achtergrond", "")}
                   for h in PORTRET.get("hemden") or [] if h.get("beeld")],
    }
    laag = lambda veld, std: img(PORTRET.get(veld) or D + std, 1)
    knop = E(PORTRET.get("knop_tekst") or "Verander hemd")
    pjs = f"<script>{PJS}</script>" if PREVIEW else f'<script src="../portret.js?v={VER}"></script>'
    portret_html = f"""<div class="jt-clip"><div class="jt-stage">
      <div class="jt-layer jt-sil" data-depth="0.25" style="background-image:url('{laag("silhouet", "silhouet.webp")}')"></div>
      <div class="jt-layer jt-mask jt-fill jt-clothes" data-depth="0.55" style="-webkit-mask-image:url('{img(D + "hemd-vorm.webp", 1)}');mask-image:url('{img(D + "hemd-vorm.webp", 1)}')"></div>
      <div class="jt-layer jt-mask jt-pat jt-pattern" data-depth="0.55" style="-webkit-mask-image:url('{img(D + "hemd-vorm.webp", 1)}');mask-image:url('{img(D + "hemd-vorm.webp", 1)}')"></div>
      <div class="jt-layer jt-mask jt-pat jt-fill jt-scrib" data-depth="0.55" style="-webkit-mask-image:url('{img(D + "krabbels.webp", 1)}');mask-image:url('{img(D + "krabbels.webp", 1)}')"></div>
      <div class="jt-layer jt-pat jt-eigen" data-depth="0.55"></div>
      <div class="jt-layer" data-depth="0.55" style="background-image:url('{laag("tshirt", "t-shirt.webp")}')"></div>
    </div></div>
    <div class="jt-kop"><div class="jt-stage">
      <div class="jt-layer jt-head" data-depth="0.95" style="background-image:url('{laag("hoofd", "hoofd.webp")}')"></div>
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


# gluurder in 'Volg mijn werk': eigen beeld uit het CMS, anders het getekende figuurtje
_gl = OVER.get("gluurder") or {}
def _getal(v, std):
    try: return float(v) if v not in (None, "") else std
    except (TypeError, ValueError): return std
if _gl.get("beeld"):
    _pup = _getal(_gl.get("pupil"), 9)
    _ogen = ""
    for _k in ("oog_links", "oog_rechts"):
        _o = _gl.get(_k) or {}
        if _o.get("x") not in (None, "") and _o.get("y") not in (None, ""):
            _ogen += f'<span class="gl-oogpunt" style="left:{_getal(_o["x"],0)}%;top:{_getal(_o["y"],0)}%;width:{_pup}%"><i class="gl-pupil"></i></span>'
    GLUUR = (f'    <span class="gluur gluur-eigen" aria-hidden="true" style="width:{_getal(_gl.get("breedte"), 110)}px">'
             f'<img src="{img(_gl["beeld"], 1)}" alt="">{_ogen}</span>')
else:
    GLUUR = """    <span class="gluur" aria-hidden="true"><svg viewBox="0 0 120 110">
      <g class="gl-hoofd">
        <path class="gl-oor" d="M24 46 L18 6 L50 30 Z"/><path class="gl-oor" d="M96 46 L102 6 L70 30 Z"/>
        <ellipse class="gl-kop" cx="60" cy="70" rx="46" ry="42"/>
        <circle class="gl-oog" cx="42" cy="62" r="13"/><circle class="gl-oog" cx="78" cy="62" r="13"/>
        <circle class="gl-pupil" cx="42" cy="62" r="5.5"/><circle class="gl-pupil" cx="78" cy="62" r="5.5"/>
        <path class="gl-mond" d="M52 86 Q60 93 68 86"/>
      </g>
      <g class="gl-hand gl-links"><ellipse cx="18" cy="104" rx="13" ry="9"/></g>
      <g class="gl-hand gl-rechts"><ellipse cx="102" cy="104" rx="13" ry="9"/></g>
    </svg></span>"""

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
    <button class="sb-knop" type="button" aria-label="Teken hier">
      <svg class="sb-ster" viewBox="0 0 120 120" aria-hidden="true"><polygon points="60.0,10.0 65.2,17.3 72.0,11.5 75.2,19.8 83.2,15.7 84.4,24.6 93.2,22.6 92.2,31.5 101.1,31.6 98.1,40.0 106.8,42.3 101.8,49.7 109.6,54.0 103.0,60.0 109.6,66.0 101.8,70.3 106.8,77.7 98.1,80.0 101.1,88.4 92.2,88.5 93.2,97.4 84.4,95.4 83.2,104.3 75.2,100.2 72.0,108.5 65.2,102.7 60.0,110.0 54.8,102.7 48.0,108.5 44.8,100.2 36.8,104.3 35.6,95.4 26.8,97.4 27.8,88.5 18.9,88.4 21.9,80.0 13.2,77.7 18.2,70.3 10.4,66.0 17.0,60.0 10.4,54.0 18.2,49.7 13.2,42.3 21.9,40.0 18.9,31.6 27.8,31.5 26.8,22.6 35.6,24.6 36.8,15.7 44.8,19.8 48.0,11.5 54.8,17.3"/></svg>
      <span class="jt-tekst" aria-hidden="true"><small>Schetsblok</small><b>TEKEN!</b></span>
    </button>
    <button class="sb-wis" type="button">Wissen</button>
  </div>
  <div class="o-volg">
{GLUUR}
    <span class="o-kicker">Volg mijn werk</span>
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
    write(".nojekyll", "")

print(f"Klaar: {len(CASES)} cases, {len(MW.get('beelden', []))} beelden in Meer werk → {OUT}")
