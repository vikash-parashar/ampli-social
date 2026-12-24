#!/usr/bin/env bash
# bash tools/make.sh content/videos/<id>.json  -> work/<id>/final.mp4
set -euo pipefail
spec=$1; id=$(basename "$spec" .json); work=work/$id; mkdir -p "$work/audio"
python3 tools/tts.py "$spec" "$work"
node tools/gen.js "$spec" "$work"
read dur cuts < <(python3 -c "import json;p=json.load(open('$work/plan.json'));print(p['dur'],','.join(map(str,p['cuts'])))")
flavor=$(python3 -c "import json;print(json.load(open('$spec')).get('music','pulse'))")
seed=$(python3 -c "import zlib;print(zlib.crc32(b'$id')%1000)")
python3 tools/score.py "$work" --cuts "$cuts" --dur "$dur" --flavor "$flavor" --key A --bpm 112 --seed "$seed"
node tools/render.js "$work"
python3 tools/mix.py "$work"
