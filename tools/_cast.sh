#!/bin/bash
# Re-place every organism that has an isolated cutout, at the staging in volume_v.json.
#   tools/_cast.sh                # writes plates/_scene_cast.png and copies to _scene_live.png
# Cutout filename is the newest living_past/plates/organisms/<CR##>_*_isolated.png per organism.
cd "$(dirname "$0")/.." || exit 1
args=()
for id in $(ls living_past/plates/organisms | sed -E 's/^(CR[0-9]+)_.*/\1/' | sort -u); do
  f=$(ls -t living_past/plates/organisms/${id}_*isolated.png | head -1)
  args+=("$id:$f")
done
python3 tools/place_on_backdrop.py "${args[@]}" --out living_past/plates/_scene_cast.png "$@" \
  && cp living_past/plates/_scene_cast.png living_past/plates/_scene_live.png
