#!/usr/bin/env python3
"""Transforme un carrousel (images 1080x1920 + son JSON) en YouTube Short muet.

Usage : python3 short_carrousel.py <dossier_images> <carrousel.json> <sortie.mp4>

- Durée de chaque slide calculée sur la quantité de texte (temps de lecture).
- Transition « glisser » entre les slides, comme un carrousel.
- Barre de progression fine en haut.
- Piste audio silencieuse : Yohann ajoute un son de la bibliothèque YouTube dans l'appli.
"""
import json, re, subprocess, sys
from pathlib import Path

FPS, TR = 30, 0.35          # images/s, durée de la transition
COUV, FIN = 2.6, 4.5        # durée couverture et dernière slide
MAX_TOTAL = 59.0            # reste sous 60 s pour que la musique couvre tout


def mots(txt):
    txt = re.sub(r"\[\[|\]\]|\|", " ", txt or "")
    return len(txt.split())


def durees(cfg, n_images):
    pages = cfg.get("pages", [])
    d = [COUV]
    for p in pages:
        n = mots(p.get("titre")) + mots(p.get("texte"))
        d.append(min(6.5, max(4.0, 1.0 + n / 4.5)))
    d.append(FIN)
    if len(d) != n_images:
        raise SystemExit(f"{n_images} images mais {len(d)} slides dans le JSON")
    total = sum(d) - TR * (len(d) - 1)
    if total > MAX_TOTAL:                      # on raccourcit les pages, pas la couverture ni la fin
        k = (MAX_TOTAL - COUV - FIN + TR * (len(d) - 1)) / sum(d[1:-1])
        d = [d[0]] + [x * k for x in d[1:-1]] + [d[-1]]
    return d


def main(dossier, js, sortie):
    imgs = sorted(Path(dossier).glob("*.jpg"))
    d = durees(json.load(open(js, encoding="utf-8")), len(imgs))
    total = sum(d) - TR * (len(d) - 1)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for img, t in zip(imgs, d):
        cmd += ["-loop", "1", "-t", f"{t:.3f}", "-framerate", str(FPS), "-i", str(img)]
    cmd += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", f"color=c=0x00E5FF:s=1080x10:r={FPS}",
            "-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    f = [f"[{i}:v]scale=1080:1920,setsar=1,format=yuv420p[v{i}]" for i in range(len(imgs))]
    prev, off = "v0", 0.0
    for i in range(1, len(imgs)):
        off += d[i - 1] - TR
        f.append(f"[{prev}][v{i}]xfade=transition=slideleft:duration={TR}:offset={off:.3f}[x{i}]")
        prev = f"x{i}"
    nb = len(imgs)
    f.append(f"[{prev}][{nb}:v]overlay=x='-W+W*t/{total:.3f}':y=0:shortest=1[out]")
    cmd += ["-filter_complex", ";".join(f), "-map", "[out]", "-map", f"{nb + 1}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", sortie]
    subprocess.run(cmd, check=True)
    print(f"{sortie} : {total:.1f} s, slides {[round(x, 1) for x in d]}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
