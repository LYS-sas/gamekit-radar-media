#!/usr/bin/env python3
"""Décode une image renvoyée en data URL par le navigateur (résultat d'outil enregistré en JSON)."""
import base64, json, re, sys

src, out = sys.argv[1], sys.argv[2]
txt = open(src, encoding="utf-8").read()
try:
    data = json.loads(txt)
    if isinstance(data, list):
        txt = "".join(d.get("text", "") for d in data if isinstance(d, dict))
except Exception:
    pass
m = re.search(r"data:image/(?:jpeg|png);base64,([A-Za-z0-9+/=]+)", txt)
open(out, "wb").write(base64.b64decode(m.group(1)))
print(out)
