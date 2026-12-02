#!/usr/bin/env python3
"""localiser_capture.py : retrouve l'emplacement exact d'une capture de la carte du jeu.

On donne une image (photo d'écran, image extraite d'une vidéo) qui montre la carte de pause
de GTA 6, et un point de cette image (le repère, ou le centre par défaut). L'outil recale l'image
sur la carte du jeu (tuiles « day » de gtadb.org) par correspondance de points SIFT,
puis renvoie les coordonnées du jeu de ce point, prêtes pour carte_radar.py.

Usage : python3 localiser_capture.py capture.png [x_pixel y_pixel] [--zone x0 y0 x1 y1]
Sortie : JSON {"xy": [x, y], "inliers": n, "echelle_m_par_px": s, "confiance": "..."}
"""
import json, os, sys
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carte_radar import fond, vers_jeu, vers_pixels, echelle  # noqa: E402

CACHE = os.path.expanduser("~/scans/gtadb_sift")
os.makedirs(CACHE, exist_ok=True)
sift = cv2.SIFT_create(nfeatures=0, contrastThreshold=0.02)


def prep(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.createCLAHE(2.0, (8, 8)).apply(g)


def reference(z, box=None):
    """Points SIFT d'une partie de la carte au niveau z (box en pixels du niveau z)."""
    if box is None:
        # emprise des tuiles « day » (maps.js de gtadb.org) : niveau 3 = tuiles x 4..20, y 4..25
        t = {3: (4, 4, 20, 25), 4: (8, 8, 41, 51), 5: (17, 17, 83, 103)}[z]
        box = (t[0] * 256, t[1] * 256, (t[2] + 1) * 256, (t[3] + 1) * 256)
    key = f"{CACHE}/z{z}_" + "_".join(str(int(v)) for v in box) + ".npz"
    if os.path.exists(key):
        d = np.load(key)
        return d["pts"], d["des"], box
    im = np.array(fond(z, *box))[:, :, ::-1].copy()
    kps, des = sift.detectAndCompute(prep(im), None)
    pts = np.float32([k.pt for k in kps])
    np.savez_compressed(key, pts=pts, des=des)
    return pts, des, box


def recaler(cap, z, box=None, facteurs=(1.0, 0.5, 0.25, 0.125)):
    rpts, rdes, rbox = reference(z, box)
    flann = cv2.FlannBasedMatcher({"algorithm": 1, "trees": 5}, {"checks": 64})
    best = None
    for f in facteurs:
        im = cv2.resize(cap, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f != 1 else cap
        kps, des = sift.detectAndCompute(prep(im), None)
        if des is None or len(kps) < 10:
            continue
        m = flann.knnMatch(des, rdes, k=2)
        good = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.75 * b.distance]
        if len(good) < 8:
            continue
        src = np.float32([kps[g.queryIdx].pt for g in good]) / f
        dst = np.float32([rpts[g.trainIdx] for g in good])
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 6.0)
        if H is None:
            continue
        n = int(mask.sum())
        if best is None or n > best[0]:
            best = (n, H, rbox)
    return best


CTRL = {}


def controle(chemin, sortie, px, py):
    """Image de contrôle : capture à gauche, carte du jeu recalée sur la même vue à droite."""
    cap = cv2.imread(chemin)
    h, w = cap.shape[:2]
    Hm, z, b = CTRL["H"], CTRL["z"], CTRL["box"]
    ref = np.array(fond(z, *b))[:, :, ::-1].copy()
    warped = cv2.warpPerspective(ref, np.linalg.inv(Hm), (w, h))
    for im in (cap, warped):
        cv2.circle(im, (int(px), int(py)), 18, (77, 46, 255), 4)
    cv2.imwrite(sortie, np.hstack([cap, warped]), [cv2.IMWRITE_JPEG_QUALITY, 85])


def localiser(chemin, px=None, py=None):
    cap = cv2.imread(chemin)
    h, w = cap.shape[:2]
    if px is None:
        px, py = w / 2, h / 2
    # 1) recalage grossier sur toute la carte (niveau 3), 2) affinage au niveau 5 autour
    g = recaler(cap, 3)
    if g is None:
        return {"erreur": "aucune correspondance"}
    n3, H3, b3 = g
    c = cv2.perspectiveTransform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), H3)[0]
    cx0, cy0 = c[:, 0].min() + b3[0], c[:, 1].min() + b3[1]
    cx1, cy1 = c[:, 0].max() + b3[0], c[:, 1].max() + b3[1]
    pad = max(cx1 - cx0, cy1 - cy0) * 0.35
    res = None
    zr = None
    for zz in (5, 4):
        k = echelle(zz) / echelle(3)
        boxz = ((cx0 - pad) * k, (cy0 - pad) * k, (cx1 + pad) * k, (cy1 + pad) * k)
        if max(boxz[2] - boxz[0], boxz[3] - boxz[1]) <= 4200:
            zr = zz
            break
    if zr is not None:
        span = max(boxz[2] - boxz[0], boxz[3] - boxz[1])
        f = min(1.0, max(0.125, (span / 1.7) / max(w, h)))
        r = recaler(cap, zr, boxz, facteurs=sorted({1.0, round(f, 3), round(min(1.0, f * 2), 3)}, reverse=True))
        if r is not None and r[0] >= 20:
            nz, Hz, bz = r
            p = cv2.perspectiveTransform(np.float32([[[px, py]]]), Hz)[0][0]
            x, y = vers_jeu(p[0] + bz[0], p[1] + bz[1], zr)
            res = {"xy": [round(float(x), 1), round(float(y), 1)], "inliers": nz, "niveau": zr}
            H5 = Hz
            CTRL["H"], CTRL["z"], CTRL["box"] = Hz, zr, bz
    if res is None:
        p = cv2.perspectiveTransform(np.float32([[[px, py]]]), H3)[0][0]
        x, y = vers_jeu(p[0] + b3[0], p[1] + b3[1], 3)
        res = {"xy": [round(float(x), 1), round(float(y), 1)], "inliers": n3, "niveau": 3}
    # échelle de la capture (m par pixel)
    Hs = H3 if res["niveau"] == 3 else H5
    a = cv2.perspectiveTransform(np.float32([[[px, py], [px + 100, py]]]), Hs)[0]
    res["echelle_m_par_px"] = round(float(np.linalg.norm(a[1] - a[0]) / 100 / echelle(res["niveau"])), 3)
    res["confiance"] = "bonne" if res["inliers"] >= 40 else ("moyenne" if res["inliers"] >= 15 else "faible")
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    ctrl = None
    if "--controle" in a:
        i = a.index("--controle"); ctrl = a[i + 1]; del a[i:i + 2]
    px = py = None
    if len(a) >= 3:
        px, py = float(a[1]), float(a[2])
    r = localiser(a[0], px, py)
    print(json.dumps(r, ensure_ascii=False))
    if ctrl and "H" in CTRL:
        img = cv2.imread(a[0]); hh, ww = img.shape[:2]
        controle(a[0], ctrl, px if px is not None else ww / 2, py if py is not None else hh / 2)
