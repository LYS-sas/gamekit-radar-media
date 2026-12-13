#!/usr/bin/env python3
"""Carrousel « une image, une info » GAMEKIT RADAR (modèle inspiré des posts qui marchent le mieux).
Une image officielle plein écran par page, un titre court, une phrase.
Usage : python3 carrousel_image.py config.json
Zone sûre TikTok (1080x1920) : y 300 -> 1400, x 70 -> 910."""
import json, os, shutil, subprocess, sys, html

CSS = """
@font-face{font-family:A;src:url(Anton.ttf)}
@font-face{font-family:M;src:url(Mont.ttf);font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;font-family:M,sans-serif;color:#fff;background:#070b14;position:relative}
.bg{position:absolute;inset:0;background-size:cover}
.v{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,20,.25) 0%,rgba(7,11,20,0) 22%,rgba(7,11,20,0) 40%,rgba(7,11,20,.78) 62%,rgba(7,11,20,.96) 78%,#070b14 100%)}
.blk{position:absolute;left:70px;right:170px;bottom:520px}
.mk{display:flex;align-items:center;gap:14px;margin-bottom:18px}
.mk img{width:64px;height:64px}
.mk span{font-weight:900;font-size:26px;letter-spacing:.14em;color:#fff}
.rg{display:flex;align-items:center;gap:16px;margin-bottom:18px}
.nb{width:84px;height:84px;border-radius:50%;border:6px solid #00F5FF;background:#070b14;display:flex;align-items:center;justify-content:center;font-family:A;font-size:50px;color:#00F5FF}
.pl{background:#FFD600;color:#070b14;font-weight:900;font-size:28px;letter-spacing:.08em;padding:8px 20px;border-radius:30px}
.t{font-family:A;font-size:104px;line-height:1.32;text-transform:uppercase;letter-spacing:.01em}
.t span{background:#00F5FF;color:#070b14;padding:2px 22px 6px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.t.j span{background:#FFD600}
.t.c{font-size:118px}
.d{margin-top:26px;background:rgba(7,11,20,.88);border-left:8px solid #00F5FF;padding:20px 24px;font-weight:700;font-size:40px;line-height:1.22}
.d b{color:#FFD600;font-weight:900}
.sw{margin-top:26px;font-weight:800;font-size:36px}
.pg{position:absolute;right:170px;bottom:468px;font-weight:800;font-size:26px;color:rgba(255,255,255,.8)}
.mention{margin-top:34px;font-weight:700;font-size:26px;color:rgba(255,255,255,.88);line-height:1.3}
.src{position:absolute;left:70px;right:170px;bottom:468px;font-weight:600;font-size:21px;color:rgba(255,255,255,.6);line-height:1.3}
.cmap{position:absolute;left:0;right:0;top:240px;border-top:5px solid #00F5FF;border-bottom:5px solid #00F5FF;overflow:hidden;background:#070b14}
.cmap img{display:block;width:1080px;height:100%;object-fit:cover}
.blk2{position:absolute;left:70px;right:170px}
.blk2 .rg{margin-bottom:12px}
.t1{font-family:A;font-size:84px;line-height:1.3;text-transform:uppercase;letter-spacing:.01em}
.t1 span{background:#00F5FF;color:#070b14;padding:2px 20px 5px}
.t1.j span{background:#FFD600}
.d2{margin-top:18px;background:rgba(7,11,20,.9);border-left:8px solid #00F5FF;padding:16px 22px;font-weight:700;font-size:35px;line-height:1.22}
.d2 b{color:#FFD600;font-weight:900}
.fin{position:absolute;left:70px;right:170px;top:420px;text-align:center}
.fin img{width:210px;height:210px}
.fin .t{margin-top:40px;font-size:var(--ft,112px)}
.fin .q{margin-top:30px;font-weight:800;font-size:46px}
.fin .cta{display:inline-block;margin-top:40px;border:5px solid #00F5FF;color:#00F5FF;font-weight:900;font-size:34px;padding:14px 28px;border-radius:14px}
"""


def e(t):
    return html.escape(t).replace("[[", "<b>").replace("]]", "</b>")


def doc(corps):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corps}</body></html>'


def titre(t, cls=""):
    return f'<div class="t {cls}">' + "<br>".join(f"<span>{e(l)}</span>" for l in t.split("|")) + "</div>"


def rendre(cfg):
    out = cfg["sortie"]; os.makedirs(out, exist_ok=True)
    shutil.copy("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", f"{out}/Mont.ttf")
    shutil.copy("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", f"{out}/Anton.ttf")
    ici = os.path.dirname(os.path.abspath(__file__))
    logo = os.path.join(ici, "logo_rond.png")
    shutil.copy(logo if os.path.exists(logo) else "/home/claude/pipeline/logo_rond.png", f"{out}/logo.png")
    base = cfg.get("base", os.environ.get("GKR_BASE", "/home/claude/serie/"))
    def chemin(src):
        return src if os.path.isabs(src) else base + src
    def img(src, nom):
        if not src:  # pas d'image : fond radar sombre
            subprocess.run(["python3", "-c", f"from PIL import Image,ImageDraw;im=Image.new('RGB',(1080,1920),(7,11,20));d=ImageDraw.Draw(im)\nfor r in range(120,1400,160): d.ellipse((540-r,960-r,540+r,960+r),outline=(0,70,90),width=2)\nim.save('{out}/{nom}.jpg')"])
            return f"{nom}.jpg"
        subprocess.run(["ffmpeg", "-v", "0", "-y", "-i", chemin(src), "-vf", "scale=-2:1920", "-q:v", "2", f"{out}/{nom}.jpg"])
        return f"{nom}.jpg"
    n = len(cfg["pages"]) + 2; pages = {}
    mk = '<div class="mk"><img src="logo.png"><span>GAMEKIT RADAR</span></div>'
    c = cfg["couverture"]
    pages["01"] = doc(f'<div class="bg" style="background-image:url({img(c.get("image"),"i01")});background-position:{c.get("pos","50%")} 50%"></div><div class="v"></div><div class="blk">{mk}<div class="rg"><span class="pl">{e(c["etiquette"])}</span></div>{titre(c["titre"],"c")}{titre(c["sous_titre"],"j") if c.get("sous_titre") else ""}<div class="sw">{e(c.get("swipe","Fais défiler pour les découvrir →"))}</div></div><div class="pg">1/{n}</div>')
    for k, p in enumerate(cfg["pages"], 2):
        num = p.get("num", str(k - 1))
        if p.get("plein"):  # image pleine page déjà composée (ex. carte complète), titre en haut, encadré optionnel
            shutil.copy(chemin(p["plein"]), f"{out}/c{k:02d}.jpg")
            rg = f'<div class="rg"><span class="pl">{e(p.get("etiquette", cfg["etiquette"]))}</span></div>'
            t1 = f'<div class="t1 {p.get("couleur","")}"><span>{e(p["titre"].replace("|", " "))}</span></div>'
            enc = ""
            if p.get("encadre"):
                x, y, w = p["encadre_pos"]
                enc = (f'<div class="d2" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;margin:0;'
                       f'font-size:{p.get("encadre_taille", 28)}px">{e(p["encadre"]).replace("|", "<br>")}</div>')
            pages[f"{k:02d}"] = doc(f'<div class="bg" style="background-image:url(c{k:02d}.jpg);background-position:50% 50%"></div>'
                                    f'<div class="blk2" style="top:{p.get("haut", 250)}px">{rg}{t1}</div>{enc}')
            continue
        if p.get("carte"):
            ch = p.get("carte_h", 720)
            shutil.copy(chemin(p["carte"]), f"{out}/c{k:02d}.jpg")
            fond_ = (f'<div class="bg" style="background-image:url({img(p["image"],f"i{k:02d}")});background-position:{p.get("pos","50%")} 50%;filter:blur(20px) brightness(.35);transform:scale(1.12)"></div>' if p.get("image") else "")
            rg = (f'<div class="rg">' + (f'<div class="nb">{e(num)}</div>' if num else "") + f'<span class="pl">{e(p.get("etiquette", cfg["etiquette"] + " " + num))}</span></div>')
            t1 = f'<div class="t1 {p.get("couleur","")}"><span>{e(p["titre"].replace("|", " "))}</span></div>'
            pages[f"{k:02d}"] = doc(f'{fond_}<div class="cmap" style="height:{ch + 10}px"><img src="c{k:02d}.jpg"></div><div class="blk2" style="top:{240 + ch + 10 + 22}px">{rg}{t1}<div class="d2">{e(p["texte"])}</div></div><div class="pg">{k}/{n}</div>')
            continue
        pages[f"{k:02d}"] = doc(f'<div class="bg" style="background-image:url({img(p.get("image"),f"i{k:02d}")});background-position:{p.get("pos","50%")} 50%"></div><div class="v"></div><div class="blk"><div class="rg"><div class="nb">{e(num)}</div><span class="pl">{e(p.get("etiquette", cfg["etiquette"] + " " + num))}</span></div>{titre(p["titre"], p.get("couleur",""))}<div class="d">{e(p["texte"])}</div></div><div class="pg">{k}/{n}</div>')
    f = cfg["fin"]
    pages[f"{n:02d}"] = doc(f'<div class="bg" style="background-image:url(i01.jpg);background-position:{c.get("pos","50%")} 50%;filter:blur(24px) brightness(.3);transform:scale(1.15)"></div><div class="fin" style="top:{f.get("top",420)}px;--ft:{f.get("taille",112)}px"><img src="logo.png">{titre(f["titre"])}<div class="q">{e(f["question"])}</div><div class="cta">{e(f.get("cta","ABONNE-TOI POUR LA SUITE"))}</div>' + (f'<div class="mention">{e(f["mention"])}</div>' if f.get("mention") and f.get("sur_image") else "") + '</div>' + (f'<div class="src">{e(f["sources"]).replace("|","<br>")}</div>' if f.get("sur_image") else ""))
    for nom, h in pages.items():
        fp = f"{out}/{nom}.html"; open(fp, "w", encoding="utf-8").write(h)
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1080,1920", f"--screenshot={out}/{nom}.png", "file://" + fp], capture_output=True, timeout=90)
        __import__("PIL.Image", fromlist=["Image"]).open(f"{out}/{nom}.png").convert("RGB").save(f"{out}/{nom}.jpg", quality=96, subsampling=0, optimize=True)  # 4:4:4 : textes colorés nets
        os.remove(f"{out}/{nom}.png"); os.remove(fp)
    for x in os.listdir(out):
        if (x.startswith("i") or x.startswith("c")) and x.endswith(".jpg"): os.remove(f"{out}/{x}")
    finales = sorted(x for x in os.listdir(out) if x[0].isdigit() and x.endswith(".jpg"))
    from PIL import Image, ImageDraw
    cols = 4; rows = (len(finales) + cols - 1) // cols
    S = Image.new("RGB", (cols * 324, rows * 576), "black")
    for i, x in enumerate(finales):
        im = Image.open(f"{out}/{x}").convert("RGBA")
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for box in [(0, 0, 1080, 231), (0, 1690, 1080, 1920), (925, 1170, 1080, 1690)]: d.rectangle(box, fill=(255, 0, 0, 95))
        d.rectangle((0, 1420, 925, 1690), fill=(255, 160, 0, 55))
        S.paste(Image.alpha_composite(im, ov).convert("RGB").resize((324, 576)), ((i % cols) * 324, (i // cols) * 576))
    S.save(f"{out}/_controle.jpg", quality=88)
    print("ok", out, finales)


if __name__ == "__main__":
    rendre(json.load(open(sys.argv[1], encoding="utf-8")))
