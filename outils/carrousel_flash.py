#!/usr/bin/env python3
"""Carrousel FLASH GAMEKIT RADAR : 3 slides (accroche, info + carte, question qui fait commenter).
Usage : python3 carrousel_flash.py config.json
config = {
 "sortie": "...",
 "couverture": {"fond": "chemin.jpg" | "fond_affiche": {"stop": "STOP!", "ligne": "DON'T FLUSH", "hashtag": "#NOFLUSHERS", "qr": "TRUTH"},
                "pill": "CODE DU JOUR #1", "titre": "Le coffre|du bowling", "code_cache": "????" (option),
                "sous_titre": "...", "swipe": "Le code →", "tag": "ILLUSTRATION · PAS UNE CAPTURE DU JEU" (option)},
 "info": {"carte": "chemin.jpg", "etiquette": "LE CODE", "titre": "0300", "texte": "... [[gras]] ..."},
 "question": {"titre": "...|...", "question": "...", "choix": ["A · ...", "B · ...", "C · ..."], "cta": "...", "sources": "...|..."}
}
"""
import html, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carrousel_image as ci

CSS = ci.CSS + """
.sombre{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,20,.3) 0%,rgba(7,11,20,.15) 30%,rgba(7,11,20,.8) 55%,rgba(7,11,20,.97) 75%,#070b14 100%)}
.pad{display:inline-flex;gap:14px;margin:6px 0 4px;padding:16px 22px;background:#05080f;border:5px solid #00F5FF;border-radius:22px;box-shadow:0 0 34px rgba(0,245,255,.45)}
.pad span{width:92px;height:118px;border-radius:12px;background:#0d1626;display:flex;align-items:center;justify-content:center;font-family:A;font-size:92px;color:#00F5FF;text-shadow:0 0 18px rgba(0,245,255,.8)}
.tagv{position:absolute;left:560px;top:290px;max-width:340px;line-height:1.3;background:#070b14;color:#fff;font-weight:600;font-size:24px;padding:6px 12px;border-radius:10px;letter-spacing:.02em}
.carreaux{position:absolute;inset:0;background-color:#cfe3e8;background-image:linear-gradient(#9fb9c0 3px,transparent 3px),linear-gradient(90deg,#9fb9c0 3px,transparent 3px);background-size:120px 120px}
.affiche{position:absolute;left:80px;top:270px;width:420px;padding:24px 22px 20px;background:#f4eedc;transform:rotate(-4deg);box-shadow:0 24px 60px rgba(0,0,0,.45);text-align:center;color:#111}
.affiche:before{content:"";position:absolute;left:50%;top:-14px;width:120px;height:34px;margin-left:-60px;background:rgba(255,240,170,.85);transform:rotate(3deg)}
.affiche .s{font-family:A;font-size:108px;line-height:1;color:#d81e1e;letter-spacing:.02em}
.affiche .l{font-family:A;font-size:54px;line-height:1.05;margin-top:6px}
.affiche img{width:180px;height:180px;margin-top:12px;image-rendering:pixelated}
.affiche .h{font-weight:900;font-size:26px;margin-top:6px;letter-spacing:.04em}
.q{position:absolute;left:70px;right:170px;top:300px}
.q .t{font-size:96px}
.qq{margin-top:26px;font-weight:800;font-size:42px}
.ch{margin-top:18px;background:rgba(7,11,20,.9);border:4px solid #00F5FF;border-radius:18px;padding:16px 22px;font-weight:800;font-size:38px;line-height:1.2}
.ch b{color:#FFD600;font-family:A;font-weight:400;font-size:44px;margin-right:10px}
.cta2{display:inline-block;margin-top:30px;background:#FFD600;color:#070b14;font-weight:900;font-size:32px;padding:14px 26px;border-radius:14px}
.src2{position:absolute;left:70px;right:170px;top:1500px;font-weight:600;font-size:21px;color:rgba(255,255,255,.6);line-height:1.3}
"""


def e(t):
    return ci.e(t)


def doc(corps):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corps}</body></html>'


def rendre(cfg):
    out = cfg["sortie"]; os.makedirs(out, exist_ok=True)
    for x in os.listdir(out):
        if x.endswith(".jpg"): os.remove(os.path.join(out, x))
    shutil.copy("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", f"{out}/Mont.ttf")
    shutil.copy("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", f"{out}/Anton.ttf")
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_rond.png"), f"{out}/logo.png")
    base = cfg.get("base", "/home/claude/serie/")
    ch = lambda s: s if os.path.isabs(s) else base + s
    c, inf, q = cfg["couverture"], cfg["info"], cfg["question"]
    mk = '<div class="mk"><img src="logo.png"><span>GAMEKIT RADAR</span></div>'
    # 1. couverture
    if c.get("fond_affiche"):
        a = c["fond_affiche"]
        import qrcode
        qrcode.make(a.get("qr", "GAMEKIT RADAR"), border=1).save(f"{out}/qr.png")
        fond = (f'<div class="carreaux"></div><div class="affiche"><div class="s">{e(a["stop"])}</div><div class="l">{e(a["ligne"])}</div>'
                f'<img src="qr.png"><div class="h">{e(a["hashtag"])}</div></div><div class="sombre" style="background:linear-gradient(180deg,rgba(7,11,20,0) 40%,rgba(7,11,20,.85) 60%,#070b14 78%)"></div>')
    else:
        shutil.copy(ch(c["fond"]), f"{out}/f1.jpg")
        fond = '<div class="bg" style="background-image:url(f1.jpg);background-position:50% 50%"></div><div class="sombre"></div>'
    pad = ""
    if c.get("code_cache"):
        pad = '<div class="pad">' + "".join(f"<span>{e(x)}</span>" for x in c["code_cache"]) + "</div>"
    tag = f'<div class="tagv">{e(c["tag"])}</div>' if c.get("tag") else ""
    p1 = doc(f'{fond}{tag}<div class="blk">{mk}<div class="rg"><span class="pl">{e(c["pill"])}</span></div>{ci.titre(c["titre"], "c")}{pad}'
             f'{ci.titre(c["sous_titre"], "j") if c.get("sous_titre") else ""}<div class="sw">{e(c.get("swipe", "Fais défiler →"))}</div></div><div class="pg">{e(c.get("pg", "1/3"))}</div>')
    # 2. info + carte
    shutil.copy(ch(inf["carte"]), f"{out}/c2.jpg")
    hh = inf.get("carte_h", 720)
    p2 = doc(f'<div class="cmap" style="height:{hh + 10}px"><img src="c2.jpg"></div><div class="blk2" style="top:{240 + hh + 32}px">'
             f'<div class="rg"><span class="pl">{e(inf["etiquette"])}</span></div><div class="t1 {inf.get("couleur", "")}"><span>{e(inf["titre"])}</span></div>'
             f'<div class="d2">{e(inf["texte"])}</div></div><div class="pg">{e(inf.get("pg", "2/3"))}</div>')
    # 3. question
    choix = "".join(f'<div class="ch"><b>{e(x.split(" · ", 1)[0])}</b>{e(x.split(" · ", 1)[1])}</div>' for x in q["choix"])
    if q.get("image"):  # illustration (IA ou officielle) derrière la question, légèrement assombrie
        shutil.copy(ch(q["image"]), f"{out}/q3.jpg")
        fond3 = '<div class="bg" style="background-image:url(q3.jpg);background-position:50% 50%;filter:brightness(.6)"></div>'
    else:
        fond3 = '<div class="bg" style="background-image:url(c2.jpg);background-position:50% 50%;filter:blur(22px) brightness(.3);transform:scale(1.15)"></div>'
    p3 = doc(f'{fond3}'
             f'<div class="q"><div class="rg"><span class="pl">{e(q.get("pill", "À TOI"))}</span></div>{ci.titre(q["titre"])}<div class="qq">{e(q["question"])}</div>{choix}'
             f'<div class="cta2">{e(q.get("cta", "ABONNE-TOI : UN SECRET CHAQUE MATIN"))}</div></div>'
             + (f'<div class="src2">{e(q["sources"]).replace("|", "<br>")}</div>' if q.get("sur_image") else "") + '<div class="pg">3/3</div>')
    for nom, h in [("01", p1), ("02", p2), ("03", p3)]:
        fp = f"{out}/{nom}.html"; open(fp, "w", encoding="utf-8").write(h)
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--window-size=1080,1920", f"--screenshot={out}/{nom}.png", "file://" + fp], capture_output=True, timeout=90)
        __import__("PIL.Image", fromlist=["Image"]).open(f"{out}/{nom}.png").convert("RGB").save(f"{out}/{nom}.jpg", quality=96, subsampling=0, optimize=True)  # 4:4:4 : textes colorés nets
        os.remove(f"{out}/{nom}.png"); os.remove(fp)
    for x in ("f1.jpg", "c2.jpg", "qr.png", "q3.jpg"):
        if os.path.exists(f"{out}/{x}"): os.remove(f"{out}/{x}")
    from PIL import Image, ImageDraw
    S = Image.new("RGB", (3 * 360, 640), "black")
    for i, x in enumerate(["01.jpg", "02.jpg", "03.jpg"]):
        im = Image.open(f"{out}/{x}").convert("RGBA")
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for box in [(0, 0, 1080, 231), (0, 1690, 1080, 1920), (925, 1170, 1080, 1690)]: d.rectangle(box, fill=(255, 0, 0, 90))
        S.paste(Image.alpha_composite(im, ov).convert("RGB").resize((360, 640)), (i * 360, 0))
    S.save(f"{out}/_controle.jpg", quality=88)
    print("ok", out)


if __name__ == "__main__":
    rendre(json.load(open(sys.argv[1], encoding="utf-8")))
