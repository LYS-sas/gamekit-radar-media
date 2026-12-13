#!/usr/bin/env python3
"""carte_radar.py : cartes précises de Leonida avec repères numérotés, au style GAMEKIT RADAR.

Fond : carte du jeu (tuiles « day » de gtadb.org, CC BY 4.0, gtadb.org et contributeurs ;
carte d'origine Rockstar Games). Coordonnées : mètres du jeu, (0, 0) au centre,
x vers l'est, y vers le nord (même repère que gtadb.org et la plupart des cartes interactives).

Usage :
  python3 carte_radar.py config.json
config = {"sortie": "x.jpg", "points": [{"nom": "...", "xy": [x, y]} | {"nom": "...", "landmark": "L1018"}],
          "zoom": 6, "largeur": 1080, "hauteur": 1100, "marge": 140, "titre": "..."}
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.expanduser("~/scans/gtadb")
TILESET = "day"
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
CYAN, JAUNE, NOIR = (0, 245, 255), (255, 214, 0), (7, 11, 20)


def echelle(z):
    """pixels par mètre au niveau z (tuiles de 256 px, carte de 32 768 m)."""
    return (2 ** (z + 2) * 256) / 32768


def vers_pixels(x, y, z):
    s = echelle(z)
    return (x + 16384) * s, (16384 - y) * s


def vers_jeu(px, py, z):
    s = echelle(z)
    return px / s - 16384, 16384 - py / s


def assurer_tuiles(z, tx0, ty0, tx1, ty1):
    """Récupère seulement les tuiles nécessaires dans le clone partiel de gtadb.org."""
    manquantes = []
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            p = f"maps/tiles/6/{TILESET}/{z}/{z},{ty},{tx}.jpg"
            if not os.path.exists(os.path.join(REPO, p)):
                manquantes.append("/" + p)
    if manquantes:
        for i in range(0, len(manquantes), 400):
            subprocess.run(["git", "-C", REPO, "sparse-checkout", "add", "--no-cone", *manquantes[i:i + 400]],
                           capture_output=True, timeout=300)
        subprocess.run(["git", "-C", REPO, "checkout"], capture_output=True, timeout=900)


def fond(z, px0, py0, px1, py1):
    tx0, ty0, tx1, ty1 = int(px0 // 256), int(py0 // 256), int(px1 // 256), int(py1 // 256)
    assurer_tuiles(z, tx0, ty0, tx1, ty1)
    im = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), (44, 140, 175))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            f = os.path.join(REPO, f"maps/tiles/6/{TILESET}/{z}/{z},{ty},{tx}.jpg")
            if os.path.exists(f):
                im.paste(Image.open(f).convert("RGB"), ((tx - tx0) * 256, (ty - ty0) * 256))
    return im.crop((int(px0 - tx0 * 256), int(py0 - ty0 * 256), int(px1 - tx0 * 256), int(py1 - ty0 * 256)))


def landmarks():
    return json.load(open(os.path.join(REPO, "map/data/6/landmarks.json"), encoding="utf-8"))


def police(f, taille, poids=None):
    p = ImageFont.truetype(f, taille)
    if poids:
        try:
            p.set_variation_by_name(poids)
        except Exception:
            pass
    return p


APERCU = os.path.expanduser("~/scans/gtadb_apercu_z3.jpg")
APERCU_BOX = (1650, 1650, 4800, 6050)  # pixels z3 couvrant Leonida


def encart(im, cfg, pts, cadre, z):
    """Petite carte de tout Leonida : où se trouve la zone zoomée."""
    if not os.path.exists(APERCU):
        fond(3, *APERCU_BOX).save(APERCU, quality=90)
    ap = Image.open(APERCU).convert("RGB")
    ew = cfg.get("encart_largeur", 210)
    eh = round(ew * (APERCU_BOX[3] - APERCU_BOX[1]) / (APERCU_BOX[2] - APERCU_BOX[0]))
    ap = ap.resize((ew, eh), Image.LANCZOS)
    f = ew / (APERCU_BOX[2] - APERCU_BOX[0])
    def p3(x, y):
        px, py = vers_pixels(x, y, 3)
        return (px - APERCU_BOX[0]) * f, (py - APERCU_BOX[1]) * f
    d = ImageDraw.Draw(ap, "RGBA")
    # cadre de la zone zoomée (si assez grand pour être visible)
    r = 2 ** (3 - z)
    x0, y0 = (cadre[0] * r - APERCU_BOX[0]) * f, (cadre[1] * r - APERCU_BOX[1]) * f
    x1, y1 = (cadre[2] * r - APERCU_BOX[0]) * f, (cadre[3] * r - APERCU_BOX[1]) * f
    if x1 - x0 > 14:
        d.rectangle((x0, y0, x1, y1), outline=CYAN + (255,), width=3)
    for _, x, y in pts:
        a, b = p3(x, y)
        d.ellipse((a - 7, b - 7, a + 7, b + 7), fill=(255, 46, 77, 255), outline=(255, 255, 255, 255), width=2)
    bx, by = cfg.get("encart_pos", [24, 24])
    D = ImageDraw.Draw(im, "RGBA")
    D.rounded_rectangle((bx - 6, by - 6, bx + ew + 6, by + eh + 40), 12, fill=(7, 11, 20, 235))
    im.paste(ap, (bx, by))
    D.rectangle((bx, by, bx + ew - 1, by + eh - 1), outline=CYAN + (255,), width=2)
    fl = police(FONT, 22, "ExtraBold"); t = cfg.get("encart_titre", "LEONIDA")
    D.text((bx + (ew - D.textlength(t, font=fl)) / 2, by + eh + 6), t, font=fl, fill=CYAN)


def rendre(cfg):
    lm = None
    pts = []
    for p in cfg["points"]:
        if "landmark" in p:
            lm = lm or landmarks()
            x, y = lm[p["landmark"]][1]
        else:
            x, y = p["xy"]
        pts.append((p["nom"], x, y))
    nums = [str(p.get("num", i)) for i, p in enumerate(cfg["points"], 1)]
    z = cfg.get("zoom", 6)
    W, H, M = cfg.get("largeur", 1080), cfg.get("hauteur", 1100), cfg.get("marge", 150)
    P = [vers_pixels(x, y, z) for _, x, y in pts]
    cx = (min(p[0] for p in P) + max(p[0] for p in P)) / 2
    cy = (min(p[1] for p in P) + max(p[1] for p in P)) / 2
    if cfg.get("centre"):
        cx, cy = vers_pixels(*cfg["centre"], z)
    # marge M en pixels de sortie autour des repères
    bw = 2 * max(max(p[0] for p in P) - cx, cx - min(p[0] for p in P))
    bh = 2 * max(max(p[1] for p in P) - cy, cy - min(p[1] for p in P))
    k = max(bw / max(W - 2 * M, 1), bh / max(H - 2 * M, 1), cfg.get("k_min", 0.5))  # pixels source par pixel de sortie
    sw, sh = W * k, H * k
    src = fond(z, cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2).resize((W, H), Image.LANCZOS)
    src = src.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    d = ImageDraw.Draw(src, "RGBA")
    ft = police(FONT, 30, "BoldItalic") if False else police(FONT, 30, "Bold")
    for tx in cfg.get("textes", []):
        qx, qy = vers_pixels(*tx["xy"], z)
        qx, qy = (qx - (cx - sw / 2)) / k, (qy - (cy - sh / 2)) / k
        tw = d.textlength(tx["t"], font=ft)
        for ox_, oy_ in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            d.text((qx - tw / 2 + ox_, qy - 18 + oy_), tx["t"], font=ft, fill=(7, 11, 20, 150))
        d.text((qx - tw / 2, qy - 18), tx["t"], font=ft, fill=(255, 255, 255, 235))
    # zones approximatives : cercle en pointillé, rayon en mètres ({"xy": [x, y], "rayon": 150})
    for zn in cfg.get("zones", []):
        qx, qy = vers_pixels(*zn["xy"], z)
        qx, qy = (qx - (cx - sw / 2)) / k, (qy - (cy - sh / 2)) / k
        rr = zn["rayon"] * echelle(z) / k
        d.ellipse((qx - rr, qy - rr, qx + rr, qy + rr), fill=(255, 214, 0, 45))
        n = max(24, int(2 * math.pi * rr / 22))
        for j in range(0, n, 2):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            d.line([(qx + rr * math.cos(a0), qy + rr * math.sin(a0)), (qx + rr * math.cos(a1), qy + rr * math.sin(a1))], fill=(255, 214, 0, 255), width=6)
    fn = police(ANTON, 46)
    fl = police(FONT, 30, "ExtraBold")
    poses = []
    if cfg.get("encart"):
        bx, by = cfg.get("encart_pos", [24, 24]); ew = cfg.get("encart_largeur", 210)
        eh = round(ew * (APERCU_BOX[3] - APERCU_BOX[1]) / (APERCU_BOX[2] - APERCU_BOX[0]))
        poses.append((bx - 6, by - 6, bx + ew + 6, by + eh + 40))
    pos_pins = []
    for (nom, x, y), (px, py) in zip(pts, P):
        pos_pins.append(((px - (cx - sw / 2)) / k, (py - (cy - sh / 2)) / k))
    def inter(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    def chevauche(r, moi=None):
        t = sum(inter(r, q) for q in poses)
        for j, (px_, py_) in enumerate(pos_pins):
            if j != moi:
                t += inter(r, (px_ - 34, py_ - 34, px_ + 34, py_ + 34)) * 2
        return t
    for i, ((nom, x, y), (ox, oy)) in enumerate(zip(pts, pos_pins), 1):
        for r, a in ((46, 60), (34, 110)):
            d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(255, 46, 77, a))
        d.ellipse((ox - 26, oy - 26, ox + 26, oy + 26), fill=(255, 46, 77, 255), outline=(255, 255, 255, 255), width=5)
        t = nums[i - 1]
        w = d.textlength(t, font=fn)
        d.text((ox - w / 2, oy - 30), t, font=fn, fill="white")
    for i, ((nom, x, y), (ox, oy)) in enumerate(zip(pts, pos_pins), 1):
        if not cfg.get("etiquettes", True):
            break
        if not nom:
            continue
        lw = d.textlength(nom, font=fl)
        choix = [(ox - lw / 2, oy + 40), (ox - lw / 2, oy - 88), (ox + 46, oy - 22), (ox - lw - 46, oy - 22),
                 (ox + 46, oy + 30), (ox - lw - 46, oy + 30), (ox + 46, oy - 74), (ox - lw - 46, oy - 74),
                 (ox - lw / 2, oy + 96), (ox - lw / 2, oy - 144)]
        best = None
        for n_, (lx, ly) in enumerate(choix):
            lx = min(max(lx, 12), W - lw - 12); ly = min(max(ly, 12), H - 110)
            r = (lx - 12, ly - 6, lx + lw + 12, ly + 42)
            sc = chevauche(r, i - 1) + n_ * 5
            if best is None or sc < best[0]:
                best = (sc, r)
            if sc == n_ * 5:
                break
        rect = best[1]
        poses.append(rect)
        d.rounded_rectangle(rect, 10, fill=(7, 11, 20, 225))
        d.text((rect[0] + 12, rect[1] + 6), nom, font=fl, fill=JAUNE if i == cfg.get("surligne") else "white")
    # échelle (mètres réels)
    ppm = echelle(z) / k  # pixels de sortie par mètre
    m = next((v for v in (2000, 1000, 500, 200, 100, 50, 20) if v * ppm <= W / 4), 20)
    lpx = m * ppm
    d.rectangle((24, H - 44, 24 + lpx, H - 36), fill="white")
    d.text((24, H - 84), f"{m} m" if m < 1000 else f"{m // 1000} km", font=police(FONT, 26, "Bold"), fill="white")
    if cfg.get("encart"):
        encart(src, cfg, pts, (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2), z)
    if cfg.get("credit"):  # crédit sur l'image : désactivé par défaut (13/12, Yohann) ; l'attribution CC BY va dans la légende
        fc = police(FONT, 16, "SemiBold"); cr = "Carte : Rockstar Games · gtadb.org (CC BY 4.0)"
        cw = d.textlength(cr, font=fc)
        d.rounded_rectangle((W - cw - 24, H - 38, W - 8, H - 10), 6, fill=(7, 11, 20, 170))
        d.text((W - cw - 16, H - 34), cr, font=fc, fill=(255, 255, 255, 220))
    src.save(cfg["sortie"], quality=92)
    return cfg["sortie"], [(n, round(x), round(y)) for n, x, y in pts]


if __name__ == "__main__":
    print(rendre(json.load(open(sys.argv[1], encoding="utf-8"))))
