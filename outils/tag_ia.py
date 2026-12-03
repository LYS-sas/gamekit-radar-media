"""Bandeau de transparence discret pour les images IA (demande de Yohann du 3 déc. : plus petit et plus discret)."""
from PIL import Image, ImageDraw, ImageFont
FONT = '/home/claude/serie/carrousels/crabe/Mont.ttf'
def tag(im, x=40, y=246, t='Image IA · pas une capture du jeu', taille=19):
    im = im.convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(FONT, taille); f.set_variation_by_name('SemiBold'); bb = d.textbbox((0, 0), t, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.rounded_rectangle((x, y, x + tw + 16, y + th + 12), radius=7, fill=(7, 11, 20, 150))
    d.text((x + 8, y + 4 - bb[1] + 2), t, font=f, fill=(255, 255, 255, 230))
    return Image.alpha_composite(im, ov).convert('RGB')
