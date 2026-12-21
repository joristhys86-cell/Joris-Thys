"""Maakt de lagen van het interactieve zelfportret uit drie eenvoudige uploads.

In het CMS upload je drie transparante PNG's op de basisfoto (1488 x 1782 px):
  - Basis  : gezicht, handen, tafel ... alles wat bovenop ligt (blijft zoals het is)
  - Shirt  : het t-shirt in de hals
  - Hemd   : het hemd of de jas, eventueel met pet

Dit script maakt daaruit wat de site nodig heeft:
  hoofd   = Basis
  shirt   = onderste laag, onder het hemd (mag eronder doorlopen)
  tshirt  = de plooien en schaduwen van het hemd (blijven over elk patroon zichtbaar)
  pet     = alles in de Hemd-laag met een duidelijk eigen kleur (rood/roze/paars), bv. een pet
  vorm    = de rest van de Hemd-laag: daarin komen de patronen
  krabbels= de krabbels, beperkt tot de vorm van het hemd
Alle lagen worden samen verkleind (0.84) zodat alleen het hoofd boven de tegel uitsteekt.
"""
import os
from PIL import Image, ImageFilter, ImageChops
import numpy as np

W, H = 1000, 1198
K = 0.88
DW, DH = int(W * K), int(H * K)
# links en onder een beetje over de rand, zodat er (ook bij het meebewegen) nooit een randje achtergrond tussen hemd en kader komt
OX, OY = -30, H - DH + 90


def _open(pad):
    return Image.open(pad).convert("RGBA").resize((W, H), Image.LANCZOS)


def _plaats(im):
    """Verklein en zet op het canvas, zoals de rest van het portret."""
    klein = im.resize((DW, DH), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(klein, (OX, OY))
    return out


def _met_alfa(rgb_im, alfa):
    im = rgb_im.copy()
    im.putalpha(Image.fromarray(alfa.astype(np.uint8)))
    return im


def maak(basis, shirt, hemd, krabbels_std, uitmap):
    """basis/shirt/hemd: paden naar de uploads (shirt mag None zijn).
    Geeft een dict terug met de bestandsnamen in uitmap."""
    os.makedirs(uitmap, exist_ok=True)
    h = _open(hemd)
    a = np.array(h).astype(np.float32)
    alfa = a[..., 3]

    # pet en andere 'eigen kleuren': rood/roze/paars en voldoende verzadigd
    hsv = np.array(h.convert("RGB").convert("HSV")).astype(np.float32)
    tint, verz = hsv[..., 0] * 360 / 255, hsv[..., 1]
    eigen = ((tint >= 280) | (tint <= 18)) & (verz > 60) & (alfa > 20)
    eigen_im = Image.fromarray((eigen * 255).astype(np.uint8))
    eigen_im = eigen_im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # gaatjes dicht
    eigen_im = eigen_im.filter(ImageFilter.MinFilter(23)).filter(ImageFilter.MaxFilter(23))  # kleine vlekjes weg
    eigen_m = np.minimum(np.array(eigen_im).astype(np.float32), alfa)
    jas = np.clip(alfa - eigen_m, 0, 255)

    # plooien: donkerder dan de omgeving -> schaduw over het patroon
    grijs = np.array(h.convert("L")).astype(np.float32)
    omgeving = np.array(h.convert("L").filter(ImageFilter.GaussianBlur(20))).astype(np.float32)
    schaduw = np.clip((omgeving - grijs) / 55, 0, 1) * 0.6 + np.clip((150 - grijs) / 150, 0, 1) * 0.25
    plooi = schaduw * jas

    laag = {}
    # hoofd = basis
    _plaats(_open(basis)).save(os.path.join(uitmap, "hoofd.webp"), "WEBP", quality=90)
    laag["hoofd"] = "hoofd.webp"
    # t-shirt: onderste laag (onder het hemd), zodat het mag doorlopen onder het hemd
    if shirt:
        _plaats(_open(shirt)).save(os.path.join(uitmap, "shirt-onder.webp"), "WEBP", quality=90)
        laag["shirt_onder"] = "shirt-onder.webp"
    # plooien van het hemd, bovenop het patroon
    donker = Image.new("RGB", (W, H), (30, 30, 30))
    _plaats(_met_alfa(donker, plooi)).save(os.path.join(uitmap, "t-shirt.webp"), "WEBP", quality=90)
    laag["tshirt"] = "t-shirt.webp"
    # pet (eigen kleuren)
    _plaats(_met_alfa(h.convert("RGB"), eigen_m)).save(os.path.join(uitmap, "pet.webp"), "WEBP", quality=90)
    laag["pet"] = "pet.webp"
    # vorm van het hemd
    vorm = _plaats(_met_alfa(Image.new("RGB", (W, H), (0, 0, 0)), jas))
    vorm.save(os.path.join(uitmap, "hemd-vorm.webp"), "WEBP", quality=90)
    laag["hemd_vorm"] = "hemd-vorm.webp"
    # krabbels binnen het hemd
    if krabbels_std and os.path.exists(krabbels_std):
        kr = Image.open(krabbels_std).convert("RGBA").resize((W, H))
        ka = ImageChops.multiply(kr.getchannel("A"), vorm.getchannel("A"))
        kr.putalpha(ka)
        kr.save(os.path.join(uitmap, "krabbels.webp"), "WEBP", quality=90)
        laag["krabbels"] = "krabbels.webp"
    return laag
