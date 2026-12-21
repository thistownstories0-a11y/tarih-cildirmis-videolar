#!/usr/bin/env bash
# animation-engine'i bulut çalışma alanına kurar ve iki yamayı uygular:
#  1) Altyazı yazı tipine Türkçe ş/Ş/ğ/Ğ/İ harflerini ekler (Fredoka-TR.ttf)
#  2) ENGINE_FAST=1 ile 1080x1920 render'ı ekran kartı olmayan makinede hızlandırır
# Kullanım: bash araclar/motor_kur.sh /home/claude/animation-engine
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-/home/claude/animation-engine}"
SRC=$(dirname "$(find / -path /proc -prune -o -name SKILL.md -path '*animation-engine*' -print 2>/dev/null | head -1)")
[ -d "$DEST" ] || cp -r "$SRC" "$DEST"
cd "$DEST"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q --disable-pip-version-check -r requirements.txt fonttools trimesh pillow scipy
[ -f .env ] || cp .env.example .env 2>/dev/null || true
.venv/bin/python "$HERE/yamalar.py" "$DEST"
bash "$HERE/varlik_indir.sh" /home/claude/varliklar
echo "Hazır: cd $DEST && ENGINE_FAST=1 xvfb-run -a -s '-screen 0 1280x1024x24' .venv/bin/python -m engine render stories/<ad> --quality preview"
