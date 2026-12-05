#!/usr/bin/env python3
"""Short YouTube avec voix off : chaque slide reste à l'écran pendant sa phrase.

Usage : python3 short_voix.py <dossier_images> <voix.mp3> <script.json> <clé> <sortie.mp4> [bornes.json]

script.json : {"<clé>": ["phrase slide 1", "phrase slide 2", ...]} (une phrase par image).
Les changements de slide sont calés sur les pauses de la voix (silencedetect), au plus près
de la position attendue d'après la longueur de chaque phrase.
"""
import json, re, subprocess, sys
from pathlib import Path

FPS, TR, LEAD, TAIL = 30, 0.3, 0.25, 1.2


def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def pauses(f):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=n=-35dB:d=0.2",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    return [(a + b) / 2 for a, b in zip(s, e)]


def frontieres(phrases, total, mids):
    n = sum(len(p) for p in phrases); cum = 0; out = []
    for p in phrases[:-1]:
        cum += len(p); attendu = total * cum / n
        proches = [m for m in mids if abs(m - attendu) < 2.0 and (not out or m > out[-1] + 1.0)]
        out.append(min(proches, key=lambda m: abs(m - attendu)) if proches else attendu)
    return out


def main(dossier, voix, script, cle, sortie, bornes=None):
    imgs = sorted(Path(dossier).glob("*.jpg"))
    phrases = json.load(open(script, encoding="utf-8"))[cle]
    if len(imgs) != len(phrases):
        raise SystemExit(f"{len(imgs)} images pour {len(phrases)} phrases")
    tv = duree(voix); total = LEAD + tv + TAIL
    fr = json.load(open(bornes)) if bornes else frontieres(phrases, tv, pauses(voix))  # bornes = horodatage des mots (transcription)
    b = [LEAD + x for x in fr]
    off = [0.0] + [x - TR / 2 for x in b]                 # début de chaque slide dans la vidéo
    lens = [off[i + 1] + TR - off[i] for i in range(len(off) - 1)] + [total - off[-1]]
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for img, t in zip(imgs, lens):
        cmd += ["-loop", "1", "-t", f"{t:.3f}", "-framerate", str(FPS), "-i", str(img)]
    nb = len(imgs)
    cmd += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", f"color=c=0x00E5FF:s=1080x10:r={FPS}", "-i", voix]
    f = [f"[{i}:v]scale=1080:1920,setsar=1,format=yuv420p[v{i}]" for i in range(nb)]
    prev = "v0"
    for i in range(1, nb):
        f.append(f"[{prev}][v{i}]xfade=transition=slideleft:duration={TR}:offset={off[i]:.3f}[x{i}]"); prev = f"x{i}"
    f.append(f"[{prev}][{nb}:v]overlay=x='-W+W*t/{total:.3f}':y=0:shortest=1[out]")
    f.append(f"[{nb + 1}:a]adelay={int(LEAD * 1000)}:all=1,loudnorm=I=-14:TP=-1.5,apad,atrim=0:{total:.3f}[a]")
    cmd += ["-filter_complex", ";".join(f), "-map", "[out]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
            "-movflags", "+faststart", sortie]
    subprocess.run(cmd, check=True)
    print(f"{sortie} : {total:.1f} s, changements à {[round(x, 1) for x in b]}")


if __name__ == "__main__":
    main(*sys.argv[1:7])
