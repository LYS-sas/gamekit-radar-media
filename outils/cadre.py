"""Recadre une image paysage en 1080x1920 en plaçant le point (cx, cy) à (540, Y) : le sujet reste visible au-dessus du bloc texte."""
from PIL import Image
def cadre(src, dst, cx, cy, zoom=1.0, Y=560):
    im = Image.open(src).convert('RGB'); W, H = im.size
    h = H / zoom; w = h * 9 / 16
    if w > W: w = W; h = w * 16 / 9
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h * Y / 1920, 0), H - h)
    im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1080, 1920), Image.LANCZOS).save(dst, quality=93)
