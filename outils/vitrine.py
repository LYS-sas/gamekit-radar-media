"""Panneau « vitrine » GAMEKIT RADAR : image nette cadrée cyan sur fond flou + pastille jaune.
vitrine(src, dst, crop=(x0,y0,x1,y1) en fractions, sticker=("PETIT", "GROS"), h=1000)
"""
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont

CYAN = (41, 229, 245)
JAUNE = (255, 214, 10)
INTER = "/usr/share/fonts/opentype/inter/Inter-"


def _font(w, s):
    for name in (f"{INTER}{w}.otf", f"{INTER}{w}.ttf"):
        try:
            return ImageFont.truetype(name, s)
        except OSError:
            pass
    return ImageFont.truetype("/home/claude/serie/carrousels/blackeagle/Anton.ttf", s)


def _cover(im, W, H):
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def sticker(petit, gros, angle=-6):
    fp, fg = _font("ExtraBold", 30), _font("Black", 64)
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    wp = d.textbbox((0, 0), petit, font=fp)[2] if petit else 0
    wg = d.textbbox((0, 0), gros, font=fg)[2]
    w = max(wp, wg) + 56
    h = (44 if petit else 0) + 92
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(s)
    sd.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=JAUNE)
    y = 14
    if petit:
        sd.text(((w - wp) // 2, y), petit, font=fp, fill=(10, 10, 10))
        y += 40
    sd.text(((w - wg) // 2, y - 6), gros, font=fg, fill=(10, 10, 10))
    return s.rotate(angle, expand=True, resample=Image.BICUBIC)


def vitrine(src, dst, crop=(0, 0, 1, 1), stick=None, W=1080, h=720, marge=40, fit="cover"):
    # h=720 par défaut : TikTok affiche les photos en 3:4 (coupe ~235 px en haut et en bas d'un 1080x1920),
    # le texte doit tenir au-dessus de y≈1420 (13/12).
    im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = crop
    im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    fond = _cover(im, W // 4, h // 4).filter(ImageFilter.GaussianBlur(6)).resize((W, h), Image.LANCZOS)
    fond = ImageEnhance.Brightness(fond).enhance(0.45)
    iw, ih = W - 2 * marge, h - 2 * marge
    if fit == "contain":  # garder le sujet entier (mannequin en pied) : carte portrait centrée
        r = min(iw / im.width, ih / im.height)
        iw, ih = round(im.width * r), round(im.height * r)
        net = im.resize((iw, ih), Image.LANCZOS)
    else:
        net = _cover(im, iw, ih)
    x, y = (W - iw) // 2, (h - ih) // 2
    fond.paste(net, (x, y))
    d = ImageDraw.Draw(fond)
    d.rectangle((x - 6, y - 6, x + iw + 5, y + ih + 5), outline=CYAN, width=6)
    if stick:
        s = sticker(*stick)
        sx = min(W - 10 - s.width, x + iw - s.width + 24 + (60 if fit == "contain" else 0))
        fond.paste(s, (sx, y + ih - s.height + 10), s)
    fond.save(dst, quality=93)
    return dst


if __name__ == "__main__":
    import sys, json
    for a in json.load(open(sys.argv[1])):
        print(vitrine(a["src"], a["dst"], tuple(a.get("crop", (0, 0, 1, 1))), tuple(a["stick"]) if a.get("stick") else None, h=a.get("h", 720), fit=a.get("fit", "cover")))


def couverture(src, dst, crop=(0, 0, 1, 1), stick=None, fit="cover", panel=None, sticker_pos="haut"):
    """Couverture 1080x1920 : panneau vitrine 1080x720 posé à y=240 (zone visible en 3:4), fond flou."""
    if panel is None:
        vitrine(src, "/tmp/_couv_panel.jpg", crop, None, 1080, 720, fit=fit); panel = "/tmp/_couv_panel.jpg"
    im = Image.open(src).convert("RGB")
    bg = _cover(im, 270, 480).filter(ImageFilter.GaussianBlur(5)).resize((1080, 1920), Image.LANCZOS)
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    bg.paste(Image.open(panel), (0, 240))
    if stick:
        s = sticker(*stick, angle=6); s = s.resize((int(s.width * 1.25), int(s.height * 1.25)), Image.LANCZOS)
        bg.paste(s, (1080 - 30 - s.width, 270 if sticker_pos == "haut" else 240 + 720 - s.height - 120), s)
    bg.save(dst, quality=93)
    return dst
