#!/usr/bin/env bash
# CC0 model ve ses paketlerini GitHub'dan indirir (~350 MB). Kullanım: bash araclar/varlik_indir.sh /home/claude/varliklar
set -e
D="${1:-/home/claude/varliklar}"; mkdir -p "$D"; cd "$D"
for r in KayKit-Medieval-Hexagon-Pack-1.0 KayKit-Halloween-Bits-1.0 KayKit-City-Builder-Bits-1.0 KayKit-Dungeon-Remastered-1.0; do
  [ -d "$r" ] || git clone -q --depth 1 "https://github.com/KayKit-Game-Assets/$r"
done
[ -d kaykit-hex ] || ln -s KayKit-Medieval-Hexagon-Pack-1.0 kaykit-hex
if [ ! -d kenney ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ETdoFresh/kenney.nl kenney
  (cd kenney && git sparse-checkout set castle-kit-1.0 fantasy-town-kit-1.0 kenney_natureKit_2.1 kenney_piratekit_1.1 kenney_impactsounds kenney_rpgaudio)
fi
[ -d ambientsounds ] || git clone -q --depth 1 https://github.com/Muges/ambientsounds
echo "Varlıklar hazır: $D"
