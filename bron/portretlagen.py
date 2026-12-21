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
K = 1.0
DW, DH = int(W * K), int(H * K)
# links en onder een beetje over de rand, zodat er (ook bij het meebewegen) nooit een randje achtergrond tussen hemd en kader komt
OX, OY = -40, H - DH + 150


def _open(pad):
    im = Image.open(pad).convert("RGBA")
    a = np.array(im)
    # vage, half doorzichtige pixels (bv. rasterpuntjes over het hele blad) weg: alleen wat bij een stevig deel hoort blijft
    stevig = Image.fromarray(((a[..., 3] > 150) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    a[..., 3][np.array(stevig) == 0] = 0
    return Image.fromarray(a).resize((W, H), Image.LANCZOS)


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

    # pet: het losse stuk bovenaan de Hemd-laag (boven de eerste lege rij onder de pet)
    rij = (alfa > 20).sum(axis=1)
    gevuld = np.where(rij > 0)[0]
    eigen_m = np.zeros_like(alfa)
    if len(gevuld):
        top = gevuld[0]
        leeg = np.where(rij[top:] == 0)[0]
        if len(leeg) and leeg[0] < H * 0.45:              # er is een opening tussen pet en hemd
            grens = top + leeg[0]
            eigen_m[:grens] = alfa[:grens]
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
    # jouw eigen hemd zoals je het tekende (eerste hemd op de site)
    _plaats(_met_alfa(h.convert("RGB"), jas)).save(os.path.join(uitmap, "eigen-hemd.webp"), "WEBP", quality=90)
    laag["eigen_hemd"] = "eigen-hemd.webp"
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
