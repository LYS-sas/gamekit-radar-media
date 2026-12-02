#!/usr/bin/env bash
# Prépare une session neuve pour les outils GAMEKIT RADAR.
# gtadb.org (code MIT, données et tuiles CC BY 4.0) : on clone seulement ses DONNÉES, on n'exécute jamais son code.
set -e
if [ ! -d "$HOME/scans/gtadb/.git" ]; then
  mkdir -p "$HOME/scans"
  git clone -q --filter=blob:none --no-checkout https://github.com/rolux/gtadb.org "$HOME/scans/gtadb"
  git -C "$HOME/scans/gtadb" sparse-checkout init --no-cone
  git -C "$HOME/scans/gtadb" sparse-checkout set --no-cone /readme.md /map/data/6/landmarks.json
  git -C "$HOME/scans/gtadb" checkout -q
fi
python3 -c "import cv2, numpy, PIL" 2>/dev/null || pip install --break-system-packages -q opencv-python-headless numpy pillow
echo "OK : gtadb prêt dans ~/scans/gtadb (les tuiles se téléchargent à la demande)"
