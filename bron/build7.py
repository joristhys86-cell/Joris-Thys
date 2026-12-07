#!/usr/bin/env python3
"""joristhys.be — versie 6.  Gebruik: python3 build4.py <uitvoermap> [preview]"""
import os, re, sys, unicodedata, urllib.parse, html, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import CDN, PROJECTS as BASE_PROJECTS, GALLERIES

OUT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
E = html.escape
LEEUW = "12297c5a-38d5-41aa-9403-ea0fa8e07d0c/1.Leeuw_Transparante_Achtergrond.png"
KONIJN = "73c13fa6-6059-4725-aa36-68e7dd0657b7/1.Konijn_Transparante_Achtergrond.png"
VOS = "714032e0-f4ea-4d5e-ace6-f6d3a4741790/Vos+en+de+zon+op+de+kast_Cre%CC%81che_001.jpeg"
BRUL = "2844ee74-09c2-44fc-a038-f5b7d9cc794d/JEUGDBOEKENMAAND_ONLINE_INSTA_001.png"

# ---------------------------------------------------------------- projecten
EXTRA = [
    dict(slug="vos-en-de-zon-op-de-kast", title="Vos en de zon op de kast", sub="Prentenboek · nieuw",
         intro=["Mijn nieuwste prentenboek."], credits=[], images=[VOS]),
    dict(slug="gorilla-is-moe", title="Gorilla is moe", sub="Prentenboek · Uitgeverij De Eenhoorn",
         intro=["Een prentenboek over voetbal, dieren en vriendschap in de zoo, op tekst van Brigitte Minne en gemaakt in samenwerking met Pairi Daiza."],
         credits=[("Tekst", "Brigitte Minne"), ("Illustratie", "Joris Thys"), ("Uitgeverij", "De Eenhoorn")],
         images=["aae10040-27b5-4f54-8b57-51c8928e4270/Gorilla_4.png"]),
    dict(slug="waarom-een-bos-geen-ramen-heeft", title="Waarom een bos geen ramen heeft", sub="Prentenboek",
         intro=[], credits=[],
         images=["8889f39a-9b5e-45b2-8c54-fd92b43c1759/Waarom_5.png",
                 "3f62dacf-544d-4c02-bd31-cb733067b8bf/Waarom_4.png",
                 "a76883fb-6da5-436f-8eef-f2ce573cc875/Waarom_6.png"]),
]
P = {p["slug"]: p for p in BASE_PROJECTS + EXTRA}
ORDER = ["vos-en-de-zon-op-de-kast", "jeugdboekenmaand", "eos", "wildvanwater",
         "waarom-een-bos-geen-ramen-heeft", "verder-dan-ver", "refind", "athena-uitgevers", "gorilla-is-moe"]
# De zes "full cases" bovenaan Meer werk (elk met een eigen pagina met beelden en uitleg).
FULL_CASES = ["vos-en-de-zon-op-de-kast", "jeugdboekenmaand", "eos", "verder-dan-ver", "refind", "athena-uitgevers"]
COVERS = {
    "jeugdboekenmaand": BRUL,
    "eos": "0751dab1-f191-4388-9b41-d4be7685b8ef/WWW_EOS3.png",
    "refind": "3e86debb-4c33-43f9-9f40-53ffda69c070/ReFind_SOCIALS_INSTA_1.jpg",
    "wildvanwater": "d3cda2d5-28c3-475d-a6ad-5f59533ddc1c/Wild_Van_Water.png",
    "athena-uitgevers": "444206b3-d27d-48b9-9bfc-c0b188fc0df3/Inleiding.png",
    "verder-dan-ver": "944477c6-5357-434a-ab99-840efa203622/Zebra_Zoekt_0093.jpg",
    "vos-en-de-zon-op-de-kast": VOS,
    "waarom-een-bos-geen-ramen-heeft": "8889f39a-9b5e-45b2-8c54-fd92b43c1759/Waarom_5.png",
    "gorilla-is-moe": "aae10040-27b5-4f54-8b57-51c8928e4270/Gorilla_4.png",
}
# Jouw functie per project. Deze labels staan onder de projecten en onder elk beeld.
TAGS = {
    "jeugdboekenmaand": ["Illustratie"],
    "eos": ["Illustratie", "Vormgeving"],
    "refind": ["Branding"],
    "wildvanwater": ["Illustratie", "Vormgeving"],
    "athena-uitgevers": ["Branding", "Vormgeving"],
    "verder-dan-ver": ["Tekst", "Illustratie", "Vormgeving"],
    "vos-en-de-zon-op-de-kast": ["Illustratie"],
    "waarom-een-bos-geen-ramen-heeft": ["Illustratie"],
    "gorilla-is-moe": ["Illustratie"],
}
GRAFISCH = {"Vormgeving", "Branding"}
downloads = []
# Logo's voor de bewegende band: (naam, bestand in images/merken/, bron om te downloaden of None).
# Ontbreekt een logo, dan toont de band gewoon de naam. Zet je eigen logo's in images/merken/ met deze bestandsnamen.
MERKEN = [
    ("Iedereen Leest", "iedereen-leest.png", None),
    ("Eos Wetenschap", "eos-wetenschap.svg", "https://www.datocms-assets.com/221658/1783590204-logo-eos.svg"),
    ("Uitgeverij De Eenhoorn", "de-eenhoorn.png", None),
    ("Uitgeverij Mythras", "mythras.png", None),
    ("Athena Uitgevers", "athena-uitgevers.png", CDN + "a0f660c0-8db4-437a-b334-37e37778e7cb/Athena_Uitgevers_Logo_zwart.png?format=1000w"),
    ("REFIND", "refind.png", CDN + "7dacebca-7f2e-4dbb-8f05-6af117eb395a/Logo_Refind.png?format=1000w"),
]
for _n, _f, _src in MERKEN:
    if _src:
        downloads.append((_src, f"images/merken/{_f}"))
G = {g["slug"]: g for g in GALLERIES}

# ---------------------------------------------------------------- afbeeldingen
def clean_name(u):
    name = urllib.parse.unquote_plus(u.split("/")[-1].split("?")[0])
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    base, ext = os.path.splitext(name)
    return re.sub(r"[^A-Za-z0-9]+", "-", base).strip("-").lower() + ext.lower()

def img(u, folder, depth):
    url = CDN + u
    if not url.lower().endswith(".gif"):
        url += "?format=2500w"
    local = f"images/{folder}/{clean_name(u)}"
    if (url, local) not in downloads:
        downloads.append((url, local))
    return url if PREVIEW else ("../" * depth) + local

LINKEDIN = "https://www.linkedin.com/in/JOUW-PROFIEL/"   # <- vervang door je eigen LinkedIn-adres
IG_SVG = '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
LI_SVG = '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/></svg>'
INSTAGRAM = "https://www.instagram.com/joristhys/"

HEADER = """<header class="top">
  <a class="wordmark" href="{r}index.html">Joris Thys</a>
  <nav aria-label="Hoofdmenu">
    <a href="{r}index.html">Home</a>
    <a href="{r}over/index.html">Over mij</a>
    <a href="{r}index.html#contact" data-contact>Contact</a>
  </nav>
</header>"""
CSS = open(os.path.join(HERE, "style8.css")).read()
JS = open(os.path.join(HERE, "script8.js")).read()
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23ef6a2a'/%3E%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='30' text-anchor='middle' fill='%23fff'%3EJT%3C/text%3E%3C/svg%3E"
ARROW = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 8v9H8"/></svg>'

def page(title, body, depth, desc_or_none=None, home=False, desc="Joris Thys — illustrator & grafisch ontwerper in Gent. Prentenboeken, campagnebeelden, boekvormgeving en branding."):
    if desc_or_none: desc = desc_or_none
    r = "../" * depth
    t = f"{title} — Joris Thys" if title else "Joris Thys — illustrator & grafisch ontwerper"
    css = f"<style>{CSS}</style>" if PREVIEW else f'<link rel="stylesheet" href="{r}style.css">'
    js = f"<script>{JS}</script>" if PREVIEW else f'<script src="{r}script.js"></script>'
    leeuw = img(LEEUW, "home", depth)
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
</head>
<body>
<a class="skip" href="#inhoud">Naar de inhoud</a>
{"" if home else HEADER.format(r=r)}
<main id="inhoud">
{body}
</main>
<div class="rider" aria-hidden="true"><img src="{leeuw}" alt=""></div>
<footer class="foot">
  <img class="foot-leeuw" src="{leeuw}" alt="" loading="lazy">
  <p class="foot-big">Een boek, campagne of huisstijl in gedachten?<br><a href="mailto:info@joristhys.be">info@joristhys.be</a></p>
  <div class="foot-row">
    <a href="tel:+32497830403">0497 83 04 03</a>
    <a href="https://www.instagram.com/joristhys/" target="_blank" rel="noopener">Instagram ↗</a>
    <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a>
  </div>
</footer>
<dialog class="contact-dlg" id="contact-dlg" aria-labelledby="dlg-title">
  <button class="dlg-close" type="button" aria-label="Sluiten">×</button>
  <h2 id="dlg-title">Samen<em>werken?</em></h2>
  <p class="contact-intro">Heb je een boek, campagne of huisstijl in gedachten? Vertel me er meer over, ik antwoord meestal binnen een paar dagen.</p>
  <form action="https://formsubmit.co/info@joristhys.be" method="POST">
    <input type="hidden" name="_subject" value="Nieuw bericht via joristhys.be">
    <input type="hidden" name="_next" value="https://www.joristhys.be/bedankt/" data-bedankt="{r}bedankt/index.html">
    <input type="hidden" name="_template" value="table">
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="row2">
      <label>Naam<input type="text" name="naam" autocomplete="name" required></label>
      <label>E-mail<input type="email" name="email" autocomplete="email" required></label>
    </div>
    <input type="hidden" name="soort" value="Samenwerking">
    <label>Bericht<textarea name="bericht" rows="5" required></textarea></label>
    <button class="btn-send" type="submit">Verstuur bericht →</button>
    <p class="direct">Of rechtstreeks: <a href="mailto:info@joristhys.be">info@joristhys.be</a> · <a href="tel:+32497830403">0497 83 04 03</a></p>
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

# ---------------------------------------------------------------- "prenten": beeld + functie eronder
ARROW_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def groups(tags):
    t = set(tags)
    return " ".join(g for g, ok in (("illustratie", "Illustratie" in t),
                                    ("grafisch", bool(t & {"Vormgeving", "Grafisch ontwerp"})),
                                    ("branding", "Branding" in t)) if ok)

# ---------------------------------------------------------------- kaders op "Meer werk" die een hele case tonen
# (link, beeld, bovenregel, titel, functies). Link naar een project, of "#branding" / "#illustratie" / "#grafisch" om die filter aan te zetten.
# Een kader toevoegen of weghalen = een regel toevoegen of weghalen. Ze verschijnen om de 9 beelden in het overzicht.
def TEGELS():
    t = lambda slug, kicker: (f"../{slug}/index.html", COVERS[slug], slug, kicker, P[slug]["title"], TAGS[slug])
    return [
        t("vos-en-de-zon-op-de-kast", "Nieuw prentenboek"),
        t("refind", "Branding · case"),
        ("#branding", COVERS["athena-uitgevers"], "athena-uitgevers", "Een greep uit mijn huisstijlen", "Branding", ["Branding"]),
        t("verder-dan-ver", "Prentenboek · tekst &amp; beeld"),
        t("jeugdboekenmaand", "Campagne · Iedereen Leest"),
        t("eos", "Magazine · Eos Wetenschap"),
        t("athena-uitgevers", "Branding · case"),
    ]

def tegel(href, u, folder, kicker, title, tags, depth):
    filt = f' data-goto="{href[1:]}"' if href.startswith("#") else ""
    return (f'  <figure class="print groot tegel" data-groups="{groups(tags)}">'
            f'<a class="tegel-link" href="{href}"{filt} aria-label="{E(title)}"></a>'
            f'<img loading="lazy" src="{img(u, folder, depth)}" alt="">'
            f'<div class="spot-info"><div><p class="spot-kicker">{kicker}</p><h2>{E(title)}</h2></div>'
            f'<span class="spot-go">{ARROW_SVG}</span></div></figure>')

def prints(items, depth, tegels=()):
    """items = lijst van (beeld, map, titel of None, [functies])"""
    out = ['<div class="prints">']
    for i, it in enumerate(items):
        u, folder, title, tags = it[:4]
        grp = groups(tags)
        if len(it) > 4:   # het raster van "Meer werk": titel + één gekleurde tag
            cap = (f"<strong>{E(title)}</strong>" if title else "") + f'<span class="tag tag-{grp.split()[0]}">{E(tags[0])}</span>'
            size = " groot" if it[4] else ""
        else:
            cap = (f"<strong>{E(title)}</strong>" if title else "") + f'<span class="tags">{tags_html(tags)}</span>'
            size = " groot" if i % 11 == 6 else ""
        if tegels and i % 9 == 2 and i // 9 < len(tegels):
            out.append(tegel(*tegels[i // 9], depth))
        out.append(f'  <figure class="print{size}" data-groups="{grp}"><img loading="lazy" src="{img(u, folder, depth)}" alt="{E(title or "")}"><figcaption>{cap}</figcaption></figure>')
    out.append("</div>")
    return "\n".join(out)

def project_items(slugs):
    return [(u, s, P[s]["title"], TAGS[s]) for s in slugs for u in P[s]["images"]]

def gallery_items(slug, tags):
    return [(u, slug, None, tags) for u in G[slug]["images"]]

def mix(*lists):
    """alles door elkaar: om de beurt een beeld uit elke lijst"""
    out, lists = [], [list(l) for l in lists]
    while any(lists):
        for l in lists:
            if l:
                out.append(l.pop(0))
    return out

# ---------------------------------------------------------------- projectpagina's
for i, slug in enumerate(ORDER):
    pr = P[slug]
    nxt = P[ORDER[(i + 1) % len(ORDER)]]
    intro = "\n".join(f"    <p>{E(t)}</p>" for t in pr["intro"]) or "    <!-- Schrijf hier een korte tekst over dit project. -->"
    cred = "\n".join(f'      <div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>' for a, b in pr["credits"])
    cred = f'    <dl class="cb-lijst">\n{cred}\n    </dl>' if cred else ""
    rest = "\n".join(f'  <figure><img loading="lazy" src="{img(u, slug, 1)}" alt=""></figure>' for u in pr["images"][1:])
    body = f"""<!-- CASE-PAGINA: tekst links, credits als blokjes rechts, daaronder de beelden.
     Tekst, credits en beelden pas je aan in bron/data.py (of bij EXTRA in bron/build7.py). -->
<section class="case-bento wrap">
  <div class="cb-tekst">
    <p class="kicker">{E(pr['sub'])}</p>
    <h1>{E(pr['title'])}</h1>
    <div class="tags">{tags_html(TAGS[slug])}</div>
{intro}
  </div>
  <aside class="cb-info">
    <div class="cb-notch"><a class="terug" href="../werk/index.html" data-terug aria-label="Terug"><span class="terug-cirkel">{ARROW_SVG}</span><span>Terug</span></a></div>
{cred}
  </aside>
</section>
<section class="wrap cb-beelden">
  <figure class="lead"><img src="{img(pr['images'][0], slug, 1)}" alt=""></figure>
{rest}
</section>
<a class="next wrap" href="../{nxt['slug']}/index.html">
  <span><span class="next-label">Volgend project</span>
  <span class="next-title">{E(nxt['title'])}</span></span>
  <span class="next-go">{ARROW_SVG}</span>
</a>"""
    write(f"{slug}/index.html", page(pr["title"], body, 1, (pr["intro"] or [pr["title"]])[0]))

# ---------------------------------------------------------------- Illustratie / Grafisch ontwerp / Al het werk
def dump(path, title, kicker, intro, items, chips=False):
    if chips:
        body = f"""<!-- Nieuw beeld toevoegen? Kopieer één <figure class="print">…</figure>-regel en pas het beeld en het label aan.
     Wil je het als groot vierkant? Gebruik dan class="print groot".
     Titel en tag (zichtbaar bij muis erover) staan in <figcaption>: <strong>Titel</strong> en de tag.
     Tag + filter: data-groups="illustratie", "grafisch" of "branding", met class="tag tag-illustratie" enz.
     Makkelijker: pas gen/meer_werk.py aan en bouw de site opnieuw.
     De grote kaders met witte balk (class="tegel") tonen een hele case; die stel je in bovenaan build7.py bij TEGELS. -->
<section class="wrap archief">
<!-- FULL CASES: de lijst bovenaan. Volgorde en keuze pas je aan bij FULL_CASES bovenaan build7.py. -->
<div class="cases-kader">
<h2 class="ck-titel">Full cases</h2>
<ol class="cases-lijst">
{"".join(f'  <li><a href="../{slug}/index.html"><span class="nr">{n}</span><span class="cl-titel">{E(P[slug]["title"])}</span><span class="cl-pijl">{ARROW_SVG}</span></a></li>' + chr(10) for n, slug in enumerate(FULL_CASES, 1))}</ol>
</div>
{CHIPS}
{prints([it for it in items if it[0] not in {t[1] for t in TEGELS()}], 1, TEGELS())}
</section>"""
        write(f"{path}/index.html", page(title, body, 1))
        return
    body = f"""<section class="phead wrap">
  <div class="phead-main">
    <p class="kicker">{kicker}</p>
    <h1>{title}</h1>
  </div>
  <div class="phead-side">
    <p>{intro}</p>
  </div>
</section>
<!-- Nieuw beeld toevoegen? Kopieer één <figure class="print">…</figure>-regel en pas het beeld en het label aan.
     Wil je het als groot vierkant? Gebruik dan class="print groot". -->
<section class="wrap">
{CHIPS if chips else ''}
{prints(items, 1)}
</section>"""
    write(f"{path}/index.html", page(title, body, 1))

CHIPS = """<div class="filters" role="group" aria-label="Filter">
  <button class="chip is-on" data-filter="alles">Alles</button>
  <button class="chip" data-filter="illustratie">Illustratie</button>
  <button class="chip" data-filter="grafisch">Grafisch ontwerp</button>
  <button class="chip" data-filter="branding">Branding</button>
</div>"""
ill_projects = [s for s in ORDER if "Illustratie" in TAGS[s]]
gra_projects = [s for s in ORDER if set(TAGS[s]) & GRAFISCH]
ill_items = mix(project_items(ill_projects), gallery_items("illustratie", ["Illustratie"]), gallery_items("infographics", ["Illustratie"]))
gra_items = mix(project_items(gra_projects), gallery_items("grafisch", ["Grafisch ontwerp"]))

dump("illustratie", "Illustratie", "Prentenboeken, campagnes &amp; beelden",
     "Prenten uit boeken, campagnes, opdrachten en vrij werk, alles door elkaar. Klik op een beeld om het groot te bekijken.", ill_items)
dump("grafisch", "Grafisch ontwerp", "Boeken, lay-out &amp; branding",
     "Boekontwerp, lay-out, affiches, huisstijlen en verpakking, alles door elkaar. Klik op een beeld om het groot te bekijken.", gra_items)

seen, all_items = set(), []
for it in mix(project_items(ORDER), gallery_items("illustratie", ["Illustratie"]), gallery_items("infographics", ["Illustratie"]), gallery_items("grafisch", ["Grafisch ontwerp"])):
    if it[0] not in seen:
        seen.add(it[0]); all_items.append(it)
# ---------------------------------------------------------------- "Meer werk": het raster met tegeltjes
# Alles staat in meer_werk.py: per beeld een titel, één tag en of het een grote tegel is.
# Bestaat dat bestand nog niet, dan wordt het hier één keer aangemaakt met voorstellen.
TAG_NAAM = {"illustratie": "Illustratie", "grafisch": "Grafisch ontwerp", "branding": "Branding"}

def een_tag(tags):
    t = set(tags)
    return "branding" if "Branding" in t else "illustratie" if "Illustratie" in t else "grafisch"

def titel_uit_bestand(u):
    import urllib.parse
    n = urllib.parse.unquote(u.rsplit("/", 1)[-1]).rsplit(".", 1)[0]
    n = re.sub(r"^\d+\.", "", n)
    n = re.sub(r"(?i)(_?transparante[_ ]achtergrond|_?www\d*|_?home|_?socials?|_?insta(gram)?|_?linkedin\d*|_?online|_?kleur|_?small|_?\d{2,4}\b|\(c\).*)", " ", n)
    n = re.sub(r"[_+\-]+", " ", n)
    n = re.sub(r"\s+\d+\s*$", "", n)
    n = re.sub(r"\s+", " ", n).strip()
    return n[:1].upper() + n[1:].lower() if n else "Zonder titel"

MW = os.path.join(HERE, "meer_werk.py")
if not os.path.exists(MW):
    with open(MW, "w") as f:
        f.write('# MEER WERK: elk beeld is één regel.\n'
                '#   beeld: adres of bestandsnaam van het beeld\n'
                '#   titel: korte titel die verschijnt als je met de muis over het tegeltje gaat\n'
                '#   tag:   "illustratie", "grafisch" of "branding"\n'
                '#   groot: True voor een grote tegel (2 x 2), False voor een kleine\n'
                '# Volgorde van de lijst = volgorde op de pagina. Een beeld weghalen = de regel wissen.\n\nMEER_WERK = [\n')
        for i, (u, folder, title, tags) in enumerate(all_items):
            f.write(f'    dict(beeld={u!r}, map={folder!r}, titel={(title or titel_uit_bestand(u))!r}, tag={een_tag(tags)!r}, groot={i % 11 == 6}),\n')
        f.write("]\n")
ns = {}
exec(open(MW).read(), ns)
werk_items = [(d["beeld"], d.get("map", "werk"), d["titel"], [TAG_NAAM[d["tag"]]], d.get("groot", False)) for d in ns["MEER_WERK"]]
dump("werk", "Al het werk", "Archief", "", werk_items, chips=True)
TOTAL = len(all_items)

write("infographics/index.html", '<!DOCTYPE html><meta charset="utf-8"><title>Doorsturen…</title><meta http-equiv="refresh" content="0; url=../illustratie/"><link rel="canonical" href="../illustratie/"><a href="../illustratie/">Ga verder</a>')

# ---------------------------------------------------------------- home
def slider(sid, title, link, link_label, slugs, tone):
    cards = []
    for s in slugs:
        pr = P[s]
        cards.append(f"""      <a class="scard" href="{s}/index.html">
        <span class="scard-img"><img loading="lazy" src="{img(COVERS[s], s, 0)}" alt=""></span>
        <span class="scard-title">{E(pr['title'])}</span>
        <span class="scard-sub">{E(pr['sub'])}</span>
        <span class="tags">{tags_html(TAGS[s])}</span>
        <span class="pill">Bekijk project →</span>
      </a>""")
    return f"""<section class="topic {tone} wrap" aria-labelledby="{sid}">
  <div class="topic-head">
    <h2 id="{sid}">{title}</h2>
    <a class="pill pill-blue" href="{link}">{link_label} →</a>
  </div>
  <div class="track" tabindex="0" aria-label="{title}: projecten">
{chr(10).join(cards)}
  </div>
  <div class="slider-nav">
    <button class="round prev" aria-label="Vorige">←</button>
    <button class="round next" aria-label="Volgende">→</button>
  </div>
</section>"""

# De zes cases op de homepagina, in deze volgorde. Illustratie en grafisch ontwerp door elkaar.
CASES = ["jeugdboekenmaand", "eos", "refind", "wildvanwater", "athena-uitgevers", "verder-dan-ver"]

def case(s):
    pr = P[s]
    imgs = [COVERS[s]] + [u for u in pr["images"] if u != COVERS[s]]
    imgs = imgs[:3]
    slides = "\n".join(f'        <div class="cslide"><img loading="lazy" src="{img(u, s, 0)}" alt="{E(pr["title"])}, beeld {i + 1}"></div>' for i, u in enumerate(imgs))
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
      <div><h2 class="case-title"><a href="{s}/index.html">{E(pr['title'])}</a></h2><p class="case-sub">{E(pr['sub'])}</p></div>
      <div class="tags">{tags_html(TAGS[s])}</div>
    </div>
  </article>"""

def merk_li(name, fname):
    src = f"images/merken/{fname}"
    if PREVIEW:
        hit = [s for n, f, s in MERKEN if f == fname and s]
        if not hit:
            return f'<li class="merk-txt">{E(name)}</li>'
        src = hit[0]
    # ontbreekt het logobestand, dan verschijnt de naam (zie onerror)
    return f'<li><img src="{src}" alt="{E(name)}" onerror="this.parentNode.className=\'merk-txt\';this.replaceWith(this.alt)"></li>'
merken = "".join(merk_li(n, f) for n, f, s in MERKEN)

MAIL_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>'

home = f"""<div class="intro">
  <header class="ibar">
    <a class="ibar-name" href="index.html"><strong>Joris Thys</strong><span class="ib-role"> · illustrator &amp; grafisch ontwerper</span><span class="ib-city"> · Gent</span></a>
    <a class="ibar-btn" href="over/index.html">Over mij <span class="ibar-go">{ARROW_SVG}</span></a>
  </header>

  <section class="about" id="over">
    <h1>Ik teken <em>&amp; ik ontwerp</em></h1>
    <p>Ik maak prentenboeken, campagnebeelden en huisstijlen, en vaak teken én ontwerp ik hetzelfde boek.</p>
    <div class="about-cta">
      <a class="btn btn-light" href="#werk">Bekijk het werk →</a>
      <a class="btn btn-line" href="#contact" data-contact>Samenwerken?</a>
    </div>
  </section>

  <section class="spot" aria-label="Nieuw werk">
    <!-- EIGEN BEELD: zet je beeld in images/home/nieuw-werk.jpg en vervang de src hieronder (vult het hele vlak). -->
    <img class="spot-bg" src="{img('2d4c14bc-9db4-4781-8443-b52519a6fb1d/Zebra_Zoekt_009.jpg', 'verder-dan-ver', 0)}" alt="">
    <span class="spot-tag"><i class="spark s1">✦</i><i class="spark s2">✦</i><i class="spark s3">✦</i>Nieuw werk</span>
    <div class="spot-notch"><a class="spot-contact" href="#contact" data-contact><span class="mail">{MAIL_SVG}</span><span>Contact</span></a></div>
    <div class="spot-info">
      <div>
        <p class="spot-kicker">In de kijker · nieuw prentenboek</p>
        <h2>Vos en de zon op de kast</h2>
      </div>
      <a class="spot-go" href="vos-en-de-zon-op-de-kast/index.html" aria-label="Meer over Vos en de zon op de kast">{ARROW_SVG}</a>
    </div>
  </section>

  <section class="merken" aria-label="Werkte voor">
    <div class="marquee"><ul>{merken}</ul><ul aria-hidden="true">{merken}</ul></div>
  </section>
</div>

<section id="werk" class="werk wrap">
  <h2 class="sec-title">Werk</h2>
  <div class="cases">
{chr(10).join(case(s) for s in CASES)}
  </div>
</section>

<p class="more-btn"><a class="btn btn-dark" href="werk/index.html">Meer werk →</a></p>

"""
write("index.html", page("", home, 0, home=True))

LINK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
EENHOORN = "https://eenhoorn.be/attribute-name/attribute/illustrator/joris-thys/"
PELCKMANS = "https://www.pelckmansuitgevers.be/auteurs-en-illustratoren/joris-thys"
LEZINGEN = "https://www.auteurslezingen.be/joris-thys"

write("over/index.html", page("Over mij", f"""<section class="over wrap">
  <figure class="o-portret">
    <!-- ZELFPORTRET: zet je bestand in images/over/ en pas de src aan, bv. src="../images/over/zelfportret.gif"
         Liever een .mp4 (veel lichter)? Vervang de <img> door:
         <video src="../images/over/zelfportret.mp4" autoplay muted loop playsinline></video> -->
    <img src="{img(KONIJN, 'home', 1)}" alt="Getekend zelfportret van Joris Thys">
  </figure>

  <div class="o-tekst">
    <h1>Hallo, ik ben <em>Joris!</em></h1>
    <p>Ik ben illustrator en grafisch vormgever in Gent. Ik teken prentenboeken en weet- en doeboeken, maak campagnebeelden zoals dat voor de Jeugdboekenmaand 2026, en ontwerp huisstijlen voor merken en uitgeverijen.</p>
    <p>Omdat ik allebei doe, denk ik bij een tekening al aan de pagina waarop ze komt, en bij een ontwerp aan het beeld dat het moet dragen.</p>
    <p class="o-cta"><a class="btn btn-light" href="#contact" data-contact>Laten we samenwerken →</a></p>
  </div>

  <div class="o-lezing">
    <p class="o-kicker">Voor scholen, bibliotheken &amp; boekhandels</p>
    <h2>Boek me voor een lezing of workshop</h2>
    <p>Ik kom graag vertellen over mijn boeken: hoe een prentenboek ontstaat, van eerste schets tot gedrukt boek. En natuurlijk tekenen we samen.</p>
    <div class="o-knoppen">
      <a class="btn btn-light" href="{LEZINGEN}" target="_blank" rel="noopener">Via Auteurslezingen.be ↗</a>
      <a class="btn btn-line" href="#contact" data-contact="Lezing of workshop">Rechtstreeks vragen</a>
    </div>
  </div>

  <a class="o-tegel o-eenhoorn" href="{EENHOORN}" target="_blank" rel="noopener">
    <span class="o-kicker">Mijn boeken bij</span>
    <strong>De Eenhoorn</strong>
    <span class="o-pijl">{LINK_SVG}</span>
  </a>
  <a class="o-tegel o-pelckmans" href="{PELCKMANS}" target="_blank" rel="noopener">
    <span class="o-kicker">Over mij bij</span>
    <strong>Pelckmans</strong>
    <span class="o-pijl">{LINK_SVG}</span>
  </a>

  <div class="o-volg">
    <span class="o-kicker">Volg mijn werk</span>
    <span class="o-icons">
      <a href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram">{IG_SVG}</a>
      <a href="{LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn">{LI_SVG}</a>
    </span>
  </div>
</section>""", 1))

write("bedankt/index.html", page("Bedankt", """<section class="phead wrap solo">
  <div class="phead-main"><h1>Bedankt!</h1><p>Je bericht is goed aangekomen. Ik antwoord zo snel mogelijk.</p>
  <p><a class="pill pill-orange" href="../index.html">Terug naar home →</a></p></div>
</section>""", 1))

if not PREVIEW:
    p404 = page("Pagina niet gevonden", """<section class="phead wrap solo">
  <div class="phead-main"><h1>Oei, die pagina is weggelopen.</h1>
  <p><a class="pill pill-orange" href="/">Naar de homepagina →</a></p></div>
</section>""", 0)
    p404 = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|data:|/|#)', r'\1="/', p404)
    write("404.html", p404)
    shutil.copy(os.path.join(HERE, "style8.css"), os.path.join(OUT, "style.css"))
    shutil.copy(os.path.join(HERE, "script8.js"), os.path.join(OUT, "script.js"))
    write("CNAME", "www.joristhys.be\n")
    write(".nojekyll", "")
    lines = ["#!/bin/bash",
             "# Dubbelklik dit bestand om al je afbeeldingen van Squarespace te downloaden.",
             'cd "$(dirname "$0")"', "echo 'Afbeeldingen downloaden van Squarespace...'", "fouten=0"]
    for url, local in downloads:
        lines.append(f"mkdir -p '{os.path.dirname(local)}'; [ -s '{local}' ] || curl -sfL '{url}' -o '{local}' && echo '✓ {local}' || {{ echo '✗ MISLUKT: {local}'; fouten=$((fouten+1)); }}")
    lines += ["echo", "if [ $fouten -eq 0 ]; then echo 'Klaar! Alle afbeeldingen staan in de map images.'; else echo \"$fouten afbeelding(en) mislukten. Dubbelklik nog eens om opnieuw te proberen.\"; fi",
              "read -p 'Druk op Enter om dit venster te sluiten.'"]
    p = os.path.join(OUT, "afbeeldingen-downloaden.command")
    open(p, "w").write("\n".join(lines) + "\n")
    os.chmod(p, 0o755)
print(len(downloads), "afbeeldingen,", TOTAL, "in archief")
