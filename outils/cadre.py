"""Recadre une image paysage en 1080x1920 en plaçant le point (cx, cy) à (540, Y) : le sujet reste visible au-dessus du bloc texte.
Retourne le facteur d'agrandissement ; au-delà de 1,25 une légère accentuation compense le flou. Utiliser les sources 4K (officiel4k/) dès que possible."""
from PIL import Image, ImageFilter
def cadre(src, dst, cx, cy, zoom=1.0, Y=560):
    im = Image.open(src).convert('RGB'); W, H = im.size
    h = H / zoom; w = h * 9 / 16
    if w > W: w = W; h = w * 16 / 9
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h * Y / 1920, 0), H - h)
    out = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1080, 1920), Image.LANCZOS)
    k = 1920 / h
    if k > 1.25: out = out.filter(ImageFilter.UnsharpMask(radius=1.4, percent=int(min(110, 50 + 40 * (k - 1.25))), threshold=2))
    out.save(dst, quality=94)
    return k
